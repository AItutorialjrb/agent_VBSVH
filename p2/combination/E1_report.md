# E1 report: post-freeze extension of the VBS VH study (executor-wh)

Date UTC 2026-11-24 04:20. Not part of the pre-registered single-vs-multi comparison. Model v14 (E1-D18/D19): nominal fake photons = Delphes genuine-in-jet rate (c = 1, frozen nuisances), leptons = E1 L1/L2/L3 classes; workspace directory p2/combination/vh_ws_v4 (vh_ws_v3 = the superseded v13 model with the CMS-calibrated fakes, kept). Old numbers = final round (tag p2-final-v1, *_v12.json), new = *_v14.json.

## 1. What changed (blocks)
- P1: Particle-record artefact study: H1 veto confirmed (leak 0 of 2996 artefacts (95 % CP upper 0.12 %), keep 842/844 = 99.8 % (R>=0.3, pooled; work/e1/p1_final_v2.json, reports/E1_P1_artefact_study_v2.md)).
- P2/P2b: CMS-SMP-19-013 calibration at 13 TeV: c, K (prompt closure 3.3 / 1.8), per-photon refit, diagnosis (E1_P2*.md): c only partly understood; the calibration is a REFERENCE only (E1-D18), the sensitivity versus a per-photon factor k is Table T12.
- L1/L2/L3: enriched b/c samples with a loose-to-SR factorisation (raw closure fails by 7, corrected), f_mu bound 4.6e-7 (placeholder retired), electron 2e-5, ZH non-prompt class (nominal 4.5e-5, HIGH = UL 0.1328).
- Model: v14 tables/workspaces (vh_ws_v4), D45 check, x0.3-x3 scans, k scan, F1 ranking (T5-VH), F2 (kW, kZ) maps, F3 toys, paper package regenerated.

## 2. Headline numbers 500 / 1000 / 3000 fb^-1, expected (Asimov), frozen cuts: old (final round) -> new (v14)

| channel, def | L | Z0 old | Z0 new | mu95 (median) old | mu95 new |
|---|---|---|---|---|---|
| WH (workspace), a | 500 | 0.4555 | 0.4568 | 6.414 | 6.402 |
| WH (workspace), a | 1000 | 0.6347 | 0.6364 | 4.103 | 4.094 |
| WH (workspace), a | 3000 | 1.0628 | 1.0656 | 2.163 | 2.158 |
| WH (workspace), b | 500 | 0.5197 | 0.5211 | 5.612 | 5.601 |
| WH (workspace), b | 1000 | 0.7239 | 0.7259 | 3.581 | 3.573 |
| WH (workspace), b | 3000 | 1.2123 | 1.2156 | 1.879 | 1.874 |
| ZH (workspace), a | 500 | 0.1310 | 0.1306 | 32.259 | 32.271 |
| ZH (workspace), a | 1000 | 0.1840 | 0.1836 | 19.093 | 19.105 |
| ZH (workspace), a | 3000 | 0.3125 | 0.3113 | 8.979 | 8.993 |
| ZH (workspace), b | 500 | 0.2096 | 0.2093 | 20.657 | 20.665 |
| ZH (workspace), b | 1000 | 0.2948 | 0.2941 | 12.153 | 12.162 |
| ZH (workspace), b | 3000 | 0.5002 | 0.4980 | 5.660 | 5.669 |
| VH (workspace), a | 500 | 0.4734 | 0.4745 | 6.005 | 5.995 |
| VH (workspace), a | 1000 | 0.6596 | 0.6611 | 3.870 | 3.863 |
| VH (workspace), a | 3000 | 1.1045 | 1.1070 | 2.055 | 2.051 |
| VH (workspace), b | 500 | 0.5594 | 0.5606 | 5.034 | 5.025 |
| VH (workspace), b | 1000 | 0.7796 | 0.7813 | 3.235 | 3.229 |
| VH (workspace), b | 3000 | 1.3062 | 1.3086 | 1.711 | 1.708 |
| WH stand-alone PL (full syst), a | 500 | 0.4451 | 0.4463 | 6.580 | 6.567 |
| WH stand-alone PL (full syst), a | 1000 | 0.6201 | 0.6218 | 4.211 | 4.202 |
| WH stand-alone PL (full syst), a | 3000 | 1.0383 | 1.0410 | 2.219 | 2.214 |
| WH stand-alone PL (full syst), b | 500 | 0.5046 | 0.5061 | 5.792 | 5.780 |
| WH stand-alone PL (full syst), b | 1000 | 0.7029 | 0.7049 | 3.696 | 3.688 |
| WH stand-alone PL (full syst), b | 3000 | 1.1771 | 1.1803 | 1.941 | 1.936 |

