#!/usr/bin/env python3
"""E3 Step 2 test-job validation (adapted from scripts/e2/check_test_e2.py v2: decay Z instead of W). Usage: python3 -P check_test_e3.py <out.json> <sample> [<sample> ...]   (files in work/e3_zh/test/<sample>/)
Pass criteria (E3_ZH_prompt.md Step 2: exit 0, right LHE photon structure in ALL events, PY8/LHE sigma within 1 %, readable by the ZH analysis code [checked separately with ntuple.py]):
 (1) condor exit 0 (checked separately with condor_history) and 'done OK' in the job .out;
 (2) n_lhe == n_delphes == 2000;
 (3) PY8 sigma vs LHE sigma within 1 %: LHE sigma = sum of all <init> process lines (both charges); PY8 = '| sum |' line (mb -> pb); also sum(Event.Weight)/N (pb) from Delphes;
 (4) every LHE event has exactly two photons, exactly one with LHE mother = the Z whose daughters contain a charged lepton (decay photon), one not (production photon), and the Z daughters are l+ l- gamma of one flavour;
     at generator level after the shower: fraction of events in which BOTH LHE photons are matched (dR < 0.1) to prompt status-1 photons of GenTruth (gph_prompt), and the
     n_prompt_photons distribution (05a definition, pT>15, isolation) for information."""
import sys, json, glob, gzip, re, math, numpy as np, uproot, awkward as ak
WH = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; DRM = float(sys.argv[sys.argv.index("--drmax")+1]) if "--drmax" in sys.argv else 0.3
if "--drmax" in sys.argv: i_ = sys.argv.index("--drmax"); del sys.argv[i_:i_+2]
def lhe_parse(path):
    init = []; ev = []; cur = None; in_init = False; in_ev = False
    with gzip.open(path, "rt") as f:
        for line in f:
            s = line.strip()
            if s.startswith("<init>"): in_init = True; k = 0; continue
            if s.startswith("</init>"): in_init = False; continue
            if in_init:
                k += 1
                if k >= 2 and s and not s.startswith("<"): init.append([float(x) for x in s.split()[:4]])
                continue
            if s.startswith("<event"): in_ev = True; cur = []; hdr = None; continue
            if s.startswith("</event>"): ev.append((hdr, cur)); in_ev = False; continue
            if in_ev:
                if s.startswith("<") or s.startswith("#"): in_ev = in_ev if not s.startswith("<rwgt") else in_ev; continue
                p = s.split()
                if hdr is None: hdr = p; continue
                if len(p) >= 13: cur.append(dict(id=int(p[0]), st=int(p[1]), m1=int(p[2]), px=float(p[6]), py=float(p[7]), pz=float(p[8]), e=float(p[9])))
    return init, ev
def etaphi(p):
    pt = math.hypot(p["px"], p["py"]); return pt, math.asinh(p["pz"]/pt) if pt > 0 else 0.0, math.atan2(p["py"], p["px"])
