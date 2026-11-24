# E1 P2b: diagnosis of the calibration factor c (E1-D13) and verifier fixes F1-F13

Date UTC: 2026-11-21 13:23. Status: **DONE; c NOT FULLY UNDERSTOOD** (see sec. 7). New files only: work/e1/p2diag/, work/e1/p2/{calib2_*,refit_v2,wh_rows_v2,zh_rows_v2}.json, rates_v2, skim2_*; refit.json and the P2 report are unchanged.

## 1. Verifier fixes folded in (version 2)
- F1/F2 chunks and E1-D10 definition: work/e1/p2diag/chunk_audit.json; STATUS.md; E1_P1_artefact_study_v2.md. Normalisation = sum of n_lhe of the delivered chunk files (cms_calib.py, sigma_check.py use the job-json n_lhe).
- F3 skim_job.sh / skim_job_v2.sh exit non-zero on any copy/skim/stage failure (v2 jobs: all 30 'done nfail=0').
- F4 tt gamma yields: the independent reproduction used k = 1; k(tta1l13) = WF*WHAD = 0.970555 and k(tta2l13) = WF^2 = 0.92175 (wh-prod-v1 SAMPLES.csv conventions, BR factors applied once): ratios 0.951/0.923 and 0.129/0.119 equal 1/k. Closed.
- F5 negative weights exist (work/e1/p2diag/negative_weights.json: <= 0.02 % of selected rows); the statement 'weights positive' of E1_P2 sec. 1 is withdrawn.
- F6 exact central Clopper-Pearson (68.2689 % and 95 %) in rates_v2, p1_summary_v2 (p1_final_v2.json); changes <= 0.1 % of the interval.
- F7 group c is now the POOLED solve N_g = c Y1_g + c^2 Y2_g (cms_refit_v2.py); the verifier's inverse-variance averages are kept only as 'pooled_vs_mean_check'. The Z group is merged to 3 bins (0-40, 40-80, 80+ GeV): the last CMS bin holds about 1 event.
- F8 rate-table ratios (exact, jet-pT x |eta| bins, nominal rates): table A / table B = 0.99-1.96; table Z / table B = 1.09-2.56 (E1_P2 sec. 2 text '1.2-1.8' and '1.7-3' is superseded).
- F9 CMS lepton categories (cms_skim_v2.py): W = exactly one electron (muon) above 35 (30) GeV, no additional different-flavour lepton, no OSSF pair; Z = OSSF pair with leading lepton above 35/30, second above 15, mll>55, additional leptons do NOT veto (the paper excludes extra leptons only from the W sample, Sec. 4 printed p. 5); electrons in the barrel-endcap gap are not selected and therefore not counted as extra leptons (as in CMS).
- F10 GenJet -> reco jet pT mismatch: rate looked up at pT_reco/r with r ~ N(1, 0.15), and scale 1.05 / 0.95: yield changes 1.009 / 1.026 / 0.972 (W channels) -> 2.8 % added to the extrapolation uncertainty (the converted jet is removed from the Jet collection, a rate vs reco jet pT cannot be measured).
- F12 P1 counts and F13 E1_plan: E1_P1_artefact_study_v2.md, E1_plan.md sec. 5. F11 (thin-ROOT veto re-derivation) is left to the verifier; the veto numbers come from the in-job tracer (e1_trace.py) on all events.

## 2. Refit v2 (pooled; table B for WH, table Z for ZH)

| group, table | c_flat | c_y | c_b | extrap. rel | v1 c_flat / c_y |
|---|---|---|---|---|---|
| W, B | 38.5 +- 5.6 | 60.3 +- 11.8 | 60.0+-8.4, 43.3+-6.2, 22.8+-3.6, 10.9+-2.0 (0-40,40-80,80-180,180+) | 30 % (chan 1, qCut 15, pairing 26, jet-pT 2.8) | 38.6 / 60.4 |
| Z, Z | 16.1 +- 3.4 | 21.1 +- 5.6 | 25.6+-5.6, 14.4+-3.2, 8.2+-2.0 (0-40,40-80,80+) | 19 % (chan 4, qCut 15, pairing 11, jet-pT 2.8) | 16.3 / 21.6 |
| W, A | 24.4 +- 3.6 | 38.3 +- 7.6 | 35.2+-5.0, 25.8+-3.8, 15.3+-2.4, 9.3+-1.7 (0-40,40-80,80-180,180+) | 30 % (chan 2, qCut 15, pairing 26, jet-pT 2.8) | 24.5 / 38.4 |
| Z, A | 19.7 +- 4.2 | 26.0 +- 6.8 | 30.6+-6.7, 17.6+-3.9, 10.3+-2.5 (0-40,40-80,80+) | 19 % (chan 4, qCut 15, pairing 11, jet-pT 2.8) | 20.0 / 26.6 |

