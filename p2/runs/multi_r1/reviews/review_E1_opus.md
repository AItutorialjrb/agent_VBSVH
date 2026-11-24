# Reviewer (opus) E1 package review, 2026-11-24 — transcribed by orchestrator (reviewer was read-only)
Verdict: HOLD (3 sev-1). Asymptotic headline Z0/mu95 WH/ZH/VH unaffected.
Passed: traceability 917 json-sourced values 0 mismatches; frozen trees clean, no deletion; seeds unique; BR once; N rule (L3 0 rows carried as UL); D45/E1-D22 logged; P1 veto; L1 closure corrected; F1 ranking.
1 sev1 k_ref = K*c_r applied with two-fake x k^2 gives K^2 c_r^2 (double-counts K vs E1-D14 N = K(c_r Y1 + c_r^2 Y2)); reference values (Z0 0.2756, mu95 9.41, Zlam 3.334, rejection 4.19x/4.12x) wrong; k_eq ~31-36; fix: reference at k_eq solving Y1 k + Y2 k^2 = K(c_r Y1 + c_r^2 Y2), +-1sigma and HIGH likewise.
2 sev1 "4.2x better jet rejection" counts K (prompt-closure, transfer unestablished) as photon-ID rejection; rate-only reading c_r/k10 = 1.3x (WH), ZH none; no band quoted.
3 sev1 T10 WH "within the toy err" false (0.457 outside [0.300,0.353]); hardcoded make_paper_v14.py:241.
4 sev2 toy Z0 unstable estimator (v12->v14 shifts, q0 pile-up, null-MC error omitted); "NOT a bug" premature (diag pending).
5 sev2 E1-D20 has no SPEC row; name collides with D20.
6 sev2 T7b kappaZ line intervals look bounded; add profiled "unbounded within |kZ|<=10" and conditional-on-kW=1 label.
7 sev2 T11 dropped unfixed limitations (template assumptions, per-bin MC err), wrong vh_ws path, missing MVA-not-retrained and toy instability.
8 sev3 P1 numbers 0/2689 vs report 0/2996, 99.8 %. 9 sev3 "about 50x" for ZH (18x). 10 sev3 f_mu called upper bound (HIGH 2.5e-6). 11 sev3 lambda toy statement: tail fractions <= chi2 at resolvable thresholds. 12 sev3 VH ref uses W k_ref on ZH rows; T12b "none needed" labels.
