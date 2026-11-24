# VERIFY_REQUEST_E1_P2b
Date UTC 2026-11-21 13:23. Report reports/E1_P2b_c_diagnosis.md; json work/e1/p2diag/*.json, work/e1/p2/{refit_v2,wh_rows_v2,zh_rows_v2,calib2_A,calib2_B,calib2_Z}.json. Please reproduce independently: prompt closure (Wgg13/Zllgg13), the pooled refit c for the W group (table B), the WH VBS fake rows.

| quantity | old | new | source key |
|---|---|---|---|
| prompt closure enugg: ours / CMS | n/a | 83.7 / 248 = 0.34 | sig_closure.json closure.enugg |
| prompt closure munugg: ours / CMS | n/a | 142.8 / 500 = 0.29 | sig_closure.json closure.munugg |
| prompt closure eegg: ours / CMS | n/a | 35.5 / 68 = 0.52 | sig_closure.json closure.eegg |
| prompt closure mumugg: ours / CMS | n/a | 88.5 / 157 = 0.56 | sig_closure.json closure.mumugg |
| pooled c_flat / c_y, W group table B | 38.6 / 60.4 (refit.json, channel mean) | 38.5 +- 5.6 / 60.3 +- 11.8 | refit_v2.json B.groups.W |
| pooled c_flat / c_y, Z group table Z | 16.3 / 21.6 (refit.json, channel mean) | 16.1 +- 3.4 / 21.1 +- 5.6 | refit_v2.json Z.groups.Z |
| binned c, W group table B | 60.1, 43.6, 22.9, 10.9 | 60.0, 43.3, 22.8, 10.9 | refit_v2.json B.groups.W.c_bin |
| binned c, Z group table Z | 26.5, 15.2, 9.0, 1.3 (4 bins, last 1 event) | 25.6, 14.4, 8.2 (3 bins) | refit_v2.json Z.groups.Z.c_bin |
| WH VBS fake rows nominal / low / high | 81.96 / 44.87 / 164.52 | 81.43 / 45.80 / 161.67 (one 42.30, two 39.13) | wh_rows_v2.json regions.VBS |
| ZH fake rows nominal / low / high | 0.0976 / 0.0597 / 0.2515 | 0.1038 / 0.0734 / 0.2368 | zh_rows_v2.json totals_events_500fb |
| coverage correction W / Z | n/a | 1.072 / 1.113 | b_coverage.json |
| jet-pT mismatch syst | n/a | 2.8 % | jet_pt_syst.json |
| P(truth photon pT>20 in jet), barrel 6 bins [%] | n/a | 0.064, 0.514, 2.728, 8.177, 16.800, 39.938 | truth_rate.json |
| missing-process bounds W / Z (events) | n/a | 28.37 / 0.009 | d_bounds.json |
| c_flat W scenario S0 raw | n/a | 38.5 | make_report_p2b.py scen() |
| c_flat W scenario S1 + coverage | n/a | 36.6 | make_report_p2b.py scen() |
| c_flat W scenario S2 + coverage + closure K | n/a | 14.2 | make_report_p2b.py scen() |
| c_flat W scenario S2b + coverage + sqrt(K) (deficit shared by the two photons of the signal) | n/a | 23.2 | make_report_p2b.py scen() |
| c_flat W scenario S3 + coverage + K + missing-process bound | n/a | 12.4 | make_report_p2b.py scen() |

## E1-D14 additions (2026-11-21 13:28)
| quantity | old (E1-D12 literal, v2) | new (E1-D14, v3) | source key |
|---|---|---|---|
| K_W / K_Z (prompt closure, pooled) | n/a | 3.30 (+-31 %) / 1.81 (+-30 %) | refit_v3.json K |
| c_r flat / y-level, W group table B | 38.5 / 60.3 | 15.1 +- 4.8 / 18.3 | refit_v3.json B.groups.W |
| c_r binned, W group table B | 60.0, 43.3, 22.8, 10.9 | 24.4, 17.2, 8.4, 3.7 | refit_v3.json B.groups.W.c_bin |
| c_r flat / y-level, Z group table Z | 16.1 / 21.1 | 9.8 / 11.7 | refit_v3.json Z.groups.Z |
| WH VBS fake nominal / low / high (one, two in nominal) | 81.43 / 45.80 / 161.67 | 74.06 / 11.01 / 200.24 (one 53.97, two 20.09) | wh_rows_v3.json regions.VBS |
| WH PEAK fake nominal / low / high | 11.371 / 6.389 / 21.777 | 10.343 / 1.538 / 26.919 | wh_rows_v3.json regions.PEAK |
| ZH fake nominal / low / high (500 fb-1) | 0.1038 / 0.0734 / 0.2368 | 0.1140 / 0.0367 / 0.3442 | zh_rows_v3.json totals_events_500fb |

## E1-D15 (HIGH = single variant)
| quantity | v3 (component-wise) | v3b (E1-D15) | source key |
|---|---|---|---|
| WH VBS HIGH one / two / total | 163.54 / 90.89 / 200.24 | 129.70 / 70.54 / 200.24 (hi_flat) | wh_rows_v3b.json regions.VBS.high |
| WH PRE HIGH total | 405.96 | 405.96 | wh_rows_v3b.json regions.PRE.high |
| WH PEAK HIGH total | 26.919 | 26.919 | wh_rows_v3b.json regions.PEAK.high |
| ZH HIGH | 0.3442 | 0.3442 (hi_y) | zh_rows_v3b.json totals_events_500fb.high |
| K uncertainty | n/a | W 31 %, Z 30 % (CMS syst linear over e/mu; d_WZ 29.1 % in full to both) | refit_v3.json K |
