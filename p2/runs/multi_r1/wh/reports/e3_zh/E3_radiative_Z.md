# E3 — missing Z → ℓℓγ photons in the ZH Z+γγ+jj background

Post-freeze extension (human request 2026-12-24, `p2/metrics/prompts/E3_ZH_prompt.md`). ZH analogue of E2.
Status: **DONE (2026-12-25)**, Steps 0–5 complete. No workspace, table, paper or frozen file was changed. Adopting E3 is a human decision.

**Summary**
- **Zero-jet closure (Step 1).** The frozen ×1.128 off-shell/FSR factor already contains part of Z → ℓℓγ. It underestimates F/A at the final cuts: 1.627 ± 0.038, +44 %.
- **Closure test fails.** (A+B)/F = 0.847 ± 0.020, a 15.3 % deviation, against the pre-declared 10 %. The residual (F−A−B)/A = 0.250 is carried as a ±100 % row.
- **Model.** Replacement model, as the human decided: existing/1.128 + G + residual. No double counting; no "on top" fits.
- **New G rows (Step 4).** Final ZH selection, 500 fb⁻¹:
  - G_QCD 0.01975 ± 0.00387 (26 raw);
  - G_EW 0.01301 ± 0.00103 (161 raw).
  - The Z+γγ+jj background goes from 0.34174 to 0.41123 (+20.3 %). The single-bin Asimov Z goes from 0.1246 to 0.1167 (−6.3 %).
- **Fits (Step 5).**
  - ZH m_γγ Z0 falls by 6.1–6.5 % at 500/1000/3000 fb⁻¹ (> 5 %). mu95 rises by 3.1–5.0 % (+5.0 % at 3000 fb⁻¹).
  - VH Z0 shifts by −0.4…−0.5 % with E3 and −3.2…−3.3 % with E2+E3. VH mu95 rises by +0.5 % and +2.6…+3.1 %.
  - Z(λ_WZ = −1): ZH −4.4…−4.6 %; VH −0.0 % (E3) and −0.3 % (E2+E3).
- **Shifts above 5 %** occur only in the ZH-only m_γγ results. The VH combination stays below 5 %.
ZH frozen code lives at the repository top level (`scripts/analysis/`, `cards/production_final/`, `work/final_ntuples/`); the v14 ZH channel is `p2/combination/vh_ws_v4/zh_channel_inputs.json`. All read-only.

## Step 0 — read-only checks

### 0a. Overlap with the Zγ+jets rows
**generate lines** (`cards/production_final/`):
| row | card | generate |
|---|---|---|
| F_QCD_Zajj | `F_QCD_llajj_vbs.mg5:16` | `p p > l+ l- a j j QCD=2 QED=3` (full ℓℓγ, γ*/Z, FSR-type photon in the ME) |
| F_EW_Zajj | `F_EW_llajj_vbs.mg5:16` | `p p > l+ l- a j j QCD=0 QED=5` |
| B_QCD_Zaajj_vbs | `B_QCD_zaajj_vbs.mg5:16` | `p p > z a a j j QCD=2 QED=3, z > l+ l-` |
| B_EW_Zaajj_vbs_is1h/2/3 | `B_EW_zaajj_vbs_is*.mg5:17` | `b1 p > z a a j j QCD=0 QED=5, z > l+ l-` (4F, beam-1 split) |

**n_prompt_photons** (`scripts/slim_gentruth.py:55-63`, run in every job by `scripts/condor/run_job.sh:41`): status-1 prompt photons (no hadron ancestor) with pT > 15, |η| < 2.5, ΔR > 0.4 to prompt leptons with pT > 10, ΔR > 0.4 to other such photons and ΔR > 0.4 to GenJets.

**Application** (`scripts/analysis/final_analysis.py`):
- line 76-77: `F_QCD_Zajj`, `F_EW_Zajj` have `ovl = 1`; line 104: `keep = d["npr"] <= r["ovl"]` → **events with ≥ 2 prompt photons are vetoed** in both Zγ+jets rows (also in their no-mjj twin, line 122).
- B_*_Zaajj rows have `ovl = None` (no npr condition), like `real2` in E2.
- There is **no Z+jets row** in the frozen ZH model (v2 `F_Zjets_*` cards are not in `REG`; `zh_channel_inputs.json` has no such sample).
- Answer: the F rows do **not** count production-γ + decay-γ events as two real photons. The prompt's 0a STOP does not fire.
- Residual corner (as E2): a decay photon at ΔR(ℓ,γ) < 0.4 is not counted in npr, but such a photon also fails the reco photon selection (ΔR(γ,ℓ) > 0.4, `ntuple.py:96-97`), so it cannot be one of the two selected photons.

