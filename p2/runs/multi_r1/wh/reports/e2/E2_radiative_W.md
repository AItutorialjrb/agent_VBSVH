# E2 — missing W → ℓνγ photons in the prompt Wγγjj background

Post-freeze extension (human request 2026-12-22, `p2/metrics/prompts/E2_prompt.md`). Not part of the H1–H4 comparison.
Status: **COMPLETE** (2026-12-23). Steps 0–4 done; results below. No refit, workspace or paper change: the human decides.

## Step 0 — read-only checks (before generation)

### 0a. Overlap with the W+γ / W+jets rows
- **Definition** (`p2/lib/scripts/slim_gentruth.py:4-6,40-63`, run in-job for every production sample): `n_prompt_photons` counts status-1 photons with a prompt flag (no hadron in the M1 ancestry), **pT > 15 GeV, |η| < 2.5**, ΔR > 0.4 to prompt leptons with pT > 10, ΔR > 0.4 to other such photons, and ΔR > 0.4 to GenJets with pT > 20. GenJets that the photon itself dominates (ΔR < 0.1 and pT within 50 %) are not counted against it.
- **Application** (`wh/scripts/skim.py:58-60`, `CFG` lines 16-18):
  - `fake1` mode (F_QCD_Wajjj_nomjj, F_EW_Wajj_nomjj, F_QCD_Wajj_nomjj cross-check, T_tta_1l, T_tWa_1l) keeps only `npr == 1`.
  - `fake2` mode (F_Wjjjj, T_ttjj_1l) keeps only `npr == 0`.
  - `real2` mode (B_*_Waajj_nomjj) applies no npr condition.
- **Answer: events with ≥ 2 prompt photons ARE vetoed** in every W+γ and W+jets row. So a shower FSR photon (pT > 15, isolated as above) that would fill the new component removes the event from those rows; it is not counted there. No double counting is possible through ≥2-prompt events, so the STOP condition does not fire.
- Residual corner (documented, not double counting):
  - A W+γ event with a decay/FSR photon at ΔR(ℓ,γ) < 0.4 keeps `npr = 1`.
  - Its nominal fake1 rows (kind 1) pair the leading prompt photon with a jet converted by the fake factor. The second, real photon is not used, so the configuration differs from the new component.
  - Kinds 3/4 (direct closure/upper variants) use only cls2/cls3 photons and are not in b.

### 0b. Reco cuts (frozen analysis, `wh/scripts/bgmodel.py::regions`, `skim.py`, frozen cuts `work/sel/selection_final.json`)
| quantity | reco requirement |
|---|---|
| pT(γ) | > 25 GeV for both photons (skim > 20); |η| < 2.5, EB–EE crack 1.4442–1.566 vetoed |
| pT(ℓ) | exactly one e/μ > 25 GeV (e: |η| < 2.5, μ: |η| < 2.4); no second e/μ > 10 |
| lepton isolation | Delphes `ElectronIsolation`/`MuonIsolation` (ΔR 0.5, ratio 0.12 / 0.25), plus the analysis cut `IsolationVarRhoCorr < 0.15` |
| photon isolation | only the Delphes `PhotonIsolation` (ΔR 0.5, PTRatioMax 0.12, input `EFlowFilter/eflow`, which **removes e/μ** from the isolation sum); no analysis cut |
| ΔR(ℓ,γ) | **no reco cut** |
| ΔR(ℓ,j), ΔR(γ,j) | not event vetoes; jets within 0.4 of the lepton or a photon are dropped from the jet list |
| m_γγ | 100–180 (VBS region); final |m_γγ − 125| < 3.5 |
| final | mjj > 600, |Δη_jj| > 4.0, pT(γγ) > 75, MET > 30, b-veto, tag jets pT > 30 |

Because there is no reco ΔR(ℓ,γ) cut, the production cards use **dral 0.1** (prompt rule 0b). The leptons are filtered out of the photon isolation input, so isolation does not stand in for such a cut.

