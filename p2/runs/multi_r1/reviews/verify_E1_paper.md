# Verifier report E1 recheck model+F and paper block (haiku, read-only), 2026-11-23 — transcribed by orchestrator
Overall: FAIL (numbers trace; text/build issues).
Closed: prev F1-F4, F6-F8, F11, F12. VH k scan PASS (940568.2 exit 0, 23 rows; VH Z0(k_ref) 0.2921, mu95 8.901, Zlam 3.341; WH 0.2756/9.406/3.334; ZH 0.1157/35.27/0.265; rejection WH 4.187 VH 4.119 ZH 1.155). Paper: 885 scalar keys equal sources; 36 kappa keys equal maps; T5-VH 55 rows equal; changed keys vs p2-final-v1 match. Integrity PASS (read-only trees clean, no deleted tracked files).
Findings:
1 sev1 stale "VH ranking NOT DELIVERED" in T5_systematics_WH.tex:28 + README.
2 sev1 T10 says toy VH Z0 below asymptotic; it is above (0.646 vs 0.474).
3 sev1 T10 says same seeds reused at every mu point; false (independent).
4 sev1 T10 caption carries R4/v12 toy counts and values (6.41->6.82) not v14 (6.650+-0.313).
5 sev1 ZH tables (T2, T2b, T3_ZH, T5_ZH, T6, T8) built from pre-E1 zh_paper_inputs (kappa 0.956, no L3 class, "NPL UNESTIMATED") while headline uses kappa=1 + L3.
6 sev1 T6 caption still says f_mu PLACEHOLDER 2e-5.
7 sev1 T7 "D46 range 5.1-7.1" untraceable.
8 sev1 regenerate.sh calls v12 make_paper.py (reverts package); tables cite commit 5fa3825.
9 sev1 E1_report F4 "p<1/2000" for all channels; wrong for ZH (1734/2000) and WH (1/2000).
10 sev2 T12 lacks mu95 method/offset note. 11 sev2 T7b caption grid text wrong (0.5/0.25 steps); kZ unbounded caveat missing. 12 sev2 T11 stale kappa 0.5-1 row, toys row lacks non-chi2 caveat, wrong pointers. 13 sev2 toy WH Z0 median v12 0.425 -> v14 0.316 with no overlap for a tiny model change; mu95 7.12->6.57; unexplained. 14 sev2 E1-D3..D9, D11 not in SPEC/E1_report D list; sec 2 lacks keys. 15 sev2 D45 fired, no retraining, no logged decision. 16 sev2 T10 -0.44 and toy bands lack summary source. 17 sev3 v1.2 labels, L=140 mtime vs STATUS, wording.