### 0b. Frozen ZH selection, isolation, normalisation and yields
**Objects** (`scripts/analysis/ntuple.py:9-11, 58, 96-105`): e pT > 15, |η| < 2.5; μ pT > 15, |η| < 2.4; OSSF pair closest to m_Z. Photons: Delphes isolated photons (stock CMS card `PhotonIsolation`), pT > 20, |η| < 2.5 outside 1.4442–1.566, **ΔR(γ, either lepton) > 0.4** (this is a reco ℓ–γ cut, unlike WH). Jets pT > 25, |η| < 4.7, ΔR > 0.4 to the leptons and the two photons (jet cleaning, not an event veto).

**Final selection** (`zh_channel_inputs.json::ZH_selection`, `final.json` optimum): |m_ℓℓ − m_Z| < 25 GeV (66.19–116.19), m_ℓℓγγ > 100, 2 photons pT > 25 with pT1/m_γγ > 1/3 and pT2/m_γγ > 0.25, no b-veto, no Zeppenfeld, mjj > 500, |Δη_jj| > 3.5, 120.84 < m_γγ < 129.11 GeV (±2σ, σ = 2.067).

**Normalisation of the Z+γγ+jj rows** (`final_analysis.py:27, 33, 109-110`): w = σ × k × corr / N, with
- k = ZF = 0.9783 (MG5 LO Z→ℓℓ BR → PDG, e+μ);
- **corr = 1.128 (off-shell/FSR correction, A4)** with nuisance `zh_offshell` (±5.7 %);
- QCD only: generator-mjj twin factor C = 2.366 (B_QCD_zaajj_nomjj / B_QCD_zaajj_vbs, ±5.6 %, nuisance `zh_genmjj_B_QCD_Zaajj_vbs`). EW: no C.
- EW rows: interference nuisance `zh_int_zaa` (±2.3 %). Scale: `scale_prompt_qcd` / `scale_prompt_ew`.

**v14 yields at 500 fb⁻¹** (`zh_channel_inputs.json` defs.a `yield_window_500`, raw in window):
| row | Y | MC | raw |
|---|---|---|---|
| zaajj_qcd (B_QCD_Zaajj_vbs) | 0.07391 | 0.00586 | 159 |
| zaajj_ew_is1 | 0.10896 | 0.00708 | 237 |
| zaajj_ew_is2 | 0.11214 | 0.00698 | 258 |
| zaajj_ew_is3 | 0.04673 | 0.00296 | 249 |
| **Z+γγ+jj** | **0.34174** | | 903 |
| total b (corrected, `frozen_code_reference.corrected_nominal.500_a`) | 0.46871 | σ_b 0.0647 | |
| signal s (EW ZHjj) | 0.08788 | | 12226 |

### 0c. Finding: the frozen model already contains a correction for this component
- `reports/FINAL_report.md` §4 "Zγγ on-shell Z and off-shell/FSR (A4)" states that the Zγγjj samples miss photons radiated in the Z decay and off-shell γ*/Z. It corrects for both with **σ(p p > ℓ⁺ℓ⁻γγ) / σ(p p > zγγ, z → ℓ⁺ℓ⁻) = 1.128 ± 0.024** (QCD 0-jet proxy, cards `cards/theory/Q_llaa0j.mg5` / `Q_zaa0j.mg5`, all non-jet analysis cuts, `work/theory/theory_summary.json::offshell_Zaa`).
- That ratio is exactly F/A of the E3 Step 1 closure. If F ≈ A + B (as in E2, 4.7 %), then **0.128 ≈ B/A, i.e. the decay-photon component itself**, transferred from 0 jets to the EW and QCD jj samples.
- Consequently **adding the new G rows on top of the ×1.128-scaled rows would double count** the Z → ℓℓγ component (≈ 0.342 × 0.128/1.128 = 0.039 events at 500 fb⁻¹ in the frozen model). The consistent alternatives are (i) G rows + existing rows **without** the 1.128 factor, plus the residual (F − A − B)/A from Step 1, or (ii) no change, with E3 serving only as a 2-jet check of the 0-jet transfer.
- This is not the 0a STOP condition literally, but it is a physics decision the prompt does not cover. Paused before any generation.

### 0d. Human decision (2026-12-24, AskUserQuestion answer, verbatim intent)
"Replacement only: existing rows/1.128 + G rows + Step 1 residual F−A−B, no 'on top' fits. In Step 1 compute F/A twice: with the cuts used for the original 1.128, and with the final ZH photon, lepton, m_ll, m_llaa and m_aa cuts. If the second value is within 10 % of 1.128, stop after Step 1 and write the report. Otherwise continue with Steps 2-5. Do not ask me again: take the choice that avoids double counting and note it in the report. The STOP conditions in the prompt still apply."