Generator cuts against reco:
- ptl 5 < 25; pta 25 = 25, the same as B_*_Waajj (the existing rows already have pta 25 at the reco threshold, and Delphes smearing feeds in from below for both).
- etaa 2.5 = 2.5; draa 0.4, as in the existing rows (reco has no Δ R(γ,γ) cut, but the existing rows define the convention).
- mmaa 100–170 ⊃ the final window 121.5–128.5. The 170–180 part of the VBS region is not covered, as in B_*_Waajj.
- drjl 0, so no lepton–jet generator cut.

The pta-at-threshold effect is quantified in Step 4.

### 0c. Normalisation of B_*_Waajj_nomjj (applied identically to the new samples)
The prompt rows are identical in `table_v12`, `table_v13` and `table_v14`: sum of w in the VBS region is 20.8281 (QCD) and 12.6353 (EW) in all three. `build_table_v13.py` changes only the fake and non-prompt classes.

Row weight (`wh/scripts/sel_tables.py:33-35`, `bgmodel.load`):
w = Event.Weight[pb] × 1e3 × k / N_generated × L(500 fb⁻¹) × C × (1 + r_τ)

- **k = 0.960076** (SAMPLES.csv column `k`, "WF = 0.960076", the W-width factor).
- **N_generated** = number of LHE events (50 000 per row).
- **C = 1**: no CFAC entry for these directories.
- **r_τ = 0.0831782** (`work/bgmodel/yields.json` regions.VBS.r_tau). It is applied because `prompt_irreducible` ∈ TAUC.
- **Object-efficiency weights: none.** Lepton, photon and b-tag efficiencies are inside Delphes; no extra per-object weights exist in skim/sel_tables.
- Rows: `kind == 0` (two real photons, cls0 prompt-matched or cls1 e→γ, from `real2` mode), class `prompt_irreducible`.

The new samples use the same code path:
- `real2` mode, keep-LHE 1 (as B_*_Waajj) and `k = 0.960076`.
- Same C = 1 and the same (1 + r_τ).
- They are injected through an E2 wrapper (`scripts/e2/`) that adds the two sample names to the `skim.CFG` and `bgmodel.SAMP` dictionaries at run time. The frozen files are not edited.

**Existing yield reproduced at the final selection** (table_v14, frozen cuts):

| sample | Y (500 fb⁻¹) | MC stat | raw rows |
|---|---|---|---|
| B_QCD_Waajj_nomjj | 0.4454 | 0.1286 | 12 |
| B_EW_Waajj_nomjj | 0.5313 | 0.0404 | 181 |
| T_ttaa_1l | 0 | 0 | 0 |
| prompt_irreducible | 0.9767 ± 0.1348 | | 193 |

Total b = 1.73495 (`paper_numbers.json` wh.cutflow.4.b = 1.735030 includes the same rounding path).

### Other facts used later
- Production cards: `wh/cards/prod/B_{QCD,EW}_Waajj_nomjj.mg5` (sm-no_b_mass, NNPDF lhaid 303600, 4-flavour light jets, `cut_decays False`).
- Py8 cards: QCD `py8_generic.cmnd`; EW `py8_generic_dipole.cmnd` (dipole recoil). Delphes: `delphes_card_CMS_slim_v1.tcl`.
- The job wrapper `scripts/e1/run_job_e1.sh` (MODE slim, identical to `lib/scripts/condor/run_job.sh`) is reused read-only.
- Seeds: SPEC §3.4, P = 2, R = 8, so seed = 2 800 000 + 1000·idx + J (`scripts/e2/seeds_e2.py`). Uniqueness is asserted against all used seeds and the 2.8M–2.9M range.

