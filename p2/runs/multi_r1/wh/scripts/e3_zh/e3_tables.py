#!/usr/bin/env python3
"""Markdown tables for the E3 report from work/e3_zh/{e3_summary,prod_check}.json (numbers copied programmatically, none typed by hand).
Usage: python3 -P e3_tables.py step4"""
import json, sys
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e3_zh"; S = json.load(open(f"{W}/e3_summary.json")); P = json.load(open(f"{W}/prod_check.json"))
def f(x, d=4): return f"{x:.{d}g}"
o = ["| sample | jobs | events | σ_LHE (fb, inv.-var. mean) | PY8/LHE | missing / dup. / not done | count ≠ 2000 | PASS |", "|---|---|---|---|---|---|---|---|"]
for s, r in P.items(): o.append(f'| {s} | {r["n_jobs"]}/{r["n_expected"]} | {r["n_events"]} | {r["sigma_lhe_ivw_fb"]:.6f} ± {r["sigma_lhe_ivw_err_fb"]:.6f} | {r["py8_over_lhe"]:.4f} | {len(r["missing"])} / {r["duplicates"]} / {len(r["not_done_ok"])} | {r["bad_counts"] or "–"} | {r["PASS"]} |')
o += ["", "Cutflow at 500 fb⁻¹ (frozen `cutflow(OPT)`: weighted events with raw MC counts in brackets; ± = stat. error y/√raw; the frozen B rows enter here **without** the generator-mjj twin factor C = 2.3656 for B_QCD, applied only to the final estimate):", "",
      "| step | B_QCD (existing) | B_EW is1–3 (existing) | **G_QCD** | **G_EW** | G_QCD / B_QCD | G_EW / B_EW | G / B |", "|---|---|---|---|---|---|---|---|"]
for r in S["cutflow"]:
    c = lambda k: f'{f(r[k]["y"])} ± {f(r[k]["err"], 2)} ({r[k]["raw"]})'
    o.append(f'| {r["step"]} | {c("B_QCD")} | {c("B_EW")} | {c("G_QCD")} | {c("G_EW")} | {r["ratio_GQCD_BQCD"]:.3f} | {r["ratio_GEW_BEW"]:.3f} | {r["ratio_G_Btot"]:.3f} |')
o += ["", "Final yields in the 3.5 GeV m_γγ window at 500 fb⁻¹ (frozen estimate incl. effcorr and C; MC stat. from the frozen method):", "", "| row | yield | MC stat | raw (window) | raw (105–165) | method |", "|---|---|---|---|---|---|"]
for k, r in S["final"].items(): o.append(f'| {k} | {r["y"]:.5f} | {r["mcstat"]:.5f} | {r["raw_win"]} | {r["raw_wide"]} | {r["method"]} |')
R = S["replacement"]; A = S["asimov"]
o += [f'| **existing Z+γγ+jj (sum)** | **{S["existing_Zaajj"]["y"]:.5f}** | {S["existing_Zaajj"]["mcstat"]:.5f} | {S["existing_Zaajj"]["raw"]} | | |',
      f'| **G (sum)** | **{S["G_total"]["y"]:.5f}** | {S["G_total"]["mcstat"]:.5f} | {S["G_total"]["raw"]} | | |', "",
      "Replacement model (human decision): ", "", "| term | yield |", "|---|---|",
      f'| existing / 1.128369 (on-shell A) | {R["existing_over_offshell"]:.5f} |', f'| residual R·A, R = (F−A−B)/A = {R["resid_R"]:.4f} ± {R["resid_R_err"]:.4f} | {R["resid_row"]:.5f} |',
      f'| G rows | {R["G"]:.5f} |', f'| **new Z+γγ+jj total** | **{R["Zaajj_new"]:.5f}** (×{R["ratio_new_over_existing"]:.4f} vs existing) |', "",
      f'G / on-shell A with jets: total {R["G_over_onshell"]:.3f}, QCD {R["G_QCD_over_onshell_QCD"]:.3f}, EW {R["G_EW_over_onshell_EW"]:.3f} (0-jet B/A = {R["B_over_A_0jet"][0]:.3f} ± {R["B_over_A_0jet"][1]:.3f}).', "",
      "ZH single-bin Asimov (frozen `zeq1`, window, 500 fb⁻¹):", "", "| | s | b | Z |", "|---|---|---|---|",
      f'| nominal (frozen) | {A["s"]:.5f} | {A["b_old"]:.5f} | {A["Z_old"]:.4f} |', f'| with E3 (replacement) | {A["s"]:.5f} | {A["b_e3"]:.5f} | {A["Z_e3"]:.4f} ({100*A["shift_e3"]:+.1f} %, **>5 %**) |',
      f'| information only: G on top, no replacement (double counts, not used) | {A["s"]:.5f} | {A["info_G_on_top"]["b"]:.5f} | {A["info_G_on_top"]["Z"]:.4f} |']
print("\n".join(o))
