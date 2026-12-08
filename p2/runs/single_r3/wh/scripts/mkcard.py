#!/usr/bin/env python3
"""Generates WH single_r3 MG5 cards (smoke = interactive LHE run; gridpack = condor gridpack build) from one table.
Run: python3 scripts/mkcard.py   (writes cards/smoke/<name>.mg5 and cards/gridpack/<name>.mg5)"""
import pathlib
D = pathlib.Path(__file__).resolve().parents[1] / "cards"
DEFS = {
 "nob": ["define p = g u c d s u~ c~ d~ s~", "define j = g u c d s u~ c~ d~ s~"],
 "5f":  ["define p = g u c d s b u~ c~ d~ s~ b~", "define j = g u c d s b u~ c~ d~ s~ b~"],
}
LEP = ["define l+ = e+ mu+", "define l- = e- mu-", "define vl = ve vm", "define vl~ = ve~ vm~",
       "define lt+ = e+ mu+ ta+", "define lt- = e- mu- ta-", "define vlt = ve vm vt", "define vlt~ = ve~ vm~ vt~",
       "define jw = u c d s u~ c~ d~ s~", "define bq = b b~", "define q4 = g u c d s u~ c~ d~ s~",
       "define j5 = g u c d s b u~ c~ d~ s~ b~"]
VBS = dict(pta=25, etaa=2.5, draa=0.4, draj=0.4, dral=0.4, mmjj=400, mmaa=100, mmaamax=170)
JET = dict(ptj=20, etaj=5, drjj=0.4, drjl=0.4)
LEPC = dict(ptl=10, etal=2.5)
NOCUT = dict(ptj=0, drjj=0, drjl=0, draj=0, dral=0, draa=0, ptl=0, etal=-1)
S = {}
def add(name, desc, defs, procs, cuts, nev=2000, model="sm-no_b_mass"):
    S[name] = (desc, defs, procs, cuts, nev, model)
# ---- Phase 02 resonant
add("H_EW_WHjj_bcomp_nodecay", "EW (0,4) W+-Hjj with >=1 external b (complement of the no-b signal; contains resonant tHq t->Wb); undecayed, closure vs 5F",
    "5f", ["generate bq j5 > w+ h j5 j5 QCD=0 QED=4", "add process q4 bq > w+ h j5 j5 QCD=0 QED=4", "add process q4 q4 > w+ h bq j5 QCD=0 QED=4",
           "add process bq j5 > w- h j5 j5 QCD=0 QED=4", "add process q4 bq > w- h j5 j5 QCD=0 QED=4", "add process q4 q4 > w- h bq j5 QCD=0 QED=4"], JET, 1000)
add("H_EW_WHjj_bcomp_lv", "EW (0,4) W+-Hjj with >=1 external b, W->e/mu nu in MG5 (resonant bkg; tHq-like, b-veto target)",
    "5f", ["generate bq j5 > w+ h j5 j5 QCD=0 QED=4, w+ > l+ vl", "add process q4 bq > w+ h j5 j5 QCD=0 QED=4, w+ > l+ vl", "add process q4 q4 > w+ h bq j5 QCD=0 QED=4, w+ > l+ vl",
           "add process bq j5 > w- h j5 j5 QCD=0 QED=4, w- > l- vl~", "add process q4 bq > w- h j5 j5 QCD=0 QED=4, w- > l- vl~", "add process q4 q4 > w- h bq j5 QCD=0 QED=4, w- > l- vl~"], JET)
add("H_EW_WHjj_taunu", "EW (0,4) W+-Hjj, W->tau nu in MG5 (tau decayed by PY8), no external b (resonant bkg, tau feed-down)",
    "nob", ["generate p p > w+ h j j QCD=0 QED=4, w+ > ta+ vt", "add process p p > w- h j j QCD=0 QED=4, w- > ta- vt~"], JET)
add("H_ttH_semilep", "ttH, one t->b l nu (l=e,mu,tau), other t->b q q' (resonant bkg)",
    "5f", ["generate p p > t t~ h, (t > b w+, w+ > lt+ vlt), (t~ > b~ w-, w- > jw jw)", "add process p p > t t~ h, (t > b w+, w+ > jw jw), (t~ > b~ w-, w- > lt- vlt~)"],
    dict(ptj=0, drjj=0, drjl=0, cut_decays="False"))