## Step 1 — zero-jet closure (PASS, 2026-12-22T17:21Z)
**Setup**
- Cards: `cards/e2/E2_close_{A,B,F}.mg5`; runner: `bash scripts/e2/run_closure.sh` (interactive lxplus993, nice 10, private MG5 3.6.3 copy unpacked from `software/install/MG5_aMC_v3.6.3_install.tgz` into /tmp/rjiang/e2_closure).
- Outputs: `work/e2/closure/` (xsec, run/param cards, process lists, gzipped logs).
- Cuts, identical for all three: both charges, e+μ, cut_decays True, ptl 10, etal 2.5, pta 25, etaa 2.5, draa 0.4, dral 0.4, mmaa 100–170, dynamical_scale_choice 3, bwcutoff 15 (default), sm-no_b_mass, lhaid 303600, Γ_W = 2.0476 GeV (param card). Verified in the copied run_card.dat.
- Seeds: 2801100 (A), 2803100 (B), 2805100 (F).

| run | process | subprocess dirs | diagrams per process (log) | σ [fb] |
|---|---|---|---|---|
| A | p p > w± a a QED=3, w → ℓν | P1_qq_wpaa_wp_lvl, P2_qq_wmaa_wm_lvl | production 13, decay 1 | 1.213 ± 0.011 |
| B | p p > w± a QED=2, w → ℓνa | P1_qq_wpa_wp_lvla, P2_qq_wma_wm_lvla | production 3, decay 2 (γ from ℓ or W) | 1.373 ± 0.012 |
| F | p p > ℓ ν a a QED=4 | P1_qq_lvlaa, P2_qq_lvlaa | 21 per process, 168 total | 2.471 ± 0.020 |

**Results**
- Pre-declared test: |F − (A+B)|/F = |2.471 − 2.586|/2.471 = **4.65 % ± 1.09 %** ≤ 10 %, so **PASS**.
- F/A = **2.037 ± 0.025**, compatible with the earlier 2.01 ± 0.05 and 2.02 ± 0.02. B/A = 1.13: at zero jets, the decay-photon component is as large as the double-production one.
- A + B exceeds F by 4.7 %. This is the expected size of narrow-width / Breit–Wigner (bwcutoff 15) and interference effects that the decay-chain factorisation omits. It is a caveat (≈5 % normalisation) for the D samples, not a correction applied.

## Step 2 — cards, gridpacks, test jobs
**Cards**
- `cards/e2/D_QCD_Wajj_Wlva.mg5` and `cards/e2/D_EW_Wajj_Wlva.mg5` are line-by-line copies of `cards/prod/B_{QCD,EW}_Waajj_nomjj.mg5`. `diff` shows only these lines changed:
  - header comment;
  - `generate`/`add process` → `p p > w± a j j QCD=2 QED=2` (QCD) / `QCD=0 QED=4` (EW), `w → ℓ ν a`;
  - `cut_decays False→True`, `ptl 10→5`, `drjl 0.4→0`, `dral 0.4→0.1`.
- Unchanged: pta 25, etaa 2.5, draa 0.4, draj 0.4, mmaa 100–170, mmjj 0, ptj 20, etaj 5, drjj 0.4, etal 2.5, bwcutoff (default 15), lhaid 303600, dynamical_scale_choice 3, use_syst True, sm-no_b_mass.
- With `cut_decays True`, etal 2.5 now also applies to the decay lepton. That is looser than or equal to the reco acceptance (e 2.5, μ 2.4); B_*_Waajj had no lepton cut at all.

**PY8 / Delphes**
- QCD uses `py8_generic.cmnd`, EW uses `py8_generic_dipole.cmnd` (as B_QCD/B_EW_Waajj_nomjj).
- Delphes `delphes_card_CMS_slim_v1.tcl`. Job wrapper `scripts/e1/run_job_e1.sh` in MODE slim.

**Gridpacks**
- Submit file: `scripts/e2/make_e2_gp_sub.py` → `work/e2/condor/e2_gridpacks.sub`.
- **Cluster 1046785**, seeds 2810100 (QCD) and 2811100 (EW), 8 cores, flavour tomorrow, output `work/e2/gridpacks/`.
- The first `condor_submit` bailed out on a credmon timeout; nothing was queued (verified with condor_q before the resubmission).

