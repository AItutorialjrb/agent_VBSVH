#!/usr/bin/env python3
"""Generate Phase-02 WH background cards (production-intent + parse + validation variants) from one table.
Outputs (all UNVALIDATED until reports/02_background_overlap.md says otherwise):
  cards/phase02/prod/<name>.mg5   gridpack-style production-intent card (OUTDIR/SEED placeholders)
  cards/phase02/parse/<name>.mg5  same without output/launch (parse audit only)
  cards/phase02/val/<name>.mg5    short LO validation: gridpack False, 500 events, req_acc 0.05 (validation only)
Usage: make_cards_p02.py   (idempotent, overwrites only cards/phase02)"""
import os, json
WH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
reg = json.load(open(os.path.join(WH, "config", "sample_registry.json")))

HEAD = """# WH Phase 02 card {name} -- {desc}
# UNVALIDATED until reports/02_background_overlap.md; OUTDIR/SEED substituted by scripts/mg5_run_p02.sh (validation) or the Phase-04 gridpack script.
set automatic_html_opening False
set auto_update 0
set nb_core 4
set run_mode 2
set lhapdf_py3 lhapdf-config
import model sm-no_b_mass
"""
DEF5 = """define p = g u c d s b u~ c~ d~ s~ b~
define j = g u c d s b u~ c~ d~ s~ b~
"""
DEF4EW = """define p = u c d s u~ c~ d~ s~
define j = u c d s u~ c~ d~ s~
"""
DEFL = """define lt+ = e+ mu+ ta+
define lt- = e- mu- ta-
define vlt = ve vm vt
define vlt~ = ve~ vm~ vt~
define q = u c d s u~ c~ d~ s~
"""
BASE = dict(ebeam1=6800, ebeam2=6800, pdlabel="lhapdf", lhaid=303600, maxjetflavor=5, asrwgtflavor=5,
            use_syst="True", dynamical_scale_choice=3, cut_decays="False", gridpack="True", nevents=2000)

def cuts(**kw):
    d = dict(BASE); d.update(kw); return d

PHO = dict(pta=25, etaa=2.5, draa=0.4, draj=0.4, dral=0.4)
JET = dict(ptj=20, etaj=5, drjj=0.4)
WGG = dict(PHO, **JET, mmaa=100, mmaamax=170)
TOPLEP = "(t > b w+, w+ > lt+ vlt)"; TOPHAD = "(t > b w+, w+ > q q)"
TBLEP = "(t~ > b~ w-, w- > lt- vlt~)"; TBHAD = "(t~ > b~ w-, w- > q q)"

S = {}
def add(name, desc, defs, procs, cut, mmjj=None):
    c = cuts(**cut)
    S[name] = dict(desc=desc, defs=defs, procs=procs, cuts=c)

W = lambda lines: lines
def wchg(prod, orders, dec_p="w+ > lt+ vlt", dec_m="w- > lt- vlt~", extra=""):
    return [f"generate p p > w+ {prod} {orders}, {dec_p}", f"add process p p > w- {prod} {orders}, {dec_m}"]

# --- resonant / signal-like (Phase 01 samples re-stated for registry; feed-down D-WH-2)
add("S_EW_WHjj_Wtau", "EW W+-Hjj (0,4) with W->tau nu in ME (feed-down sample, D-WH-2); tau decays in PY8, H->aa forced in PY8",
    DEF5 + DEFL, ["generate p p > w+ h j j QCD=0 QED=4, w+ > ta+ vt", "add process p p > w- h j j QCD=0 QED=4, w- > ta- vt~"], cuts(**JET))
add("H_QCD_WHjj_Wtau", "QCD W+-Hjj (2,2) with W->tau nu (feed-down of resonant QCD background)",
    DEF5 + DEFL, ["generate p p > w+ h j j QCD=2 QED=2, w+ > ta+ vt", "add process p p > w- h j j QCD=2 QED=2, w- > ta- vt~"], cuts(**JET))
add("H_ttH_1l", "ttH, t/tbar -> b W, single-lepton (one W->l nu with l=e,mu,tau, other W->qq) and dilepton (lost lepton); H->aa forced in PY8",
    DEF5 + DEFL,
    [f"generate p p > t t~ h, {TOPLEP}, {TBHAD}", f"add process p p > t t~ h, {TOPHAD}, {TBLEP}", f"add process p p > t t~ h, {TOPLEP}, {TBLEP}"],
    cuts(ptj=0, drjj=0, drjl=0, draj=0))
add("H_tHq_1l", "tHq (5F, w+w- exchange only), top -> b l nu (single lepton); H->aa in PY8",
    DEF5 + DEFL,
    ["generate p p > t h j $$ w+ w-, (t > b w+, w+ > lt+ vlt)", "add process p p > t~ h j $$ w+ w-, (t~ > b~ w-, w- > lt- vlt~)"],
    cuts(ptj=20, etaj=5, drjj=0.4))
