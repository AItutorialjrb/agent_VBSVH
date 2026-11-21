# Verifier (haiku) E1 test-job audit, 2026-11-21 ~11:25Z (orchestrator transcription of the verifier's read-only report)
PASS: 7 test types exit 0, N 5000/5000/5000, sqrt(s) 13 (P2) / 13.6 (P1), sigma closure (gridpack vs PY8) <=1.1 %; seeds 2700000+1000*idx+J unique (1191 rows + 6 gridpacks) vs SAMPLES.csv, wh files, frozen ZH, preG1; Particle present in P1 full files; production submitted after its test; no writes in p2/production/wh or frozen ZH (no mtimes > 2026-11-16).
F1 FAIL 929187.291 (P1_ttjj seed 2702291) evicted, re-ran, Delphes SimpleCalorimeter crash, exit 15, no output (wh/work/e1/condor/P1_ttjj_2702291.out).
F2 wh/work/e1/ledger.csv lacks 929190-929192; utc column identical for 929183/84/86/87 (not submission time).
F3 JSON lhe_init_xsec_pb (XSECUP, scripts/e1/run_job_e1.sh:41) is not sigma (Wjj13 992 vs 1761 pb); sum(w) is correct; do not use the field.
F4 P1 PY8 sigma 1.1 % (Wjets) / 0.9 % (Wajjj) below gridpack; close with full-N weight sum.
F5 Wjj13rate test rate json num=0 (den 9203 jets): non-zero rate path untested.
F6 Zlla13 uses py8_mlm_wa13.cmnd qCut 19, merging unvalidated (E1-D5).
F7 P1_Wjets thin_full 40/41 finished jobs; empty dir p2/production/e1/P1_Wajjj.