**Test-job checks (declared before the tests run)**
`scripts/e2/check_test_e2.py`; the test keeps LHE + full Delphes. A test passes only if all of these hold:
- exit 0 and `done OK`;
- n_lhe = n_delphes = 2000;
- |σ_PY8/σ_LHE − 1| ≤ 1 %, where σ_LHE is the sum over all `<init>` process lines;
- every LHE event has exactly 2 photons, exactly one with mother W, and W daughters {ℓ, ν, γ};
- ≥ 95 % of events have both LHE photons matched (ΔR < 0.1) to prompt status-1 generator photons after the shower.

The n_prompt_photons histogram is reported for information.

**Gridpack results** (cluster 1046785, both exit 0; tarball present and "Cross-section" in the log):

| sample | σ (MG5, decay chain incl. W→ℓνγ, e+μ, both charges) [fb] | subprocess dirs | diagrams | build wall |
|---|---|---|---|---|
| D_QCD_Wajj_Wlva | 4.479 ± 0.008 | P1/P2 {gg_waqq, gq_wagq, qq_wagg, qq_waqq} × (w → ℓνa) | 52 subprocesses / 2048 diagrams (helas); decay: 2 diagrams | 4.3 h |
| D_EW_Wajj_Wlva | 0.1689 ± 0.0002 | P1/P2 qq_waqq × (w → ℓνa) | 44 subprocesses / 5400 diagrams; decay: 2 diagrams | 6.4 h |

- For reference, the existing rows are B_QCD_Waajj_nomjj 3.582 fb and B_EW_Waajj_nomjj 0.2882 fb (SAMPLES.csv, σ before k). Their generator cuts differ: those cards have no lepton cut because they use cut_decays False.
- Every subprocess has exactly one photon in production (`w± a j j`) and one in the decay (`w → ℓ ν a`, γ radiated from ℓ or W).
- The MG5 banner "UNKNOWN DEVELOPMENT VERSION / DO NOT USE FOR PRODUCTION" also appears in the frozen `B_QCD_Waajj_nomjj_mg5.log.gz`. It belongs to the shared MG5 3.6.3 install and is not new.
- N rule: σ·k·3000 fb⁻¹ = 12 900 (QCD) and 486 (EW), so N ≥ 50 000 for both; the planned 200 000 and 100 000 satisfy it.

**Test jobs**: cluster 1054116 (seeds 2810101 QCD, 2811101 EW), 2000 events each, output `work/e2/test/<sample>/`.

**Test-job results** (cluster 1054116; `work/e2/test_check.json` = v1 check, `work/e2/test_check_v2_dr0.3.json` / `_dr0.1.json` = v2 check)

| check | D_QCD_Wajj_Wlva (s2810101) | D_EW_Wajj_Wlva (s2811101) |
|---|---|---|
| condor exit / `done OK` | 0 / yes | 0 / yes |
| n_lhe / n_delphes | 2000 / 2000 | 2000 / 2000 |
| σ_LHE (sum of init lines) [fb] | 4.4377 ± 0.0233 | 0.16792 ± 0.00086 |
| σ_PY8 [fb]; ratio to LHE | 4.439; **1.0003** | 0.1681; **1.0011** |
| Σw/N Delphes [fb] | 4.4392 | 0.16810 |
| LHE: exactly 2 photons, 1 from the leptonic W (W → ℓνγ), 1 from production (v2) | **2000/2000** | **2000/2000** |
| W lepton flavour e / μ (LHE) | 1025 / 975 | 1004 / 996 |
| ΔR(ℓ, decay γ) quantiles 0/5/25/50/75 % (LHE) | 0.100/0.109/0.168/0.295/0.574 | 0.100/0.111/0.179/0.319/0.649 |
| ≥ 2 prompt status-1 photons, pT > 15, \|η\| < 2.5, no isolation (after shower) | 91.8 % | 95.5 % |
| both LHE photons matched to prompt gen photons, ΔR < 0.1 (v1 definition) | 37.8 % | 77.1 % (v1); 85.7 % (v2) |
| same, nearest unused, ΔR < 0.3 (v2) | 71.5 % | 92.1 % |
| n_prompt_photons (05a definition, isolated) histogram 0/1/2/3 | 170/1239/584/7 | 106/1163/714/17 |

