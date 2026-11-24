#!/usr/bin/env python3
"""E1-L1: direct Delphes non-prompt-lepton yields in the WH regions (PRE/VBS/PEAK of scripts/bgmodel.py regions, lepton iso<0.15) for the enriched HF samples, per lepton flavour and quark flavour class.
events at 500 fb-1 = L*1e3*sum(w_pb)/N_LHE (k=1, no BR: photons from the ME).  Reports raw rows, N_eff, weighted MC uncertainty, 95 % UL if zero.  Usage: l1_yields.py <out.json> <skim_root> <prod_root> sample [sample ...]"""
import sys, json, glob, os, re, numpy as np
sys.path.insert(0, "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/scripts"); import bgmodel as B
out, sk, pr = sys.argv[1:4]; res = {}
for s in sys.argv[4:]:
    parts = []; ng = 0
    for jf in sorted(glob.glob(f"{sk}/{s}/*.json")):
        seed = re.search(r"_s(\d+)\.json", jf).group(1); ng += json.load(open(f"{pr}/{s}/{s}_s{seed}.json"))["n_lhe"]; parts.append(np.load(jf[:-5]+".npz"))
    D = {k: np.concatenate([p[k] for p in parts]) for k in parts[0].files}; D["w"] = D["w"].astype(float)
    R, _ = B.regions(D, iso=True); k0 = D["kind"] == 0; fl = np.abs(D["lep"][:, 3]).astype(int); wev = D["w"]*B.LUMI*1e3/ng/1e3   # pb -> events: L[fb-1]*1e3[fb/pb]*w/N
    wev = D["w"]*B.LUMI*1e3/ng
    res[s] = dict(n_lhe=ng, n_rows_kind0=int(k0.sum()), regions={})
    for rn in ("PRE", "VBS", "PEAK"):
        res[s]["regions"][rn] = {}
        for lab, m in (("e", fl == 11), ("mu", fl == 13), ("all", fl > 0)):
            mm = R[rn] & k0 & m; x = wev[mm]; n = int(mm.sum())
            d = dict(Y=float(x.sum()), stat=float(np.sqrt((x**2).sum())), nraw=n, neff=float(x.sum()**2/(x**2).sum()) if n and (x**2).sum() > 0 else 0.0)
            if n == 0: d["UL95"] = float(2.996*np.mean(np.abs(wev[k0])) ) if k0.any() else None
            res[s]["regions"][rn][lab] = d
    print(s, "N_LHE", ng, {rn: {l: (v["nraw"], round(v["Y"], 4)) for l, v in res[s]["regions"][rn].items()} for rn in res[s]["regions"]})
json.dump(res, open(out, "w"), indent=1)
