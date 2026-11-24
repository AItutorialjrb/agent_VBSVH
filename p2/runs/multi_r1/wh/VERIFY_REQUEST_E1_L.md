# VERIFY_REQUEST_E1_L (block L: L1 + L2 + L3)
Date UTC 2026-11-21 20:20. Reports reports/E1_L1.md, E1_L2.md, E1_L3.md; json work/e1/L/. Please reproduce independently: the L2 muon decay-in-flight bound, the L1 closure factor and one L1 yield, one L3 sample.

| quantity | old | new | source key |
|---|---|---|---|
| muon light-hadron per-jet rate | 2e-5 (placeholder f_mu) | 4.59e-07 +- 1.2e-07 (computed bound; no iso: 2.26e-04) | l2_muon_bound.json per_jet_bound_iso |
| non-prompt muons from heavy flavour (MC ancestry) | n/a | 99.5 % of 1025 | l2_ancestry.json |
| pi+- / K+- / K_L status 1 in record | n/a | 2987942 of 2987942 / 350056 of 350056 / 172211 of 172211 | l2_muon_bound.json |
| L1 closure factor (observed/predicted, pooled) | n/a | 7.06 +- 1.62 (19 rows) | l1_fact.json closure_superset |
| L1 total HF class VBS / PEAK / PRE (F, nominal, high) | 05a heavy flavour: direct 0.79 PRE (Q_aajjj, 5 raw rows), UL in VBS | VBS: 0.0129, 0.0914, 0.133; PEAK: 0.00202, 0.0143, 0.0208; PRE: 0.0274, 0.194, 0.283 | l1_fact.json regions |
| L3 ZH non-prompt: direct 95 % UL (wide) | not estimated | 0.133 events (zero raw rows in 5 samples) | l3_v3/*.json unit_event_weight |
| L3 rate-based wide / window (R_W, R_TT, R_LIGHT) | not estimated | 4e-06/1e-06, 4.5e-05/1e-05, 2e-05/3.1e-06 | l3_v3/*.json |
| per-jet non-prompt lepton rates (pT>15), W+jets e / mu; tt+jets e / mu | n/a | 1.02e-06 / 2.12e-06; 1.20e-05 / 2.66e-05 | lep_rate_table.json |
| CMS-SMP-19-013 non-prompt-lepton yield | n/a | none published (Table 2: misid jets, misid electrons, others) | E1_L2.md sec. 4 |
