# E2 cross-check fits (human request, 2026-12-23)
Read-only: v14 workspaces, tables, paper files, tags, ZH files. New files only in
p2/runs/multi_r1/wh/{scripts,work,reports}/e2/. Append-only: SPEC, ledger, prompts CSV.
No new samples, no toys, no paper edits, no subagents, no file deletion. Save tokens.
Never touch /eos/home-r/rjiang/.git. Never handle tokens; if push auth fails, stop and tell the human.
0. If E2 (cards, scripts, reports) is not yet committed and pushed, do that first.
1. Reproduce the nominal v14 Asimov results at 500 fb^-1: Z0 0.4568 WH / 0.4745 VH, mu95 6.402 / 5.995,
   Z(lambda_WZ=-1) in the kZ-sign convention 3.767 WH / 3.777 VH. If they do not reproduce, STOP.
2. Add D_QCD_Wajj_Wlva and D_EW_Wajj_Wlva to a COPY of the model, class prompt_irreducible. Same nuisances as
   B_QCD/B_EW_Waajj_nomjj (scale terms correlated with them), plus own MC-stat terms, 5 % normalisation
   (decay-chain closure) and one-sided +10 % (pT(gamma) feed-in). No R_BR scaling: continuum background.
3. m_gg fits: frozen smoothing and binning. lambda fits: frozen mT bins; take the E2 mT shape from the final
   cuts without the m_gg window, normalised to the in-window yield. Also quote the direct in-window mT counts.
4. Table: nominal vs with-E2 for Z0, mu95 and Z(lambda_WZ=-1), WH and VH, at 500, 1000 and 3000 fb^-1, and
   the E2 yield per mT bin with raw counts. Write clearly if any shift exceeds 5 %.
5. If a fit needs more than 10 min, run it on HTCondor: one test job first, no duplicates, and one waiter that
   polls every 10 min or slower, checks that the job is alive and times out after 6 h.
6. Write p2/runs/multi_r1/wh/reports/e2/E2_fits.md and e2_fits.json, log it, commit scripts/JSON/reports only,
   push, print the table, then stop.