WH VBS fake rows (events at 500 fb^-1; nominal / low / high; one-fake, two-fake in the nominal): v1 -> v2: nominal 81.96 -> 81.43 (one 42.49 -> 42.30, two 39.47 -> 39.13), low 44.87 -> 45.80, high 164.52 -> 161.67; direct genuine 0.513, incl. artefacts 5.281 (unchanged); c = 1 (05a): 1.415.
ZH fake rows (500 fb^-1): v1 -> v2 nominal 0.0976 -> 0.1038, low 0.0597 -> 0.0734, high 0.2515 -> 0.2368; kappa 0.956: 0.0081; direct frozen 0.0590.

## 3. (a) Prompt closure: V gamma gamma at 13 TeV against the CMS expected signal (Table 2, printed p. 9)
LO MG5 p p > l nu a a / l l a a (QED=4, no ME jets; generator cuts pT(a)>15, dR(aa), dR(al)>0.4, pT(l)>25 (W) / 12 (Z), mll>40; Wgg13 sigma 0.0147 pb, Zllgg13 0.0258 pb), same Delphes chain and cms_skim_v2 selection (two leading prompt photons), 137 fb^-1, N_LHE = 50000 / 50000.  The CMS signal is NLO, includes tau feed-down and data/MC scale factors.

| channel | ours (MC stat) | CMS expected signal | ours/CMS | K_eff = CMS/ours |
|---|---|---|---|---|
| enugg | 83.7 +- 1.8 | 248 (+- 6 +- 17) | 0.34 | 2.96 +- 0.22 |
| munugg | 142.8 +- 2.4 | 500 (+- 8 +- 33) | 0.29 | 3.50 +- 0.24 |
| eegg | 35.5 +- 1.6 | 68 (+- 2 +- 5) | 0.52 | 1.91 +- 0.17 |
| mumugg | 88.5 +- 2.5 | 157 (+- 3 +- 11) | 0.56 | 1.77 +- 0.14 |

Result: closure is NOT 1: the prompt prediction is 1.8-3.5 times below CMS (W channels 3.0-3.5, Z channels 1.8-1.9); pooled K_W = 3.30, K_Z = 1.81. Expected contributors: NLO QCD K-factor of V gamma gamma (known to be large, about 2) and data/MC efficiency scale factors and lepton/photon efficiencies; the e/mu difference in the W channels (3.0 vs 3.5) and the W/Z difference remain unexplained and indicate a selection/efficiency effect beyond a pure K. The same LO/efficiency deficit applies to the fake-photon yields only to the extent that those are V gamma(+jets) processes with a similar K (about 1.3-1.5 for V gamma + jets at NLO).

## 4. (b) Coverage of the fake-factor model
Rate numerator = reco photon pT>20 within dR<0.2 of a GenJet with pT>25 (rate_genuine.py), x histogram conditional on pT(gamma)>20; the skim additionally required x*pT_jet>20 for each individual jet (a double penalty near the 25 GeV edge) and used jets above 25 GeV only. Variants on the first 20 files of Wa13 and Zlla13 (table B): V1 drop the redundant q>20 check; V2 jets above 20 GeV (rate of the 25-35 bin extrapolated to 20-25); V3 both. Ratio to nominal (V1 / V2 / V3): Wa13 e nu: 1.009 / 1.042 / 1.070; Wa13 mu nu: 1.005 / 1.042 / 1.073; Zlla13 ee: 1.002 / 1.033 / 1.100; Zlla13 mumu: 1.010 / 1.069 / 1.118. Coverage corrections +1 to +13 % (used as S1 in sec. 6; W 1.072, Z 1.113); they cannot explain a factor 35-50. The x = pT(gamma)/pT(jet) convention is consistent: rate and x histogram are both conditional on pT(gamma)>20.