## Step 1 — zero-jet closure (DONE 2026-12-25)
**Runs** (HTCondor cluster 1065232, `scripts/e3_zh/make_closure_sub.py`, job `scripts/e3_zh/closure_job.sh`, 4 cores, MG5 3.6.3, sm-no_b_mass, lhaid 303600, 5F, dynamical_scale_choice 3, bwcutoff 15; 100 000 events each; all exit 0):
| run | card | process | cut_decays | diagrams/process | σ_gen [fb] | seed |
|---|---|---|---|---|---|---|
| A | `cards/e3_zh/E3_close_A.mg5` | p p > z a a, z > l+ l- | True | 6 | 0.4615 | 2901100 |
| B | `E3_close_B.mg5` | p p > z a, z > l+ l- a | True | 2 | 0.9947 | 2902100 |
| F | `E3_close_F.mg5` (= `Q_llaa0j`) | p p > l+ l- a a | – | 40 | 1.9148 | 2903100 |
| A_orig | `E3_close_Aorig.mg5` (= `Q_zaa0j`) | p p > z a a, z > l+ l- | False (as frozen) | 6 | 0.7033 | 2904100 |

All four share the generator cuts of the frozen Q pair (ptl 10, etal 2.5, mmll 30, drll 0.4, pta 20, etaa 2.5, draa 0.4, dral 0.4, mmaa 100–170). With cut_decays False (A_orig, as in the frozen Q_zaa0j) these lepton cuts do **not** act on the Z leptons. Cuts are applied to status-1 LHE particles by `scripts/e3_zh/closure_lhe.py`:
- **orig** = `scripts/theory/lhe_theory.py` kind `zaa0` copied verbatim: 66 < m_ℓℓ < 116, pT(γ₂) > 25, pT1/mγγ > 1/3, pT2/mγγ > 1/4, 105 < mγγ < 145, m_ℓℓγγ > 100. No lepton pT/η/ΔR cut.
- **final** = frozen ZH final cuts without jets: e/μ pT > 15, |η| < 2.5/2.4, |m_ℓℓ − m_Z| < 25 (66.19–116.19), photons pT > 25, |η| < 2.5 outside 1.4442–1.566, ΔR(γ,ℓ) > 0.4, pT1/mγγ > 1/3, pT2/mγγ > 0.25, m_ℓℓγγ > 100, 120.84 < mγγ < 129.11. Plus ΔR(ℓ,ℓ) > 0.4, which equals the F/A/B generator drll, so every sample shares it.

**Script validation**: on the frozen Q LHE files (20k each) the orig cuts give F/A = 1.1284 ± 0.0208, with n = 3216 / 7779 identical to `theory_summary.json` (1.12837) (`work/e3_zh/closure_frozenQ.json`). The final cuts on the same files give 1.615 ± 0.089.

**Results** (`work/e3_zh/closure.json`, `closure_summary.json`; σ after cuts in fb, raw events in brackets; errors binomial ⊕ MG5 integration):
| cuts | A | B | F | A_orig | F/A_orig | F/A | B/A | (A+B)/F | (F−A−B)/A |
|---|---|---|---|---|---|---|---|---|---|
| orig | 0.1743 ± 0.0007 (37770) | 0.0766 ± 0.0009 (7697) | 0.3110 ± 0.0022 (16244) | 0.2720 ± 0.0011 (38673) | **1.1435 ± 0.0095** | 1.784 ± 0.015 | 0.439 ± 0.005 | 0.807 ± 0.007 | 0.345 ± 0.014 |
| **final** | 0.02941 ± 0.00036 (6372) | 0.01110 ± 0.00033 (1116) | 0.04785 ± 0.00095 (2499) | 0.02850 ± 0.00044 (4051) | 1.679 ± 0.042 | **1.627 ± 0.038** | **0.378 ± 0.012** | **0.847 ± 0.020** | **0.250 ± 0.036** |