paper_numbers.json keys of the headline numbers (combination/paper/paper_numbers.json; value / key):
- `res.WH.a.500.Z0` = 0.45677206655791147
- `res.WH.a.500.mu95` = 6.4018895856623255
- `res.WH.a.1000.Z0` = 0.6363735408507908
- `res.WH.a.1000.mu95` = 4.09411743818732
- `res.WH.a.3000.Z0` = 1.0656022141795978
- `res.WH.a.3000.mu95` = 2.1579793640558025
- `res.ZH.a.500.Z0` = 0.13060085967305304
- `res.ZH.a.500.mu95` = 32.27086641868442
- `res.ZH.a.1000.Z0` = 0.18359665325539837
- `res.ZH.a.1000.mu95` = 19.104959957288063
- `res.ZH.a.3000.Z0` = 0.31131976520187543
- `res.ZH.a.3000.mu95` = 8.992866887586477
- `res.VH.a.500.Z0` = 0.4744921938005336
- `res.VH.a.500.mu95` = 5.99537794751064
- `res.VH.a.1000.Z0` = 0.6611358769015665
- `res.VH.a.1000.mu95` = 3.8625949925318954
- `res.VH.a.3000.Z0` = 1.106950495952848
- `res.VH.a.3000.mu95` = 2.051013795204052
- `wh.standalone.500.Z0` = 0.446320353191934
- `wh.standalone.500.mu95` = 6.567409690694813
- `toys.q0.WH.Z0_toy_median` = 0.31600330441248287
- `toys.q0.VH.Z0_toy_median` = 0.6464314163244075
- `toys.q0.ZH.Z0_unclipped` = 0.06773071300425916
- `toys.q0.ZH.Z0_tie1e6` = -0.44267614420382145
- `coup.closure.lo` = 5.105943869422256
- `coup.closure.hi` = 7.1207195741057285

Counting window (cut-based, hw 3.5, 500 fb^-1): s 0.6123 / b 1.7468 (old) -> b 1.7350 (new); Eq.1 Z 0.4395 -> 0.4409. The change is the lepton classes only (fake photons restored to the 05a model).

## 3. D45 retraining check (v14 vs frozen)
Non-prompt share of the selected background changes by -57 %, lost-lepton by 0.7 %: the 30 % rule FIRES (non-prompt). The pre-declared cut rescan on table_v14 chooses {'mjj': 600, 'deta': 4.0, 'ptgg': 75, 'met': 30, 'mt': 0, 'ptl': 25, 'hw': 3.5, 'zs': 99}: identical to the frozen cuts; frozen cuts kept, no retraining of the MVA (alternative, D44).

## 4. x0.3-x3 scans (photons and leptons separately), 500 fb^-1, expected Z0 / mu95

**WH**: photon x0.3: Z0 0.4593, mu95 6.45; photon x0.5: Z0 0.4586, mu95 6.46; photon x1: Z0 0.4568, mu95 6.47; photon x2: Z0 0.4530, mu95 6.50; photon x3: Z0 0.4492, mu95 6.52; lepton x0.3: Z0 0.4574, mu95 6.46; lepton x0.5: Z0 0.4572, mu95 6.47; lepton x1: Z0 0.4568, mu95 6.47; lepton x2: Z0 0.4559, mu95 6.48; lepton x3: Z0 0.4550, mu95 6.48
**ZH**: photon x0.3: Z0 0.1313, mu95 32.56; photon x0.5: Z0 0.1311, mu95 32.60; photon x1: Z0 0.1306, mu95 32.68; photon x2: Z0 0.1296, mu95 32.85; photon x3: Z0 0.1286, mu95 33.02; lepton x0.3: Z0 0.1310, mu95 32.67; lepton x0.5: Z0 0.1310, mu95 32.67; lepton x1: Z0 0.1306, mu95 32.68; lepton x2: Z0 0.1303, mu95 32.71; lepton x3: Z0 0.1298, mu95 32.74. Robustness (ZH NPL at the UL 0.1328 as nominal): Z0 0.1201, mu95 33.77
**VH**: photon x0.3: Z0 0.4772, mu95 6.14; photon x0.5: Z0 0.4764, mu95 6.15; photon x1: Z0 0.4745, mu95 6.16; photon x2: Z0 0.4706, mu95 6.19; photon x3: Z0 0.4667, mu95 6.22; lepton x0.3: Z0 0.4751, mu95 6.15; lepton x0.5: Z0 0.4749, mu95 6.16; lepton x1: Z0 0.4745, mu95 6.16; lepton x2: Z0 0.4736, mu95 6.17; lepton x3: Z0 0.4726, mu95 6.17. Robustness (ZH NPL at the UL 0.1328 as nominal): Z0 0.4722, mu95 6.18

