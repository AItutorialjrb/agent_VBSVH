#!/usr/bin/env python3
"""Generate MG5 cards (OUTDIR/SEED placeholders substituted by scripts/mg5_run.sh / make_gridpack.sh).
Header mirrors the frozen-ZH cards (lib/ cards, cards/phase03_smoke) so stack/PDF/scale conventions are identical."""
import os
HDR = """# {name}: {desc}
# UNVALIDATED until reports/03_generation_validation.md says otherwise (multi_r3 WH).
set automatic_html_opening False
set auto_update 0
set nb_core 4
set run_mode 2
set lhapdf_py3 lhapdf-config
import model sm-no_b_mass
define p = g u c d s b u~ c~ d~ s~ b~
define j = g u c d s b u~ c~ d~ s~ b~
define q = u c d s u~ c~ d~ s~
define l+ = e+ mu+
define l- = e- mu-
define vl = ve vm
define vl~ = ve~ vm~
"""
BASE = dict(ebeam1=6800, ebeam2=6800, pdlabel="lhapdf", lhaid=303600, maxjetflavor=5, asrwgtflavor=5,
            use_syst="True", dynamical_scale_choice=3)
def card(name, desc, gen, cuts, nev, gridpack, extra_hdr=""):
    s = HDR.format(name=name, desc=desc) + extra_hdr + "\n".join(gen) + "\noutput OUTDIR -nojpeg\nlaunch OUTDIR\n0\n"
    c = dict(BASE); c.update(cuts); c.update(gridpack=str(gridpack), nevents=nev, iseed="SEED")
    s += "".join(f"set run_card {k} {v}\n" for k, v in c.items()) + "done\n"
    return s
JJ = dict(ptj=20, etaj=5, drjj=0.4)             # as frozen ZH signal generation
JJ0 = dict(ptj=0, drjj=0, draj=0, dral=0, drjl=0)
OUT = {}
# --- signal-process definition cards (W undecayed: sigma only) ---
for ch, w in (("p", "w+"), ("m", "w-")):
    OUT[f"smoke/ew_w{ch}hjj_nodecay"] = card(f"ew_w{ch}hjj_nodecay", f"EW {w} H j j, (QCD,QED)=(0,4), W and H undecayed", [f"generate p p > {w} h j j QCD=0 QED=4"], dict(JJ, cut_decays="False"), 500, False)
    OUT[f"smoke/qcd_w{ch}hjj_nodecay"] = card(f"qcd_w{ch}hjj_nodecay", f"QCD {w} H j j, (QCD,QED)=(2,2), undecayed", [f"generate p p > {w} h j j QCD=2 QED=2"], dict(JJ, cut_decays="False"), 500, False)
    OUT[f"smoke/int_w{ch}hjj_nodecay"] = card(f"int_w{ch}hjj_nodecay", f"EW x QCD interference {w} H j j (squared orders QCD^2==2 QED^2==6), sigma only", [f"generate p p > {w} h j j QCD^2==2 QED^2==6"], dict(JJ, cut_decays="False"), 100, False)
# W decayed in the ME chain, both charges (W+ and W-): the signal / resonant-background production cards
def wdec(order, tag):
    return [f"generate p p > w+ h j j {order}, w+ > l+ vl", f"add process p p > w- h j j {order}, w- > l- vl~"]
for tag, order, desc in (("ew", "QCD=0 QED=4", "EW (0,4)"), ("qcd", "QCD=2 QED=2", "QCD (2,2)")):
    nm = {"ew": "S_EW_WHjj", "qcd": "H_QCD_WHjj"}[tag]
    OUT[f"smoke/{tag}_whjj_wlnu"] = card(f"{tag}_whjj_wlnu", f"{desc} W+/-Hjj, W->e/mu nu in ME chain, H undecayed (forced to gamma gamma in PY8)", wdec(order, tag), dict(JJ, cut_decays="False"), 1000, True)
    OUT[f"prod/{nm}"] = card(nm, f"{desc} W+/-Hjj gridpack card", wdec(order, tag), dict(JJ, cut_decays="False"), 2000, True)