**Findings**
- The frozen 1.128 is reproduced (orig cuts, A_orig): 1.1435 ± 0.0095 vs 1.128 ± 0.024.
- That ratio compares F, whose leptons pass generator cuts (pT > 10, |η| < 2.5, ΔR(ℓ,γ) > 0.4, ΔR(ℓ,ℓ) > 0.4), with A_orig, whose Z leptons have no cut (cut_decays False). The orig region adds no lepton cut, so A_orig/A = 1.56 at orig cuts. **The frozen 1.128 therefore underestimates F/A for equal lepton acceptance.**
- With the final ZH lepton/photon cuts, which both samples must pass, F/A_orig = 1.679 and F/A = 1.627 (A and A_orig agree within 1.6σ).
- **Human decision rule:** F/A(final) = 1.627 ± 0.038 is +44 % from 1.128, **not within 10 %, so Steps 2–5 are run.**
- **Prompt closure test (fixed in advance):** |(A+B)/F − 1| = 15.3 % ± 2.0 % > 10 %. Fails. As the prompt requires, I continue and quote **B/A = 0.378 ± 0.012** and **F/A − 1 = 0.627 ± 0.038**. Their difference, (F − A − B)/A = 0.250 ± 0.036 (γ*/Z interference and non-resonant ℓℓγγ outside the decay-chain split), is treated as an extra uncertainty.
- **Replacement model used from here on (human decision, no double counting):** Z+γγ+jj = existing rows / 1.128 (pure on-shell A) + G rows (explicit Z → ℓℓγ, measured with jets) + residual row = 0.250 × (existing rows / 1.128), the 0-jet (F−A−B)/A transferred to jj as the frozen 1.128 was. The residual row carries a ±100 % nuisance: it is exactly the prompt's "difference treated as an extra uncertainty".

## Step 2 — G cards, gridpacks and test jobs (DONE 2026-12-25)
**Cards**
- `cards/e3_zh/G_QCD_Zajj_Zlla.mg5`: frozen `B_QCD_zaajj_nomjj` with only `generate p p > z a j j QCD=2 QED=2, z > l+ l- a`.
- `cards/e3_zh/G_EW_Zajj_Zlla.mg5`: frozen `B_EW_zaajj_vbs` (4F) with `generate p p > z a j j QCD=0 QED=4, z > l+ l- a` and mmjj 400 → 0. There is no generator mjj cut in either card.
- Required changes (not in the frozen B cards):
  - `cut_decays True`, so the generator lepton/photon cuts act on the decay products. Without it, Z → ℓℓγ is IR/collinear divergent.
  - drjl 0.4 → 0, so the frozen B cards do not cut the Z leptons.
  - dral 0.4 → 0.3, below the analysis ΔR(ℓ,γ) > 0.4. The test jobs show the smallest LHE ΔR(ℓ, decay γ) at 0.300.

**Gridpacks** (cluster 1065233, rc 0, seeds 2910100 / 2911100):
- σ(QCD) = 0.3094 ± 0.0006 fb; σ(EW) = 0.01652 ± 0.00003 fb (MG5 status files; Z → ℓℓγ included, ℓ = e, μ).
- MG5 decay subprocesses: z > e+ e- a and z > mu+ mu- a. The mixed-flavour attempts give no diagrams.

**Test jobs** (cluster 1065325, 1 × 2000 events each, seeds 2910101 / 2911101; `work/e3_zh/test_check.json`):

| sample | exit | LHE / Delphes | bad photon structure | PY8/LHE σ | ntuple.py (frozen) | PASS |
|---|---|---|---|---|---|---|
| G_QCD_Zajj_Zlla | 0 | 2000 / 2000 | 0 / 2000 | 0.9996 | reads, 2000 rows, 338 after skim | yes |
| G_EW_Zajj_Zlla | 0 | 2000 / 2000 | 0 / 2000 | 1.0036 | reads, 2000 rows, 395 after skim | yes |

For information: after the shower, the fraction of events with both LHE photons matched to prompt gen photons is 0.755 (QCD) and 0.913 (EW). The n_prompt_photons distribution is [0, 1, 2, 3] = [110, 963, 914, 13] (QCD) and [76, 962, 937, 25] (EW).


## Step 3 — production (DONE 2026-12-25)
Cluster 1065405 (150 jobs, all condor exit code 0): QCD 100 × 2000 (J = 200–299), EW 50 × 2000 (J = 200–249), seeds 2910200–2911249 (`work/e3_zh/seeds_used.txt`, unique vs. all E1/E2/ZH seeds). Output in `p2/production/e3_zh/`, 0.79 GB (total E3 disk incl. test + gridpacks ≈ 1.2 GB < 5 GB). Check: `scripts/e3_zh/check_prod_e3.py` → `work/e3_zh/prod_check.json`.

| sample | jobs | events | σ_LHE (fb, inv.-var. mean) | PY8/LHE | missing / dup. / not done | count ≠ 2000 | PASS |
|---|---|---|---|---|---|---|---|
| G_QCD_Zajj_Zlla | 100/100 | 199995 | 0.310541 ± 0.000191 | 1.0002 | 0 / 0 / 0 | [2910228] | False |
| G_EW_Zajj_Zlla | 50/50 | 100000 | 0.016515 ± 0.000016 | 1.0000 | 0 / 0 / 0 | – | True |