## 5. k scan (E1-D18)

**WH**: k=1: Z0 0.4568, mu95 6.47, Z(lambda=-1) 3.767; k=1.5: Z0 0.4549, mu95 6.48, Z(lambda=-1) 3.764; k=2: Z0 0.4530, mu95 6.50, Z(lambda=-1) 3.762; k=3: Z0 0.4492, mu95 6.52, Z(lambda=-1) 3.756; k=5: Z0 0.4413, mu95 6.58, Z(lambda=-1) 3.742; k=7: Z0 0.4332, mu95 6.64, Z(lambda=-1) 3.726; k=9.514: Z0 0.4225, mu95 6.80, Z(lambda=-1) 3.703; k=10: Z0 0.4204, mu95 6.84, Z(lambda=-1) 3.699; k=15: Z0 0.3985, mu95 7.20, Z(lambda=-1) 3.649; k=17.86: Z0 0.3862, mu95 7.41, Z(lambda=-1) 3.620; k=20: Z0 0.3772, mu95 7.57, Z(lambda=-1) 3.599; k=26.205: Z0 0.3523, mu95 8.00, Z(lambda=-1) 3.539; k=27.557: Z0 0.3472, mu95 8.09, Z(lambda=-1) 3.527; k=30: Z0 0.3381, mu95 8.25, Z(lambda=-1) 3.504; k=32.657: Z0 0.3286, mu95 8.42, Z(lambda=-1) 3.480; k=49.755: Z0 0.2756, mu95 9.41, Z(lambda=-1) 3.334; k=50: Z0 0.2749, mu95 9.42, Z(lambda=-1) 3.332; k=70: Z0 0.2283, mu95 11.20, Z(lambda=-1) 3.167; k=71.952: Z0 0.2245, mu95 11.39, Z(lambda=-1) 3.151; k=93.94: Z0 0.1883, mu95 13.11, Z(lambda=-1) 2.977; k=100: Z0 0.1798, mu95 13.50, Z(lambda=-1) 2.930; k=150: Z0 0.1313, mu95 18.13, Z(lambda=-1) 2.568; k=200: Z0 0.1028, mu95 21.78, Z(lambda=-1) 2.255
**ZH**: k=1: Z0 0.1306, mu95 32.68, Z(lambda=-1) 0.289; k=1.5: Z0 0.1301, mu95 32.77, Z(lambda=-1) 0.289; k=2: Z0 0.1296, mu95 32.85, Z(lambda=-1) 0.288; k=3: Z0 0.1286, mu95 33.02, Z(lambda=-1) 0.286; k=5: Z0 0.1266, mu95 33.35, Z(lambda=-1) 0.283; k=7: Z0 0.1248, mu95 33.67, Z(lambda=-1) 0.280; k=9.514: Z0 0.1225, mu95 34.06, Z(lambda=-1) 0.277; k=10: Z0 0.1221, mu95 34.14, Z(lambda=-1) 0.276; k=15: Z0 0.1179, mu95 34.87, Z(lambda=-1) 0.269; k=17.86: Z0 0.1157, mu95 35.28, Z(lambda=-1) 0.265; k=20: Z0 0.1141, mu95 35.57, Z(lambda=-1) 0.263; k=26.205: Z0 0.1098, mu95 36.37, Z(lambda=-1) 0.256; k=27.557: Z0 0.1089, mu95 36.54, Z(lambda=-1) 0.254; k=30: Z0 0.1074, mu95 36.84, Z(lambda=-1) 0.252; k=32.657: Z0 0.1057, mu95 37.15, Z(lambda=-1) 0.249; k=49.755: Z0 0.0967, mu95 39.05, Z(lambda=-1) 0.233; k=50: Z0 0.0966, mu95 39.08, Z(lambda=-1) 0.233; k=70: Z0 0.0884, mu95 40.85, Z(lambda=-1) 0.218; k=71.952: Z0 0.0877, mu95 41.01, Z(lambda=-1) 0.216; k=93.94: Z0 0.0808, mu95 42.64, Z(lambda=-1) 0.203; k=100: Z0 0.0792, mu95 43.05, Z(lambda=-1) 0.200; k=150: Z0 0.0686, mu95 45.91, Z(lambda=-1) 0.178; k=200: Z0 0.0615, mu95 50.64, Z(lambda=-1) 0.161
**VH**: k=1: Z0 0.4745, mu95 6.16, Z(lambda=-1) 3.777; k=1.5: Z0 0.4726, mu95 6.17, Z(lambda=-1) 3.775; k=2: Z0 0.4706, mu95 6.19, Z(lambda=-1) 3.772; k=3: Z0 0.4667, mu95 6.22, Z(lambda=-1) 3.766; k=5: Z0 0.4586, mu95 6.27, Z(lambda=-1) 3.752; k=7: Z0 0.4503, mu95 6.34, Z(lambda=-1) 3.736; k=9.514: Z0 0.4394, mu95 6.42, Z(lambda=-1) 3.713; k=10: Z0 0.4373, mu95 6.43, Z(lambda=-1) 3.709; k=15: Z0 0.4152, mu95 6.60, Z(lambda=-1) 3.659; k=17.86: Z0 0.4028, mu95 6.77, Z(lambda=-1) 3.630; k=20: Z0 0.3938, mu95 6.94, Z(lambda=-1) 3.608; k=26.205: Z0 0.3688, mu95 7.42, Z(lambda=-1) 3.548; k=27.557: Z0 0.3636, mu95 7.52, Z(lambda=-1) 3.535; k=30: Z0 0.3545, mu95 7.69, Z(lambda=-1) 3.513; k=32.657: Z0 0.3450, mu95 7.87, Z(lambda=-1) 3.489; k=49.755: Z0 0.2921, mu95 8.90, Z(lambda=-1) 3.341; k=50: Z0 0.2915, mu95 8.91, Z(lambda=-1) 3.339; k=70: Z0 0.2448, mu95 10.02, Z(lambda=-1) 3.174; k=71.952: Z0 0.2409, mu95 10.23, Z(lambda=-1) 3.159; k=93.94: Z0 0.2050, mu95 12.12, Z(lambda=-1) 2.984; k=100: Z0 0.1970, mu95 12.53, Z(lambda=-1) 2.937; k=150: Z0 0.1504, mu95 15.96, Z(lambda=-1) 2.574; k=200: Z0 0.1203, mu95 19.44, Z(lambda=-1) 2.261