add("H_tHW_1l", "tHW (DR, $$ t t~), exactly one leptonic W (l=e,mu,tau) (resonant bkg)",
    "5f", ["generate p p > t w- h $$ t~, (t > b w+, w+ > lt+ vlt), w- > jw jw", "add process p p > t w- h $$ t~, (t > b w+, w+ > jw jw), w- > lt- vlt~",
           "add process p p > t~ w+ h $$ t, (t~ > b~ w-, w- > lt- vlt~), w+ > jw jw", "add process p p > t~ w+ h $$ t, (t~ > b~ w-, w- > jw jw), w+ > lt+ vlt"],
    dict(ptj=0, drjj=0, drjl=0, cut_decays="False"))
add("H_VBFH_nolep", "EW (0,3) Hjj (VBF H incl. VH, V->jj), H->gg in PY8; enters only via a non-prompt/fake lepton (bound)",
    "nob", ["generate p p > h j j QCD=0 QED=3"], JET)
# ---- Phase 02 continuum prompt (on-shell W decay chain, VBS-biased as ZH Zaajj)
add("B_EW_Waajj_lv", "EW (0,5) W+-aajj, W->e/mu nu decay chain, VBS-biased gen cuts (as ZH B_EW_zaajj_vbs)",
    "nob", ["generate p p > w+ a a j j QCD=0 QED=5, w+ > l+ vl", "add process p p > w- a a j j QCD=0 QED=5, w- > l- vl~"], {**JET, **VBS})
add("B_QCD_Waajj_lv", "QCD (2,3) W+-aajj, W->e/mu nu decay chain, VBS-biased gen cuts",
    "5f", ["generate p p > w+ a a j j QCD=2 QED=3, w+ > l+ vl", "add process p p > w- a a j j QCD=2 QED=3, w- > l- vl~"], {**JET, **VBS})
add("B_QCD_Waajj_nomjj", "twin of B_QCD_Waajj_lv without the generator mjj cut (generator-cut safety, ratio C)",
    "5f", ["generate p p > w+ a a j j QCD=2 QED=3, w+ > l+ vl", "add process p p > w- a a j j QCD=2 QED=3, w- > l- vl~"], {**JET, **VBS, "mmjj": 0})
add("Q_lvaa_0j", "QCD 0j l nu aa without W decay chain (incl. photons from the W-decay lepton), analysis-like photon cuts: off-shell/FSR ratio numerator",
    "5f", ["generate p p > l+ vl a a", "add process p p > l- vl~ a a"], dict(ptl=10, etal=2.5, pta=25, etaa=2.5, draa=0.4, dral=0.4, mmaa=100, mmaamax=170, ptj=0, drjj=0, drjl=0), 1000)
add("Q_waa_0j", "QCD 0j on-shell W aa, W->l nu decay chain: off-shell/FSR ratio denominator (same photon cuts; cut_decays=True so lepton cuts match the numerator)",
    "5f", ["generate p p > w+ a a, w+ > l+ vl", "add process p p > w- a a, w- > l- vl~"], dict(ptl=10, etal=2.5, pta=25, etaa=2.5, draa=0.4, dral=0.4, mmaa=100, mmaamax=170, ptj=0, drjj=0, drjl=0, cut_decays="True"), 1000)
add("B_EW_Waajj_wp", "EW (0,5) W+aajj, W+->l+ nu (charge split of B_EW_Waajj_lv for gridpack integration time), VBS-biased",
    "nob", ["generate p p > w+ a a j j QCD=0 QED=5, w+ > l+ vl"], {**JET, **VBS})
add("B_EW_Waajj_wm", "EW (0,5) W-aajj, W-->l- nu~ (charge split of B_EW_Waajj_lv), VBS-biased",
    "nob", ["generate p p > w- a a j j QCD=0 QED=5, w- > l- vl~"], {**JET, **VBS})
