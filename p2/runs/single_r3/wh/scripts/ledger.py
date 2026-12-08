#!/usr/bin/env python3
"""WH single_r3 per-sample BR ledger + N_MC check (patch 003 of p2/lib/scripts/analysis/final_analysis.py BR/nmc code).
Changes vs lib: (1) W factors WF/WF_tau/WF3/WFhad added (derived below from the MG5 sm-no_b_mass inputs and PDG 2025);
(2) nmc_check enforces N >= max(50k, sigma x BR x 3000 fb^-1) (handoff §1; lib version had no 50k floor);
(3) the assertion 'each decay factor at most once' is extended to W factors.
Run: python3 -P ledger.py  (self-test; prints the ledger table as JSON)."""
import math, json, sys

# ---------------- inputs (sources in wh/reports/01_signal_definition.md §4)
BGG = 0.002270                       # LHCHWG YR4, mH = 125 GeV (as ZH)
ZF = 0.9783                          # ZH: PDG/MG5-LO Z->ee+mumu (frozen ZH value, used for reused ZH samples)
BR_ZLL = 0.033632 + 0.033662         # PDG 2025 Z->ee + mumu
PDG_W = dict(e=0.1071, mu=0.1063, tau=0.1138, had=0.6741)   # PDG 2025 W listing (wh/sources/pdg_w)
# MG5 sm-no_b_mass: aEWM1=132.507, Gf=1.16639e-5, MZ=91.188, WW (param card) = 2.0476 GeV
aEW, Gf, MZ, GW = 1 / 132.507, 1.16639e-5, 91.188, 2.0476
MW = math.sqrt(MZ**2 / 2 + math.sqrt(MZ**4 / 4 - aEW * math.pi * MZ**2 / (Gf * math.sqrt(2))))
G_LNU = (4 * math.pi * aEW / (1 - MW**2 / MZ**2)) * MW / (48 * math.pi)   # tree Gamma(W->l nu), massless lepton
B_MG_L = G_LNU / GW                  # per lepton flavour (tau mass effect ~1e-3, neglected; stated)
B_MG_HAD = 6 * G_LNU / GW            # 2 quark doublets x 3 colours, diagonal CKM, no QCD correction
WF = (PDG_W["e"] + PDG_W["mu"]) / (2 * B_MG_L)
WF_TAU = PDG_W["tau"] / B_MG_L
WF3 = (PDG_W["e"] + PDG_W["mu"] + PDG_W["tau"]) / (3 * B_MG_L)
WF_HAD = PDG_W["had"] / B_MG_HAD
BRF = dict(BGG=BGG, ZF=ZF, BR_ZLL=BR_ZLL, WF=WF, WF_TAU=WF_TAU, WF3=WF3, WF_HAD=WF_HAD, WF2=WF * WF, one=1.0)
W_FACTORS = ("WF", "WF_TAU", "WF3", "WF2")