E1-D24 reference points (NOT nominal; supersede the pre-D24 K c_r points, which double-counted K for the two-fake term; old values in scripts/e1/k_refs_preD24.json): per-channel k_eq solving Y1 k + Y2 k^2 = N (N = E1-D14 fake yield: nominal, -1 sigma, +1 sigma, E1-D15 HIGH; Y1, Y2 = c = 1 one-fake / two-fake rows, ZH one-fake only). WH: Y1 1.381, Y2 0.03458, N 74.06 / HIGH 200.2 -> k_eq 30.4 (band 19.8-39.2), HIGH 58.7 (pre-D24 49.8). ZH: Y1 0.008458, N 0.1140 / HIGH 0.3442 -> k_eq 13.5 (band 7.2-19.8), HIGH 40.7 (pre-D24 17.9). Check: Y1 k + Y2 k^2 reproduces N for each point (asserted in k_eq_d24.py). VH uses k_eq(WH) on the WH rows and k_eq(ZH) on the ZH rows. Each reference point is evaluated as its own fit point (k_scan_d24.py, work/e1/model14/k_scan_d24_*.json); tables T12 / T12b, figure fig_kscan in the paper package.
**WH reference fits**: k_ref_minus1sigma (kW 19.8, kZ 7.2): Z0 0.3778, mu95 7.56, Z(lambda=-1) 3.601; k_ref (kW 30.4, kZ 13.5): Z0 0.3365, mu95 8.28, Z(lambda=-1) 3.500; k_ref_plus1sigma (kW 39.2, kZ 19.8): Z0 0.3068, mu95 8.82, Z(lambda=-1) 3.423; k_high_E1D15 (kW 58.7, kZ 40.7): Z0 0.2529, mu95 9.98, Z(lambda=-1) 3.260
**ZH reference fits**: k_ref_minus1sigma (kW 19.8, kZ 7.2): Z0 0.1246, mu95 33.70, Z(lambda=-1) 0.280; k_ref (kW 30.4, kZ 13.5): Z0 0.1192, mu95 34.65, Z(lambda=-1) 0.271; k_ref_plus1sigma (kW 39.2, kZ 19.8): Z0 0.1143, mu95 35.54, Z(lambda=-1) 0.263; k_high_E1D15 (kW 58.7, kZ 40.7): Z0 0.1014, mu95 38.13, Z(lambda=-1) 0.241
**VH reference fits**: k_ref_minus1sigma (kW 19.8, kZ 7.2): Z0 0.3976, mu95 6.85, Z(lambda=-1) 3.611; k_ref (kW 30.4, kZ 13.5): Z0 0.3568, mu95 7.64, Z(lambda=-1) 3.510; k_ref_plus1sigma (kW 39.2, kZ 19.8): Z0 0.3273, mu95 8.21, Z(lambda=-1) 3.433; k_high_E1D15 (kW 58.7, kZ 40.7): Z0 0.2724, mu95 9.30, Z(lambda=-1) 3.268

