#!/usr/bin/env python3
"""E3 Step 5 result tables + reports/e3_zh/e3_zh.json, all numbers read from files:
 nominal m_gg: work/e1/model14/vh_z0mu_<L>_a_<zh|both>_v14.json (stored v14; 500 reproduced in work/e3_zh/fits/mgg_500_{zh_nominal,both_nominal14_b*}.json);
 E3: work/e3_zh/fits/mgg_<L>_zh_e3.json (ZH, unsplit), mgg_<L>_both_<e3|e2e3>_b<1-3>.json (VH, one mu95 band per job, Z0 from band 2);
 ZH 'E2+E3' = ZH 'E3' (E2 changes only the WH channel); coupling Z(lambda_WZ=-1), kZ-sign: work/e3_zh/fits/lam_<L>.json (lamfix code = primary; frozen code nominal also given).
Usage: python3 -P e3_final.py   (prints the markdown tables; writes reports/e3_zh/e3_zh.json and work/e3_zh/final_tables.md)"""
import json, os
WH = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; F = f"{WH}/work/e3_zh/fits"; E1 = f"{WH}/work/e1/model14"
def J(p): return json.load(open(p)) if os.path.exists(p) else None
def vh(L, m):
    b = [J(f"{F}/mgg_{L}_both_{m}_b{i}.json") for i in (1, 2, 3)]
    if any(x is None for x in b): return None
    return dict(Z0=b[1]["Z0"], mu95=[x["mu95_band"] for x in b], files=[f"work/e3_zh/fits/mgg_{L}_both_{m}_b{i}.json" for i in (1, 2, 3)])
res = dict(convention="m_gg fits: def a, common mu, Asimov Z0, asymptotic CLs mu95 [-1s, median, +1s]; Z(lambda_WZ=-1) kZ-sign (kZ=-1, kW=-lambda)", mgg={}, lam={})
for L in (500, 1000, 3000):
    zn, bn = J(f"{E1}/vh_z0mu_{L}_a_zh_v14.json"), J(f"{E1}/vh_z0mu_{L}_a_both_v14.json"); ze = J(f"{F}/mgg_{L}_zh_e3.json")
    res["mgg"][L] = dict(ZH=dict(nominal=dict(Z0=zn["Z0"], mu95=zn["mu95"]), e3=(dict(Z0=ze["Z0"], mu95=ze["mu95"]) if ze else None)),
                         VH=dict(nominal=dict(Z0=bn["Z0"], mu95=bn["mu95"]), e3=vh(L, "e3"), e2e3=vh(L, "e2e3")))
    res["mgg"][L]["ZH"]["e2e3"] = res["mgg"][L]["ZH"]["e3"]
    l = J(f"{F}/lam_{L}.json")
    res["lam"][L] = {ch: dict(frozen_nominal=l["frozen_nominal"][ch], nominal=l["lamfix_nominal"][ch], e3=l["lamfix_e3"][ch], e2e3=l["lamfix_e2e3"][ch],
                              frozen_e3=l["frozen_e3"][ch], frozen_e2e3=l["frozen_e2e3"][ch]) for ch in ("ZH", "VH")}
def sh(x, x0):
    if x is None: return "pending"
    d = x/x0 - 1; return f"{x:.4g} ({100*d:+.1f} %{' **>5 %**' if abs(d) > 0.05 else ''})"
o = ["**m_γγ fits** (Z0 = expected Asimov significance; mu95 = median expected 95 % CL upper limit on μ, ±1σ band in brackets for the nominal):", "",
     "| L (fb⁻¹) | channel | Z0 nominal | Z0 with E3 | Z0 with E2+E3 | mu95 nominal | mu95 with E3 | mu95 with E2+E3 |", "|---|---|---|---|---|---|---|---|"]
for L, r in res["mgg"].items():
    for ch in ("ZH", "VH"):
        n, e, e2 = r[ch]["nominal"], r[ch]["e3"], r[ch]["e2e3"]
        o.append(f'| {L} | {ch} | {n["Z0"]:.4g} | {sh(e and e["Z0"], n["Z0"])} | {sh(e2 and e2["Z0"], n["Z0"])}{" (= E3)" if ch == "ZH" else ""} | {n["mu95"][1]:.4g} [{n["mu95"][0]:.3g}, {n["mu95"][2]:.3g}] | {sh(e and e["mu95"][1], n["mu95"][1])} | {sh(e2 and e2["mu95"][1], n["mu95"][1])}{" (= E3)" if ch == "ZH" else ""} |')
o += ["", "**Coupling fit Z(λ_WZ = −1)** (kZ-sign convention; QCD lost-lepton event counted once, reports/lamfix/; last column = nominal with the frozen code):", "",
      "| L (fb⁻¹) | channel | nominal | with E3 | with E2+E3 | nominal (frozen code) |", "|---|---|---|---|---|---|"]
for L, r in res["lam"].items():
    for ch in ("ZH", "VH"):
        x = r[ch]; o.append(f'| {L} | {ch} | {x["nominal"]:.4g} | {sh(x["e3"], x["nominal"])} | {sh(x["e2e3"], x["nominal"])} | {x["frozen_nominal"]:.4g} |')
t = "\n".join(o); print(t); open(f"{WH}/work/e3_zh/final_tables.md", "w").write(t + "\n")
S = J(f"{WH}/work/e3_zh/e3_summary.json"); C = J(f"{WH}/work/e3_zh/closure_summary.json")
res.update(closure=C, step4=dict(existing=S["existing_Zaajj"], G=S["G_total"], final_rows=S["final"], replacement=S["replacement"], asimov=S["asimov"], npr_split=S["npr_split"]),
           production=J(f"{WH}/work/e3_zh/prod_check.json"), test=J(f"{WH}/work/e3_zh/test_check.json"),
           reproduction=dict(step4_existing=S["existing_Zaajj"]["y"], ZH500=J(f"{F}/mgg_500_zh_nominal.json"), VH500=vh(500, "nominal14"), lam500_nominal=res["lam"][500]),
           model="replacement (human decision 2026-12-24): existing Z+gg+jj rows / 1.128369 + G rows + residual (F-A-B)/A x (existing/1.128369) with +-100 % (x2/x0.5)")
json.dump(res, open(f"{WH}/reports/e3_zh/e3_zh.json", "w"), indent=1, default=float)
