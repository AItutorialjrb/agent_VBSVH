#!/usr/bin/env python3
"""E3 Step 4 summary: cutflow table (new G rows vs existing Z+gg+jj rows, raw counts, stat errors, ratios), final-selection yields in the
replacement model, and the ZH single-bin Asimov significance (frozen final_analysis.zeq1 formula) before / after.
Inputs: work/e3_zh/{yields_new,closure_summary,npr_split}.json; b_old = 0.46871 (frozen corrected ZH background, vh_ws_v4/zh_channel_inputs.json).
Usage: python3 -P e3_summary.py -> work/e3_zh/e3_summary.json"""
import json, numpy as np
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e3_zh"
Y = json.load(open(f"{W}/yields_new.json")); C = json.load(open(f"{W}/closure_summary.json")); NP = json.load(open(f"{W}/npr_split.json"))
ZH = json.load(open("/eos/home-r/rjiang/vbs_zh_codex_starter/p2/combination/vh_ws_v4/zh_channel_inputs.json"))
OFF = 1.128369377995218; R, Re = C["final"]["resid_FmAmB_over_A"]
def zeq1(s, b): return float(np.sqrt(2*((s + b)*np.log(1 + s/b) - s))) if b > 0 and s > 0 else 0.0   # = frozen final_analysis.zeq1
BQ = ["B_QCD_Zaajj_vbs"]; BE = [f"B_EW_Zaajj_vbs_is{i}" for i in (1, 2, 3)]; GQ, GE = "G_QCD_Zajj_Zlla", "G_EW_Zajj_Zlla"
def grp(step, ids):
    y = sum(step[i]["y"] for i in ids); n = sum(step[i]["raw"] for i in ids); e = float(np.sqrt(sum((step[i]["y"]/np.sqrt(step[i]["raw"]))**2 for i in ids if step[i]["raw"] > 0))); return dict(y=y, err=e, raw=n)
cf = []
for st in Y["cutflow"]:
    r = dict(step=st["step"], B_QCD=grp(st, BQ), B_EW=grp(st, BE), G_QCD=grp(st, [GQ]), G_EW=grp(st, [GE]))
    r["ratio_GQCD_BQCD"] = r["G_QCD"]["y"]/r["B_QCD"]["y"] if r["B_QCD"]["y"] else None; r["ratio_GEW_BEW"] = r["G_EW"]["y"]/r["B_EW"]["y"] if r["B_EW"]["y"] else None
    r["ratio_G_Btot"] = (r["G_QCD"]["y"] + r["G_EW"]["y"])/(r["B_QCD"]["y"] + r["B_EW"]["y"]); cf.append(r)
rows = Y["rows"]; fin = {k: dict(y=rows[k]["y"], mcstat=rows[k]["mcstat"], raw_win=rows[k]["raw_win"], raw_wide=rows[k]["raw_wide"], method=rows[k]["method"]) for k in BQ + BE + [GQ, GE]}
Bex = sum(rows[k]["y"] for k in BQ + BE); Bex_e = float(np.sqrt(sum(rows[k]["mcstat"]**2 for k in BQ + BE)))
Gt = rows[GQ]["y"] + rows[GE]["y"]; Gt_e = float(np.hypot(rows[GQ]["mcstat"], rows[GE]["mcstat"]))
A = Bex/OFF; resid = R*A; new = A + resid + Gt
s = rows["S_EW_ZHjj"]["y"]; b_old = 0.46871   # frozen corrected ZH background in the window (vh_ws_v4, E3 prompt)
assert abs(Bex - 0.34174) < 5e-5 and abs(s - 0.08788) < 5e-5, "Step 4.1 reproduction"
b_e3 = b_old - Bex + new; b_add = b_old + Gt   # 'add' = G on top of the frozen model (NOT used: double counting, human decision) - information only
out = dict(cutflow=cf, final=fin, npr_split={k: NP[k] for k in (GQ, GE)},
           existing_Zaajj=dict(y=Bex, mcstat=Bex_e, raw=sum(rows[k]["raw_win"] for k in BQ + BE)), G_total=dict(y=Gt, mcstat=Gt_e, raw=rows[GQ]["raw_win"] + rows[GE]["raw_win"]),
           replacement=dict(existing_over_offshell=A, resid_R=R, resid_R_err=Re, resid_row=resid, G=Gt, Zaajj_new=new, ratio_new_over_existing=new/Bex,
                            G_over_onshell=Gt/A, G_QCD_over_onshell_QCD=rows[GQ]["y"]/(rows[BQ[0]]["y"]/OFF), G_EW_over_onshell_EW=rows[GE]["y"]/(sum(rows[k]["y"] for k in BE)/OFF),
                            B_over_A_0jet=C["final"]["B_over_A"]),
           asimov=dict(s=s, b_old=b_old, b_e3=b_e3, Z_old=zeq1(s, b_old), Z_e3=zeq1(s, b_e3), shift_e3=zeq1(s, b_e3)/zeq1(s, b_old) - 1,
                       info_G_on_top=dict(b=b_add, Z=zeq1(s, b_add)), formula="sqrt(2((s+b)ln(1+s/b)-s)), frozen final_analysis.zeq1; s, b in the 3.5 GeV window at 500/fb"))
json.dump(out, open(f"{W}/e3_summary.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("existing_Zaajj", "G_total", "replacement", "asimov")}, indent=1))
for r in cf: print(f'{r["step"][:44]:44s} BQ {r["B_QCD"]["y"]:.4g}({r["B_QCD"]["raw"]}) BE {r["B_EW"]["y"]:.4g}({r["B_EW"]["raw"]}) GQ {r["G_QCD"]["y"]:.4g}±{r["G_QCD"]["err"]:.2g}({r["G_QCD"]["raw"]}) GE {r["G_EW"]["y"]:.4g}±{r["G_EW"]["err"]:.2g}({r["G_EW"]["raw"]}) G/B {r["ratio_G_Btot"]:.3f}')
