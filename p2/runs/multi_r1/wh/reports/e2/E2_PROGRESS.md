# E2 progress (resume point for "continue")

- 2026-12-22T17:15Z Step 0 DONE. Answers are in reports/e2/E2_radiative_W.md §Step 0. No STOP: ≥2-prompt-photon events are vetoed in the W+γ/W+jets rows. dral 0.1 is used (no reco ΔR(ℓ,γ) cut). Prompt yield 0.9767 is reproduced from table_v14.
- 2026-12-22T17:20Z Step 1 STARTED: `scripts/e2/run_closure.sh` runs in the background (interactive lxplus, nice 10, private MG5 copy in /tmp/rjiang/e2_closure). Outputs go to work/e2/closure/. Seeds 2801100, 2803100, 2805100 are registered in work/e2/seeds_used.txt. Each card skips itself if its `_xsec.txt` exists.
- Step 2 prepared: cards/e2/D_{QCD,EW}_Wajj_Wlva.mg5 (diff vs prod shown in the report) and scripts/e2/make_e2_gp_sub.py. NOT submitted yet; this waits for the closure PASS.
- 2026-12-22T17:25Z Step 1 DONE, PASS (4.65 % ± 1.09 %; F/A 2.037 ± 0.025). Report §Step 1.
- 2026-12-22T17:23:27Z Step 2: gridpacks submitted, cluster 1046785 (bigbird103/EosSubmit); seeds 2810100 QCD, 2811100 EW. Output work/e2/gridpacks/. Valid = tarball + 'Cross-section' in <card>_status.txt / mg5 log. The first submit attempt bailed out on a credmon timeout with nothing queued. Next: check the diagrams in the mg5 logs, then make_e2_sub.py test.
- 2026-12-22T23:57:22Z Gridpacks VALID (tarball + xsec): QCD 4.479±0.008 fb, EW 0.1689±0.0002 fb. Subprocess lists checked (w± a jj, w→ℓνa only). Test jobs: cluster 1054116 → work/e2/test/. Next: check_test_e2.py, then make_e2_sub.py prod.
- 2026-12-23T00:33:03Z Step 2 DONE (tests passed; check v2 deviation documented). Step 3: production cluster 1054975 (150 jobs) → p2/production/e2/<s>/. Next: waiter, then verify exit codes, counts, missing and duplicate files, then skim (scripts/e2/skim_e2.py → work/e2/skim) and e2_yields.py.
- 2026-12-23T01:08:38Z Step 3 DONE (production verified), Step 4 DONE (table in report). Finish: SPEC/ledger/prompts appended. Remaining: commit + push.
