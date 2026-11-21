# VERIFY_REQUEST_E1_P (block P: P1 + P2)
Date UTC 2026-11-21 12:41. Files: reports/E1_plan.md, E1_P1_artefact_study.md, E1_P2_cms_calibration.md; json work/e1/p1_final.json, work/e1/p2/(c_final, calib_A, calib_B, calib_Z, sigma_check).json. Please re-derive from the raw production files with independent code (not cms_skim.py) at least: the Wa13 e-nu-gg FF yield for table B, the P1 veto confusion matrix on 50 thinned full files, c_B.

| quantity | old | new | source key |
|---|---|---|---|
| H1 veto confirmed (pooled keep, leak upper 95 % CP) | 05a sec.1: 73/73 kept, 0/123 leaked, 35 test files | keep 842/844, leak 0/2996, upper 0.13 % | p1_final.json decision |
| artefact fraction of lepton-free non-prompt photons | 55 % (pT>25) | P1_Wjets 81 %, P1_ttjj 77 %, P1_Wajjj 76 % (pT>20) | p1_final.json samples.*.classes_lepton_free.artefact |
| 13 TeV W+2j rate table A | none | rates in E1_P2 sec. 2 | rates/rate_A.json nom_W |
| c calibration, W/Z photon rows (FF, E1-D9 pairing) | c = 1 (WH), kappa = 0.96 (ZH) | c_A 31.8+-19.1, c_B 50.9+-33.9, c_Z 25.9+-16.0 | c_final.json A/B/Z c, c_unc_total |
| CMS predictions | 918/1441/42/98 | FF A 23.4/38.2/1.5/3.9 ; B 15.0/24.1/1.0/2.4 ; Z 28.9/47.0/1.9/4.7 | calib_*.json channels.*.ff_nom.y |
| E1-D12 per-photon c, W group table B (flat / yield-level) | c=1 | 38.6+-3.9 / 60.4+-8.3; binned 60.1, 43.6, 22.9, 10.9 | refit.json B.groups.W |
| E1-D12 per-photon c, Z group table Z (flat / yield-level) | kappa=0.956 | 16.3+-2.4 / 21.6+-3.9; binned 26.5, 15.2, 9.0, 1.3 | refit.json Z.groups.Z |
| WH VBS fake rows nominal / low / high (events 500 fb-1): one-fake, two-fake, total | 1.381, 0.03458, 1.415 (c=1) | PRE: one 88.94, two 81.51, total 170.5 / low 93.46 / high 331.6; direct genuine 1.37, incl. artefacts 10.9; VBS: one 42.49, two 39.47, total 81.96 / low 44.87 / high 164.5; direct genuine 0.513, incl. artefacts 5.28; PEAK: one 5.894, two 5.551, total 11.45 / low 6.258 / high 22.16; direct genuine 0, incl. artefacts 0.683 | wh_rows.json regions.*.nom/low/high/dir3/dir4 |
| ZH fake rows (500 fb-1) nominal / low / high; direct frozen | 0.0081 (kappa 0.956); direct 0.0590 | 0.0976 / 0.0597 / 0.2515; direct 0.0590 | zh_rows.json totals_events_500fb |
| implied per-jet rate c_flat*r (table B, barrel 25-35 .. 150-1000 GeV, percent) | n/a | 0.15, 0.18, 0.22, 0.26, 0.29, 0.48 vs ATLAS EPJC 76 (2016) 666 loose ~0.1, tight ~0.02 (ID only) | refit.json, rates/rate_B.json |
No WH/ZH/VH model number changed in block P (the model rebuild waits for the verifier) (application of c is block model, pending the decision on c vs c^2).

Dropped chunks (E1-D10): P1_ttjj s2702291, Zlla13 s2711308, Wa13 s2710206 (N counted from delivered files). Failed skim cluster 929198 (rate tables deleted by the job cleanup; rerun 929200 complete, 30/30 jobs).