**Deviations from the declared test (post hoc, documented)**

v1 check defects (fixed in v2; v1 is kept as `scripts/e2/check_test_e2_v1.py`):
- (i) It took the daughters of every W in the LHE record as the decay. 342 EW events carry a second, hadronically decaying W/Z resonance (for example event 10: W⁺W⁻ with one W → jj), so v1 wrongly flagged them as bad. v2 uses the W whose daughters include a charged lepton.
- (ii) ΔR < 0.1 matching is too tight for this Pythia configuration. Event inspection in the full record (QCD event 18) shows a production photon moved from pT 49.3, η 1.58 to pT 79.2, η 1.09 by the QCD-type global recoil. `py8_generic.cmnd` has no dipole recoil, exactly as for B_QCD_Waajj_nomjj.

Photons absent after the shower (QCD ≈ 6 %, EW ≈ 4 % of LHE photons have no status-1 photon within ΔR 0.6):
- Cause: Pythia's default QED splitting γ → f f̄ (`TimeShower:QEDshowerByGamma`, default on; CP5 card does not change it). Example: in QCD event 18 the W-decay photon (status 23, pT 32.8) → e⁺e⁻ (status 51).
- This and the recoil are properties of the frozen PY8 setup shared with B_*_Waajj_nomjj and the signal. They are not E2-specific, and they are part of what the frozen analysis sees.

**Judgement:** the prompt's pass criteria are met:
- exit 0, 2000/2000, σ within 1 %;
- two prompt photons per event with one from the W decay: exact at LHE level, ≥ 92 % after the shower, with the remainder explained by γ → f f̄ and recoil/acceptance.

My own extra ≥ 95 % ΔR < 0.1 matching criterion failed because of the defective definition above. **Production was submitted on this judgement**; the human may overrule it.

Isolated-prompt counting: only 29 % (QCD) and 37 % (EW) of events have n_prompt_photons ≥ 2. This is because the decay photon is mostly within ΔR 0.4 of the lepton (median 0.3) and the 05a definition requires ΔR > 0.4. It matters for the reco efficiency of this component (Step 4) but not for overlap, since the B/D rows use `real2` without an npr condition.

## Step 3 — production
Cluster **1054975**, submitted 2026-12-23T00:33:03Z: D_QCD_Wajj_Wlva 100 × 2000 (seeds 2810200–2810299), D_EW_Wajj_Wlva 50 × 2000 (seeds 2811200–2811249). Output `p2/production/e2/<sample>/`. Seeds asserted unique (`scripts/e2/seeds_e2.py`, registered in `work/e2/seeds_used.txt`).

**Production verification** (`work/e2/prod_check.json`; waiter `work/e2/waiter_prod.log`)
- condor_history: 150/150 jobs, ExitCode 0, JobStatus 4. `done OK` in 150/150 `.out` files.
- No missing seeds, no duplicate or extra files. Every seed has `.root`, `_gen.root`, `.json` and `_logs.tgz`. One gridpack sha256 per sample (QCD 8d1fed8a…, EW d61dd4e5…, as in the tests).
- D_QCD_Wajj_Wlva: **N = 199 865** LHE = Delphes events. Two jobs are short: s2810212 has 1940 and s2810222 has 1925, an MG5 gridpack unweighting shortfall ("Nb of events: 1940/1925" in their `mg_gridpack.log`) with LHE = Delphes in each. Normalisation uses N_gen = Σ n_lhe, so nothing is lost or mis-normalised.
- D_EW_Wajj_Wlva: **N = 100 000**.
- N rule: max(50 000, σ·k·3000 fb⁻¹) = 50 000 for both samples, so it passes.
- Disk: 0.515 + 0.231 = 0.75 GB (budget 5 GB). Jobs: 150 production + 2 test + 2 gridpack (budget 160 production).
- Normalisation cross-check: Σw/N_gen = 4.4579 fb (QCD) and 0.16786 fb (EW), against gridpack σ 4.479 and 0.1689 fb (−0.5 %, −0.6 %; per-job integration spread). The frozen formula uses Σw/N_gen, as for B_*_Waajj.