- **Note on QCD job 2910228**: the gridpack returned 1995 events instead of 2000 (normal MG5 gridpack behaviour for unweighting). LHE = PY8 = Delphes = 1995, and the job ended "done OK". The frozen normalisation divides by the generated count (`nev_total`), so the file is kept and is unbiased. The checker's strict "== 2000" flag is the only reason for PASS = False. Everything else passes: no missing or duplicate seeds, gridpack sha identical to the test job, σ consistent with the gridpack (0.3094 / 0.01652 fb) within 0.4 %.
- σ used for normalisation (as the frozen `sigma_used_fb`): QCD 0.310541 fb, EW 0.016515 fb, with k = ZF = 0.9783 as B_*_Zaajj.
- Ntupling: the frozen `scripts/analysis/ntuple.py` (direct mode) + `skim_npz.py`, unchanged, run interactively in chunks of 10 files through `scripts/e3_zh/ntuple_e3.sh` → `work/e3_zh/ntuples/<sample>__cNNN.npz` (10 + 5 chunks, ≈2 min in total). Nothing is written to the frozen `work/final_ntuples`.

## Step 4 — yields with the frozen ZH analysis (DONE 2026-12-25)
Command: `scripts/e3_zh/e3_yields.py work/e3_zh/yields_new.json --g G_QCD_Zajj_Zlla=0.310541:<10 npz> --g G_EW_Zajj_Zlla=0.016515:<5 npz>`. This execs the frozen `final_analysis.py` with the frozen optimum. The summary comes from `scripts/e3_zh/e3_summary.py` → `work/e3_zh/e3_summary.json`, and the tables from `scripts/e3_zh/e3_tables.py`.

**4.1 Reproduction: PASS.** In the same run, the frozen code gives B_QCD 0.07391 + B_EW 0.10896 + 0.11214 + 0.04673 = **0.34174** (raw 159 / 237 / 258 / 249) and s = 0.08788, identical to the frozen value. The per-row templates reproduce `vh_ws_v4/zh_channel_inputs.json` to 1e-16 (`work/e3_zh/repro_existing.json`).

**4.2 New rows.** Both G rows have ≥ 10 raw events in the window (26 and 161), so no looser-selection estimate is needed.

Cutflow at 500 fb⁻¹ (frozen `cutflow(OPT)`: weighted events with raw MC counts in brackets; ± = stat. error y/√raw; the frozen B rows enter here **without** the generator-mjj twin factor C = 2.3656 for B_QCD, applied only to the final estimate):

| step | B_QCD (existing) | B_EW is1–3 (existing) | **G_QCD** | **G_EW** | G_QCD / B_QCD | G_EW / B_EW | G / B |
|---|---|---|---|---|---|---|---|
| N generated x sigma x BR | 17.41 ± 0.055 (100000) | 19.18 ± 0.083 (60000) | 151.9 ± 0.34 (199995) | 8.078 ± 0.026 (100000) | 8.723 | 0.421 | 4.372 |
| OSSF + >=2 photons + >=2 jets | 2.242 ± 0.021 (11410) | 4.338 ± 0.042 (12096) | 10.68 ± 0.09 (14058) | 0.865 ± 0.0084 (10708) | 4.763 | 0.199 | 1.754 |
| + Z window & m_llgg | 2.204 ± 0.021 (11216) | 4.261 ± 0.041 (11884) | 4.723 ± 0.06 (6218) | 0.3881 ± 0.0056 (4804) | 2.143 | 0.091 | 0.791 |
| + photon pT, pT/m_gg | 1.705 ± 0.018 (8675) | 3.163 ± 0.036 (8809) | 2.862 ± 0.047 (3768) | 0.216 ± 0.0042 (2674) | 1.679 | 0.068 | 0.632 |
| + b-veto | 1.705 ± 0.018 (8675) | 3.163 ± 0.036 (8809) | 2.862 ± 0.047 (3768) | 0.216 ± 0.0042 (2674) | 1.679 | 0.068 | 0.632 |
| + mjj, deta_jj | 0.2383 ± 0.0068 (1213) | 2.164 ± 0.03 (5919) | 0.1223 ± 0.0096 (161) | 0.09767 ± 0.0028 (1209) | 0.513 | 0.045 | 0.092 |
| + Zeppenfeld | 0.2383 ± 0.0068 (1213) | 2.164 ± 0.03 (5919) | 0.1223 ± 0.0096 (161) | 0.09767 ± 0.0028 (1209) | 0.513 | 0.045 | 0.092 |
| + m_gg window (120.8-129.1) | 0.03124 ± 0.0025 (159) | 0.2678 ± 0.01 (744) | 0.01975 ± 0.0039 (26) | 0.01301 ± 0.001 (161) | 0.632 | 0.049 | 0.110 |