## 6. F1 (VH nuisance ranking), F2 (kappa maps), F3 (toys)

F1: 54 nuisances, one condor job each (cluster 931325); baseline Z0 0.4745, mu95 5.995. Largest Z0 shifts when removed: ps_qcd +0.0058; scale_prompt_qcd +0.0010; tau_r +0.0007; pheff +0.0005; scale_prompt_ew +0.0002; lumi +0.0002; scale_higgs_other +0.0002; tau_r_zrows +0.0001; zh_ggzh_norm +0.0001; zh_npl +0.0001. (Table T5-VH.)
F2 WH reduced model: step 0.1, kW [-12.0, 13.0], kZ [-10.0, 10.0], edge check passed = False, declared unbounded within |kZ| <= 10: ['2D68', '2D95', 'kZ68', 'kZ95'] (E1-D20; the full plane is mapped: the kZ = 0 line is NOT a boundary because R_BR(kW) is not even under (kW,kZ) -> (-kW,-kZ), A_gg = -8.32 kW + 1.84 with kt = +1).
F2 VH reduced model: step 0.1, kW [-12.0, 13.0], kZ [-10.0, 10.0], edge check passed = False, declared unbounded within |kZ| <= 10: ['2D68', '2D95', 'kZ68', 'kZ95'] (E1-D20; the full plane is mapped: the kZ = 0 line is NOT a boundary because R_BR(kW) is not even under (kW,kZ) -> (-kW,-kZ), A_gg = -8.32 kW + 1.84 with kt = +1).

F3 toys (E1 model v14, 500 fb^-1, definition a; 250 toys per job x 4 jobs = 1000 toys per point; seeds 8 000 000 + 100 000 ch + 1 000 kind + job, scripts/e1/toy_seeds_v13.py; q0 s+b toys at mu = 1 and null toys at mu = 0; mu95 from 5 mu points x (s+b, b-only) x 1000 toys).

| channel | Z0 asymptotic (headline) | Z0 toy median [-1s, +1s] [-2s, +2s] | q0 = 0 in s+b / null toys | mu95 asymptotic | mu95 toy interp. | mu95 toy fit +- err | N toys (q0 s+b / null; mu95 per point) |
|---|---|---|---|---|---|---|---|
| WH | 0.4568 | 0.316 [0.000, 1.359] [0.000, 2.366] | 0.167 / 0.200 | 6.40 | 6.79 | 6.57 +- 0.23 | 1000 / 1000; 1000 |
| ZH | 0.1306 | indeterminate: +0.07 (tie-free) / -0.44 (q0<1e-6 as tie) | 0.312 / 0.350 | 32.27 | 31.11 | 32.77 +- 1.15 | 1000 / 1000; 1000 |
| VH | 0.4745 | 0.646 [0.000, 1.616] [0.000, 2.366] | 0.104 / 0.176 | 6.00 | 6.23 | 6.65 +- 0.31 | 1000 / 1000; 1000 |