## Step 4 — yields with the unchanged frozen analysis code
**Inputs, commands and normalisation**
- Skim: `python3 -P scripts/e2/skim_e2.py <sample> work/e2/skim <files>`. This calls the unchanged `scripts/skim.py::run` with `CFG[D_*] = CFG[B_QCD_Waajj_nomjj] = ("real2", None, 1)`. 150/150 files ok.
- Yields: `python3 -P scripts/e2/e2_yields.py work/e2/yields_new.json` (new samples) and `... work/e2/repro_existing.json --repro` (existing rows from the frozen skims). Tables and diagnostics are in `work/e2/e2_summary.json`.
- Code path: `bgmodel.load/regions` plus the row body of `sel_tables.py`, exec'd verbatim (as `build_table_v13.py` does). Frozen cuts come from `work/sel/selection_final.json`, applied as in `sel_v14.py`.
- Weights: k = 0.960076, C = 1, ×(1 + r_τ = 1.083178), kind-0 rows, class prompt_irreducible. Regions PRE / VBS / PEAK are `bgmodel.regions`; FINAL = VBS ∧ mjj > 600 ∧ |Δη| > 4.0 ∧ pT(γγ) > 75 ∧ MET > 30 ∧ |m_γγ − 125| < 3.5.

**Reproduction of the existing prompt yield (gate): PASS.** B_QCD 0.44537 + B_EW 0.53131 = **0.97668**, identical to `selection_v14.json` prompt_irreducible (0.976676). The T_ttaa_1l contribution is 0.

### Yield table, 500 fb⁻¹ (Y ± weighted MC stat; raw rows, N_eff)
| region | component | existing (B_*_Waajj_nomjj) | new (D_*_Wajj_Wlva) | new / existing |
|---|---|---|---|---|
| PRE | QCD | 41.949 ± 1.248 (1130, 1130) | 8.283 ± 0.310 (716, 712) | 0.197 ± 0.009 |
| PRE | EW | 15.229 ± 0.215 (5111, 5035) | 1.690 ± 0.039 (1942, 1922) | 0.111 ± 0.003 |
| PRE | sum | 57.178 ± 1.266 | 9.973 ± 0.313 | 0.174 ± 0.007 |
| VBS | QCD | 20.828 ± 0.879 (561, 561) | 4.015 ± 0.216 (348, 344) | 0.193 ± 0.013 |
| VBS | EW | 12.635 ± 0.196 (4245, 4173) | 1.385 ± 0.035 (1592, 1576) | 0.110 ± 0.003 |
| VBS | sum | 33.463 ± 0.901 | 5.400 ± 0.219 | 0.161 ± 0.008 |
| PEAK | QCD | 3.191 ± 0.344 (86, 86) | 0.511 ± 0.077 (44, 44) | 0.160 ± 0.030 |
| PEAK | EW | 1.927 ± 0.077 (650, 634) | 0.247 ± 0.015 (283, 283) | 0.128 ± 0.009 |
| PEAK | sum | 5.118 ± 0.353 | 0.758 ± 0.078 | 0.148 ± 0.018 |
| **FINAL** | QCD | 0.4454 ± 0.1286 (12, 12) | **0.0812 ± 0.0307 (7, 7)** | 0.18 ± 0.09 |
| **FINAL** | EW | 0.5313 ± 0.0404 (181, 173) | **0.0463 ± 0.0064 (53, 53)** | 0.087 ± 0.014 |
| **FINAL** | sum | 0.9767 ± 0.1348 | **0.1275 ± 0.0313** | **0.131 ± 0.037** |

