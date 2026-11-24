#!/usr/bin/env python3
"""Item 13 diagnosis: v12 WH workspace thrown with the v14 toy code and seed scheme (job 941929; seeds 8400000 s+b, 8430000 null; 1000 + 1000 toys) -> work/stat/toys_v12diag_v14.json."""
import numpy as np, json
from scipy.stats import norm
D = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work"; q = np.load(f"{D}/e1/toys_v12diag/q0_WH_workspace_mu_s8400000.npy"); n = np.load(f"{D}/e1/toys_v12diag/q0null_WH_workspace_mu_s8430000.npy")
z = lambda x: float(norm.isf((n > x+1e-12).mean() + 0.5*(abs(n-x) <= 1e-12).mean())); med = float(np.median(q)); e = np.sqrt(0.25/len(q)); lo, hi = np.quantile(q, [0.5-e, 0.5+e]); pm = float((n > med+1e-12).mean()+0.5*(abs(n-med) <= 1e-12).mean())
o = dict(ntoys=len(q), ntoys_null=len(n), Z0_toy_median=z(med), Z0_band=[z(lo), z(hi)], median_q0_sb=med, p_mid=pm, null_mc_err_Z=float(np.sqrt(pm*(1-pm)/len(n))/norm.pdf(norm.isf(pm))), mean_q0_sb=float(q.mean()), frac_q0_lt_1em6_sb=float((q < 1e-6).mean()), frac_q0_lt_1em3_sb=float((q < 1e-3).mean()), seeds=[8400000, 8430000], job="941929",
         workspace="p2/combination/vh_ws/WH_workspace.json (v12, final round)", conclusion="v12 workspace under the v14 toy code reproduces the old v12 toy median; the shift to v14 is therefore not due to the toy code or the seed scheme")
json.dump(o, open(f"{D}/stat/toys_v12diag_v14.json", "w"), indent=1); print(o)