F5 (toy vs Asimov Z0: WH 0.316 vs 0.457, ZH toy Z0 INDETERMINATE vs asymptotic 0.131: +0.07 (tie-free, p_mid 0.473) / -0.44 (q0 < 1e-6 treated as a tie, p_mid 0.671); median q0 is numerically zero (62 % of toys below 1e-6); no single value is quoted, VH 0.646 vs 0.474: the VH toy value is 36 % ABOVE the asymptotic one, i.e. the asymptotic value is 27 % below the toy): the toy Z0 is an UNSTABLE ESTIMATOR at these counts (null-MC binomial error about 0.04 in Z, q0 pile-up near zero); the earlier statement 'NOT a bug' is withdrawn in favour of the item-13 diagnosis below. The expected background is small (about 1.7 events in the window), so the q0 distribution is strongly discrete and skewed: the Asimov Z0 is the Z of the median-signal dataset in the asymptotic approximation, the toy median is the median of a discrete distribution with a pile-up at q0 = 0 (the mu_hat >= 0 clipping gives q0 = 0 for 17 % (WH), 31 % (ZH), 10 % (VH) of the s+b toys and 20/35/18 % of the null toys); for ZH (s about 0.09, b about 0.47) more than half of the s+b toys have q0 < 1e-6, so the median s+b q0 is numerically tiny and the toy Z0 depends on the tie convention (+0.07 tie-free, -0.44 with a 1e-6 tie width): no discovery sensitivity either way. Both numbers are reported; the HEADLINE stays asymptotic (Asimov) and is labelled as such everywhere.

F4 lambda_WZ = -1, WH (kZ-sign primary): 1 of 2000 toys thrown at lambda = -1 reach the Asimov q = 14.189 (Z = 3.77); p = 1/2000 = 5.00e-04, Clopper-Pearson 95 % [1.3e-05, 2.8e-03]; toy mean q = 0.42 (chi2(1 dof) would give 1.0): the asymptotic p-value is NOT validated by the toys (headline stays asymptotic, with this caveat). Tail fractions toy vs chi2(1) at the resolvable thresholds (q>thr: toy / chi2, toy count): 1.0: 0.1135 / 0.3173 (227); 2.71: 0.0565 / 0.0997 (113); 3.84: 0.0380 / 0.0500 (76); 6.63: 0.0115 / 0.0100 (23); 9.0: 0.0030 / 0.0027 (6); 10.83: 0.0010 / 0.0010 (2). Consistency of the 1 observed toy(s) at q >= q_Asimov with the chi2(1) expectation 0.33: Poisson P(>= 1) = 0.28 (the toys are consistent with chi2(1) in the far tail, not with a narrower distribution; the bulk is below chi2(1)).
F4 lambda_WZ = -1, ZH (kZ-sign primary): 1734 of 2000 toys thrown at lambda = -1 reach the Asimov q = 0.084 (Z = 0.29); p = 1734/2000 = 8.67e-01, Clopper-Pearson 95 % [8.5e-01, 8.8e-01]; toy mean q = 0.68 (chi2(1 dof) would give 1.0): the asymptotic p-value is NOT validated by the toys (headline stays asymptotic, with this caveat). Tail fractions toy vs chi2(1) at the resolvable thresholds (q>thr: toy / chi2, toy count): 1.0: 0.1575 / 0.3173 (315); 2.71: 0.0435 / 0.0997 (87); 3.84: 0.0205 / 0.0500 (41); 6.63: 0.0035 / 0.0100 (7). Consistency of the 1734 observed toy(s) at q >= q_Asimov with the chi2(1) expectation 1544.49: Poisson P(>= 1734) = 0.00.
F4 lambda_WZ = -1, VH (kZ-sign primary): 0 of 2000 toys thrown at lambda = -1 reach the Asimov q = 14.267 (Z = 3.78); p < 1/2000, 95 % UL 1.5e-03; toy mean q = 0.40 (chi2(1 dof) would give 1.0): the asymptotic p-value is NOT validated by the toys (headline stays asymptotic, with this caveat). Tail fractions toy vs chi2(1) at the resolvable thresholds (q>thr: toy / chi2, toy count): 1.0: 0.1010 / 0.3173 (202); 2.71: 0.0545 / 0.0997 (109); 3.84: 0.0365 / 0.0500 (73); 6.63: 0.0120 / 0.0100 (24); 9.0: 0.0045 / 0.0027 (9); 10.83: 0.0010 / 0.0010 (2). Consistency of the 0 observed toy(s) at q >= q_Asimov with the chi2(1) expectation 0.32: Poisson P(>= 0) = 1.00 (the toys are consistent with chi2(1) in the far tail, not with a narrower distribution; the bulk is below chi2(1)).