# W-decay width check: W+ H (0 jets) with and without the decay (sigma ratio vs analytic Gamma(W->l nu)/Gamma_W)
OUT["smoke/wh_0j_nodecay"] = card("wh_0j_nodecay", "W+ H, no decay, sigma for the W branching-ratio closure", ["generate p p > w+ h"], dict(JJ0, cut_decays="False"), 500, False)
OUT["smoke/wh_0j_wlnu"] = card("wh_0j_wlnu", "W+ H, W+ > l+ vl in ME", ["generate p p > w+ h, w+ > l+ vl"], dict(JJ0, cut_decays="False"), 500, False)
# off-shell cross-check (0,5): l+ vl H j j without a required W
OUT["smoke/ew_lvhjj_offshell"] = card("ew_lvhjj_offshell", "EW l v H j j (0,5), no W required (off-shell/non-resonant check, never added to signal)", ["generate p p > l+ vl h j j QCD=0 QED=5", "add process p p > l- vl~ h j j QCD=0 QED=5"], dict(JJ, ptl=0, cut_decays="False"), 200, False)
OUT["smoke/ew_wphjj_noVs"] = card("ew_wphjj_noVs", "DIAGNOSTIC ONLY (gauge-dependent label): EW W+ H j j with s-channel W/Z propagators vetoed ($ w+ w- z)", ["generate p p > w+ h j j QCD=0 QED=4 $ w+ w- z"], dict(JJ, cut_decays="False"), 200, False)
OUT["smoke/wh_0j_wlnu_bw100"] = card("wh_0j_wlnu_bw100", "W+ H, W+ > l+ vl in ME, bwcutoff 100 (diagnostic of BW truncation in the BR closure)", ["generate p p > w+ h, w+ > l+ vl"], dict(JJ0, cut_decays="False", bwcutoff=100), 500, False)
OUT["smoke/wh_0j_wlnu_bw5"] = card("wh_0j_wlnu_bw5", "W+ H, W+ > l+ vl in ME, bwcutoff 5 (diagnostic)", ["generate p p > w+ h, w+ > l+ vl"], dict(JJ0, cut_decays="False", bwcutoff=5), 500, False)
OUT["smoke/wh_0j_nodecay_s4"] = card("wh_0j_nodecay_s4", "W+ H undecayed, dynamical_scale_choice 4 (sqrt(shat), identical for decayed/undecayed): scale-matched BR closure", ["generate p p > w+ h"], dict(JJ0, cut_decays="False", dynamical_scale_choice=4), 500, False)
OUT["smoke/wh_0j_wlnu_s4"] = card("wh_0j_wlnu_s4", "W+ H, W+ > l+ vl, dynamical_scale_choice 4: scale-matched BR closure", ["generate p p > w+ h, w+ > l+ vl"], dict(JJ0, cut_decays="False", dynamical_scale_choice=4), 500, False)
OUT["smoke/wjjjj_sigma"] = card("wjjjj_sigma", "W+4j LO sigma only (W->l nu), upper-bound input for the W+jets double-fake estimate (may time out interactively)", ["generate p p > l+ vl j j j j", "add process p p > l- vl~ j j j j"], dict(ptj=25, etaj=4.7, drjj=0.4, ptl=10, cut_decays="False"), 100, False)
OUT["smoke/ew_lvhjj_offshell_s4"] = card("ew_lvhjj_offshell_s4", "off-shell l v H j j (0,5), dynamical_scale_choice 4 for scale-matched comparison with the on-shell chain", ["generate p p > l+ vl h j j QCD=0 QED=5", "add process p p > l- vl~ h j j QCD=0 QED=5"], dict(JJ, ptl=0, cut_decays="False", dynamical_scale_choice=4), 200, False)
OUT["smoke/ew_whjj_wlnu_s4"] = card("ew_whjj_wlnu_s4", "on-shell chain W+-Hjj W->l nu, dynamical_scale_choice 4 (scale-matched comparison; sigma only)", wdec("QCD=0 QED=4", "ew"), dict(JJ, cut_decays="False", dynamical_scale_choice=4), 200, False)
# --- background proxies (sigma ranking pilots; production cards are Phase 04) ---
PH = dict(pta=20, etaa=2.5, dral=0.4, draj=0.4, ptl=10, etal=2.5)
OUT["smoke/waa_0j"] = card("waa_0j", "W gamma gamma 0j LO (W->e/mu nu), no H: sample-type test (direct photons, generic PY8)", ["generate p p > l+ vl a a", "add process p p > l- vl~ a a"], dict(PH, ptj=0, drjj=0, mmaa=90, mmaamax=190, cut_decays="False"), 500, False)
OUT["prod/B_QCD_Waa_0j"] = card("B_QCD_Waa_0j", "W gamma gamma 0j gridpack (sample-type test job)", ["generate p p > l+ vl a a", "add process p p > l- vl~ a a"], dict(PH, ptj=0, drjj=0, mmaa=90, mmaamax=190, cut_decays="False"), 2000, True)
OUT["smoke/waajj_ew_onshellW"] = card("waajj_ew_onshellW", "EW W gamma gamma j j (0,5), on-shell W->l nu in ME", ["generate p p > w+ a a j j QCD=0 QED=5, w+ > l+ vl", "add process p p > w- a a j j QCD=0 QED=5, w- > l- vl~"], dict(PH, ptj=20, etaj=5, drjj=0.4, mmaa=100, mmaamax=170, cut_decays="False"), 200, False)
OUT["smoke/waajj_qcd_onshellW"] = card("waajj_qcd_onshellW", "QCD W gamma gamma j j (2,3), on-shell W->l nu in ME", ["generate p p > w+ a a j j QCD=2 QED=3, w+ > l+ vl", "add process p p > w- a a j j QCD=2 QED=3, w- > l- vl~"], dict(PH, ptj=20, etaj=5, drjj=0.4, mmaa=100, mmaamax=170, cut_decays="False"), 200, False)
TT1 = ["generate p p > t t~ {X}, (t > b w+, w+ > l+ vl), (t~ > b~ w-, w- > q q)", "add process p p > t t~ {X}, (t > b w+, w+ > q q), (t~ > b~ w-, w- > l- vl~)"]
for nm, X, cuts in (("H_ttH_1l", "h", dict(JJ0)), ("T_tta_1l", "a", dict(JJ0, pta=20, etaa=2.5)), ("T_ttaa_1l", "a a", dict(JJ0, pta=20, etaa=2.5, mmaa=90, mmaamax=190))):
    gen = [g.format(X=X) for g in TT1]
    for pre in ("smoke", "prod"):
        if pre == "prod" and nm != "H_ttH_1l": continue
        OUT[f"{pre}/{nm}"] = card(nm, f"{nm}: single-lepton ttbar+X, t decays in ME", gen, dict(cuts, cut_decays="False"), 2000 if pre == "prod" else 300, pre == "prod")
