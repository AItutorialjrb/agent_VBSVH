# E1 P2: CMS-SMP-19-013 calibration of the misidentified-jet photon model

Date UTC: 2026-11-21 12:41. Status: **PASS (analysis done, verification pending)**; finding: the Delphes fake-factor prediction is 26-51 times below the CMS misidentified-jet yield (see sec. 4 and DECISIONS).
Inputs: p2/production/e1/{Wa13,Zlla13,tta1l13,tta2l13,Wjj13,Zjj13,Wjj13rate} (13 TeV, MG5 3.6.3 + Pythia 8.317 CP5 + Delphes slim_v1, seeds 2.7M+1000*idx+J), plan in reports/E1_plan.md. Code: scripts/e1/{cms_skim,cms_calib,cms_final,rate_table13,rate_table_zh,sigma_check,skim_job.sh}. Outputs: work/e1/p2/*.json. Condor clusters: ledger work/e1/ledger.csv (929183 gridpacks, 929186/929190-929192/929195 tests, 929189/929197/929196 production, 929198 failed skim, 929200 skim).
Paper: CMS, JHEP 10 (2021) 174, arXiv:2105.12780 (Sec. 3 printed p. 2-3; Sec. 4 'Event selection' printed p. 4-5; Sec. 5 background estimation printed p. 5-6; Table 1 and Table 2 printed p. 9; Fig. 2 printed p. 7). HEPData ins1865855 (recid 113759, DOI 10.17182/hepdata.113759.v1; Figure 2 tables give the per-bin 'Misid. jets' histograms whose sums reproduce Table 2; the paper's Table 2 is not a HEPData table; x values are bin centres of edges 0/40/80/180/300 GeV).

## 1. Normalisation (F3, F4)
Only sum(w)/N_LHE of the delivered files is used (never the LHE-init sigma). Matched (MLM) samples: sigma_eff = sum w / N_LHE equals gridpack sigma times the delivered fraction.

| sample | files | N_LHE | N_Delphes | sum(w)/N_LHE [pb] | LHE-init mean (info only) [pb] | delivered fraction |
|---|---|---|---|---|---|---|
| Wa13 | 399 | 1994941 | 765094 | 21.27 | 24.47 | 0.384 |
| Wjj13 | 300 | 1500000 | 1500000 | 1760 | 992.4 | 1.000 |
| Zjj13 | 120 | 600000 | 600000 | 197.1 | 197.1 | 1.000 |
| Zlla13 | 239 | 1195000 | 526343 | 13.18 | 8.082 | 0.440 |
| tta1l13 | 60 | 300000 | 300000 | 0.4627 | 0.2311 | 1.000 |
| tta2l13 | 20 | 100000 | 100000 | 0.07715 | 0.07714 | 1.000 |

Gridpack sigma (pb, status files): Wa13 55.66, Zlla13 30.05, Wjj13 1762, Zjj13 196.3, tta2l13 0.07718. Matched ratios: Wa13 0.382 vs delivered 0.384; Zlla13 0.439 vs 0.440 (consistent). Weights are positive for these LO samples.

## 2. Selection and models
CMS selection (cms_skim.py docstring): leptons pT>15 (W: single e>35/mu>30 and no other lepton; Z: OSSF pair, leading >35/30, second >15, mll>55), >=2 photons pT>20 (|eta|<1.44 or 1.57-2.5), dR>0.4 to each other and to leptons, |m(e,g)-mZ|<5 and |m(e,g,g)-mZ|<5 removed, no jet/MET/mgg cut. Overlap removal as CMS Sec. 3: one-fake rows n_prompt_photons==1, two-fake n_prompt_photons==0.
Models: NOMINAL = H1 fake factor (genuine in-jet photons, artefact-free; the CMS estimate is data-driven and has no Delphes artefacts, so this is the one compared with CMS); VARIANT = direct Delphes count of genuine in-jet photons, and direct count including artefacts. Rate tables (percent per jet, barrel | endcap, jet pT 25-35,35-50,50-75,75-100,100-150,150-1000): 

- A = 13 TeV W+2j (this study; 6.0M events, 970 genuine photons): barrel 0.0068, 0.0090, 0.0090, 0.0111, 0.0113, 0.0122 | endcap 0.0051, 0.0077, 0.0093, 0.0146, 0.0145, 0.0188
- B = 05a 13.6 TeV W+4j (WH model): barrel 0.0038, 0.0046, 0.0058, 0.0067, 0.0074, 0.0123 | endcap 0.0033, 0.0046, 0.0057, 0.0079, 0.0097, 0.0161
- Z = ZH-erratum Z gamma+jets (ZH model): barrel 0.0079, 0.0117, 0.0126, 0.0142, 0.0144, 0.0176 | endcap 0.0044, 0.0089, 0.0119, 0.0111, 0.0132, 0.0175

Even/odd closure of table A (disjoint job halves): {'measure_even': {'chi2': 6.42323538123882, 'ndof': 12}, 'measure_odd': {'chi2': 7.730757301127216, 'ndof': 12}}. The 13 TeV W+2j rate is 1.2-1.8 times the 05a W+4j rate and the ZH table is 1.7-3 times the W+4j table: the genuine in-jet photon rate depends on the jet topology/flavour mix, so c is only valid for the rate table it was derived with (E1-D9).

## 3. Predicted misidentified-jet yields at 137 fb^-1 (events; MC stat = weighted-MC unc., rate stat = bin-by-bin Clopper-Pearson 68 %, uncorrelated)

| channel | CMS (stat, syst) | FF table A | FF table B | FF table Z | direct genuine | direct incl. artefacts |
|---|---|---|---|---|---|---|
| e nu gg | 918 (23, 180) | 23.38 +- 0.09 (MC) +- 0.84 (rate) | 14.99 +- 0.06 (MC) +- 0.24 (rate) | 28.90 +- 0.11 (MC) +- 0.76 (rate) | 5.3 +- 3.9 (raw 8) | 86.1 +- 17.3 (raw 52) |
| mu nu gg | 1441 (27, 280) | 38.22 +- 0.11 (MC) +- 1.32 (rate) | 24.15 +- 0.08 (MC) +- 0.39 (rate) | 47.05 +- 0.14 (MC) +- 1.29 (rate) | 48.2 +- 13.2 (raw 24) | 431.6 +- 163.6 (raw 123) |
| ee gg | 42 (4, 9) | 1.52 +- 0.02 (MC) +- 0.05 (rate) | 0.96 +- 0.01 (MC) +- 0.02 (rate) | 1.88 +- 0.03 (MC) +- 0.05 (rate) | 0.0 +- 0.0 (raw 0) | 17.3 +- 7.7 (raw 7) |
| mumu gg | 98 (5, 27) | 3.86 +- 0.03 (MC) +- 0.13 (rate) | 2.36 +- 0.02 (MC) +- 0.04 (rate) | 4.74 +- 0.04 (MC) +- 0.15 (rate) | 3.5 +- 3.4 (raw 2) | 31.1 +- 10.3 (raw 11) |

Per-sample breakdown (table B, nominal FF, events at 137 fb^-1, raw rows, N_eff):

| sample | N_gen | e nu gg | mu nu gg | ee gg | mumu gg |
|---|---|---|---|---|---|
| Wa13 | 1994941 | 11.117 (46760, 46711) | 18.646 (81985, 81947) | 0.000 (1, 1) | 0.000 (0, 0) |
| Wjj13 | 1500000 | 0.197 (369829, 369728) | 0.325 (650083, 649904) | 0.000 (3, 3) | 0.000 (1, 1) |
| Zjj13 | 600000 | 0.030 (217049, 217021) | 0.035 (260879, 260834) | 0.011 (70861, 70848) | 0.026 (179690, 179635) |
| Zlla13 | 1195000 | 2.604 (14535, 14534) | 3.463 (20438, 20433) | 0.927 (4695, 4695) | 2.283 (12498, 12489) |
| tta1l13 | 300000 | 0.923 (69047, 69021) | 1.490 (113527, 113425) | 0.000 (2, 2) | 0.000 (17, 17) |
| tta2l13 | 100000 | 0.119 (18719, 18719) | 0.190 (30348, 30296) | 0.020 (3244, 3244) | 0.051 (8131, 8131) |

Cutflow Wa13 (events, sum w pb): {"all": [765094, 42434345.109615326], "npr_condition (overlap removal)": [602001, 33388578.589580536], "1 or 2 selected leptons pT>15": [395227, 21920452.277004242], "jets available for conversion": [260657, 14456285.766021729]}. Two-fake samples (Wjj13, Zjj13) contribute 1-2 % of the yield; one-fake Wa13 and Zlla13 dominate; tta1l13/tta2l13 about 5 %.

E1-D1 check (MC stat and rate stat each <= 1/3 of the CMS total stat (+) syst of the channel): enugg: OK, munugg: OK, eegg: OK, mumugg: OK (table A; B and Z likewise in c_final.json). The direct-count variants do NOT meet it (raw 0-24 rows): they are variants only.

## 4. Yield-level calibration factor c_y = N_CMS / (Y1+Y2), earlier definition (E1-D9 pairing; the per-photon refit of sec. 5 is the nominal)

| table | c per channel (enu, munu, ee, mumu) | c combined | chi2/ndof (scale) | stat+syst | channel spread | kinematic spread | qCut 15/25 | pairing spread | **c +- total** |
|---|---|---|---|---|---|---|---|---|---|
| A | 39.3, 37.7, 27.6, 25.4 | 31.83 +- 3.61 | 2.7/3 (1.00) | 11.3 % | 23.3 % | 43.2 % | 14.5 % | 29.4 % | **31.8 +- 19.1** (60 %) |
| B | 61.2, 59.7, 43.8, 41.5 | 50.87 +- 5.70 | 2.4/3 (1.00) | 11.2 % | 20.4 % | 53.3 % | 14.5 % | 29.4 % | **50.9 +- 33.9** (67 %) |
| Z | 31.8, 30.6, 22.3, 20.7 | 25.86 +- 2.92 | 2.7/3 (1.00) | 11.3 % | 22.8 % | 45.9 % | 14.5 % | 29.4 % | **25.9 +- 16.0** (62 %) |

c_W / c_Z (table B): 60.4 / 42.8; (table Z): 31.2 / 21.6.
Components: CMS stat and syst per channel (rel. 2.5-10 % and 19.6-28 %), MC and rate statistics (< 2 %), channel spread (max |c_ch/c-1|), kinematic spread = CMS-yield-weighted rms over the four pT(gg) bins of c_bin/c_ch-1 (c falls with pT(gg): table B 108->13 in the e nu channel: the predicted pT(gg) spectrum is harder than the CMS misidentified-jet one), merging scale = max |Y(qCut 15 or 25)/Y(qCut 19)-1| + 1 sigma (per-LHE-event yields, table B: Wa13_q15 0.974+-0.031, Wa13_q25 0.942+-0.029, Zlla13_q15 1.018+-0.038, Zlla13_q25 0.890+-0.035), pairing spread = largest bin deviation of c_B,bin/c_A,bin from the inclusive ratio (all bins 29.4 %, bins with >= 5 % of the CMS yield 10.2 %; the larger is used).
Variants (NOT nominal): direct genuine count c = 30.4 (table-independent, raw rows 8/24/0/2: statistics-limited), direct incl. artefacts c = 3.39 +- 1.09 (chi2/ndof 6.5/3, scale 1.47); the artefact-included Delphes count is closer to CMS (3-11) but is not what a data-driven estimate contains.

## 5. E1-D12: per-photon refit N_CMS = c Y1 + c^2 Y2 (NOMINAL definition), VBS fake rows for WH and ZH

Definition (coordinator ruling E1-D12): one-fake rows x c, two-fake rows x c^2, c solved per channel (flat) and per CMS pT(gg) bin from N_CMS = c Y1 + c^2 Y2 (Y1 = Wa13+Zlla13+tta1l13+tta2l13, Y2 = Wjj13+Zjj13 FF yields); nominal = binned c applied per event by its pT(gg) (last-bin c above 300 GeV; Z-group last bin is CMS-statistics limited, c_b = 1.3 +- 1.7); variants: flat per-photon c, yield-level c_y = N/(Y1+Y2) on both rows. Low = nominal -1 sigma, high = max{binned, flat, yield-level} +1 sigma. Uncertainties: toys (CMS stat independent per bin/channel, CMS syst one common nuisance, MC stat, rate stat bin-by-bin) in quadrature with the extrapolation systematics (channel spread, qCut 15/25 and pairing spread (values: sec. 4); the pT dependence is carried by the binned nominal and by high = max over variants). Group: W = e nu + mu nu (WH, table B = 05a rate), Z = ee + mumu (ZH, table Z = ZH-erratum rate).

| table, group | c_flat | c_y = N/(Y1+Y2) | c_b (bins 0-40, 40-80, 80-180, 180+ GeV) | relative total unc. per bin | extrapolation part |
|---|---|---|---|---|---|
| B, W | 38.6 +- 3.9 | 60.4 +- 8.3 | 60.1, 43.6, 22.9, 10.9 | 34 %, 34 %, 35 %, 35 % | 33 % |
| Z, Z | 16.3 +- 2.4 | 21.6 +- 3.9 | 26.5, 15.2, 9.0, 1.3 | 36 %, 36 %, 38 %, 133 % | 33 % |
| A, ALL | 22.5 +- 2.0 | 31.8 +- 3.7 | 34.0, 22.5, 13.6, 6.0 | 37 %, 37 %, 37 %, 53 % | 36 % |
| B, ALL | 35.7 +- 3.0 | 50.8 +- 5.7 | 58.0, 37.8, 20.3, 7.0 | 36 %, 37 %, 36 %, 53 % | 35 % |
| Z, ALL | 18.4 +- 1.6 | 25.9 +- 2.9 | 28.4, 18.6, 11.0, 4.5 | 37 %, 37 %, 37 %, 53 % | 36 % |

Per channel (table B): enugg: Y1 14.76, Y2 0.227, c_flat 38.9 +- 5.7, c_y 61.2, share of c^2 Y2 in N_CMS 37 %; munugg: Y1 23.79, Y2 0.361, c_flat 38.3 +- 5.6, c_y 59.7, share of c^2 Y2 in N_CMS 37 %; eegg: Y1 0.95, Y2 0.011, c_flat 32.3 +- 6.0, c_y 43.8, share of c^2 Y2 in N_CMS 27 %; mumugg: Y1 2.33, Y2 0.026, c_flat 31.2 +- 7.1, c_y 41.5, share of c^2 Y2 in N_CMS 26 %. The c^2 two-fake term carries 25-38 % of the CMS yield in the refit (Y2/Y1 = 1-3 %), which is why c_flat is 35-40 % below the yield-level c_y.

### 5a. Sanity cross-check: implied per-jet rate c * r(pT) vs a cited jet-to-photon misidentification rate
Implied rate (percent per jet, table B, c_flat = 38.6): barrel 0.15, 0.18, 0.22, 0.26, 0.29, 0.48; endcap 0.13, 0.18, 0.22, 0.30, 0.37, 0.62 (jet pT 25-35 ... 150-1000 GeV). Table Z with c_Z = 16.3: barrel 0.13, 0.19, 0.21, 0.23, 0.24, 0.29.
Cited reference: ATLAS, Eur. Phys. J. C 76 (2016) 666, arXiv:1606.01813, Sec. 3 (photon identification; PDF p. 10): loose identification background rejection about 1000 and tight about 5000 at 85 % signal efficiency, rejection = (initial jets pT>40 GeV in the calorimeter acceptance)/(reconstructed background photon candidates passing the ID), i.e. per-jet ID-only misID of about 1e-3 (loose) and 2e-4 (tight), before any isolation requirement. No per-jet misidentification rate is given in CMS-SMP-19-013 (it quotes isolation probabilities e and f of the data-driven method only), and no CMS per-jet number for the medium ID was found. Result: the implied rate (0.13-0.6 % per jet) is 1.3-6 times the ATLAS loose-ID rate and 7-30 times the tight-ID rate, whereas CMS medium ID plus isolation should be at or below the loose-ID value: c therefore cannot be read as a pure per-jet rate correction; it also absorbs the LO normalisation, the Delphes photon/lepton efficiencies and the pT spectrum (c falls by a factor 5-8 from the lowest to the highest pT(gg) bin). The refit result is applied as instructed (conservative); this tension is the reason why the direct-count variant is quoted next to it.

### 5b. Resulting VBS fake rows (events at 500 fb^-1, Delphes level)

WH (05a rows with the 05a rate table, c from table B / W group; tau factor 1+r_tau as in 05a; c = 1 reproduces 05a exactly: VBS one-fake 1.3807 vs 1.3807, two-fake 0.03458 vs 0.03458):

| region | row | 05a (c=1) | NOMINAL (binned c) | low | high (max) | high: binned / flat / yield-level | direct genuine | direct incl. artefacts |
|---|---|---|---|---|---|---|---|---|
| PRE | one-fake | 2.826 | 88.94 | 58.31 | 231.4 | 119.6 / 146.5 / 231.4 | 1.37 | 10.9 |
| PRE | two-fake | 0.06888 | 81.51 | 35.14 | 185.1 | 147.1 / 185.1 / 5.641 | 0 | 0 |
| PRE | total | 2.895 | 170.5 | 93.46 | 331.6 | 266.7 / 331.6 / 237.1 | 1.37 | 10.9 |
| VBS | one-fake | 1.381 | 42.49 | 27.85 | 113.1 | 57.12 / 71.58 / 113.1 | 0.513 | 5.28 |
| VBS | two-fake | 0.03458 | 39.47 | 17.02 | 92.94 | 71.25 / 92.94 / 2.832 | 0 | 0 |
| VBS | total | 1.415 | 81.96 | 44.87 | 164.5 | 128.4 / 164.5 / 115.9 | 0.513 | 5.28 |
| PEAK | one-fake | 0.185 | 5.894 | 3.865 | 15.15 | 7.923 / 9.591 / 15.15 | 0 | 0.683 |
| PEAK | two-fake | 0.004677 | 5.551 | 2.393 | 12.57 | 10.02 / 12.57 / 0.383 | 0 | 0 |
| PEAK | total | 0.1897 | 11.45 | 6.258 | 22.16 | 17.94 / 22.16 / 15.53 | 0 | 0.683 |

(High total = max over the three variants of the total; the high one-fake/two-fake entries are the separate maxima.) Signal in the VBS region: 1.02 events (05a). MC stat of the VBS nominal total: 0.16.

ZH (frozen ZH fake rows F_QCD_Zajj + F_EW_Zajj, one-fake only; ZH SR of the optimum selection; c from the Z group with the ZH-erratum rate table, replacing kappa = 0.956; proxy method in apply_c_zh.py: ZH erratum nominal rescaled by the weighted mean of c(pT(gg))/0.956 over the fake-factor rows passing the ZH SR; mean pT(gg) of those rows QCD 119 GeV): old (kappa 0.956) 0.0081; **NOMINAL 0.0976**; low 0.0597; high 0.2515 (binned 0.1355 / flat 0.1883 / yield-level 0.2515); direct count (frozen, artefacts included) 0.0590. The ZH row has no two-fake part because the frozen ZH production has no Z+jets sample (stated, unestimated).

DECISION STATUS: the model rebuild is NOT started (coordinator: after the verifier). The size of the c-based rows relative to the 1.02-event WH signal (and the tension of sec. 5a) is flagged for the human: it drives the fake component from a negligible to the dominant background if c is applied as defined.

## 6. Checks
- Rate path (F5): Wjj13rate in-job rates non-zero, 970 genuine photons over 1.1e7 jets, closure chi2/ndof 6.4/12 and 7.7/12.
- sigma_eff vs gridpack sigma: sec. 1.
- N_eff of rows equals raw rows for the FF yields (weights ~ equal); direct rows are few.
- Merging: MLM xqcut 10 / qCut 19 not validated by a DJR plot (E1-D5); qCut 15/25 variation 2.6-11 % in the yield (in the uncertainty).
- HEPData Fig. 2 sums reproduce Table 2 (918.1, 1441.0, 42.3, 97.9).

## 7. Caveats
LO samples with no NLO K factor; Delphes object efficiencies instead of CMS scale factors; tt-class jets use the W-class rate (E1-D3); t gamma, VV gamma, tt+jets two-fake, gamma+jets not generated (E1-D7); tau-feed down ignored; the Z-veto and extra-lepton vetoes use the Delphes lepton objects; photon from lepton FSR in the tt gamma decay chain is not generated (chain syntax).

## 8. Next
Model block: rebuild WH/ZH fake rows with c_B / c_Z according to the decision on sec. 5; the L and F blocks follow.