add("H_tHW_1l", "tHW (5F, t~ resonance removed by $$ t~), single-lepton configs (t->lnu,W->qq) and (t->qq,W->lnu); H->aa in PY8",
    DEF5 + DEFL,
    [f"generate p p > t w- h $$ t~, {TOPLEP}, w- > q q", f"add process p p > t w- h $$ t~, {TOPHAD}, w- > lt- vlt~",
     f"add process p p > t~ w+ h $$ t, {TBLEP}, w+ > q q", f"add process p p > t~ w+ h $$ t, {TBHAD}, w+ > lt+ vlt"],
    cuts(ptj=0, drjj=0, drjl=0, draj=0))
add("H_QCD_ZHjj_ll", "QCD ZHjj (2,2), Z -> e e/mu mu in ME with NO lepton cuts (lost-lepton background), H->aa in PY8; no mjj cut (twin issue: ZH 64% for QCD)",
    DEF5 + "define l+ = e+ mu+\ndefine l- = e- mu-\n",
    ["generate p p > z h j j QCD=2 QED=2, z > l+ l-"], cuts(**JET))
add("H_VBF_Hjj", "EW (0,3) VBF H jj, H undecayed in LHE, H->aa forced in PY8; other-Higgs-mode bound with non-prompt lepton (conditional production)",
    DEF4EW, ["generate p p > h j j QCD=0 QED=3"], cuts(**JET))
add("H_QCD_ZHjj_tautau", "QCD ZHjj (2,2), Z -> tau tau in ME (tau decays in PY8; one tau -> l nu gives lepton + real MET: WH-like), H->aa in PY8; no mjj cut",
    DEF5 + "define l+ = e+ mu+\ndefine l- = e- mu-\n", ["generate p p > z h j j QCD=2 QED=2, z > ta+ ta-"], cuts(**JET))
# --- prompt W gamma gamma jj
for nm, mj, tag in (("biased", 400, "VBS-biased generation mmjj>400"), ("nomjj", 0, "no mmjj cut (twin)")):
    add(f"B_EW_Wggjj_{nm}", f"EW (0,5) W gamma gamma jj, 4F, W->l nu (e,mu,tau) in ME, {tag}",
        DEF4EW + DEFL, wchg("a a j j", "QCD=0 QED=5"), dict(WGG, mmjj=mj))
    add(f"B_QCD_Wggjj_{nm}", f"QCD (2,3) W gamma gamma jj, 5F, W->l nu (e,mu,tau) in ME, {tag}",
        DEF5 + DEFL, wchg("a a j j", "QCD=2 QED=3"), dict(WGG, mmjj=mj))
# W-decay-FSR photon completion (ISR gamma in ME + FSR gamma in W decay chain); cut_decays True so ptl/etal/pta/dral act on decay products
FSRC = dict(PHO, **JET, mmaa=100, mmaamax=170, ptl=10, etal=2.5, cut_decays="True")
add("B_EW_WggjjFSR_biased", "EW (0,4)xFSR: W a j j with W -> l nu a in the decay chain (photon from W decay), cut_decays True, mmjj>400",
    DEF4EW + DEFL, wchg("a j j", "QCD=0 QED=4", "w+ > lt+ vlt a", "w- > lt- vlt~ a"), dict(FSRC, mmjj=400))
add("B_QCD_WggjjFSR_biased", "QCD (2,2)xFSR: W a j j with W -> l nu a in the decay chain, cut_decays True, mmjj>400",
    DEF5 + DEFL, wchg("a j j", "QCD=2 QED=2", "w+ > lt+ vlt a", "w- > lt- vlt~ a"), dict(FSRC, mmjj=400))
# --- W gamma + jets (one j->gamma fake, direct Delphes)
WG = dict(PHO, **JET)
for nm, mj, tag in (("biased", 400, "mmjj>400"), ("nomjj", 0, "no mmjj cut (twin)")):
    add(f"F_QCD_Wgjj_{nm}", f"QCD (2,2) W gamma jj, W->l nu (e,mu,tau); fake photon from jet in Delphes; {tag}",
        DEF5 + DEFL, wchg("a j j", "QCD=2 QED=2"), dict(WG, mmjj=mj))
    add(f"F_EW_Wgjj_{nm}", f"EW (0,4) W gamma jj, 4F, W->l nu; fake photon from jet in Delphes; {tag}",
        DEF4EW + DEFL, wchg("a j j", "QCD=0 QED=4"), dict(WG, mmjj=mj))
add("F_QCD_Wgjjj", "QCD (3,2) W gamma jjj, fixed order, W->l nu: 3-jet topology (2 VBS tags + 1 jet faking a photon); no mjj cut (all-pair cut would remove fake-source pair)",
    DEF5 + DEFL, wchg("a j j j", "QCD=3 QED=2"), dict(WG, ptj=25))
# --- W+jets double fake
add("F_Wjets_4j", "QCD (4,0..) W + 4 jets, W->l nu; two jets fake photons, two are VBS tags; no mjj cut; bound/production candidate",
    DEF5 + DEFL, wchg("j j j j", "QCD=4"), dict(ptj=25, etaj=5, drjj=0.4))
