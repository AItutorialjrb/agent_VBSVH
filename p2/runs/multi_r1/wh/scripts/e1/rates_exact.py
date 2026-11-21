#!/usr/bin/env python3
"""F6: rewrite up/dn of rate tables with EXACT central Clopper-Pearson 68.2689 % intervals (a = 1 - 0.682689; lower = Beta(a/2; k, n-k+1), upper = Beta(1-a/2; k+1, n-k)), half-width symmetrised as before.
Reads work/e1/p2/rates/rate_{A,B,Z}.json (unchanged), writes work/e1/p2/rates_v2/rate_{A,B,Z}.json. Nominal rates are unchanged (k/n)."""
import json, os, numpy as np
from scipy.stats import beta, norm
a = 2*(1-norm.cdf(1.0)); W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/p2"; os.makedirs(f"{W}/rates_v2", exist_ok=True)
for T in "ABZ":
    d = json.load(open(f"{W}/rates/rate_{T}.json")); den = np.array(d["den_W"]); k = np.array(d["num_gen_W"]); nom = np.where(den > 0, k/np.maximum(den, 1), 0.0)
    lo = np.where(k > 0, beta.ppf(a/2, np.maximum(k, 1e-9), den-k+1), 0.0); hi = np.where(den > 0, beta.ppf(1-a/2, k+1, np.maximum(den-k, 1e-9)), 1.0); err = 0.5*(hi-lo)*(den > 0)
    for suf in ("W", "TT"): d["up_"+suf] = (nom+err).tolist(); d["dn_"+suf] = np.maximum(nom-err, 0).tolist(); d["nom_"+suf] = nom.tolist()
    d["cp_method"] = "exact central Clopper-Pearson, 68.2689 %"; json.dump(d, open(f"{W}/rates_v2/rate_{T}.json", "w"), indent=1)
    old = json.load(open(f"{W}/rates/rate_{T}.json")); print(T, "max |dup/up-1| %.3f" % np.nanmax(np.abs((np.array(d["up_W"])-np.array(old["up_W"]))/np.maximum(np.array(old["up_W"]), 1e-12))))
