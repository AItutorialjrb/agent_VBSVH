#!/bin/bash
# E1 gridpack cards (13 TeV calibration samples, P2). Writes cards/e1/<sample>.mg5 ; OUTDIR/SEED substituted by lib make_gridpack.sh. UNVALIDATED until gridpack + test job pass.
cd "$(dirname "$0")/../.."
HD='# E1 P2 13 TeV card (CMS-SMP-19-013 calibration). UNVALIDATED until gridpack + test job pass. OUTDIR/SEED substituted by runner.
set automatic_html_opening False
set auto_update 0
set nb_core 4
set run_mode 2
set lhapdf_py3 lhapdf-config
import model sm-no_b_mass
define p = g u c d s b u~ c~ d~ s~ b~
define j = g u c d s b u~ c~ d~ s~ b~
define l+ = e+ mu+
define l- = e- mu-
define vl = ve vm
define vl~ = ve~ vm~
define q = u c d s u~ c~ d~ s~'
COMMON='set run_card ebeam1 6500
set run_card ebeam2 6500
set run_card pdlabel lhapdf
set run_card lhaid 303600
set run_card maxjetflavor 5
set run_card asrwgtflavor 5
set run_card use_syst False
set run_card cut_decays False
set run_card gridpack True
set run_card nevents 2000'
mk(){ { echo "$HD"; echo "$2"; echo "output OUTDIR -nojpeg"; echo "launch OUTDIR"; echo 0; echo "$COMMON"; echo "$3"; echo "set run_card iseed SEED"; echo done; } > cards/e1/$1.mg5; }
MLM='set run_card ickkw 1
set run_card xqcut 10
set run_card ptj 10
set run_card drjj 0
set run_card drjl 0
set run_card dynamical_scale_choice -1'
mk Wa13 "generate p p > l+ vl a QED=3 @0
add process p p > l+ vl a j QED=3 @1
add process p p > l+ vl a j j QED=3 @2
add process p p > l- vl~ a QED=3 @0
add process p p > l- vl~ a j QED=3 @1
add process p p > l- vl~ a j j QED=3 @2" "$MLM
set run_card pta 15
set run_card etaa 2.5
set run_card draj 0.4
set run_card dral 0.4
set run_card ptl 25
set run_card etal 2.5"
mk Zlla13 "generate p p > l+ l- a QED=3 @0
add process p p > l+ l- a j QED=3 @1
add process p p > l+ l- a j j QED=3 @2" "$MLM
set run_card pta 15
set run_card etaa 2.5
set run_card draj 0.4
set run_card dral 0.4
set run_card ptl 12
set run_card etal 2.5
set run_card mmll 40"
mk Wjj13 "generate p p > l+ vl j j QED=2
add process p p > l- vl~ j j QED=2" "set run_card ptj 20
set run_card etaj 5
set run_card drjj 0.4
set run_card drjl 0.4
set run_card ptl 25
set run_card etal 2.5
set run_card dynamical_scale_choice 3"
mk Zjj13 "generate p p > l+ l- j j QED=2" "set run_card ptj 20
set run_card etaj 5
set run_card drjj 0.4
set run_card drjl 0.4
set run_card ptl 12
set run_card etal 2.5
set run_card mmll 40
set run_card dynamical_scale_choice 3"
TOPS='set run_card ptj 0
set run_card drjj 0
set run_card drjl 0
set run_card draj 0
set run_card dynamical_scale_choice 3
set run_card pta 15
set run_card etaa 2.5
set run_card draa 0
set run_card dral 0'
mk tta1l13 "generate p p > t t~ a, (t > b w+, w+ > l+ vl), (t~ > b~ w-, w- > q q)
add process p p > t t~ a, (t > b w+, w+ > q q), (t~ > b~ w-, w- > l- vl~)" "$TOPS"
mk tta2l13 "generate p p > t t~ a, (t > b w+, w+ > l+ vl), (t~ > b~ w-, w- > l- vl~)" "$TOPS"
echo ok
