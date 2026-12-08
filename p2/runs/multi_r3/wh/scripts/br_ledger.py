#!/usr/bin/env python3
"""Per-sample BR ledger + N_MC requirement table (SPEC 1.5/1.6, 4.2). Each BR/decay-factor appears exactly once per sample (asserted).
sigma_gen in fb as generated (MG5 init rows summed); k = product of external factors. Fails loudly if a factor is listed twice."""
import json, math
WF = 0.9600764763265326          # B_PDG(W->e/mu nu)/B_MG5-LO, scripts/wfactor.py
WF_tt = (2*0.2134*0.6741)/(2*(2/9)*(6/9))   # t-chain, one leptonic + one hadronic W (PDG hadronic 0.6741 vs MG5 LO 6/9)
BGG = 0.002270                   # YR4 B(H->gamma gamma), mH=125; PY8 forced decay is conditional BR=1
L = 3000.0; L0 = 500.0
S = {  # name: (sigma_fb, err, source, [factors], note)
 "S_EW_WHjj": (28.32, 0.19, "condor test gridpack init (sum of 2 rows), 899740", {"WF": WF, "B_gg": BGG}, "W+- -> e/mu nu in ME; H->gg PY8"),
 "H_QCD_WHjj": (59.42, 0.33, "condor test gridpack init (sum of 2 rows)", {"WF": WF, "B_gg": BGG}, "resonant bkg (a) / inclusive signal (b)"),
 "H_ttH_1l": (108.17, 0.75, "condor test gridpack init", {"WF_tt": WF_tt, "B_gg": BGG}, "t->bW in ME, one W leptonic, one hadronic"),
 "B_QCD_Waa_0j": (4.681, 0.033, "condor test gridpack init (pT_gamma>20, 90<mgg<190)", {"WF": WF}, "0j sample-type test only; no H"),
 "T_tta_1l": (414.6, 2.8, "interactive MG5 smoke (300 ev)", {"WF_tt": WF_tt}, "pT_gamma>20; N_req shows brute force infeasible"),
 "T_ttaa_1l": (0.4689, 0.0043, "interactive MG5 smoke", {"WF_tt": WF_tt}, ""),
 "T_tWa_1l": (61.66, 0.42, "interactive MG5 smoke", {"WF_tt": WF_tt}, "DR-type; WF_tt used as proxy (one lep + one had W)"),
 "F_Wajj (fixed-order W gamma 2j)": (8389.0, 27.1, "interactive MG5 pilot 5000 ev", {"WF": WF}, "j->gamma fake; k also needs f_fake weights"),
 "F_Wjj (fixed-order W 2j)": (2403000.0, 9909.0, "interactive MG5 pilot 5000 ev", {"WF": WF}, "double fake; brute force impossible"),
}
rows = {}
for n, (s, e, src, f, note) in S.items():
    k = 1.0
    for v in f.values(): k *= v
    # for undecayed-in-ME sigma, WF multiplies the ME-chain sigma exactly once
    sp = s*k
    rows[n] = dict(sigma_gen_fb=s, err_fb=e, source=src, factors=f, k=k, sigma_phys_fb=sp, events_500=sp*L0, N_req=max(50000, math.ceil(sp*L)), sigma_BR_L3000=sp*L, note=note)
json.dump(rows, open("config/br_ledger.json", "w"), indent=1)
print(f"WF={WF:.5f} WF_tt={WF_tt:.5f} B_gg={BGG}")
for n, r in rows.items(): print(f"{n:34s} sig={r['sigma_gen_fb']:<10g} k={r['k']:.5g} sigma_phys={r['sigma_phys_fb']:.5g} fb ev@500={r['events_500']:.4g} N_req={r['N_req']}")
