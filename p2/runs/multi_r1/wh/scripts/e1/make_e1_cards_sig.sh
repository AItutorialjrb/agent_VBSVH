#!/bin/bash
# E1-D13(a) prompt-closure cards: 13 TeV W gamma gamma and Z gamma gamma (LO, no ME jets), CMS-like generator cuts. UNVALIDATED until gridpack + test.
cd "$(dirname "$0")/../.."
HD=$(sed -n '1,13p' cards/e1/Wa13.mg5 | sed '1s/.*/# E1 P2b prompt-closure card (V gamma gamma, 13 TeV). UNVALIDATED until gridpack + test job pass. OUTDIR\/SEED substituted by runner./')
COMMON=$(sed -n '/^set run_card ebeam1/,/^set run_card nevents 2000/p' cards/e1/Wa13.mg5)
mk(){ { echo "$HD"; echo "$2"; echo "output OUTDIR -nojpeg"; echo "launch OUTDIR"; echo 0; echo "$COMMON"; echo "$3"; echo "set run_card iseed SEED"; echo done; } > cards/e1/$1.mg5; }
mk Wgg13 "generate p p > l+ vl a a QED=4
add process p p > l- vl~ a a QED=4" "set run_card ptj 0
set run_card drjj 0
set run_card drjl 0
set run_card draj 0
set run_card pta 15
set run_card etaa 2.5
set run_card draa 0.4
set run_card dral 0.4
set run_card ptl 25
set run_card etal 2.5
set run_card dynamical_scale_choice 3"
mk Zllgg13 "generate p p > l+ l- a a QED=4" "set run_card ptj 0
set run_card drjj 0
set run_card drjl 0
set run_card draj 0
set run_card pta 15
set run_card etaa 2.5
set run_card draa 0.4
set run_card dral 0.4
set run_card ptl 12
set run_card etal 2.5
set run_card mmll 40
set run_card dynamical_scale_choice 3"
