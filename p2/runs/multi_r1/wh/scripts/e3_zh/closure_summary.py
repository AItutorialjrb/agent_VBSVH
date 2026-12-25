#!/usr/bin/env python3
"""E3 Step 1 summary: ratios with errors (independent samples, relative errors in quadrature) from work/e3_zh/closure.json -> closure_summary.json"""
import json, numpy as np
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e3_zh"; R = json.load(open(f"{W}/closure.json")); O = {}
def v(s, k): return R[s][k]["sigma_fb"], R[s][k]["sigma_err_fb"]
def ratio(num, den):
    n = sum(x[0] for x in num); en = np.sqrt(sum(x[1]**2 for x in num)); d = sum(x[0] for x in den); ed = np.sqrt(sum(x[1]**2 for x in den))
    r = n/d; return [r, r*np.hypot(en/n, ed/d)]
for k in ("orig", "final"):
    A, B, F, Ao = (v(s, k) for s in ("A", "B", "F", "Aorig"))
    O[k] = dict(sigma_fb={s: list(v(s, k)) for s in ("A", "B", "F", "Aorig")}, raw={s: R[s][k]["n"] for s in ("A", "B", "F", "Aorig")},
                F_over_Aorig=ratio([F], [Ao]), F_over_A=ratio([F], [A]), B_over_A=ratio([B], [A]), ApB_over_F=ratio([A, B], [F]), Aorig_over_A=ratio([Ao], [A]))
    O[k]["closure_dev"] = O[k]["ApB_over_F"][0] - 1; O[k]["resid_FmAmB_over_A"] = [(F[0] - A[0] - B[0])/A[0], np.sqrt(F[1]**2 + A[1]**2 + B[1]**2)/A[0]]
O["frozen_ratio"] = [1.128369377995218, 0.023657109086718184]
O["decision"] = dict(rule="human 2026-12-24: stop after Step 1 if F/A (final ZH cuts) within 10 % of 1.128",
                     F_over_A_final=O["final"]["F_over_A"], rel_to_1128=O["final"]["F_over_A"][0]/1.128369377995218 - 1)
O["decision"]["continue"] = bool(abs(O["decision"]["rel_to_1128"]) > 0.10)
O["prompt_test"] = dict(rule="|(A+B)/F - 1| <= 10 % (final cuts)", value=O["final"]["closure_dev"], pass_=bool(abs(O["final"]["closure_dev"]) <= 0.10))
json.dump(O, open(f"{W}/closure_summary.json", "w"), indent=1)
for k in ("orig", "final"): print(k, {x: (np.round(y, 4).tolist() if isinstance(y, list) else round(y, 4)) for x, y in O[k].items() if x not in ("sigma_fb", "raw")})
print(O["decision"], O["prompt_test"])