# ---------------- per-sample ledger: (W/Z/t decay location, H decay location, factors). Each decayed boson counted once.
LEDGER = {
 "S_EW_WHjj_lv":       ("W->e/mu nu in MG5 chain", "H->gg forced PY8 (cond. BR 1)", ["WF", "BGG"]),
 "H_QCD_WHjj_lv":      ("W->e/mu nu in MG5 chain", "H->gg forced PY8", ["WF", "BGG"]),
 "H_EW_WHjj_bcomp_lv": ("W->e/mu nu in MG5 chain (t->Wb inside ME, BR(t->Wb)=1)", "H->gg forced PY8", ["WF", "BGG"]),
 "H_EW_WHjj_taunu":    ("W->tau nu in MG5 chain, tau decays PY8 (BR 1 inclusive)", "H->gg forced PY8", ["WF_TAU", "BGG"]),
 "H_ttH_semilep":      ("t->b W, one W->l nu (e,mu,tau), one W->qq' in MG5", "H->gg forced PY8", ["WF3", "WF_HAD", "BGG"]),
 "H_tHW_1l":           ("one W->l nu (e,mu,tau), one W->qq' in MG5", "H->gg forced PY8", ["WF3", "WF_HAD", "BGG"]),
 "H_VBFH_nolep":       ("no W decay (V->jj inside ME)", "H->gg forced PY8", ["BGG"]),
 "B_EW_Waajj_wp":      ("W->e/mu nu in MG5 chain", "no H", ["WF"]),
 "B_EW_Waajj_wm":      ("W->e/mu nu in MG5 chain", "no H", ["WF"]),
 "B_QCD_Waajj_lv":     ("W->e/mu nu in MG5 chain", "no H", ["WF"]),
 "B_QCD_Waajj_nomjj":  ("W->e/mu nu in MG5 chain", "no H", ["WF"]),
 "F_QCD_lvajj_vbs":    ("l nu in ME (no chain; off-shell W, BR inside ME)", "no H", ["one"]),
 "F_QCD_lvajj_nomjj":  ("l nu in ME (no chain)", "no H", ["one"]),
 "F_EW_lvajj_vbs":     ("l nu in ME (no chain)", "no H", ["one"]),
 "F_Wjj_pilot":        ("W->e/mu nu in MG5 chain", "no H", ["WF"]),
 "T_tta_semilep":      ("one W->l nu (e,mu,tau), one W->qq' in MG5", "no H", ["WF3", "WF_HAD"]),
 "T_ttaa_semilep":     ("one W->l nu (e,mu,tau), one W->qq' in MG5", "no H", ["WF3", "WF_HAD"]),
 "T_tWa_1l":           ("one W->l nu (e,mu,tau), one W->qq' in MG5", "no H", ["WF3", "WF_HAD"]),
 # reused frozen ZH samples (lost-lepton / one-lepton configurations); ZH ledger factors + W factors the ZH ledger omitted
 "ZH:S_EW_ZHjj":       ("Z->ee/mumu in MG5 chain", "H->gg forced PY8", ["ZF", "BGG"]),
 "ZH:H_QCD_ZHjj":      ("Z->ee/mumu in MG5 chain", "H->gg forced PY8", ["ZF", "BGG"]),
 "ZH:H_ggZH":          ("Z->ee/mumu forced PY8", "H->gg forced PY8", ["BR_ZLL", "BGG"]),
 "ZH:H_ttH_dilep":     ("both t->b l nu (e,mu) in MG5", "H->gg forced PY8", ["WF2", "BGG"]),
 "ZH:H_ZH_tautau":     ("Z->tautau in MG5", "H->gg forced PY8", ["BGG"]),
 "ZH:B_Zaajj_vbs":     ("Z->ee/mumu in MG5 chain", "no H", ["ZF"]),
 "ZH:T_tta_dilep":     ("both W->l nu (e,mu) in MG5", "no H", ["WF2"]),
 "ZH:T_tWa_dilep":     ("both W->l nu (e,mu) in MG5", "no H", ["WF2"]),
}

def k_of(sid):
    fac = LEDGER[sid][2]
    nW = sum(fac.count(x) for x in W_FACTORS); nZ = fac.count("ZF") + fac.count("BR_ZLL")
    if fac.count("BGG") > 1 or nZ > 1 or fac.count("WF_HAD") > 1 or nW > 1 or len(fac) != len(set(fac)):
        raise SystemExit(f"BR factor applied twice for {sid}: {fac}")
    return float(math.prod(BRF[x] for x in fac))

def nmc_check(reg, L=3000.0, floor=50000):
    """reg: {sid: dict(N=..., sigma_fb=...)}; enforces N >= max(floor, sigma x k x L). Raises SystemExit on violation."""
    rows, bad = {}, []
    for sid, r in reg.items():
        k = k_of(sid); need = max(floor, r["sigma_fb"] * k * L)
        rows[sid] = dict(N=r["N"], sigma_fb=r["sigma_fb"], k=k, sigmaBRL=r["sigma_fb"] * k * L, N_required=math.ceil(need), ok=r["N"] >= need)
        if r["N"] < need: bad.append(f"{sid}: N={r['N']} < max({floor}, sigma x BR x {L:.0f} = {r['sigma_fb'] * k * L:.0f})")
    if bad: raise SystemExit("N_MC >= max(50k, sigma x BR x L) VIOLATED:\n  " + "\n  ".join(bad))
    return rows

if __name__ == "__main__":
    # self-tests: factor values, double-counting guard, nmc floor
    assert abs(B_MG_L - 0.11114) < 2e-5 and abs(WF - 0.9601) < 2e-4, (B_MG_L, WF)
    LEDGER["_bad"] = ("x", "y", ["WF", "WF3"])
    try: k_of("_bad"); raise AssertionError("double W factor not caught")
    except SystemExit: pass
    del LEDGER["_bad"]
    try: nmc_check({"S_EW_WHjj_lv": dict(N=49999, sigma_fb=13.62)}); raise AssertionError("50k floor not enforced")
    except SystemExit: pass
    assert nmc_check({"S_EW_WHjj_lv": dict(N=50000, sigma_fb=13.62)})["S_EW_WHjj_lv"]["ok"]
    out = dict(MW_GeV=MW, Gamma_lnu_MeV=G_LNU * 1e3, B_MG_per_lepton=B_MG_L, B_MG_had=B_MG_HAD,
               factors={k: v for k, v in BRF.items()}, ledger={s: dict(decay=v[0], h=v[1], factors=v[2], k=k_of(s)) for s, v in LEDGER.items()})
    json.dump(out, sys.stdout, indent=1); print("\nself-tests PASS")
