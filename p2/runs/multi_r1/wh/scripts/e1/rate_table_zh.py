#!/usr/bin/env python3
"""E1: ZH-erratum rate table (zh_check/out/*_rate.npz, read-only; ZH_erratum.md sec. 'Rate') in the rate_table.json format (class key W) so cms_skim.py can use it (pairing for the ZH model, E1-D9).
Sum over all *_rate.npz (den, num_gen = genuine lepton-decontaminated, num_art, xh; arrays [jet-pT bin(6), eta(barrel,endcap)]); up/dn = Clopper-Pearson 68 % half widths. Usage: rate_table_zh.py <out.json>"""
import sys, glob, json, numpy as np
from scipy.stats import beta
D = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/combination/zh_check/out/"
den = np.zeros((6, 2)); g = np.zeros((6, 2)); a = np.zeros((6, 2)); xh = np.zeros((6, 15)); n = 0
for f in sorted(glob.glob(D + "*_rate.npz")):
    z = np.load(f, allow_pickle=True); den += z["den"]; g += z["num_gen"]; a += z["num_art"]; xh += z["xh"]; n += 1
den, g, a = den.T, g.T, a.T   # -> [eta, pT]
cp = lambda k, m: (float(beta.ppf(0.16, k, m-k+1)) if k > 0 else 0.0, float(beta.ppf(0.84, k+1, m-k)) if m else 1.0)
r = lambda x: np.where(den > 0, x/np.maximum(den, 1), 0.0); nom = r(g)
err = np.array([[0.5*(cp(g[i, j], den[i, j])[1]-cp(g[i, j], den[i, j])[0]) if den[i, j] > 0 else 0 for j in range(6)] for i in range(2)])
out = {"pt_edges": [25, 35, 50, 75, 100, 150, 1000], "x_edges": np.linspace(0, 1.5, 16).tolist(), "n_files": {"W": n}, "nom_W": nom.tolist(), "up_W": (nom+err).tolist(), "dn_W": np.maximum(nom-err, 0).tolist(),
       "all_W": r(g+a).tolist(), "r03_W": nom.tolist(), "r07_W": nom.tolist(), "den_W": den.tolist(), "num_gen_W": g.tolist(), "x_hist_W": xh.tolist()}
for k in list(out):
    if k.endswith("_W"): out[k[:-2]+"_TT"] = out[k]
json.dump(out, open(sys.argv[1], "w"), indent=1); print(n, "files; barrel %", np.round(nom[0]*100, 4), "endcap %", np.round(nom[1]*100, 4))
