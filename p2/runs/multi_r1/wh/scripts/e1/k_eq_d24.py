#!/usr/bin/env python3
"""E1-D24: reference points as the per-photon k_eq solving Y1 k + Y2 k^2 = N (E1-D14 N = K(c_r Y1 + c_r^2 Y2), no second K).  Inputs (events at 500 fb-1, wh/reports/E1_P2b_c_diagnosis.md, VBS-stage fake rows, c = 1 at the Delphes genuine-in-jet rate):
WH: Y1 = 1.381, Y2 = 0.03458, N nominal 74.06, HIGH (E1-D15) 200.2;  ZH (one-fake only): Y1 = F_QCD_Zajj + F_EW_Zajj window rows at kappa = 1 (0.0080833/kappa_pre), Y2 = 0, N nominal 0.1140, HIGH 0.3442.
+-1 sigma: N (1 +- rel) with rel = k_ref_rel_unc_stat_syst of k_refs_preD24.json.  Writes k_refs.json (old file kept as k_refs_preD24.json) and checks Y1 k + Y2 k^2 = N for every point."""
import json, numpy as np
D = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; H = f"{D}/scripts/e1"; old = json.load(open(f"{H}/k_refs_preD24.json"))
ZPF = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/combination/vh_ws_v4/zh_paper_inputs_v1basis.json"; zp = json.load(open(ZPF)); kap = zp["fake_photon"]["artefact_and_rate"]["calibration"]["kappa"]
c = zp["results"]["500_a"]["corrected"]["components"]; y1z = (c["F_QCD_Zajj"]["y"] + c["F_EW_Zajj"]["y"]) / kap
IN = {"W": dict(Y1=1.381, Y2=0.03458, N=74.06, N_high=200.2), "Z": dict(Y1=y1z, Y2=0.0, N=0.1140, N_high=0.3442)}
def keq(Y1, Y2, N): return N / Y1 if Y2 == 0 else (-Y1 + np.sqrt(Y1**2 + 4*Y2*N)) / (2*Y2)
out = {}
for g, v in IN.items():
    r = dict(old[g]); rel = r["k_ref_rel_unc_stat_syst"]; r.update(Y1=v["Y1"], Y2=v["Y2"], N_nominal=v["N"], N_high=v["N_high"], N_minus1sigma=v["N"]*(1-rel), N_plus1sigma=v["N"]*(1+rel), prescription="E1-D24: k_eq solves Y1 k + Y2 k^2 = N (N includes K once); the pre-D24 value K*c_r double-counted K for the two-fake term")
    for lab, N in (("k_ref", v["N"]), ("k_ref_minus1sigma", r["N_minus1sigma"]), ("k_ref_plus1sigma", r["N_plus1sigma"]), ("k_high_E1D15", v["N_high"])):
        k = float(keq(v["Y1"], v["Y2"], N)); r[lab] = k; assert abs(v["Y1"]*k + v["Y2"]*k*k - N) < 1e-9*max(N, 1), lab
    r["k_old_preD24"] = {kk: old[g][kk] for kk in ("k_ref", "k_ref_minus1sigma", "k_ref_plus1sigma", "k_high_E1D15")}
    r["rate_only_K1_k10_note"] = "rate-only (K = 1) reading: c_r_flat / k(-10 %) quoted in the report"
    out[g] = r; print(g, {kk: round(r[kk], 3) for kk in ("k_ref", "k_ref_minus1sigma", "k_ref_plus1sigma", "k_high_E1D15")})
json.dump(out, open(f"{H}/k_refs.json", "w"), indent=1)
