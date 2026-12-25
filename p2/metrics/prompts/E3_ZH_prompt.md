# E3: missing Z -> l l gamma photons in the ZH background (human request, 2026-12-24)

The ZH prompt Z+aa+jj cards (`B_QCD_zaajj_*`, `B_EW_zaajj_*`) use `z > l+ l-`, so events with one photon from
production and one from Z -> l l gamma are missing. This is the ZH analogue of E2. Measure the size; nothing else.
Template to follow: `p2/metrics/prompts/E2_prompt.md`, `p2/runs/multi_r1/wh/reports/e2/E2_radiative_W.md`,
`E2_fits.md` and the scripts in `p2/runs/multi_r1/wh/scripts/e2/`. Read these first, then reuse them.

## Rules
- Read-only: all ZH files (tags zh-final-v1.1 and earlier), v14 workspaces, tables, paper, tags, E1/E2 outputs.
- New files only in `p2/runs/multi_r1/wh/{cards,scripts,work,reports}/e3_zh/` and `p2/production/e3_zh/`.
  Append-only: SPEC, ledger, prompts CSV. No file deletion. No subagents. Save tokens.
- Never touch /eos/home-r/rjiang/.git. Never handle tokens; if push auth fails, stop and tell the human.
- HTCondor: one test job per sample first; no bulk production before both pass; no duplicate submissions.
  Budget: 160 production jobs, 40 fit jobs, 5 GB. Interactive work under 10 min and single-threaded.
- One waiter at a time: poll every 10 min or slower, check that the job is alive, time out after 8 h.
- No fabricated or estimated numbers in result tables. Report raw MC counts with every yield.

## Step 0. Read-only checks
a. Overlap: do the ZH rows F_QCD_Zajj, F_EW_Zajj (and any Z+jets row) keep or veto events with >= 2 prompt photons?
   Quote file and line. Give their `generate` lines (l+ l- a j j or z a j j, z > l+ l-).
   If events with one production photon and one Z-decay photon are already counted there as two real photons,
   STOP and report.
b. List the frozen ZH final selection, photon-lepton isolation, normalisation (k, mjj twin factor C) and the
   corrected yields used in v14 (total background about 0.469, Z+aa+jj 0.342, signal 0.0879 at 500 fb^-1).

## Step 1. Zero-jet closure at generator level
A: p p > z a a, z > l+ l-          B: p p > z a, z > l+ l- a          F: p p > l+ l- a a
Same cuts for all, including 66.2 < m_ll < 116.2 GeV. Report A, B, F, F/A and (A+B)/F with errors.
Fixed in advance: if |(A+B)/F - 1| <= 10 %, use the difference as the uncertainty of the decay-chain split.
If it is larger (gamma*/Z interference or non-resonant production), still continue, but quote both B/A and F/A - 1,
and treat the difference as an extra uncertainty. Do not change the 10 % afterwards.

## Step 2. Cards and test jobs
G_QCD_Zajj_Zlla: p p > z a j j QCD=2 QED=2, z > l+ l- a
G_EW_Zajj_Zlla:  p p > z a j j QCD=0 QED=4, z > l+ l- a
Same settings as the frozen B_*_zaajj cards (PDF, scale, photon, lepton and jet cuts, cut_decays), with NO generator
mjj cut, so that no twin factor C is needed. l = e, mu. Same shower settings and slim Delphes card as the frozen ZH
samples. Test: 2000 events per sample. Required: exit 0, right LHE photon structure in all events, generator and
shower cross sections agree within 1 %, output readable by the ZH analysis code.

## Step 3. Production
200k QCD and 100k EW events, unique seeds. Check exit codes, event counts and cross sections.

## Step 4. Yields with the unchanged ZH analysis code
1. Reproduce the frozen Z+aa+jj yield (0.342) first. If it does not reproduce, STOP.
2. Yields of the new samples after every selection step, raw counts, stat errors, ratio to the existing samples.
   If a sample has fewer than 10 raw events at the end, also give the estimate from a looser selection, labelled.
3. ZH single-bin significance (Asimov, same formula) before and after.

## Step 5. Cross-check fits, on a COPY of the v14 model
1. Reproduce at 500 fb^-1: ZH Z0 0.1316, VH Z0 0.4745, VH mu95 5.995. If they do not reproduce, STOP.
2. Add the new rows to the ZH channel only, as non-resonant background, with the same nuisances as the existing
   Z+aa+jj rows, their own MC-stat terms and the Step 1 uncertainty.
3. Table at 500, 1000 and 3000 fb^-1: Z0, mu95 and Z(lambda_WZ=-1) in the kZ-sign convention, for ZH and VH:
   nominal | with E3 | with E2 + E3. Use the frozen smoothing and binning. No toys. Mark any shift above 5 %.
   Run every fit longer than 10 min on HTCondor: VH fits need hours, so split them as in E2 (one mu95 band per job,
   see cluster 1057102 in `E2_fits.md`). Take nominal values at 1000 and 3000 fb^-1 from the stored v14 results.
4. In the coupling fits, count the QCD lost-lepton event once: see `reports/lamfix/` if present. Give the nominal
   values with the frozen code as well.

## Finish
Write `reports/e3_zh/E3_radiative_Z.md` and `e3_zh.json`, log it, commit cards, scripts, JSON and reports only, push,
print the two result tables, then stop. Changing the ZH study, the model or the paper is a human decision.