## 5. (c) Photon ID and isolation: CMS definition vs the Delphes objects
CMS (Sec. 4, printed p. 4): photons pT>20, medium ID (shower shape, H/E, ~80 % efficiency) and isolation Ichg+Ineu+Ipho in dR=0.3 with pile-up subtraction (jet-area), all in the object definition. The misidentified-jet background (Sec. 5, printed p. 5-6) is estimated from photon candidates that pass the ID but NOT the isolation requirement ('loose' category) in data, scaled with the isolation probability f of jets (f = N_T/(N_T+N_L)); i.e. the CMS category is built from the number of ID-passing photon-like clusters in jets, including non-isolated ones, and pile-up and underlying-event clusters. Delphes: the Photon collection is built from energy-flow ECal towers after PhotonIsolation (PTRatioMax 0.12 in dR 0.5); non-isolated candidates are not stored, there is no shower-shape ID, no pile-up, and the isolation cone is larger (0.5 vs 0.3), so the isolated in-jet photon rate is a different (smaller) quantity.
Quantification (truth_rate.py, 12 Wjj13 files, jets pT>25, no prompt lepton): probability that a GenJet contains a non-prompt status-1 photon with pT>20 within dR<0.2 (no isolation, no ID): barrel 0.064 %, 0.514 %, 2.728 %, 8.177 %, 16.800 %, 39.938 % (jet pT 25-35 ... 150-1000); fraction of those with a reco isolated Photon: 0.071, 0.019, 0.009, 0.002, 0.000, 0.000. The Delphes isolation therefore removes 93-99.9 % of the in-jet photons.
Required fraction f_req = c_flat * r_Delphes / P_truth (the fraction of truth in-jet photons that must survive to give the CMS yield, table B, W group c_flat 38.5): barrel 2.28, 0.34, 0.08, 0.03, 0.02, 0.01. Values above 1 for the lowest jet-pT bins mean that even 100 % efficiency for hadron-decay photons inside the jet cone cannot reproduce the implied rate: at low jet pT the CMS misidentified-jet photons cannot be in-cone pi0/eta photons of the same GenJet (pile-up/UE clusters, jet mismeasurement, other objects).

## 6. (d) Missing processes (E1-D7) and corrected c

| process | bound W channels | bound Z channels | rule |
|---|---|---|---|
| t_gamma | 0.820 | 0.000 | 2*sigma(tW gamma 1l, 0.0786 pb)/sigma_eff(tta1l13) x Y(tta1l13) x 2 (fewer jets than tt gamma: factor 2 would be < 1, kept 1 -> use x1 conservative) |
| VV_gamma | 0.046 | 0.002 | sum sigma(VV gamma)/sigma_eff(Wa13) x Y(Wa13); Z: (WZ+ZZ gamma)/sigma_eff(Zlla13) x Y(Zlla13) |
| tt_jets_two_fake | 0.105 | 0.007 | 0.2 (05a PRE ratio T_ttjj_1l/F_Wjjjj, two-fake FF yield) x Y2 (Wjj13) |
| gamma_jets_nonprompt_lepton | 27.400 | 0.000 | L*sigma(gamma+jets, pT>25, <=1e5 pb assumed upper) * [f_l 4e-5 (05a nominal e+mu) * heavy-flavour x2 * 0.5 jets pT>30] * [r_photon 5e-5 per jet * 1 jet]; assumption-based |
| total | 28.37 | 0.009 | vs FF yield (all generated samples) W 39.1, Z 3.32 events |

The gamma+jets row is an assumption-based order-of-magnitude estimate (no MC, no citation for sigma) and the largest term; the other processes are below 1 event.

c after corrections (pooled flat per-photon c; S0 raw refit v2; S1 coverage; S2 closure factor K applied to the fake yields as an upper-end correction; S3 plus missing-process bound):

| scenario | W group (table B) c | implied per-jet rate barrel 25-35 / 75-100 / 150+ [%] | Z group (table Z) c |
|---|---|---|---|
| S0 raw | 38.5 | 0.15 / 0.26 / 0.47 | 16.1 |
| S1 + coverage | 36.6 | 0.14 / 0.25 / 0.45 | 14.8 |
| S2 + coverage + closure K | 14.2 | 0.05 / 0.10 / 0.18 | 9.0 |
| S2b + coverage + sqrt(K) (deficit shared by the two photons of the signal) | 23.2 | 0.09 / 0.16 / 0.29 | 11.6 |
| S3 + coverage + K + missing-process bound | 12.4 | 0.05 / 0.08 / 0.15 | 9.0 |