OUT["smoke/T_tWa_1l"] = card("T_tWa_1l", "tW gamma single-lepton (one W->l nu, other W hadronic), DR-type $$ t~ removal", [
    "generate p p > t w- a $$ t~, (t > b w+, w+ > l+ vl), w- > q q", "add process p p > t w- a $$ t~, (t > b w+, w+ > q q), w- > l- vl~",
    "add process p p > t~ w+ a $$ t, (t~ > b~ w-, w- > l- vl~), w+ > q q", "add process p p > t~ w+ a $$ t, (t~ > b~ w-, w- > q q), w+ > l+ vl"],
    dict(JJ0, pta=20, etaa=2.5, cut_decays="False"), 300, False)
# jet->gamma / non-prompt-lepton pilot sigmas (generator-level cuts, fixed-order)
OUT["smoke/wjj_pilot"] = card("wjj_pilot", "W+2j LO (W->l nu), pilot for the j->gamma double-fake bound", ["generate p p > l+ vl j j", "add process p p > l- vl~ j j"], dict(JJ, ptl=10, cut_decays="False"), 5000, False)
OUT["smoke/wajj_pilot"] = card("wajj_pilot", "W gamma + 2j LO (W->l nu), pilot for the single-fake bound", ["generate p p > l+ vl a j j", "add process p p > l- vl~ a j j"], dict(JJ, pta=20, etaa=2.5, dral=0.4, draj=0.4, ptl=10, cut_decays="False"), 5000, False)
OUT["smoke/aajj_pilot"] = card("aajj_pilot", "gamma gamma + 2j LO (QCD, no lepton), sigma for the non-prompt-lepton bound", ["generate p p > a a j j"], dict(JJ, pta=20, etaa=2.5, dral=0.4, draj=0.4, mmaa=90, mmaamax=190, cut_decays="False"), 500, False)
OUT["smoke/zajj_ee_pilot"] = card("zajj_ee_pilot", "Z gamma + 2j LO (Z->e+e-), pilot for e->gamma single-lepton feed", ["generate p p > e+ e- a j j"], dict(JJ, pta=20, etaa=2.5, dral=0.4, draj=0.4, ptl=10, etal=2.5, mmll=50, cut_decays="False"), 5000, False)
for k, v in OUT.items():
    os.makedirs(os.path.join("cards", os.path.dirname(k)), exist_ok=True)
    open(os.path.join("cards", k + ".mg5"), "w").write(v)
print(len(OUT), "cards written")
