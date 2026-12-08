#!/usr/bin/env python3
"""BR ledger for all WH samples (BR applied exactly once). Writes config/br_ledger.json.
MG5 partial widths from work/p01/widths/pc_in.dat (compute_widths, Phase 01): W->l nu 0.2275641 (e,mu), 0.2273974 (tau), W->ud+cs 1.3653845 GeV, Gamma_W(param card)=2.0476.
PDG-like W BRs (same quote as Phase 01, arXiv:2202.14015; RPP not independently re-verified): e 0.1071, mu 0.1063, tau 0.1138, had 0.6741.
H->aa: 0.002270 (LHCHXSWG YR4, mH=125, as ZH). Z->ee/mumu: ZF = 0.9783 (frozen ZH, applies to frozen ZH samples only)."""
import json, os
GW = 2.0476
bmg = dict(e=0.2275641/GW, mu=0.2275641/GW, tau=0.2273974/GW, had=1.3653845/GW)
bpdg = dict(e=0.1071, mu=0.1063, tau=0.1138, had=0.6741)
bpdg_err = dict(e=0.0016, mu=0.0015, tau=0.0021, had=0.0027)
F = {}
F["WF_em"] = (bpdg["e"] + bpdg["mu"]) / (bmg["e"] + bmg["mu"])            # P01: 0.9601 (up to Gamma_W rounding)
F["WF_emt"] = (bpdg["e"] + bpdg["mu"] + bpdg["tau"]) / (bmg["e"] + bmg["mu"] + bmg["tau"])
F["WF_tau"] = bpdg["tau"] / bmg["tau"]
F["WF_had"] = bpdg["had"] / bmg["had"]
BGG = 0.002270; ZF = 0.9783
ZF_TAU = 0.033696 / (0.0837765 / 2.441404)   # B_PDG(Z->tautau) / B_MG5(Z->tautau) (MG5 Gamma_tautau/Gamma_Z(param card))
semilep = F["WF_emt"] * F["WF_had"]; dilep = F["WF_emt"] ** 2
# sample -> (list of factor names, comment). Each factor name must appear at most once per sample (asserted).
S = {
 "S_EW_WHjj_Wlnu": (["WF_em", "BGG"], "P01"), "H_QCD_WHjj_Wlnu": (["WF_em", "BGG"], "P01"), "I_EW_QCD_WHjj": (["WF_em", "BGG"], "P01, signed"),
 "S_EW_WHjj_Wtau": (["WF_tau", "BGG"], "feed-down W->tau nu (D-WH-2); tau leptonic BR is PY8's, not folded"),
 "H_QCD_WHjj_Wtau": (["WF_tau", "BGG"], "feed-down"),
 "T_ttjj_1l": (["WF_semilep"], "no H; two fakes, ME jets are tags"),
 "H_VBF_Hjj": (["BGG"], "no V decay"),
 "H_ttH_1l": (["WF_semilep", "BGG"], "semilep factor applied to whole sample (dilep component differs by -2.9%: uncertainty)"),
 "H_tHq_1l": (["WF_emt", "BGG"], "one leptonic W (top decay)"),
 "H_tHW_1l": (["WF_semilep", "BGG"], "t and W: one leptonic, one hadronic"),
 "H_QCD_ZHjj_ll": (["ZF", "BGG"], "Z->ee/mumu ME"),
 "B_EW_Wggjj": (["WF_emt"], "no H"), "B_QCD_Wggjj": (["WF_emt"], "no H"),
 "B_EW_WggjjFSR": (["WF_emt"], "W->l nu gamma ME decay; ratio Gamma(l nu gamma, cuts)/Gamma_W is inside the chain; WF_emt applied as for l nu"),
 "B_QCD_WggjjFSR": (["WF_emt"], "same"),
 "F_QCD_Wgjj": (["WF_emt"], "fake gamma weight f applied in analysis (not a BR)"), "F_EW_Wgjj": (["WF_emt"], ""),
 "F_QCD_Wgjjj": (["WF_emt"], ""), "F_Wjets_4j": (["WF_emt"], ""),
 "T_tta_1l": (["WF_semilep"], "no H"), "T_ttaa_1l": (["WF_semilep"], "no H"), "T_tWa_1l": (["WF_semilep"], "no H"), "T_tt_1l": (["WF_semilep"], "no H; two fakes"),
 "Q_aajj_nplep": ([], "no decay in ME; non-prompt lepton weight f_l (analysis)"),
 "H_QCD_ZHjj_tautau": (["ZF_TAU", "BGG"], "Z->tautau ME; tau decays by PY8 (leptonic BR is PY8, not folded)"),
 "F_QCD_Zgjj_ll": (["ZF"], "Z->ee/mumu chain, lepton lost"),
 "ZH_frozen_K_EW_ZHjj_lam_p000": (["ZF", "BGG"], "frozen ZH sample reuse, same ZF and BGG as ZH"),
 "ZH_frozen_B_zaajj": (["ZF"], "frozen ZH Zaajj, no H"),
}
val = dict(F, ZF_TAU=ZF_TAU, WF_semilep=semilep, WF_dilep=dilep, BGG=BGG, ZF=ZF)
out = dict(B_MG5=bmg, B_PDG=bpdg, B_PDG_err=bpdg_err, factors=val, samples={})
for s, (fs, c) in S.items():
    assert len(set(fs)) == len(fs), s
    k = 1.0
    for f in fs: k *= val[f]
    out["samples"][s] = dict(factors=fs, k=k, comment=c)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config", "br_ledger.json"), "w"), indent=1)
for f, v in val.items(): print(f"{f:12s} {v:.5f}")