## 7. Sanity ratio and conclusion
ATLAS EPJC 76 (2016) 666 (arXiv:1606.01813, Sec. 3): per-jet ID-only misID about 1e-3 (loose), 2e-4 (tight), before isolation. Implied per-jet rate c*r (table B, barrel jet pT 25-35 GeV) and its ratio to the ATLAS loose / tight rate: S0: 0.15 % (1.5 x loose, 7.3 x tight); S1: 0.14 % (1.4 x loose, 6.9 x tight); S2: 0.05 % (0.5 x loose, 2.7 x tight); S2b: 0.09 % (0.9 x loose, 4.4 x tight); S3: 0.05 % (0.5 x loose, 2.3 x tight).
Verdict: **c is only PARTLY understood**. The prompt-closure deficit K_W = 3.30 (K_Z = 1.81) is a large, directly measured part of the discrepancy (CMS signal is NLO and efficiency-corrected): if it transfers to the fake processes (S2) c falls from 38.5 to 14.2 and the implied rate to 0.05 % = 0.5 x the ATLAS loose-ID rate, which is physically plausible for a medium ID plus isolation; if only sqrt(K) transfers (S2b) c = 23.2 (0.9 x loose). Whether K transfers is NOT established (V gamma + jets at NLO has K of about 1.3-1.5 and the fakes have one prompt photon, the signal two), so the factor is not removed from the nominal. Remaining after all corrections: c = 12.4 (W) / 9.0 (Z). Not quantified: pile-up and underlying-event photon clusters, the medium-ID non-isolated category, NLO K of the fake processes, CMS photon efficiency scale factors. The lowest-jet-pT in-cone argument of sec. 5 (f_req > 1 for c = 38.5) is relieved only for the S2 scenario.
Conservative default (E1-D13): c is applied as in E1-D12 (refit v2, nominal binned, high = max over variants), with the mismatch stated, and the c = 1 and direct-count results shown alongside: WH VBS fake rows c = 1 (05a) 1.415, direct genuine 0.513, direct incl. artefacts 5.281, c-nominal 81.4 (low 45.8, high 161.7); ZH fake rows kappa 0.956 0.0081, direct frozen 0.0590, c-nominal 0.1038 (low 0.0734, high 0.2368).

## 8. E1-D14: factorised normalisation N_CMS = K (c_r Y1 + c_r^2 Y2) (ruling after sec. 7)

Literal c^2 on the two-fake row double-counts the normalisation deficit K (E1-D12 sec. 2/5 of E1_P2). Factorised model: K = prompt-closure factor of the channel group (sec. 3: K_W = 3.30, K_Z = 1.81); relative uncertainty of K = e/mu spread (W 8.3 %, Z 3.8 %) (+) K_W-K_Z difference (29.1 %) (+) CMS signal stat+syst (W 6.8 %, Z 7.3 %) (+) our MC stat (1-2 %) = W 31 %, Z 30 %. c_r (per-photon rate correction) is fitted per group with N_CMS/K = c_r Y1 + c_r^2 Y2, pooled, pT(gg)-binned (Z group merged bin 80+), toys with a log-normal K nuisance common to the bins (cms_refit_v3.py, refit_v3.json). NOT subtracted from N_CMS: the assumption-based gamma+jets non-prompt-lepton term (sec. 6: about 27 events in the W channels, no MC/citation): subtracting it would lower N_CMS by about 1 % of the W-channel total and is not justified by a measurement.