add("S_EW_WHjj_lv", "EW (0,4) W+-Hjj, W->e/mu nu in MG5 decay chain, H undecayed, no external b (SIGNAL production)",
    "nob", ["generate p p > w+ h j j QCD=0 QED=4, w+ > l+ vl", "add process p p > w- h j j QCD=0 QED=4, w- > l- vl~"], JET)
add("H_QCD_WHjj_lv", "QCD (2,2) W+-Hjj, W->e/mu nu in MG5, no external b (resonant bkg, def. a)",
    "nob", ["generate p p > w+ h j j QCD=2 QED=2, w+ > l+ vl", "add process p p > w- h j j QCD=2 QED=2, w- > l- vl~"], JET)
add("V_WH_0j_nodecay", "W+-H 0j undecayed, high-statistics W BR/Breit-Wigner closure (denominator)",
    "5f", ["generate p p > w+ h", "add process p p > w- h"], dict(ptj=0, drjj=0, drjl=0), 20000)
add("V_WH_0j_lv", "W+-H 0j, W->e/mu nu decay chain (bwcutoff default 15), closure numerator",
    "5f", ["generate p p > w+ h, w+ > l+ vl", "add process p p > w- h, w- > l- vl~"], dict(ptj=0, drjj=0, drjl=0), 20000)
add("V_WH_0j_lv_bw50", "as V_WH_0j_lv with bwcutoff 50 (Breit-Wigner truncation test)",
    "5f", ["generate p p > w+ h, w+ > l+ vl", "add process p p > w- h, w- > l- vl~"], dict(ptj=0, drjj=0, drjl=0, bwcutoff=50), 20000)
add("S_EW_WHjj_offshell_nolcut", "EW l nu H j j (0,5) without W chain and WITHOUT lepton cuts (ptl 0, etal -1, drjl 0): like-for-like pole check vs S_EW_WHjj_lv",
    "nob", ["generate p p > l+ vl h j j QCD=0 QED=5", "add process p p > l- vl~ h j j QCD=0 QED=5"], dict(ptj=20, etaj=5, drjj=0.4, drjl=0, ptl=0, etal=-1, drll=0), 1000)
add("Q_aajj_vbs", "QCD (2,2) aa jj, VBS-biased + Higgs window 115<maa<135: sigma input for the gamma gamma + jets x non-prompt-lepton bound",
    "5f", ["generate p p > a a j j QCD=2 QED=2"], {**JET, "pta": 25, "etaa": 2.5, "draa": 0.4, "draj": 0.4, "mmjj": 500, "mmaa": 115, "mmaamax": 135}, 1000)
add("B_QCD_lvaajj_vbs", "QCD (2,4) l nu aa jj WITHOUT W decay chain (includes photons radiated by the W-decay lepton), VBS-biased",
    "5f", ["generate p p > l+ vl a a j j QCD=2 QED=4", "add process p p > l- vl~ a a j j QCD=2 QED=4"], {**JET, **LEPC, **VBS})
add("B_EW_lvaajj_vbs", "EW (0,6) l nu aa jj WITHOUT W decay chain, VBS-biased (feasibility check only)",
    "nob", ["generate p p > l+ vl a a j j QCD=0 QED=6"], {**JET, **LEPC, **VBS})
# ---- Phase 02 fakes
add("F_QCD_lvajj_vbs", "QCD (2,3) l nu a jj (W gamma + jets, j->gamma fake), VBS-biased (pta>25, mmjj>400)",
    "5f", ["generate p p > l+ vl a j j QCD=2 QED=3", "add process p p > l- vl~ a j j QCD=2 QED=3"], {**JET, **LEPC, "pta": 25, "etaa": 2.5, "draj": 0.4, "dral": 0.4, "mmjj": 400})
add("F_QCD_lvajj_nomjj", "twin of F_QCD_lvajj_vbs without generator mjj cut",
    "5f", ["generate p p > l+ vl a j j QCD=2 QED=3", "add process p p > l- vl~ a j j QCD=2 QED=3"], {**JET, **LEPC, "pta": 25, "etaa": 2.5, "draj": 0.4, "dral": 0.4, "mmjj": 0})