## 5b. Statements (E1-D18, E1-D24) and reference point
- The reference k_eq (E1-D24) is 30.4 (19.8-39.2) per photon on the WH rows (about 30 times the nominal Delphes genuine-in-jet rate) and 13.5 (7.2-19.8) on the ZH rows (about 13 times).
- Sensitivity at the references: see the reference fits in sec. 5 and Table T12; the k_Z0 crossings (-10 %, -50 %) are log-linear interpolations of Z0(k) between grid points.
- WORDING (E1-D24): the result is a REQUIRED FAKE-YIELD REDUCTION relative to the reference (band from the +-1 sigma references), not a measured rejection. Rate-only reading (K = 1): c_r_flat / k(-10 %) per photon. The term jet->gamma rejection applies only to the c_r part; the transfer of the prompt-closure factor K to the fake component is NOT established.

- WH: k_eq 30.4 (19.8-39.2); at k_eq: Z0 0.3365, mu95 8.28, Z(lambda=-1) 3.500; Z0 -10 % at k = 11.9: required fake-yield reduction vs reference 2.56x (band 1.67x to 3.30x); rate-only (K = 1) reading c_r/k(-10 %) = 1.27x; -50 % at k = 70.0: reduction none needed (band none needed to none needed); nominal (k = 1): Z0 0.4568.
- ZH: k_eq 13.5 (7.2-19.8); at k_eq: Z0 0.1192, mu95 34.65, Z(lambda=-1) 0.271; Z0 -10 % at k = 15.5: required fake-yield reduction vs reference none needed (band none needed to 1.28x); rate-only (K = 1) reading c_r/k(-10 %) = none needed; -50 % at k = 171.3: reduction none needed (band none needed to none needed); nominal (k = 1): Z0 0.1306.
- VH (k_eq per channel on its rows): Z0 at the reference 0.3568 vs nominal 0.4745; common reduction r (both channels' references / r): -10 % Z0 at r = 2.44, -50 % at r = 1.0 (None = not reached on the scanned r grid; r = 1.0 means none needed). Common-k scan (k on both channels): -10 % at k = 12.1.

Item 13 (toy stability, job 941929): the v12 WH workspace thrown with the v14 toy code and seed scheme (1000 s+b + 1000 null toys, seeds 8400000 / 8430000) gives a toy median Z0 = 0.434 [0.402, 0.479] (median q0 0.081, null-MC error 0.041), reproducing the old v12 value 0.425 (2000 toys), against 0.316 for the v14 workspace. RESULT: the old-versus-new shift is NOT caused by the toy code or the seed scheme (same code, old workspace, old result). It comes from the workspace change (asymptotic Z0 0.4555 -> 0.4568, i.e. 0.3 %) amplified by the q0 pile-up at small counts: the median of a discrete, pile-up-dominated q0 distribution shifts by about 2 sigma (null-MC and median-bracket errors about 0.04 each) for a very small change. No bug in the toy code was found; the toy Z0 is an unstable estimator and is not used for any headline (script scripts/e1/toys_v12diag_agg.py, work/stat/toys_v12diag_v14.json).

## 7. Closures and checks
- Coupling jsons (all L incl. 140): produced by jobs p14_coup_* / p14_vhcoup_* with outputs written 22 Nov 14:14-16:01 local (before E1-D21), not rerun; mtime 23 Nov 10:59 local is the copy into work/stat; provenance rests on output mtimes plus md5 (couplings_vh_L140_v14.json f9018500..., couplings_vh_kzneg_L140_v14.json 58e0989a...); D21 shift 2.3e-7 events at 500 fb-1.
- DEVIATION (E1-D22 = D45): the MVA is not retrained on the v14 background model; every MVA number in this study is the pre-E1 background model, not retrained (the cut-based selection and the D45 rescan are the v14 results).
- sigma closure sum(w)/N vs gridpack sigma: Wa13/Zlla13 matched ratios 0.382 vs 0.384 / 0.439 vs 0.440; Q_aabbj -0.58 %, Q_aaccj -0.47 %; 05a closures unchanged.
- P1 veto: leak 0 of 2996 artefacts (95 % CP upper 0.12 %), keep 842/844 = 99.8 % (R>=0.3, pooled; work/e1/p1_final_v2.json, reports/E1_P1_artefact_study_v2.md); prompt closure of the CMS signal 0.29-0.56 (failed, K applied only in the reference calibration).
- L1 loose-to-SR closure fails by a factor 7.1 +- 1.6 (stated, corrected by the measured factor).
- E1-D21 (verifier F1): the ZH NPL class of vh_ws_v4 was set to the L3 v3 frozen-selection rates (nominal 4.477e-5, low 3.96e-6, high = UL 0.1328): the nominal changed by +2.3e-7 events (< 1e-6), so the F1 (ranking) and F3 (toy) inputs are otherwise identical and F1/F3 were NOT rerun; the workspaces (preD21 copies in vh_ws_v4/preD21/) and the z0mu headline numbers were rebuilt (test job 941403, rerun 941404).
- Scans (F10): the x0.3-x3 and k scans use mu95_expected(refine=False) (coarse 16-point grid); the headline z0mu uses the refined grid; offset at x1: WH 6.47 vs 6.40, ZH 32.68 vs 32.27, VH 6.16 vs 6.00 (captions of T12/T13 state it). scan_v14_both.json was recovered from the stdout of job 931215.2 (all 10 scan rows + robustness line reproduced; parse_logs_v14.py).
- F2 assertion (F8): scripts/e1/f8_edge_check.py on the existing outputs (80 maps): no kW edge touch in any map; kZ touches only as the declared unbounded case with the map extending to |kZ| = 10 (work/stat/f2_edge_check_v14.json).
- b difference between code paths (F13): counting window b 1.73503 (stat_run counting) vs 1.73495 (sel scan / selection_v14): 8e-5 events (summation order of the same rows).
- Labels (F12): yields_v14 f_muon = 4.6e-7 (FL block v14), table_v14_meta / vh_ws_v4 ZH_selection text cleaned (kappa 0.956 -> 1, no fakecal); old files untouched.
- Workspace test: ws job 931211; F1/F3 test jobs 931222 / 931224; every v14 table has the model checks of the final round (compile 20/20, 692 numbers).

## 8. E1 decisions (orchestrator, human and executor-taken)
E1-D1/D2 (orchestrator defaults); D3 tt-class jets use the W-class rate; D4 13 TeV rate measured on 6M W+2j events; D5 MLM validated by the qCut variation only; D6 c includes LO normalisation / efficiencies; D7 tgamma, VVgamma, tt+jets, gamma+jets not generated; D8 P1 sample sizes; D9 c paired with its rate table; D10 chunk rules; D11 pairing difference from per-bin c; D12 per-photon refit; D13 diagnosis; D14 K x c_r factorisation; D15 HIGH = one variant; D16 L1/L3 defaults; D17 root cause of the stuck waiter and waiter rule; D18 nominal fake photons = Delphes rate, calibration reference only, k scan; D19 leptons accepted, exact frozen ZH selection; D20 kappa_Z unbounded within |kZ| <= 10 (conservative default: report as not bounded with the profile shape); D21 ZH non-prompt-lepton class from L3 v3; D22 (= D45) the MVA is NOT retrained: every MVA number is labelled "pre-E1 background model, not retrained" (deviation in sec 7); D23 adopts D3, D4, D5, D6, D7, D8, D9 and D11 as listed one per line below.
- D3: tt-class jets use the W-class fake rate.
- D4: the 13 TeV fake-rate calibration uses 6M W+2j events.
- D5: MLM matching validated only by the qCut 15/25 variation.
- D6: the calibration factor c includes LO normalisation and efficiencies.
- D7: t gamma, VV gamma, tt+jets and gamma+jets are not generated.
- D8: P1 sample sizes as in the plan.
- D9: c is paired with its rate table.
- D11: the pairing difference is taken from the per-bin c.


## 9. Old vs new, key files
Paper package: p2/combination/paper/ (paper_numbers.json: every number with source and script; make_paper_v14.py). Workspaces: p2/combination/vh_ws_v4/. Model code: scripts/e1/ (build_table_v13.py, make_yields_v13.py, stat_lib.py V13/V14 modes, make_zh_inputs_v14.py, scan_v14.py, k_scan.py, coup_run_v13.py, vh_coup_v13.py, rankvh1.py, toy_seeds_v13.py, job_model14.sh, job_toys_v14.sh).