| group, table | K | c_r flat | c_r y-level | c_r binned | extrap. rel | (E1-D12 v2 literal c_flat) |
|---|---|---|---|---|---|---|
| W, B | 3.30 +- 31 % | 15.1 +- 4.8 | 18.3 +- 7.3 | 24.4+-7.5, 17.2+-5.4, 8.4+-2.9, 3.7+-1.4 | 30 % | 38.5 |
| Z, Z | 1.81 +- 30 % | 9.8 +- 3.5 | 11.7 +- 5.1 | 15.6+-5.6, 8.7+-3.2, 5.0+-1.9 | 19 % | 16.1 |
| W, A | 3.30 +- 31 % | 9.6 +- 3.1 | 11.6 +- 4.6 | 14.3+-4.4, 10.3+-3.3, 5.7+-1.9, 3.2+-1.2 | 30 % | 24.4 |
| Z, A | 1.81 +- 30 % | 12.0 +- 4.3 | 14.3 +- 6.2 | 18.6+-6.7, 10.7+-3.9, 6.2+-2.4 | 19 % | 19.7 |

VBS fake rows (events at 500 fb^-1; E1-D14 definition: NOMINAL = K x (c_r(pT(gg)) x one-fake + c_r^2 x two-fake); LOW = c_r(1-u) with K = 1; HIGH = max(E1-D12 literal high, K(1+dK) x {binned, flat, yield-level} at +1 sigma); c = 1 and direct counts alongside):

| region | row | c = 1 (05a) | NOMINAL | low | high | E1-D12 literal nominal / high | direct genuine | direct incl. artefacts |
|---|---|---|---|---|---|---|---|---|
| PRE | one-fake | 2.826 | 113.2 | 19.09 | 334.7 | 88.55 / 230.9 | 1.37 | 10.9 |
| PRE | two-fake | 0.06888 | 41.57 | 3.973 | 181 | 80.8 / 181 | 0 | 0 |
| PRE | total | 2.895 | 154.8 | 23.06 | 406 | 169.4 / 325.9 | 1.37 | 10.9 |
| VBS | one-fake | 1.381 | 53.97 | 9.092 | 163.5 | 42.3 / 112.8 | 0.513 | 5.28 |
| VBS | two-fake | 0.03458 | 20.09 | 1.918 | 90.89 | 39.13 / 90.89 | 0 | 0 |
| VBS | total | 1.415 | 74.06 | 11.01 | 200.2 | 81.43 / 161.7 | 0.513 | 5.28 |
| PEAK | one-fake | 0.185 | 7.511 | 1.267 | 21.91 | 5.868 / 15.12 | 0 | 0.683 |
| PEAK | two-fake | 0.004677 | 2.832 | 0.2707 | 12.29 | 5.503 / 12.29 | 0 | 0 |
| PEAK | total | 0.1897 | 10.34 | 1.538 | 26.92 | 11.37 / 21.78 | 0 | 0.683 |

ZH fake rows (500 fb^-1, one-fake only, ZH SR proxy as in sec. 5b): kappa 0.956: 0.0081; **E1-D14 nominal 0.1140**; low 0.0367; high 0.3442 (E1-D12 literal: nominal 0.1038, high 0.2368); direct count (frozen) 0.0590.
WH VBS total: 05a 1.415 -> nominal 74.1 (one 54.0, two 20.1), low 11.0, high 200.2; signal 1.02. The model rebuild waits for the verifier of P2b.

## 9. E1-D15: HIGH = one variant (supersedes the component-wise maximum of sec. 8)
HIGH is the single variant with the largest total among {E1-D12 literal per-photon c +1 sigma (binned, flat, yield-level), K(1+sigma_K) x c_r +1 sigma (binned, flat, yield-level)}, evaluated per region; its one-fake and two-fake components are those of that same variant (wh_rows_v3b.json, zh_rows_v3b.json; v3 files kept). K uncertainty: the CMS signal systematics are added linearly over the e and mu channels of a group, statistics in quadrature; d_WZ = |K_W-K_Z|/(K_W+K_Z) = 29.1 % is applied in full to both groups.

| region | HIGH variant | one-fake | two-fake | total | (v3 component-wise: one / two / total) |
|---|---|---|---|---|---|
| PRE | hi_flat | 265.5 | 140.5 | 406 | 334.7 / 181 / 406 |
| VBS | hi_flat | 129.7 | 70.54 | 200.2 | 163.5 / 90.89 / 200.2 |
| PEAK | hi_flat | 17.38 | 9.54 | 26.92 | 21.91 / 12.29 / 26.92 |

ZH fake rows HIGH (500 fb^-1): variant hi_y, 0.3442 (v3 0.3442); nominal 0.1140, low 0.0367 unchanged.
