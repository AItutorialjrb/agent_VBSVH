# E1 P1: artefact study of isolated non-prompt reco photons (Particle-record truth)

Date UTC: 2026-11-21 13:05. Status: see end. Inputs: p2/production/e1/P1_* (trace json per job, thinned full ROOT of events with a non-prompt non-e->gamma photon), scripts/e1/e1_trace.py, p1_summary.py, make_report_p1.py; summary json work/e1/p1_final_v2.json.
Seeds 2 700 000 + 1000*idx + J (scripts/e1/seeds_e1.py). Same gridpacks and cards as wh-prod-v1 (F_Wjjjj, T_ttjj_1l, F_QCD_Wajjj_nomjj), Pythia 8.317 CP5, Delphes slim_v1 card, 13.6 TeV; the Particle record is used in-job (not stored for all events). The Photon collection is already isolated (PTRatioMax 0.12 in dR 0.5).
Sample = reco Photon pT>20, |eta|<2.5, not matched (dR<0.1) to a prompt-flag generator photon. Classes and definitions: docstring of e1_trace.py (prompt > e_gamma > artefact > genuine > other; fractions of the energy of the unique Photon.Particles entries; f_ref = E_ref/E_reco). Intervals: Clopper-Pearson 95 % in brackets, percent.

## Class fractions, all non-prompt photons (incl. e->gamma)

| sample | events | N non-prompt | genuine | pi0 | eta | other hadron | artefact | e_gamma | other |
|---|---|---|---|---|---|---|---|---|---|
| P1_Wjets | 995000 | 19943 | 1.1 [1.0, 1.3] | 1.0 [0.9, 1.2] | 0.1 [0.0, 0.1] | 0.0 [0.0, 0.0] | 4.7 [4.4, 5.0] | 94.2 [93.8, 94.5] | 0.0 [0.0, 0.0] |
| P1_ttjj | 1195000 | 21642 | 1.5 [1.3, 1.6] | 1.4 [1.2, 1.5] | 0.1 [0.1, 0.1] | 0.0 [0.0, 0.0] | 5.0 [4.7, 5.3] | 93.6 [93.2, 93.9] | 0.0 [0.0, 0.0] |
| P1_Wajjj | 986028 | 22346 | 1.4 [1.2, 1.5] | 1.3 [1.1, 1.4] | 0.1 [0.1, 0.2] | 0.0 [0.0, 0.0] | 4.4 [4.1, 4.7] | 94.2 [93.9, 94.5] | 0.0 [0.0, 0.0] |

## Lepton-free subset (no prompt lepton dR<0.2, not e_gamma): the 05a sample

| sample | N | genuine | pi0 | eta | other hadron | artefact | artefact photon_underfill | charged_hadron | neutral_hadron | mixed | no_refs | in-jet (dR<0.4) genuine | in-jet artefact |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1_Wjets | 1159 | 19.0 [16.8, 21.4] | 17.3 [15.2, 19.6] | 1.4 [0.8, 2.2] | 0.3 [0.1, 0.8] | 81.0 [78.6, 83.2] | 81.0 [78.6, 83.2] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 100.0 [98.3, 100.0] | 0.7 [0.3, 1.5] |
| P1_ttjj | 1392 | 22.8 [20.6, 25.1] | 21.1 [19.0, 23.4] | 1.4 [0.8, 2.1] | 0.3 [0.1, 0.7] | 77.2 [74.9, 79.4] | 77.2 [74.9, 79.4] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 100.0 [98.8, 100.0] | 1.1 [0.6, 1.9] |
| P1_Wajjj | 1289 | 23.8 [21.5, 26.2] | 21.9 [19.6, 24.2] | 1.9 [1.2, 2.8] | 0.1 [0.0, 0.4] | 76.2 [73.8, 78.5] | 76.2 [73.8, 78.5] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 0.0 [0.0, 0.3] | 100.0 [98.8, 100.0] | 0.4 [0.1, 1.0] |

## pT and |eta| dependence of the genuine fraction (lepton-free: all non-prompt non-e_gamma photons in the bin)

| sample | 20-25 | 25-35 | 35-50 | 50-100 | 100-1000 | barrel | endcap |
|---|---|---|---|---|---|---|---|
| P1_Wjets (genuine, incl. e_gamma in denominator) | 1.3 [0.8, 1.9] | 0.9 [0.6, 1.2] | 0.7 [0.5, 0.9] | 0.8 [0.6, 1.0] | 3.6 [2.8, 4.6] | 2.0 [1.7, 2.3] | 0.6 [0.5, 0.8] |
| P1_ttjj (genuine, incl. e_gamma in denominator) | 2.1 [1.5, 2.8] | 1.2 [0.9, 1.6] | 1.3 [1.0, 1.7] | 1.1 [0.9, 1.3] | 3.8 [2.9, 4.7] | 1.7 [1.5, 1.9] | 1.2 [1.0, 1.4] |
| P1_Wajjj (genuine, incl. e_gamma in denominator) | 1.1 [0.7, 1.7] | 1.1 [0.8, 1.5] | 1.1 [0.8, 1.4] | 0.9 [0.8, 1.2] | 3.6 [3.0, 4.3] | 2.0 [1.8, 2.3] | 0.8 [0.7, 1.0] |

