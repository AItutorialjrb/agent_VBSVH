# VERIFY_REQUEST_E1_paper
Date UTC 2026-11-24 04:20. Paper package regenerated (make_paper_v14.py): 20/20 tables compile, numbers in paper_numbers.json with source; T11 limitations updated (removed: f_mu placeholder, VH ranking not delivered, ZH NPL unestimated, calibration-mismatch text; added: fake-photon rate assumption, prompt closure, non-prompt classes, kappa_Z unbounded, MLM, toys). Tables T12/T12b and fig_kscan are new.

Old -> new: E1_report.md; every changed number has its key in paper_numbers.json.

New in the paper: Table T13 (scans WH/ZH/VH with the mu95 method statement), T12/T12b (k scan with VH once available), T11 item on the data-calibrated reference k about 50 times nominal.

## Reviewer (opus) HOLD fixes, E1-D24 (2026-11-24): finding -> file:line
Files: MP = scripts/make_paper_v14.py, ER = scripts/e1/make_e1_report.py, KQ = scripts/e1/k_eq_d24.py, KS = scripts/e1/k_scan_d24.py.
1. k references double-counted K: KQ solves Y1 k + Y2 k^2 = N (nominal, -1/+1 sigma, E1-D15 HIGH) per channel and asserts the insertion (k_refs.json; old file k_refs_preD24.json); KS evaluates each k_eq as its own fit (WH rows k_eq(WH), ZH rows k_eq(ZH), VH both, + common reduction scan r); results work/e1/model14/k_scan_d24_{wh,zh,both}.json (test job 941975, production 941976). T12 rows MP:299, T12b MP:310-315, fig_kscan MP:319, T11 MP:340, README (generated from T11), E1_report sec 5/5b ER:49-50, ER:84.
2. wording: T12b MP:310-315 (required fake-yield reduction with +-1 sigma band; rate-only c_r/k(-10 %); "jet->gamma rejection" only for c_r; K transfer not established; WH 2.6x (1.7-3.3), rate-only 1.3x; ZH none needed), T11 MP:340, ER:84; "about 50x" replaced per channel from registry (MP:340).
3. T10 WH remark generated from numbers (asymptotic 0.457 OUTSIDE [0.300, 0.353]): MP:255 (rem), toys_derived_v14.json (asym_inside_band).
4. toy Z0 unstable estimator, null-MC error, "NOT a bug" withdrawn: MP:249, ER (F5 text), item 13 result: ER:109, work/stat/toys_v12diag_v14.json (scripts/e1/toys_v12diag_agg.py).
6. T7b profiled kappaZ columns and conditional label: MP:207-215.
7. T11 rows (templates, per-bin MC err, MVA not retrained, toy instability, vh_ws_v4 path): MP:345-347.
8. P1 numbers generated from work/e1/p1_final_v2.json: ER:9 (P1S) and its two uses.
10. f_mu decay-in-flight bound, HIGH 2.5e-6 registered (wh.fmu.high): MP:52, T11, T6 caption.
11. lambda toy tail fractions vs chi2(1) and Poisson consistency: ER:80.
12. T12b "none needed": MP:310 (red()).
Item 13: job 941929 -> toy median Z0 0.434 [0.402, 0.479] for the v12 workspace with v14 code and seeds (reproduces 0.425; v14 workspace 0.316): not a toy-code bug; the toy median is hypersensitive (q0 pile-up, asymptotic Z0 changes by 0.3 %).