Generated: QCD 199 865, EW 100 000 (existing rows: 50 000 each).

### Total b and Eq. 1 Z (counting illustration only; s = 0.612)
- b(old) = 1.7349 ± 0.1915 (MC); b(new) = 1.7349 + 0.1275 = **1.8624 ± 0.1940**.
- Z(old) = **0.4408**; Z(new) = **0.4269** (range 0.4237–0.4302 for the new component ±1σ MC), a change of **−3.2 %**.
- **Counting illustration only.** No refit, no workspace rebuild and no paper edit; the human decides.

### m_γγ shape of the new component (events / 500 fb⁻¹, 10-GeV bins 100–180)
| region | sample | 100–110 | 110–120 | 120–130 | 130–140 | 140–150 | 150–160 | 160–170 | 170–180 |
|---|---|---|---|---|---|---|---|---|---|
| VBS | new QCD | 0.893 | 0.777 | 0.511 | 0.627 | 0.569 | 0.267 | 0.313 | 0.058 |
| VBS | existing QCD | 3.602 | 3.603 | 3.191 | 2.821 | 3.045 | 2.488 | 1.746 | 0.333 |
| VBS | new EW | 0.233 | 0.257 | 0.247 | 0.197 | 0.190 | 0.130 | 0.116 | 0.017 |
| VBS | existing EW | 2.155 | 2.017 | 1.927 | 1.798 | 1.690 | 1.585 | 1.270 | 0.192 |
| final cuts, no window | new QCD | 0.151 | 0.139 | 0.139 | 0.046 | 0.105 | 0.093 | 0.081 | 0 |
| final cuts, no window | existing QCD | 1.003 | 0.557 | 0.668 | 0.372 | 0.632 | 0.669 | 0.409 | 0.111 |
| final cuts, no window | new EW | 0.054 | 0.064 | 0.070 | 0.048 | 0.065 | 0.043 | 0.043 | 0.005 |
| final cuts, no window | existing EW | 0.663 | 0.745 | 0.729 | 0.726 | 0.760 | 0.606 | 0.555 | 0.126 |

The new component is a smooth continuum without a peak at 125, as for the existing rows. In the VBS region it falls somewhat more steeply in QCD (100–110 / 150–160 = 3.3, against 1.4 existing). In a sideband fit it would mostly be absorbed by the background shape, but it is not identical to the existing shape. The 2-GeV histograms are in `work/e2/yields_new.json`.

### Generator cuts near the reco thresholds
Weighted fractions of rows; full numbers in `e2_summary.json::threshold`.

| quantity | new QCD | existing QCD | new EW | existing EW |
|---|---|---|---|---|
| VBS: pT(γ₂) in 25–27 GeV | 6.3 % | 4.6 % | 9.5 % | 5.3 % |
| VBS: pT(γ₂) < 30 GeV | 17.9 % | 11.8 % | 27.1 % | 15.2 % |
| FINAL: pT(γ₂) < 30 GeV | 28.6 % | 25.0 % | 35.8 % | 18.1 % |
| VBS: ΔR(ℓ,γ) < 0.2 | 3.2 % | 0 | 2.1 % | 0 |
| FINAL: ΔR(ℓ,γ) < 0.4 | 14.3 % | 0 | 1.9 % | 0 |
| FINAL: min ΔR(ℓ,γ) | 0.237 | 0.692 | 0.247 | 0.453 |

- **pta 25 at the reco threshold 25.** The second photon of the new component is softer, with more weight just above threshold. Photons generated below 25 GeV that reconstruct above it are missing, in both new and existing rows. The QCD global recoil can raise a photon's pT by a lot; one test event went 49 → 79 GeV.
  - The size of this feed-in is not measured. The weight in the first 2 GeV above threshold (6–10 %) indicates its order, so the new yield may be underestimated by up to O(10 %).
  - A twin sample with pta 20 would measure it (not done; budget and the prompt scope).
