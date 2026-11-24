# VERIFY_REQUEST_E1_F
Date UTC 2026-11-24 04:20. F1 ranking (55 jobs; recovered from stdout: parse_logs_v14.py, the json staging had a name bug), F2 maps (full plane, E1-D20), F3 toys (seeds scripts/e1/toy_seeds_v13.py; 1000 toys per point). Reproduce: one F1 nuisance removal, the edge check of couplings_vh_v14.json, the toy summary mu95 at one point.

Old -> new numbers: E1_report.md sec. 6 (source: vh_rankvh_v14.json, couplings_*_v14.json::map2d.edge_check, toys_summary_v14.json).

Verifier fixes folded in: scan_v14_both.json recovered (stdout of 931215.2), explicit F2 edge assertion (f2_edge_check_v14.json: 80 maps, no kW touch, kZ unbounded declared), F3 toy table with bands and seeds, lambda=-1 reachable p-value (< 1/2000, Z > 2.97; asymptotic 3.78 kept with the chi2 caveat), explanation of toy vs Asimov Z0, k scan wording (hand-chosen grid), mu95 method statement and x1 offsets.