Final yields in the 3.5 GeV m_γγ window at 500 fb⁻¹ (frozen estimate incl. effcorr and C; MC stat. from the frozen method):

| row | yield | MC stat | raw (window) | raw (105–165) | method |
|---|---|---|---|---|---|
| B_QCD_Zaajj_vbs | 0.07391 | 0.00586 | 159 | 1025 | L0 direct |
| B_EW_Zaajj_vbs_is1 | 0.10896 | 0.00708 | 237 | 1721 | L0 direct |
| B_EW_Zaajj_vbs_is2 | 0.11214 | 0.00698 | 258 | 1668 | L0 direct |
| B_EW_Zaajj_vbs_is3 | 0.04673 | 0.00296 | 249 | 1556 | L0 direct |
| G_QCD_Zajj_Zlla | 0.01975 | 0.00387 | 26 | 127 | L0 direct |
| G_EW_Zajj_Zlla | 0.01301 | 0.00103 | 161 | 947 | L0 direct |
| **existing Z+γγ+jj (sum)** | **0.34174** | 0.01191 | 903 | | |
| **G (sum)** | **0.03275** | 0.00401 | 187 | | |

Replacement model (human decision): 

| term | yield |
|---|---|
| existing / 1.128369 (on-shell A) | 0.30286 |
| residual R·A, R = (F−A−B)/A = 0.2497 ± 0.0362 | 0.07561 |
| G rows | 0.03275 |
| **new Z+γγ+jj total** | **0.41123** (×1.2033 vs existing) |

G / on-shell A with jets: total 0.108, QCD 0.302, EW 0.055 (0-jet B/A = 0.377 ± 0.012).

ZH single-bin Asimov (frozen `zeq1`, window, 500 fb⁻¹):

| | s | b | Z |
|---|---|---|---|
| nominal (frozen) | 0.08788 | 0.46871 | 0.1246 |
| with E3 (replacement) | 0.08788 | 0.53820 | 0.1167 (-6.3 %, **>5 %**) |
| information only: G on top, no replacement (double counts, not used) | 0.08788 | 0.50146 | 0.1207 |

Reading the cutflow:
- The early-step ratios compare samples generated with different biases. B_EW was generated with mmjj > 400 and B_QCD is the VBS-biased sample; G has no generator mjj cut. So only the ratios after the mjj / Δη_jj step are physically comparable.
- The decay photon is soft and close to a lepton, and m_ℓℓ is pulled below m_Z (m_ℓℓγ ≈ m_Z). The Z-window, m_ℓℓγγ and photon-pT cuts therefore remove most G events.
- With jets and the final cuts, G is 0.108 of the on-shell A rows. The 0-jet value is 0.377. QCD keeps 0.30, EW only 0.055. A likely reason (interpretation, not tested here): in the EW B rows many photons are radiated from the t-channel W/Z system, which gives harder photons than the radiative Z decay.

**Overlap check with the Zγ + fake rows (F_*_Zajj keep npr ≤ 1)** (`scripts/e3_zh/e3_npr_split.py` → `work/e3_zh/npr_split.json`):
- Selected G events in the window have npr = 2 in 25/26 (QCD) and 156/161 (EW) of raw events. The npr ≤ 1 part, which could also be counted in the F rows as a shower photon + "fake", is 1 + 4 raw events, ≈ 0.0011 expected events (1 × 0.00076 + 4 × 0.00008), 0.2 % of the E3 background. Negligible, and not subtracted.
- The B rows have 0–1 npr ≤ 1 events in the window.

**4.3 Asimov.** With E3 the single-bin Z falls from 0.1246 to 0.1167 (−6.3 %, more than 5 %); the numbers are in the Asimov table above.

## Step 5 — fits on a copy of the v14 model (DONE 2026-12-25)
Code: `scripts/e3_zh/e3_fits.py`. It uses the frozen `vh_build`, `stat_lib`, `e1/coup_run_v13` and `e1/vh_coup_v13`, and the frozen E2 in-memory patch `e2/e2_fits.py`, all unchanged. Condor wrapper `job_fit_e3.sh`, submit files from `make_fit_sub_e3.py`, tables from `e3_final.py` → `reports/e3_zh/e3_zh.json`. Asimov only, no toys; frozen smoothing and binning; definition a, common μ, μ ∈ [0, 100].

**5.1 Reproduction (500 fb⁻¹): PASS**
- ZH: Z0 = 0.130601, mu95 = [19.353, 32.271, 56.149] (interactive, `fits/mgg_500_zh_nominal.json`). This equals the stored v14 value and `paper_numbers` res.ZH.a.500.Z0 = 0.13060.
  - **Note:** the prompt's target "0.1316" matches no stored v14 number. I read it as a typo for 0.1306.