res = {}
for smp in sys.argv[2:]:
    d = f"{WH}/work/e3_zh/test/{smp}"; js = sorted(glob.glob(f"{d}/{smp}_s*.json")); assert len(js) == 1, js; J = json.load(open(js[0])); tag = js[0][:-5]
    r = dict(n_lhe=J["n_lhe"], n_delphes=J["n_delphes"], seed=J["mg_seed"], gridpack_sha256=J["gridpack_sha256"])
    m = re.search(r"\|\s+sum\s+\|\s+(\d+)\s+(\d+)\s+(\d+)\s+\|\s+(\S+)\s+(\S+)\s+\|", J["pythia_sum_line"]); r["sigma_py8_pb"] = float(m.group(4))*1e9; r["sigma_py8_err_pb"] = float(m.group(5))*1e9
    init, ev = lhe_parse(tag + ".lhe.gz"); r["lhe_init_lines"] = init; r["sigma_lhe_pb"] = sum(x[0] for x in init); r["sigma_lhe_err_pb"] = math.sqrt(sum(x[1]**2 for x in init))
    r["sigma_lhe_events_mean_w_pb"] = float(np.mean([float(h[2]) for h, _ in ev])) if ev else None
    T = uproot.open(tag + ".root")["Delphes"]; w = ak.to_numpy(ak.firsts(T["Event/Event.Weight"].array())); r["sigma_delphes_sumw_over_N_pb"] = float(w.sum()/len(w))
    r["py8_over_lhe"] = r["sigma_py8_pb"]/r["sigma_lhe_pb"]; r["delphes_over_lhe"] = r["sigma_delphes_sumw_over_N_pb"]/r["sigma_lhe_pb"]
    # photon origin (LHE)
    nbad = 0; nlep = {11: 0, 13: 0}; dec = []
    G = uproot.open(tag + "_gen.root")["GenTruth"].arrays(["gph_pt", "gph_eta", "gph_phi", "gph_prompt", "n_prompt_photons"], library="ak")
    both = 0; dmatch = 0; pmatch = 0
    for i, (h, P) in enumerate(ev):
        ph = [p for p in P if p["id"] == 22 and p["st"] == 1]
        # decay Z = the Z whose daughters contain a charged lepton (EW events may carry a second, hadronic W/Z resonance)
        Wl = [j for j, p in enumerate(P) if p["id"] == 23 and any(q["m1"] == j+1 and abs(q["id"]) in (11, 13) for q in P)]
        Wd = [p for p in P if Wl and p["m1"] == Wl[0]+1]; frw = [p for p in Wd if p["id"] == 22]
        ok = len(Wl) == 1 and len(ph) == 2 and len(frw) == 1 and sorted(p["id"] for p in Wd) in ([-11, 11, 22], [-13, 13, 22])
        if not ok: nbad += 1; continue
        for p in Wd:
            if abs(p["id"]) in nlep: nlep[abs(p["id"])] += 1
        if i < len(G):
            g = [(pt, e, f) for pt, e, f, q in zip(G["gph_pt"][i], G["gph_eta"][i], G["gph_phi"][i], G["gph_prompt"][i]) if q]
            used = set()
            def matched(p, dmax=DRM):   # v2: nearest not-yet-used prompt gen photon within DRM (v1: any within 0.1); PY8 recoil shifts photon directions
                _, e0, f0 = etaphi(p); best = None
                for k, (_, e, f) in enumerate(g):
                    dd = math.hypot(e - e0, (f - f0 + math.pi) % (2*math.pi) - math.pi)
                    if k not in used and dd < dmax and (best is None or dd < best[0]): best = (dd, k)
                if best: used.add(best[1])
                return best is not None
            a = matched(frw[0]); b = matched([p for p in ph if p is not frw[0]][0]); dmatch += a; pmatch += b; both += a and b
        _, e1, f1 = etaphi(frw[0]); dec.append(min(math.hypot(e1-etaphi(l)[1], (f1-etaphi(l)[2]+math.pi) % (2*math.pi)-math.pi) for l in Wd if abs(l["id"]) in (11, 13)))
    n = len(ev); r.update(lhe_events=n, lhe_events_bad_photon_structure=nbad, lhe_Z_lepton_flavours=nlep, frac_decay_photon_matched_prompt=dmatch/n, frac_prod_photon_matched_prompt=pmatch/n, frac_both_matched_prompt=both/n,
             n_prompt_photons_hist=np.bincount(ak.to_numpy(G["n_prompt_photons"])).tolist(), dR_lep_decayphoton_quantiles=np.quantile(dec, [0, 0.05, 0.25, 0.5, 0.75]).tolist() if dec else None)
    out = open(f"{WH}/work/e3_zh/condor/{smp}_{J['mg_seed']}.out").read(); r["job_done_ok"] = "done OK" in out
    r["PASS"] = bool(r["job_done_ok"] and r["n_lhe"] == 2000 and r["n_delphes"] == 2000 and abs(r["py8_over_lhe"]-1) <= 0.01 and nbad == 0)   # photon matching after the shower: information only (E2 lesson: recoil / gamma->ff)
    res[smp] = r; print(smp, {k: v for k, v in r.items() if k not in ("lhe_init_lines",)}, flush=True)
json.dump(res, open(sys.argv[1], "w"), indent=1)
