#!/usr/bin/env python3
"""E1-D13(a): prompt closure. Usage: sig_closure.py <skim_dir containing Wgg13/ Zllgg13/> <meta_root> <out.json>
yield(channel) = events = 137e3 [pb^-1] * sum(w_pb)/N_LHE (k = 1; W and Z decay inside the ME), rows kind 0 (two leading real photons passing the CMS selection, cms_skim_var.py real2).
CMS expected signal (arXiv:2105.12780 Table 2, printed p. 9): W: e nu gg 248 +- 6 +- 17, mu nu gg 500 +- 8 +- 33; Z: ee 68 +- 2 +- 5, mumu 157 +- 3 +- 11. Ratio ours/CMS and the correction K_eff = CMS/ours."""
import sys, json, glob, os, re, numpy as np
sk, meta, out = sys.argv[1:4]; CMS = {"enugg": (248, 6, 17), "munugg": (500, 8, 33), "eegg": (68, 2, 5), "mumugg": (157, 3, 11)}; CHN = ["enugg", "munugg", "eegg", "mumugg"]; res = {}
for s in ("Wgg13", "Zllgg13"):
    ng = 0.0; acc = np.zeros(4); acc2 = np.zeros(4); raw = np.zeros(4, int); sw = 0.0; nd = 0
    for jf in sorted(glob.glob(f"{sk}/{s}/*.json")):
        j = json.load(open(jf)); seed = re.search(r"_s(\d+)\.json", jf).group(1); ng += json.load(open(f"{meta}/{s}/{s}_s{seed}.json"))["n_lhe"]; sw += j["cutflow"]["all"][1]; nd += j["cutflow"]["all"][0]
        z = np.load(jf[:-5] + ".npz")
        for c in range(4):
            m = (z["kind"] == 0) & (z["chan"] == c); acc[c] += z["w"][m].sum(); acc2[c] += (z["w"][m]**2).sum(); raw[c] += int(m.sum())
    sc = 137e3/max(ng, 1); res[s] = dict(n_lhe=ng, n_delphes=nd, sigma_eff_pb=sw/max(ng, 1), yields={CHN[c]: dict(y=float(acc[c]*sc), mc=float(np.sqrt(acc2[c])*sc), raw=int(raw[c])) for c in range(4)})
res["closure"] = {}
for c, (n, st, sy) in CMS.items():
    s = "Wgg13" if c in ("enugg", "munugg") else "Zllgg13"; y = res[s]["yields"][c]["y"]; mc = res[s]["yields"][c]["mc"]
    res["closure"][c] = dict(ours=y, mc=mc, cms=n, cms_stat=st, cms_syst=sy, ratio_ours_over_cms=y/n if n else None, K_eff=n/y if y > 0 else None, K_eff_unc=(n/y)*float(np.sqrt((mc/y)**2+(st/n)**2+(sy/n)**2)) if y > 0 else None)
json.dump(res, open(out, "w"), indent=1)
for c, v in res["closure"].items(): print(c, "ours %.1f +- %.1f  CMS %d  ours/CMS %.3f  K_eff %.2f" % (v["ours"], v["mc"], v["cms"], v["ratio_ours_over_cms"], v["K_eff"]))
