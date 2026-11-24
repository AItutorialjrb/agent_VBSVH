#!/usr/bin/env python3
"""E1-D14 (v3, refit_v3.json): N_CMS = K (c_r Y1 + c_r^2 Y2); NOMINAL rows = K x (c_r(pT(gg)) x one-fake + c_r^2 x two-fake); LOW = c_r(1-u) with K = 1; HIGH (E1-D15) = the single variant with the largest total among {E1-D12 literal binned/flat/yield-level +1 sigma (wh_rows_v2.json), K(1+dK) x binned/flat/yield-level +1 sigma}, components of that same variant; the non-prompt-lepton gamma+jets term is NOT subtracted from N_CMS. WH fake-photon rows (05a classes fake_photon_1 / fake_photon_2) with the per-photon calibration factor c from refit.json (W group, rate table B = the 05a table the WH model uses).
Rows = 05a skims (kind 1 rows of F_QCD_Wajjj_nomjj, F_EW_Wajj_nomjj, T_tta_1l, T_tWa_1l; kind 2 rows of F_Wjjjj, T_ttjj_1l), regions VBS / PEAK / PRE of scripts/bgmodel.py, events at 500 fb-1, tau factor (1+r_tau) as in bg_yields.py (nominal).
Nominal = c(pT(gg)) binned (CMS Fig. 2 bins 0/40/80/180/inf, last-bin c above), one-fake x c, two-fake x c^2, applied per row by its pT(gg); low = same with c_b(1-u_b); high = max over {binned +u_b, flat c(1+u_flat) (one x c, two x c^2), yield-level c_y(1+u_y) on both rows}.
u = total relative uncertainty (toy stat+syst, channel spread, qCut, pairing). Direct-count variants: kind 3 (genuine) and kind 4 (incl. artefacts) rows, weight 1, no c.  Usage: apply_c_wh.py <refit.json> <out.json> [--ccheck]"""
import sys, json, numpy as np
sys.path.insert(0, "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/scripts")
import bgmodel as B
refit = json.load(open(sys.argv[1])); out = sys.argv[2]; G = refit["B"]["groups"]["W"]; KK = G["K"]; DK = G["K_rel_unc"]; LIT = json.load(open("/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/p2/wh_rows_v2.json"))
ONE = ["F_QCD_Wajjj_nomjj", "F_EW_Wajj_nomjj", "T_tta_1l", "T_tWa_1l"]; TWO = ["F_Wjjjj", "T_ttjj_1l"]; EDG = np.array(list(G['bin_edges'][:-1]) + [1e9]); NB = len(G['c_bin'])
Y = json.load(open("/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/bgmodel/yields.json"))
cb = np.array(G["c_bin"]); ub = np.array(G["c_bin_rel_total"]); cf = G["c_flat"]; uf = G["flat_rel_total"]; cy = G["c_y"]; uy = G["y_rel_total"]
res = {"group": "W", "table": "B", "c_bin": cb.tolist(), "u_bin": ub.tolist(), "c_flat": cf, "u_flat": uf, "c_y": cy, "u_y": uy, "regions": {}}
acc = {r: {k: dict(one=0.0, two=0.0, o2=0.0, t2=0.0) for k in ("c1", "nom", "low", "hi_bin", "hi_flat", "hi_y", "dir3", "dir4")} for r in ("PRE", "VBS", "PEAK")}
for s in ONE + TWO:
    D = B.load(s)
    if D is None: print("missing", s); continue
    R, _ = B.regions(D, iso=True); kind = D["kind"]; fk = 1 if s in ONE else 2; w0 = D["w"]*D["norm"]*B.LUMI*D["f"][:, 0]
    ph = D["ph"]; ptgg = np.hypot(ph[:, :, 0]*np.cos(ph[:, :, 2]) if False else (ph[:, 0, 0]*np.cos(ph[:, 0, 2]) + ph[:, 1, 0]*np.cos(ph[:, 1, 2])), ph[:, 0, 0]*np.sin(ph[:, 0, 2]) + ph[:, 1, 0]*np.sin(ph[:, 1, 2]))
    ib = np.clip(np.digitize(ptgg, EDG) - 1, 0, NB-1)
    for rn in ("PRE", "VBS", "PEAK"):
        m = R[rn] & (kind == fk); p = 1 if fk == 1 else 2; a = acc[rn]; key = "one" if fk == 1 else "two"
        def add(name, fac, mm=m, wv=w0):
            a[name][key] += float((wv*fac)[mm].sum()); a[name]["o2" if fk == 1 else "t2"] += float(((wv*fac)[mm]**2).sum())
        add("c1", 1.0); add("nom", KK*cb[ib]**p); add("low", (cb[ib]*(1-ub[ib]))**p); add("hi_bin", KK*(1+DK)*(cb[ib]*(1+ub[ib]))**p); add("hi_flat", KK*(1+DK)*(cf*(1+uf))**p); add("hi_y", KK*(1+DK)*cy*(1+uy))
        d3 = D["w"]*D["norm"]*B.LUMI; add("dir3", 1.0, R[rn] & (kind == 3), d3); add("dir4", 1.0, R[rn] & (kind == 4), d3)
for rn in ("PRE", "VBS", "PEAK"):
    rt = Y["regions"][rn]["r_tau"]; tf = 1 + rt; a = acc[rn]; o = {}
    for k, v in a.items(): o[k] = dict(one=v["one"]*tf, two=v["two"]*tf, total=(v["one"]+v["two"])*tf, stat=float(np.sqrt(v["o2"]+v["t2"]))*tf)
    litv = {"lit_"+k: LIT["regions"][rn][k] for k in ("hi_bin", "hi_flat", "hi_y")}; cand = {**{k: o[k] for k in ("hi_bin", "hi_flat", "hi_y")}, **litv}
    best = max(cand, key=lambda k: cand[k]["total"])   # E1-D15: ONE variant (largest total); its one-/two-fake components are kept
    o["high_variants_total"] = {k: v["total"] for k, v in cand.items()}; o["high_variant"] = best; o["high"] = {"one": cand[best]["one"], "two": cand[best]["two"], "total": cand[best]["total"]}
    o["r_tau"] = rt; o["check_05a_nominal_c1"] = dict(one_new=o["c1"]["one"], one_05a=Y["regions"][rn]["classes"]["fake_photon_1"]["nom"], two_new=o["c1"]["two"], two_05a=Y["regions"][rn]["classes"]["fake_photon_2"]["nom"])
    res["regions"][rn] = o
    print(rn, "c=1 check one %.4f (05a %.4f) two %.5f (05a %.5f)" % (o["c1"]["one"], Y["regions"][rn]["classes"]["fake_photon_1"]["nom"], o["c1"]["two"], Y["regions"][rn]["classes"]["fake_photon_2"]["nom"]))
    print("   high variant", o["high_variant"], "| nominal one %.2f two %.2f total %.2f | low %.2f | high bin %.2f flat %.2f yield %.2f -> %.2f | direct genuine %.3f incl.art %.3f" % (o["nom"]["one"], o["nom"]["two"], o["nom"]["total"], o["low"]["total"], o["hi_bin"]["total"], o["hi_flat"]["total"], o["hi_y"]["total"], o["high"]["total"], o["dir3"]["total"], o["dir4"]["total"]))
json.dump(res, open(out, "w"), indent=1)
