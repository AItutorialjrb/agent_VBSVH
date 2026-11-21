# Brief E1: post-freeze extension of the VBS VH study (orchestrator, 2026-11-21)

Human request 2026-11-21 (metrics/prompts/multi_r1.csv, phase E1). **Not part of the pre-registered single-vs-multi comparison.** Never edit metrics/AI_results.md (orchestrator adds an E1 cost section only).

## Read first
p2/SPEC.md §6 D1-D50 and §7; p2/combination/paper/README.md and tables T3, T6, T11; wh/reports/05a_background_model.md, 07_sensitivity.md; p2/combination/ZH_erratum.md; p2/production/wh/SAMPLES.csv, FORMAT.md. Earlier briefs (brief_wh_final.md, brief_final_round.md) keep their safety rules.

## Write locations / safety
- Writes: p2/runs/multi_r1/wh/ (put E1 work under wh/work/e1/, scripts under wh/scripts/e1/, reports wh/reports/E1_*.md), p2/production/e1/ (new samples, own SAMPLES.csv/FORMAT.md/SHA256SUMS), p2/combination/ (new E1 files under p2/combination/e1/; vh_ws/ and paper/ are regenerated in place — the old state is in git tag p2-final-v1).
- READ-ONLY: the frozen ZH tree (tag zh-final-v1.1: repo-root reports/ cards/ config/ scripts/ work/ production/ figures/), every file of wh-prod-v1 (p2/production/wh/*), p2/lib/, combination/zh_check/ (read; new ZH work goes to combination/e1/zh/). Never touch other run dirs, hh/, ~/.codex, /eos/home-r/rjiang/.git. No deletion anywhere. No git (orchestrator commits). No tokens in files.
- Anything >~10 min CPU goes to condor (schedd bigbird103.cern.ch); check condor_q before every submission (no duplicates). **One successful test job per new sample type before any batch.** D33 for held jobs.
- Seeds for new samples: seed = 2 000 000 + 100 000·7 + 1000·sample_index + J (R = 7, sample index < 100, J < 1000); assert uniqueness in code against every seed in p2/production/wh/SAMPLES.csv, frozen ZH and seeds_used_preG1.txt. Toy seeds: separate documented scheme, unique per (channel, μ point, job).
- N rule unchanged (SPEC §1.5) for every sample entering s or b. Storage: keep p2/production total ≤ 200 GB (currently 160 GB, so E1 ≤ 40 GB); full-content (Particle) samples small.
- Every new number: source json + script; cutflow; raw N, Σw, N_eff, weighted MC unc.

## Orchestrator defaults already taken (log them in your reports; human may override)
- E1-D1: the 13 TeV CMS calibration samples (P2) do not enter s or b, so the N rule is not applied to them literally; instead MC-stat uncertainty on each channel's predicted misID-jet yield must be ≤ 1/3 of the CMS total (stat⊕syst) uncertainty of that channel, and MC stat is propagated into c. 13 TeV samples use the same Delphes card (stated as limitation).
- E1-D2: if a step cannot be done as asked, take the most conservative option (larger uncertainty / upper end as nominal-high), log it as E1-D<n> in wh/STATUS.md with the reason, and continue.

## Tasks (order: P1, P2, L1, L2, L3 physics → model → F1-F3 → paper)
P1 Artefact study: ≥ 300 isolated non-prompt reco photons traced with the full Particle record in W+jets, tt̄ 1ℓ and Wγ+jets (produce small full-content samples under p2/production/e1/ if needed, same cards as wh-prod-v1 + Particle kept). Classes: genuine in-jet π⁰/η (and other hadron decays), energy-flow artefact, e→γ, other. Fractions with Clopper-Pearson intervals, pT and |η| dependence. Confirm or revise the H1 artefact exclusion (05a §1 GenTruth-proxy veto) with its leak/keep rates against the Particle truth.
P2 CMS calibration: CMS-SMP-19-013, JHEP 10 (2021) 174, arXiv:2105.12780, HEPData ins1865855 (verify the record, cite page/table). Generate 13 TeV samples for the processes that make misidentified-jet photons in that analysis (justify the list from the paper, e.g. W/Z+jets and Wγ/Zγ+jets, tt̄(γ)), apply its object and event selection, predict misidentified-jet yields per channel (eνγγ, μνγγ, eeγγ, μμγγ) at 137 fb⁻¹ with the nominal H1 fake-factor method (rate measured as in 05a, on the 13 TeV samples) and the direct-count variant. Compare with Table 2 → c with uncertainty (MC stat ⊕ CMS stat ⊕ CMS syst); channel and kinematic (pT/η) spread → extrapolation systematic to the VBS region. Apply c ± unc to the WH fake-photon rows (one-fake ×c, two-fake ×c²) and to the ZH fake-photon rows (replacing κ = 0.96).
L1 Heavy flavour: direct Delphes non-prompt leptons, e and μ separately, N_eff ≥ 10 per class at the stage used; or a validated loose-to-SR factorisation with closure. New enriched samples allowed under the rules above.
L2 Light-hadron misID: electrons at the cited tight value (2e-5, ATLAS EPJC 72 (2012) 1909). Muons: show from MC that heavy flavour dominates (state what the generator/Delphes chain does with π/K decays in flight), and replace the f_μ placeholder by a cited or physically justified upper bound (no placeholder). If the CMS record gives any non-prompt-lepton yield use it for closure, otherwise state none exists.
L3 ZH non-prompt leptons (currently unestimated): one prompt + one non-prompt lepton forming an OSSF pair in the ZH Z window, from the frozen WH samples (Wγγjj, Wγjj, W+jets, tt̄ 1ℓ) with L1/L2; frozen ZH SR selection; yield or 95 % UL in the ZH SR; add to the ZH model.
Both: every non-prompt class gets nominal, low, high and a cross-check; redo the ×0.3-×3 scans (photons and leptons separately) for WH, ZH and VH.
F1 VH nuisance ranking: one condor job per nuisance, sufficient wall time (+JobFlavour / MaxRuntime), deliver T5-VH.
F2 (κW, κZ): rescan with step 0.1 on a range where no 68 %/95 % interval touches the grid edge (verify in code).
F3 Toys: independent seeds per μ point and per channel; ≥ 1000 toys per point for μ95 and for Z0 at 500 fb⁻¹, WH, ZH, VH; λWZ = −1: resolve the VH significance with toys or report the reachable p-value and keep the asymptotic value with that caveat.
THEN: regenerate the joint VH workspace and the paper package (all tables and figures; T11 limitations updated — remove the ones fixed, add new ones; every number traceable to paper_numbers.json), write p2/combination/E1_report.md (what changed, old vs new numbers with keys, closures, E1-D decisions). VERIFY_REQUEST_E1_<block>.md per block (P, L, model, F, paper) listing every changed number old→new with source key.

## Protocol
First line of your work log: ROLE=executor-wh PHASE=E1. Update wh/PROGRESS.md per item and wh/STATUS.md (≤ 25 lines) before returning. Waiting on condor: STATUS "waiting on clusters X", return; no idle polling. Reply to the orchestrator = pointer to STATUS.md only. Return at the end of each block (P1+P2 / L1-L3 / model+F / paper) so the verifier can run.