# --- top
add("T_tta_1l", "ttbar gamma, single lepton (one W->l nu e,mu,tau, other W->qq) + dilepton lost-lepton; photon from ME only",
    DEF5 + DEFL,
    [f"generate p p > t t~ a, {TOPLEP}, {TBHAD}", f"add process p p > t t~ a, {TOPHAD}, {TBLEP}", f"add process p p > t t~ a, {TOPLEP}, {TBLEP}"],
    cuts(ptj=0, drjj=0, drjl=0, draj=0, pta=15, etaa=2.5, draa=0, dral=0))
add("T_ttaa_1l", "ttbar gamma gamma, single lepton + dilepton; mmaa 90-190 (ZH)",
    DEF5 + DEFL,
    [f"generate p p > t t~ a a, {TOPLEP}, {TBHAD}", f"add process p p > t t~ a a, {TOPHAD}, {TBLEP}", f"add process p p > t t~ a a, {TOPLEP}, {TBLEP}"],
    cuts(ptj=0, drjj=0, drjl=0, draj=0, pta=15, etaa=2.5, draa=0.4, dral=0, mmaa=90, mmaamax=190))
add("T_tWa_1l", "t W gamma (DR: $$ t~ / $$ t), single-lepton configs",
    DEF5 + DEFL,
    [f"generate p p > t w- a $$ t~, {TOPLEP}, w- > q q", f"add process p p > t w- a $$ t~, {TOPHAD}, w- > lt- vlt~",
     f"add process p p > t~ w+ a $$ t, {TBLEP}, w+ > q q", f"add process p p > t~ w+ a $$ t, {TBHAD}, w+ > lt+ vlt"],
    cuts(ptj=0, drjj=0, drjl=0, draj=0, pta=15, etaa=2.5, draa=0, dral=0))
add("T_tt_1l", "ttbar single lepton (two jets faking photons); bound / filtered-production candidate",
    DEF5 + DEFL,
    [f"generate p p > t t~, {TOPLEP}, {TBHAD}", f"add process p p > t t~, {TOPHAD}, {TBLEP}"],
    cuts(ptj=0, drjj=0, drjl=0, draj=0))
add("T_ttjj_1l", "ttbar + 2 ME jets (QCD 4), single lepton (W->l nu one side, W->qq other); two jets fake photons, ME jets are VBS tags; no mmjj cut",
    DEF5 + DEFL,
    [f"generate p p > t t~ j j QCD=4 QED=0, {TOPLEP}, {TBHAD}", f"add process p p > t t~ j j QCD=4 QED=0, {TOPHAD}, {TBLEP}"],
    cuts(ptj=25, etaj=5, drjj=0.4, drjl=0, draj=0))
# --- QCD gamma gamma + jets with non-prompt lepton (bound)
add("Q_aajj_nplep", "QCD (2,..) gamma gamma j j, VBS-biased; non-prompt lepton applied as event weight f_l (bound)",
    DEF5, ["generate p p > a a j j QCD=2 QED=2"], dict(WGG, mmjj=400))
# --- Z gamma jj lost lepton + fake photon (decay chain, no lepton cuts)
ZG = dict(PHO, **JET)
for nm, mj, tag in (("biased", 400, "mmjj>400"), ("nomjj", 0, "no mmjj cut (twin)")):
    add(f"F_QCD_Zgjj_ll_{nm}", f"QCD (2,2) Z gamma jj, Z->ee/mumu in ME chain with NO lepton cuts (lost lepton) + fake photon; {tag}",
        DEF5 + "define l+ = e+ mu+\ndefine l- = e- mu-\n", ["generate p p > z a j j QCD=2 QED=2, z > l+ l-"], dict(ZG, mmjj=mj))

def render(name, spec, mode):
    t = HEAD.format(name=name, desc=spec["desc"]) + spec["defs"]
    t += "\n".join(spec["procs"]) + "\n"
    if mode == "parse":
        return t
    t += "output OUTDIR -nojpeg\nlaunch OUTDIR\n0\n"
    c = dict(spec["cuts"])
    if mode == "val":
        c["gridpack"] = "False"; c["nevents"] = 500; c["req_acc"] = 0.05
    for k, v in c.items():
        t += f"set run_card {k} {v}\n"
    t += f"set run_card iseed SEED\ndone\n"
    return t

for sub in ("prod", "parse", "val"):
    os.makedirs(os.path.join(WH, "cards", "phase02", sub), exist_ok=True)
for name, spec in S.items():
    for sub, mode in (("prod", "prod"), ("parse", "parse"), ("val", "val")):
        open(os.path.join(WH, "cards", "phase02", sub, name + ".mg5"), "w").write(render(name, spec, mode))
json.dump({k: dict(desc=v["desc"], procs=v["procs"], cuts=v["cuts"]) for k, v in S.items()},
          open(os.path.join(WH, "config", "phase02_cards.json"), "w"), indent=1)
print(len(S), "samples:", " ".join(S))
