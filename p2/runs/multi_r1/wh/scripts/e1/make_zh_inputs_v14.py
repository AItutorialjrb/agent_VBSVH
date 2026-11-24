#!/usr/bin/env python3
"""E1 model block: p2/combination/vh_ws/zh_channel_inputs.json -> p2/combination/vh_ws_v4/zh_channel_inputs.json (the v1 file is untouched).
 fake1_qcd / fake1_ew (ZH F_QCD_Zajj / F_EW_Zajj fake-factor rows, kappa = 0.956 baseline): nominal and mcstat x factor_vs_kappa['nom'] of zh_rows_v3b.json (E1-D14: K_Z c_r(pT(gg))/0.956 over the ZH-SR rows);
   nuisances 'fakerate' removed (WH/ZH shared D39 floor) and replaced by the ZH-only normsys 'fakecal_zh' with hi = high/nominal, lo = low/nominal of the totals (E1-D14/15: low = c_r(-1 sigma), K=1; high = the single largest variant).
 NEW sample 'npl' (E1-L3: one prompt + one non-prompt lepton OSSF pair in the ZH Z window): nominal = largest rate-based estimator (R_TT, wide 105-165 GeV) with the fake-row mgg shape, low = smallest (R_W), HIGH = 95 % MC-statistics UL of the direct estimator (0.131 events); normsys 'zh_npl' hi = UL/nominal, lo = low/nominal; lumi, lepeff, pheff.
 Robustness variant (labelled): the UL as the NOMINAL yield of 'npl' (scenario scripts/e1/scan_v13.py 'npl_ul')."""
import json, copy, numpy as np
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; C = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/combination"
Z = json.load(open(f"{C}/vh_ws/zh_channel_inputs.json")); ZR = json.load(open(f"{W}/work/e1/p2/zh_rows_v3b.json")); T = ZR["totals_events_500fb"]; S = ZR["samples"]
SM = ("B_QCD_Waajj_nomjj", "B_EW_Waajj_nomjj", "S_EW_WHjj", "H_QCD_WH_mlm", "T_ttaa_1l"); L3 = {s: json.load(open(f"{W}/work/e1/L/l3_v2/{s}_0.json"))[s] for s in SM}
tot = lambda k: sum(L3[s][k]["wide"] for s in SM); unit = sum(L3[s]["unit_event_weight"] for s in SM)
nom = tot("R_TT"); low = tot("R_W"); ul = 2.996*unit; hi_fc = T["high"]/T["nom"]; lo_fc = T["low"]/T["nom"]; info = dict(npl_nominal=nom, npl_low=low, npl_high_UL95=ul, fakecal_hi=hi_fc, fakecal_lo=lo_fc)
for d in Z["defs"]:
    smp = Z["defs"][d]["samples"]
    for nm_ in ("fake1_qcd", "fake1_ew"):
        v = smp[nm_]; f = 1.0/0.956; v["nominal"] = [x*f for x in v["nominal"]]; v["mcstat"] = [x*f for x in v["mcstat"]]; v["e1_note"] = "E1-D18 (v14): frozen ZH fake rows with kappa 0.956 replaced by 1 (x1.046); frozen nuisances kept"
    shape = np.array(smp["fake1_qcd"]["nominal"]); shape = shape/shape.sum()
    smp["npl"] = dict(role="background", mu="none", nominal=list(nom*shape), mcstat=list(0.3*nom*shape), nuis={"lumi": dict(norm_up=1.025, norm_down=0.975), "lepeff": dict(norm_up=1.02, norm_down=0.98), "pheff": dict(norm_up=1.04, norm_down=0.96), "zh_npl": dict(norm_up=ul/nom, norm_down=low/nom)}, e1_note="E1-L3 non-prompt leptons (nominal R_TT, low R_W, high = 95 % UL of the direct estimator)")
Z["e1_v3"] = info; Z["version"] = "E1-v14"; json.dump(Z, open(f"{C}/vh_ws_v4/zh_channel_inputs.json", "w"), indent=0)
import shutil, glob
for f in glob.glob(f"{C}/vh_ws/*"):
    b = f.split("/")[-1]
    if b != "zh_channel_inputs.json" and not b.startswith(("VH_workspace", "WH_workspace", "ZH_workspace")): shutil.copy(f, f"{C}/vh_ws_v4/{b}")
print(info, {d: round(sum(sum(v["nominal"]) for k, v in Z["defs"][d]["samples"].items() if k.startswith("fake1")), 4) for d in Z["defs"]})
# NOTE (E1-D21): zh_channel_inputs.json of vh_ws_v4 was patched in place by scripts/e1/patch_zh_npl_D21.txt (values from l3_v3); this script's npl numbers are the pre-D21 ones
