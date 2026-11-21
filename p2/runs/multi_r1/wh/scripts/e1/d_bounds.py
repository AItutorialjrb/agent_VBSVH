#!/usr/bin/env python3
"""E1-D13(d): upper bounds on processes not generated (E1-D7) for the CMS-selection misID-jet yield at 137 fb-1 (W channels = e nu + mu nu, Z channels = ee + mumu), table-B fake-factor units (before any c).
Method: scale the corresponding generated reference yield (calib_B.json, FF nominal) by the ratio of fiducial cross sections (wh-prod-v1 SAMPLES.csv sigma rows, 13.6 TeV, used unchanged: conservative +7 %) and a stated factor for jets per event. Inputs and assumptions are written to the json.
Usage: d_bounds.py <out.json>"""
import json, sys
D = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/p2"; C = json.load(open(f"{D}/calib_B.json")); S = C["samples"]
y = lambda s, chs: sum(S[s]["channels"][c]["ff_nom"]["y"] for c in chs); W = ["enugg", "munugg"]; Z = ["eegg", "mumugg"]; SG = json.load(open(f"{D}/sigma_check.json"))
out = {}
# t gamma: tW gamma (wh-prod T_tWa_1l sigma 0.0786 pb) and t-channel/s-channel t gamma(+j): <= same order -> bound = 2 x tWa; reference tt gamma 1l (sigma_eff of tta1l13 0.4627 pb); one-fake yield per sigma proportional (tt gamma has 4 jets vs 2-3: factor 2 conservative)
r = (2*0.0786)/SG["tta1l13"]["sigma_eff_pb"]; out["t_gamma"] = dict(rule="2*sigma(tW gamma 1l, 0.0786 pb)/sigma_eff(tta1l13) x Y(tta1l13) x 2 (fewer jets than tt gamma: factor 2 would be < 1, kept 1 -> use x1 conservative)", ratio=r, W=r*y("tta1l13", W), Z=r*y("tta1l13", Z))
# VV gamma (WW gamma 0.02809, WZ gamma 0.005128, ZZ gamma 0.001054 pb; no ME jets, jets from PS only): reference Wa13 (W) / Zlla13 (Z); jets factor 1 (PS jets in the reference too)
rw = (0.02809+0.005128)/SG["Wa13"]["sigma_eff_pb"]; rz = (0.005128+0.001054)/SG["Zlla13"]["sigma_eff_pb"]
out["VV_gamma"] = dict(rule="sum sigma(VV gamma)/sigma_eff(Wa13) x Y(Wa13); Z: (WZ+ZZ gamma)/sigma_eff(Zlla13) x Y(Zlla13)", ratio_W=rw, ratio_Z=rz, W=rw*y("Wa13", W)+0.0, Z=rz*y("Zlla13", Z))
# tt+jets two-fake: 05a PRE yields F_Wjjjj 0.05303, T_ttjj_1l 0.01062 -> tt/W two-fake = 0.2; apply to the two-fake yield Y2 (Wjj13+Zjj13)
r2 = 0.01062/0.05303; out["tt_jets_two_fake"] = dict(rule="0.2 (05a PRE ratio T_ttjj_1l/F_Wjjjj, two-fake FF yield) x Y2 (Wjj13)", ratio=r2, W=r2*y("Wjj13", W), Z=r2*y("Zjj13", Z))
# gamma+jets with a non-prompt lepton and a misidentified jet photon (one genuine photon + fake lepton + fake photon): order-of-magnitude estimate, NOT from MC
L = 137e3; sig = 1.0e5; flep = 4e-5; njet_l = 0.5; hf = 2.0; r_ph = 5e-5; nj_ph = 1.0
est = L*sig*flep*hf*njet_l*r_ph*nj_ph
out["gamma_jets_nonprompt_lepton"] = dict(rule="L*sigma(gamma+jets, pT>25, <=1e5 pb assumed upper) * [f_l 4e-5 (05a nominal e+mu) * heavy-flavour x2 * 0.5 jets pT>30] * [r_photon 5e-5 per jet * 1 jet]; assumption-based, no citation (sigma is a stated upper estimate)", sigma_pb=sig, f_l=flep, hf=hf, W=est, Z=0.0)
out["total_bound_W"] = sum(v["W"] for v in out.values() if isinstance(v, dict)); out["total_bound_Z"] = sum(v["Z"] for v in out.values() if isinstance(v, dict))
out["reference_FF_yield_W"] = sum(y(s, W) for s in S); out["reference_FF_yield_Z"] = sum(y(s, Z) for s in S)
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, v in out.items():
    if isinstance(v, dict): print(k, {a: round(b, 3) for a, b in v.items() if a in ("W", "Z")})
print("bounds total W %.2f Z %.3f vs FF W %.1f Z %.2f" % (out["total_bound_W"], out["total_bound_Z"], out["reference_FF_yield_W"], out["reference_FF_yield_Z"]))