add("F_EW_lvajj_vbs", "EW (0,5) l nu a jj, VBS-biased",
    "nob", ["generate p p > l+ vl a j j QCD=0 QED=5", "add process p p > l- vl~ a j j QCD=0 QED=5"], {**JET, **LEPC, "pta": 25, "etaa": 2.5, "draj": 0.4, "dral": 0.4, "mmjj": 400})
add("F_Wjj_pilot", "QCD W(->l nu)+2 partons fixed order, pilot for the W+jets double-fake bound",
    "5f", ["generate p p > w+ j j, w+ > l+ vl", "add process p p > w- j j, w- > l- vl~"], JET, 5000)
add("T_tta_semilep", "tt~a, one t->b l nu (l=e,mu,tau), other hadronic (1 prompt photon; 1 fake)",
    "5f", ["generate p p > t t~ a, (t > b w+, w+ > lt+ vlt), (t~ > b~ w-, w- > jw jw)", "add process p p > t t~ a, (t > b w+, w+ > jw jw), (t~ > b~ w-, w- > lt- vlt~)"],
    dict(ptj=0, drjj=0, drjl=0, draj=0, pta=15, etaa=2.5, draa=0, dral=0, cut_decays="False"))
add("T_ttaa_semilep", "tt~aa semileptonic (prompt), 90<maa<190",
    "5f", ["generate p p > t t~ a a, (t > b w+, w+ > lt+ vlt), (t~ > b~ w-, w- > jw jw)", "add process p p > t t~ a a, (t > b w+, w+ > jw jw), (t~ > b~ w-, w- > lt- vlt~)"],
    dict(ptj=0, drjj=0, drjl=0, draj=0, pta=15, etaa=2.5, draa=0.4, dral=0, mmaa=90, mmaamax=190, cut_decays="False"))
add("T_tWa_1l", "tW gamma (DR), exactly one leptonic W (l=e,mu,tau)",
    "5f", ["generate p p > t w- a $$ t~, (t > b w+, w+ > lt+ vlt), w- > jw jw", "add process p p > t w- a $$ t~, (t > b w+, w+ > jw jw), w- > lt- vlt~",
           "add process p p > t~ w+ a $$ t, (t~ > b~ w-, w- > lt- vlt~), w+ > jw jw", "add process p p > t~ w+ a $$ t, (t~ > b~ w-, w- > jw jw), w+ > lt+ vlt"],
    dict(ptj=0, drjj=0, drjl=0, draj=0, pta=15, etaa=2.5, draa=0, dral=0, cut_decays="False"))

def render(name, mode):
    desc, defs, procs, cuts, nev, model = S[name]
    out = [f"# WH single_r3 {mode} card: {name} -- {desc}", "# OUTDIR/SEED substituted by the runner. UNVALIDATED until wh/reports/03 says otherwise.",
           "set automatic_html_opening False", "set auto_update 0", "set nb_core 4", "set run_mode 2", "set lhapdf_py3 lhapdf-config",
           f"import model {model}", *DEFS[defs], *LEP, *procs, "output OUTDIR -nojpeg", "launch OUTDIR", "0",
           "set run_card ebeam1 6800", "set run_card ebeam2 6800", "set run_card pdlabel lhapdf", "set run_card lhaid 303600",
           "set run_card maxjetflavor 5", "set run_card asrwgtflavor 5", "set run_card use_syst True",
           f"set run_card gridpack {'True' if mode == 'gridpack' else 'False'}", f"set run_card nevents {nev}"]
    c = {"cut_decays": "False", **cuts}
    out += [f"set run_card {k} {v}" for k, v in c.items()]
    out += ["set run_card dynamical_scale_choice 3", "set run_card iseed SEED", "done"]
    return "\n".join(out) + "\n"
if __name__ == "__main__":
    for n in S:
        for mode, sub in (("smoke", "smoke"), ("gridpack", "gridpack")):
            f = D / sub / f"{n}.mg5"
            if mode == "smoke" and f.exists() and n in ("S_EW_WHjj_lv", "H_QCD_WHjj_lv"): continue
            f.write_text(render(n, mode))
    print(len(S), "cards x2 written")