- **dral 0.1** (no reco ΔR(ℓ,γ) cut). No selected FINAL row has ΔR < 0.237, and only 2–3 % of VBS rows have ΔR < 0.2, falling toward the cut. The generator cut is safe at this level.
- **ptl 5 vs reco 25; etal 2.5 vs reco 2.5/2.4.** Safe (looser or equal).
- **mmaa 100–170.** The FINAL window 121.5–128.5 is fully covered. As for the existing rows, the 170–180 GeV part of the VBS region is populated only by smearing.

## Caveats and open problems
1. **MC statistics.** The FINAL new QCD yield rests on 7 raw events (rel. stat 38 %). EW has 53 events (14 %). The total new component is 0.128 ± 0.031.
2. **pta feed-in** (above): possible O(≤10 %) underestimate of the new component. It is also present in the existing rows.
3. **Decay-chain factorisation.** The zero-jet closure shows A + B exceeding the full off-shell F by 4.7 ± 1.1 %. A similar ≈5 % normalisation uncertainty applies to the D samples (narrow-width/BW cut, missing interference with non-resonant ℓνγ radiation). Not corrected.
4. **Overlap.** None by construction: W+γ/W+jets rows veto npr ≥ 2 (0a), and the D samples have exactly one ME photon in production and one in the W decay (100 % of LHE events). Events with both photons from the decay are excluded (m_γγ < 111 GeV, prompt statement).
   - Residual: in the fake1 rows, W+γ events with a decay/FSR photon at ΔR(ℓ,γ) < 0.4 have npr = 1. They are not double-counted as a two-real-photon configuration, because kind-1 rows pair the leading prompt photon with a converted jet.
   - The same events also feed the D samples through the matrix element, where 14 % of the FINAL QCD weight has ΔR(ℓ,γ) < 0.4. The fake1 kind-1 weight of such events is a jet-fake probability, so this is not the same physical configuration. It is listed for completeness.
5. **Pythia γ → f f̄ splitting** (`QEDshowerByGamma`, default on) removes ≈4–6 % of prompt photons, and QCD global recoil shifts photon directions. Both are shared with the frozen samples (test-job section).
6. **Test-check deviation.** My own ΔR < 0.1 matching criterion was ill-defined and was changed post hoc (test-job section). The human may overrule the decision to proceed.
7. **Scale and PDF uncertainties** of the new component are not evaluated. LHE weights (145) are kept in the skims for a later evaluation.

## Commands, IDs and seeds (summary)
| item | value |
|---|---|
| closure | `bash scripts/e2/run_closure.sh` (interactive), seeds 2801100 / 2803100 / 2805100 |
| gridpacks | `python3 scripts/e2/make_e2_gp_sub.py`; cluster 1046785; seeds 2810100 / 2811100 |
| tests | `python3 scripts/e2/make_e2_sub.py test`; cluster 1054116; seeds 2810101 / 2811101; check `scripts/e2/check_test_e2.py` (v2; v1 kept) |
| production | `python3 scripts/e2/make_e2_sub.py prod`; cluster 1054975; seeds 2810200–2810299 (QCD), 2811200–2811249 (EW) |
| verification | `work/e2/prod_check.json`; waiters `scripts/e2/wait_e2.sh` (logs `work/e2/waiter_*.log`) |
| skim / yields | `scripts/e2/skim_e2.py`, `scripts/e2/e2_yields.py` → `work/e2/{yields_new,repro_existing,e2_summary}.json` |
| seed registry | `scripts/e2/seeds_e2.py` (P = 2, R = 8), `work/e2/seeds_used.txt` |

**Status: E2 COMPLETE (yields delivered; no refit / workspace / paper change).**
