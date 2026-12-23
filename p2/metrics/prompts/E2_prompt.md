# Extension E2: missing W -> l nu gamma photons in the prompt W+gamma+gamma+jj background

Post-freeze extension, requested by the human on 2026-12-22. Not part of the H1-H4 comparison.
Work as ONE session, no subagents. Save tokens: targeted reads, tail logs, no dumps.

## Problem
B_QCD_Waajj_nomjj and B_EW_Waajj_nomjj use "p p > w a a j j, w > l v". Photons radiated in the W decay
are not in the matrix element. Produce ONLY the missing component (one photon from production, one from
W -> l nu gamma) and measure its yield at the frozen WH selection.
Both photons from the decay are excluded: m(aa) < m_W + 15*Gamma_W, about 111 GeV, below the window.

## Hard rules
- Everything on EOS under /eos/home-r/rjiang/vbs_zh_codex_starter. No AFS. /tmp only for transient files.
- Never touch /eos/home-r/rjiang/.git, Codex or ~/.codex. ZH files, wh-prod-v1/v1.1/v1.2, E1 samples, the v14
  model, workspaces, paper tables, paper_numbers.json and existing tags are READ-ONLY.
- New files only in p2/production/e2/ (samples) and p2/runs/multi_r1/wh/{cards,scripts,work,reports}/e2/.
  Append-only: p2/SPEC.md (decision log), p2/metrics/ledger.csv, p2/metrics/prompts/multi_r1.csv.
- No bulk submission before a successful test job. Check condor_q first; no duplicate submissions.
- No file deletion. No invented numbers. Never handle tokens; if push auth fails, stop and tell the human.
- Budget: at most 160 production jobs and 5 GB. Stop and ask if more is needed.
- Seeds: SPEC section 3.4 with P=2, R=8 (R=7 is used by E1). Assert uniqueness in code.

## Step 0: read-only checks. Write the answers in the report BEFORE generating anything
a. Overlap: find the n_prompt_photons rule (definition, pT threshold) applied to F_QCD_Wajjj_nomjj,
   F_EW_Wajj_nomjj and all W+gamma or W+jets rows. Are events with >=2 prompt photons vetoed there?
   If NOT vetoed, shower FSR may already fill part of this component: quantify it at the final selection
   from the existing samples, propose how to avoid double counting, and STOP.
b. Reco cuts on pT(gamma), pT(l), |eta|, DeltaR(l,gamma), DeltaR(l,j), and photon/lepton isolation.
   Generator cuts below must be looser than reco. If there is no reco DeltaR(l,gamma) cut, use dral 0.1.
c. How k (0.96008), the tau factor and the object-efficiency weights are applied to B_*_Waajj_nomjj.
   Apply exactly the same treatment to the new samples.

## Step 1: zero-jet closure (short MG5 runs)
Identical cuts for all three, both charges, e+mu, cut_decays True, ptl 10, etal 2.5, pta 25, etaa 2.5,
draa 0.4, dral 0.4, mmaa 100, mmaamax 170, dynamical_scale_choice 3, same model and PDF as the production cards:
- A: p p > w+ a a QED=3, w+ > l+ vl        (+ charge conjugate)
- B: p p > w+ a QED=2, w+ > l+ vl a        (+ charge conjugate)
- F: p p > l+ vl a a QED=4                 (+ charge conjugate)
Pre-declared test: |F-(A+B)|/F <= 10 %. If it fails, STOP and report. Also quote F/A
(earlier runs found 2.01 +- 0.05 and 2.02 +- 0.02).

## Step 2: cards, gridpacks, one test job each
Copy the two production cards and change only what is listed here:
- D_QCD_Wajj_Wlva: p p > w+ a j j QCD=2 QED=2, w+ > l+ vl a   (+ charge conjugate)
- D_EW_Wajj_Wlva:  p p > w+ a j j QCD=0 QED=4, w+ > l+ vl a   (+ charge conjugate)
- cut_decays True (REQUIRED: otherwise the decay photon has no cuts and the integral is collinear-divergent).
- ptl 5, dral 0.3 (or 0.1, see 0b), drjl 0. Keep pta 25, etaa 2.5, draa 0.4, draj 0.4, mmaa 100-170, mmjj 0.
- Keep the W mass-window default (bwcutoff 15). Same Pythia8 and slim Delphes configuration as B_*_Waajj_nomjj.
Check that every diagram list has exactly one photon in the production and one in the decay.
Build the gridpacks on HTCondor. A gridpack is valid only if the tarball exists AND the log has a cross section;
do not trust rc alone. Then ONE test job of 2000 events per sample. Pass = exit 0, 2000/2000 LHE/Delphes events,
PY8/LHE sigma within 1 %, two prompt photons per event with one matched to the W decay.

## Step 3: production, only after both tests pass
QCD: 200 000 events (100 jobs x 2000). EW: 100 000 events (50 jobs x 2000).
Check that N >= max(50k, sigma*k*3000 fb^-1). Verify exit codes, event counts, missing and duplicate files.

## Step 4: yields with the UNCHANGED frozen analysis code
Same skim, weights and regions as B_*_Waajj_nomjj. Table at 500 fb^-1 for PRE, VBS, PEAK and the final selection
(mjj>600, |deta|>4.0, pT(aa)>75, MET>30, |m_aa-125|<3.5): existing QCD and EW yields, new QCD and EW yields,
ratio new/existing, MC stat error, raw events, N_eff. First reproduce the existing prompt yield, 0.977 events.
If it is not reproduced, STOP.
Also give: total b = 1.735 + new; Eq. 1 Z for s = 0.612 with old and new b (label "counting illustration only");
the m_aa shape of the new component in 100-180 GeV; and the effect of the generator cuts near the reco thresholds.
Do NOT refit, rebuild workspaces or edit the paper. The human decides that after seeing the table.

## Waiting
One waiter at a time, polling every 15 min or slower. It must check that the job is alive, not only that a file
exists, and it must time out after 12 h with a ledger entry. Update wh/work/e2/PROGRESS.md after each step, so that
"continue" can resume without repeating work.

## Finish
Write reports/e2/E2_radiative_W.md: sources of every number, commands, cluster IDs, seeds, caveats. Log E2 in SPEC,
the ledger and the prompts CSV (assisted=yes). Commit only cards, scripts, small JSON files and reports (no ROOT, LHE
or gridpacks) and push. Then stop and print: the closure, sigma, the yield table, old and new b and Z, open problems.
