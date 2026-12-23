#!/usr/bin/env python3
"""E2 Step 4 yields with the UNCHANGED frozen code path:
 bgmodel.load/regions (05a) + the row body of scripts/sel_tables.py (exec'd verbatim, as build_table_v13.py does) with class prompt_irreducible
 weights: w = Event.Weight * 1e3*k/N_gen * 500 * C(=1) * (1+r_tau[VBS]) ; kind == 0 rows; frozen cut-based selection from work/sel/selection_final.json (as sel_v14.py).
Usage: python3 -P e2_yields.py <out.json> [--repro]   (--repro: B_QCD/B_EW_Waajj_nomjj from the frozen skims, must give 0.977 total with T_ttaa_1l = 0)
New samples: skims in work/e2/skim, k = 0.960076 (as B_*_Waajj), N_gen = sum of n_lhe of the job jsons (p2/production/e2/<s>/*.json)."""
import sys, os, json, glob, textwrap, numpy as np
WHS = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/scripts"; sys.path.insert(0, WHS)
import bgmodel as B
from bgmodel import regions, LUMI, WH
out = sys.argv[1]; REPRO = "--repro" in sys.argv
Y = json.load(open(f"{WH}/work/bgmodel/yields.json")); RTAU = Y["regions"]["VBS"]["r_tau"]
cb = json.load(open(f"{WH}/work/sel/selection_final.json"))["cut_based"]["cuts"]
src = open(f"{WHS}/sel_tables.py").read(); body = textwrap.dedent(src[src.index("        lep, ph, j, met = D"):src.index("        if (c in (\"signal\", \"tau_feeddown\")")])
PE2 = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/e2"; SKE2 = f"{WH}/work/e2/skim"
NEW = ("D_QCD_Wajj_Wlva", "D_EW_Wajj_Wlva"); OLD = ("B_QCD_Waajj_nomjj", "B_EW_Waajj_nomjj")
def ngen_e2(s):
    n = 0; files = sorted(glob.glob(f"{PE2}/{s}/{s}_s*.json"))
    for f in files: n += json.load(open(f))["n_lhe"]
    return n, len(files)
for s in NEW:
    n, nf = ngen_e2(s)
    if n: B.SAMP[s] = dict(B.SAMP["B_QCD_Waajj_nomjj"], sample=s, N_generated_LHE=str(n), files_glob=f"{s}/{s}_s*.root", k="0.960076")
assert float(B.SAMP["B_QCD_Waajj_nomjj"]["k"]) == float(B.SAMP["B_EW_Waajj_nomjj"]["k"]) == 0.960076
res = dict(r_tau=RTAU, cuts=cb, lumi=LUMI, samples={})
for s in (OLD if REPRO else NEW):
    if s in NEW: B.SK = SKE2
    else: B.SK = f"{WH}/work/bgmodel/skim"
    D = B.load(s)
    if D is None: print("no skims", s); continue
    R, d = regions(D); cols = {}; meta = {"samples": []}
    def add(k, v): cols.setdefault(k, []).append(v)
    kind = D["kind"]; w = D["w"]*D["norm"]*LUMI*D["cfac"][:, 0]; m = R["VBS"] & (kind == 0); whf = np.zeros(len(w)); w = w*(1+RTAU)
    env = dict(D=D, m=m, w=w, whf=whf, s=s, c="prompt_irreducible", d=d, sid=0, meta=meta, CID={"prompt_irreducible": 1}, add=add, kind=kind, np=np, KMODE=False, TAUC=set(), RTAU=RTAU, LUMI=LUMI)
    exec(compile(body, "sel_body", "exec"), env); t = {k: np.concatenate(v) for k, v in cols.items()}
    tw = t["w"]
    F = (t["mjj"] > cb["mjj"]) & (t["deta"] > cb["deta"]) & (t["ptgg"] > cb["ptgg"]) & (t["met"] > cb["met"]) & (t["mt"] > cb["mt"]) & (t["ptl"] > cb["ptl"]) & (np.abs(t["mgg"]-125) < cb["hw"]) & (t["zstar"] < cb["zs"])
    def ys(x):
        return dict(Y=float(x.sum()), stat=float(np.sqrt((x**2).sum())), nraw=int(len(x)), neff=float(x.sum()**2/(x**2).sum()) if len(x) and (x**2).sum() > 0 else 0.0)
    # PRE and PEAK from the region masks (kind 0, same weights); VBS and FINAL from the table rows
    wall = D["w"]*D["norm"]*LUMI*D["cfac"][:, 0]*(1+RTAU)
    r = dict(N_gen=float(B.SAMP[s]["N_generated_LHE"]), k=float(B.SAMP[s]["k"]), n_files=D["n_files"], n_events_skimmed=D["n_events_skimmed"],
             PRE=ys(wall[R["PRE"] & (kind == 0)]), VBS=ys(tw), PEAK=ys(wall[R["PEAK"] & (kind == 0)]), FINAL=ys(tw[F]),
             mgg_hist_VBS_100_180=np.histogram(t["mgg"], bins=np.arange(100, 182, 2), weights=tw)[0].tolist(),
             mgg_hist_finalnowin_100_180=np.histogram(t["mgg"][(t["mjj"] > cb["mjj"]) & (t["deta"] > cb["deta"]) & (t["ptgg"] > cb["ptgg"]) & (t["met"] > cb["met"])], bins=np.arange(100, 182, 2), weights=tw[(t["mjj"] > cb["mjj"]) & (t["deta"] > cb["deta"]) & (t["ptgg"] > cb["ptgg"]) & (t["met"] > cb["met"])])[0].tolist(),
             ncls1_final=int((t["ncls1"][F] > 0).sum()), drlg_final=[float(x) for x in np.sort(t["drlg"][F])[:20]],
             pt1_final=t["pt1"][F].tolist(), pt2_final=t["pt2"][F].tolist(), ptl_final=t["ptl"][F].tolist(), drlg_all_final=t["drlg"][F].tolist(), w_final=tw[F].tolist(),
             VBS_rows=dict(pt2=t["pt2"].tolist(), drlg=t["drlg"].tolist(), w=tw.tolist(), F=F.tolist()))
    res["samples"][s] = r; print(s, {k: r[k] for k in ("N_gen", "PRE", "VBS", "PEAK", "FINAL")}, flush=True)
json.dump(res, open(out, "w"))