## H1 veto (05a sec. 1: artefact if R = sum pT(gen photons within dR<0.2)/pT_reco < RCUT) against the Particle truth (lepton-free subset)

| RCUT | sample | genuine n | kept | keep rate % | artefact n | leaked | leak rate % |
|---|---|---|---|---|---|---|---|
| R>=0.3 | P1_Wjets | 220 | 220 | 100.0 [98.3, 100.0] | 939 | 0 | 0.0 [0.0, 0.4] |
| R>=0.3 | P1_ttjj | 317 | 316 | 99.7 [98.3, 100.0] | 1075 | 0 | 0.0 [0.0, 0.3] |
| R>=0.3 | P1_Wajjj | 307 | 306 | 99.7 [98.2, 100.0] | 982 | 0 | 0.0 [0.0, 0.4] |
| R>=0.3 | pooled | 844 | 842 | 99.8 [99.1, 100.0] | 2996 | 0 | 0.0 [0.0, 0.1] |
| R>=0.5 | P1_Wjets | 220 | 220 | 100.0 [98.3, 100.0] | 939 | 0 | 0.0 [0.0, 0.4] |
| R>=0.5 | P1_ttjj | 317 | 316 | 99.7 [98.3, 100.0] | 1075 | 0 | 0.0 [0.0, 0.3] |
| R>=0.5 | P1_Wajjj | 307 | 306 | 99.7 [98.2, 100.0] | 982 | 0 | 0.0 [0.0, 0.4] |
| R>=0.5 | pooled | 844 | 842 | 99.8 [99.1, 100.0] | 2996 | 0 | 0.0 [0.0, 0.1] |
| R>=0.7 | P1_Wjets | 220 | 209 | 95.0 [91.2, 97.5] | 939 | 0 | 0.0 [0.0, 0.4] |
| R>=0.7 | P1_ttjj | 317 | 303 | 95.6 [92.7, 97.6] | 1075 | 0 | 0.0 [0.0, 0.3] |
| R>=0.7 | P1_Wajjj | 307 | 295 | 96.1 [93.3, 98.0] | 982 | 0 | 0.0 [0.0, 0.4] |
| R>=0.7 | pooled | 844 | 807 | 95.6 [94.0, 96.9] | 2996 | 0 | 0.0 [0.0, 0.1] |

Veto by pT bin and |eta| (RCUT 0.5): see work/e1/p1_final_v2.json -> samples.<s>.veto['R>=0.5']; leaks by artefact subclass likewise.

## Decision

Rule (fixed in E1_plan.md before the data): 95% CP upper limit of artefact leak < 5% and 95% CP lower limit of genuine keep > 90% (pooled, pT>20, R>=0.5). Pooled artefact leak upper limit (95 % CP) = 0.12 %, genuine keep lower limit = 99.15 % -> **H1 artefact exclusion CONFIRMED**.

Note: the Particle-truth artefact fraction (77-81 % of lepton-free non-prompt photons at pT>20, all-eta) is larger than the 55 % quoted in 05a sec. 1 (pT>25, 35 test files); the pT dependence in the table above shows the trend; the nominal fake factor uses genuine photons only and is not affected by the artefact fraction. All artefacts here are photon-underfill (the referenced particles are photons but account for < 50 % of E_reco: energy-flow overestimate), none is charged-hadron or neutral-hadron dominated.

Caveats: Delphes tower-level EFlow, no pile-up; Photon.Particles lists the particles in the tower, not their deposited energies (E of the particle is used); the classes depend on the 0.5 thresholds (E_ref/E_reco and photon share). Weighted-MC does not enter (unweighted counting of photons).

## Counts and chunk accounting (verifier F1, F2, F12; version 2: exact Clopper-Pearson intervals, central 95 % and 68.2689 %)
Lepton-free non-prompt photons pT>20 (target >= 300 per process: MET): P1_Wjets 1159 (genuine 220, artefact 939); P1_ttjj 1392 (genuine 317, artefact 1075); P1_Wajjj 1289 (genuine 307, artefact 982).
E1-D10 definition: a production chunk that fails twice (one retry with the same seed), or is delivered with fewer LHE events than requested, is NOT resubmitted when the sample target is still met; the chunk is kept with its ACTUAL N_LHE (job json n_lhe) or dropped if it has none; every normalisation uses the sum of n_lhe of the delivered files, never the requested number. Chunks: P1_Wjets s2701387 delivered 0 events (missing LHE, exit 0, no photons), P1_Wajjj s2703240/247/318/358 delivered 1382/758/2126/1762 of 5000 LHE events (986028 of 1e6), P1_ttjj s2702291 not delivered (Delphes crash exit 15, retry 929194 failed as well), Zlla13 s2711308 not delivered, Wa13 s2710386 4941 LHE events (1889 after matching). Full table: work/e1/p2diag/chunk_audit.json. P1 reports counts and fractions only (no cross section).