- VH: Z0 = 0.474492, mu95 = [3.8662, 5.9954, 9.6464] (cluster 1065408, `fits/mgg_500_both_nominal14_b{1,2,3}.json`). This equals `work/e1/model14/vh_z0mu_500_a_both_v14.json` (0.474492; 3.8662 / 5.9954 / 9.6464).
- **First VH attempt invalid** (cluster 1065234, `fits/mgg_500_both_nominal_b*.json`, kept but not used). It gave Z0 0.4633 / mu95 6.093. My `mgg` mode did not set the v14 environment (STAT_V14, STAT_TABLE = table_v14, STAT_YIELDS = yields_v14), so stat_lib loaded its default WH table. This was a bug in the new E3 script, not a v14 non-reproduction.
  - Fix: set the environment at module level, as e2_fits.py does. Before rerunning, the fixed build was checked bin-sum by bin-sum against the stored `vh_ws_v4/VH_workspace.json`: SR 15.295869 and ZH 2.490303, identical. The rerun used the model label `nominal14` so that nothing was overwritten.
- Coupling fit nominal at 500, kZ-sign, frozen code: ZH 0.28944, VH 3.77719, WH 3.76677. Equal to `couplings_vh_kzneg_v14.json` (0.28944 / 3.77719 / 3.76677). At 1000 and 3000 the VH values are 5.2972 and 8.8792, equal to the E2_fits.md reruns.

**5.2 E3 rows** (copy `work/e3_zh/fits/vh_ws_e3/zh_channel_inputs.json`, ZH channel only, defs a and b; written by `e3_fits.py zhws`):
- The four existing `zaajj_*` rows are divided by 1.128369 and their `zh_offshell` nuisance is removed: it is not corrected, because the factor is replaced.
- `resid_zaajj_*` = 0.2497 × each on-shell row. Each keeps all nuisances of its parent row and adds `e3_resid` (×2 / ×0.5, the frozen ggZH ±100 % convention).
  - Its MC stat is R × the parent's, entered as an independent staterror contribution. This is a slight underestimate of a correlated error, at most 0.25 × the parent's MC stat. Negligible next to the ±100 % normalisation.
- `e3g_qcd` and `e3g_ew` are non-resonant continuum templates (frozen exponential method, `template_method` as the existing rows).
  - Nuisances as the existing rows: scale_prompt_qcd / scale_prompt_ew, lumi, pheff, lepeff, zh_int_zaa (EW), plus their own zh_norm 10 %.
  - Their own MC-stat staterror is renamed to `mcstat_e3` after the build.
  - zh_offshell and zh_genmjj are not applied: the G rows have no off-shell factor and no generator mjj twin.
- Window background (def a): 0.46871 → 0.53820, consistent with Step 4.

**5.3 Results** (nominal at 1000/3000 fb⁻¹ = stored v14 files `work/e1/model14/vh_z0mu_<L>_a_<zh|both>_v14.json`, as the prompt asks; shifts > 5 % are marked)

**m_γγ fits** (Z0 = expected Asimov significance; mu95 = median expected 95 % CL upper limit on μ, ±1σ band in brackets for the nominal):

| L (fb⁻¹) | channel | Z0 nominal | Z0 with E3 | Z0 with E2+E3 | mu95 nominal | mu95 with E3 | mu95 with E2+E3 |
|---|---|---|---|---|---|---|---|
| 500 | ZH | 0.1306 | 0.1226 (-6.1 % **>5 %**) | 0.1226 (-6.1 % **>5 %**) (= E3) | 32.27 [19.4, 56.1] | 33.26 (+3.1 %) | 33.26 (+3.1 %) (= E3) |
| 500 | VH | 0.4745 | 0.4724 (-0.4 %) | 0.4588 (-3.3 %) | 5.995 [3.87, 9.65] | 6.024 (+0.5 %) | 6.15 (+2.6 %) |
| 1000 | ZH | 0.1836 | 0.1721 (-6.2 % **>5 %**) | 0.1721 (-6.2 % **>5 %**) (= E3) | 19.1 [11.8, 32.2] | 19.84 (+3.9 %) | 19.84 (+3.9 %) (= E3) |
| 1000 | VH | 0.6611 | 0.6581 (-0.5 %) | 0.6392 (-3.3 %) | 3.863 [2.55, 6.04] | 3.882 (+0.5 %) | 3.973 (+2.9 %) |
| 3000 | ZH | 0.3113 | 0.2912 (-6.5 % **>5 %**) | 0.2912 (-6.5 % **>5 %**) (= E3) | 8.993 [5.83, 14.4] | 9.443 (+5.0 % **>5 %**) | 9.443 (+5.0 % **>5 %**) (= E3) |
| 3000 | VH | 1.107 | 1.102 (-0.5 %) | 1.071 (-3.2 %) | 2.051 [1.39, 3.11] | 2.062 (+0.5 %) | 2.115 (+3.1 %) |

