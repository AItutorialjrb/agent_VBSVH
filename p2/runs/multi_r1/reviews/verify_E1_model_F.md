# Verifier report E1 blocks model + F (haiku, read-only), 2026-11-23 — transcribed by orchestrator
Overall: FAIL (headline numbers reproduce from json; rule slip + missing deliverables).
PASS: v14 fake rows = 05a (WH VBS 1.415; no fakecal/K/c_r in ws); ZH kappa -> 1 (ratio 1.04603); lepton sums = yields_v14; D45 grid/criteria pre-declared, cuts = frozen; WH/ZH x0.3-x3 scans; k scan scaling (fake1 x k, fake2 x k^2), refs (49.75 [27.56,71.95], 93.94; Z 17.86 [9.51,26.21], 32.66), crossings (WH 11.88/69.97, ZH 15.46/171.3), rejection 4.19; F1 55/55 exit 0, parse 0 mismatches, T5-VH 55/55 exact; F2 kZ honestly unbounded (q(+-10)=0.155/0.158), kW closed; F3 seeds 164 unique 8.000-8.322M no overlap, 1000 toys/point, exits 0, tests excluded; E1_report sec 2 all rows match json.
Findings:
F1 sev1 L3 ZH NPL nominal/low use pre-v3 rates (4.4545e-5, 3.7098e-6) vs v3 frozen-selection 4.48e-5 / 3.96e-6 (E1-D19). Negligible numerically.
F2 sev2 VH x0.3-x3 scan json missing (out has rows, staging FileNotFoundError); not in report.
F3 sev2 E1_report.md:62 F3 section is truncated raw JSON; no toy mu95 summary.
F4 sev2 lambdaWZ=-1 caveat absent: 0/2000 toys >= q_asimov 14.27; toy q mean 0.40 vs chi2 1.0.
F5 sev2 Toy vs Asimov Z0 unexplained (WH 0.316 vs 0.457; ZH 0 vs 0.131; VH 0.646 vs 0.474).
F6 sev2 E1-D18 statements (ref >~10x nominal, sensitivity there, rejection needed) absent from E1_report/T11.
F7 sev2 yields_v14 switches.f_muon label 2e-5 stale (numbers right).
F8 sev2 F2 assertion 'not bad or kz_hi>=10' would pass kW edge touches.
F9 sev2 k grid hand list, docstring claims log-spaced.
F10 sev2 mu95 in scans differs from headline at x1 (WH 6.47 vs 6.40, ZH 32.68 vs 32.27, VH 6.16 vs 5.995); method not stated.
F11-F14 sev3: interpolation method, stale kappa/fakecal metadata, 8e-5 b mismatch between code paths, F1 explicit wall time.