**Coupling fit Z(λ_WZ = −1)** (kZ-sign convention; QCD lost-lepton event counted once, reports/lamfix/; last column = nominal with the frozen code):

| L (fb⁻¹) | channel | nominal | with E3 | with E2+E3 | nominal (frozen code) |
|---|---|---|---|---|---|
| 500 | ZH | 0.2894 | 0.2768 (-4.4 %) | 0.2768 (-4.4 %) | 0.2894 |
| 500 | VH | 3.777 | 3.776 (-0.0 %) | 3.765 (-0.3 %) | 3.777 |
| 1000 | ZH | 0.4085 | 0.3904 (-4.4 %) | 0.3904 (-4.4 %) | 0.4085 |
| 1000 | VH | 5.297 | 5.296 (-0.0 %) | 5.28 (-0.3 %) | 5.297 |
| 3000 | ZH | 0.7025 | 0.67 (-4.6 %) | 0.67 (-4.6 %) | 0.7025 |
| 3000 | VH | 8.88 | 8.878 (-0.0 %) | 8.85 (-0.3 %) | 8.879 |

Notes:
- **ZH "with E2+E3" equals "with E3"**: E2 changes only the WH channel. The E2+E3 VH fits use the frozen E2 in-memory patch together with the E3 ZH copy.
- **Coupling fits.** The main columns use the lamfix code (QCD lost-lepton event counted once). The frozen-code nominal is in the last column. The frozen-code E3 values are in `e3_zh.json`: ZH identical; VH 3.7763 / 3.7650 at 500.
- **Jobs.** m_γγ fits on HTCondor, 30 fit jobs of the 40 budget:
  - repro: 3 (invalid, see 5.1) + repro2: 3;
  - ZH E3 unsplit: 3 failed + 3 resubmitted;
  - VH E3 and E2+E3, one mu95 band per job: 18.
  - Fit job wall times: VH E3 2.2–2.7 h, VH E2+E3 3.3–4.1 h, ZH E3 about 25 min. All exit 0.

## Deviations and procedural notes
- Prompt target ZH Z0 "0.1316" read as a typo for the stored 0.1306, which was reproduced exactly.
- Step 1 closure failed the pre-declared 10 % (15.3 %). As the prompt requires, the analysis continued, with the difference carried as an extra ±100 % residual row.
- First VH reproduction (cluster 1065234) invalid because of a bug in my script (missing v14 environment). Fixed, checked against the stored workspace and rerun (1065408): PASS.
- ZH E3 fit cluster 1065510 failed at file staging (exit 12). An inline comment I added to `job_fit_e3.sh` commented out the X/B/W definitions. Fixed; resubmitted as 1065719, exit 0. The failure logs are kept as `work/e3_zh/condor/fit_*_zh_e3_b0_try1.{out,err}`.
- One interactive ZH E3 fit was stopped at 10 min (limit). It ran multithreaded (76 CPU-min) because the BLAS thread variables were not set. That breaks the single-threaded rule; no result was used from it. All later interactive work (coupling fits, about 12 s per luminosity) ran with OMP/OPENBLAS/MKL_NUM_THREADS = 1.
- Production job 2910228 has 1995 events (MG5 gridpack shortfall). It is kept; normalisation is unaffected.
- G cards differ from the frozen B cards in cut_decays, drjl and dral (Step 2); these changes are needed for a finite Z → ℓℓγ cross-section.
- Waiters: at most one waiter was active at any time; each was restarted to cover the current clusters. 600 s polling, 8 h timeout, never reached.

## Reproduce
```
scripts/envrun.sh python3 -P scripts/e3_zh/closure_lhe.py ...; closure_summary.py          # Step 1 (closure LHE from cluster 1065232)
condor_submit work/e3_zh/condor/e3_{gp,test,prod}.sub; check_test_e3.py; check_prod_e3.py # Steps 2-3
scripts/envrun.sh bash scripts/e3_zh/ntuple_e3.sh <sample>                                # ntuples
e3_yields.py work/e3_zh/yields_new.json --g ...; e3_npr_split.py; e3_summary.py; e3_tables.py step4   # Step 4
e3_fits.py zhws work/e3_zh/yields_new.json work/e3_zh/closure_summary.json; condor_submit work/e3_zh/condor/e3_fit_{repro2,zh2,prod}.sub
e3_fits.py lam {500,1000,3000}; e3_final.py                                                # Step 5
```
