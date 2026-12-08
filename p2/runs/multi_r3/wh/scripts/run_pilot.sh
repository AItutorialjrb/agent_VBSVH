#!/bin/bash
# LHE (from work/smoke/<card>/) -> PY8 (CP5) -> Delphes slim card -> GenTruth slimming. Interactive, <=5000 events.
# Usage: run_pilot.sh <smoke_card_name> <py8cmnd in cards/py8> <nevents> <mg_seed> [keep_full]
set -o pipefail
WH=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r3/wh; PROJECT=/eos/home-r/rjiang/vbs_zh_codex_starter; export PROJECT
NAME=$1; CMND=$2; N=$3; SEED=$4; KEEP=${5:-0}
LHE=$(ls $WH/work/smoke/$NAME/*.lhe.gz | head -1); [ -f "$LHE" ] || { echo "no LHE for $NAME"; exit 2; }
SCR=/tmp/$USER/wh_r3_pilots/$NAME; mkdir -p $SCR; OUT=$WH/work/pilots/$NAME; mkdir -p $OUT
PYSEED=$((SEED + 100000000))
DELPHES_CARD=$PROJECT/cards/phase04_candidates/delphes_card_CMS_slim_v1.tcl bash $PROJECT/p2/lib/scripts/run_py8_delphes.sh "$LHE" $WH/cards/py8/$CMND $N $PYSEED $SCR/full.root > $OUT/py8_delphes.log 2>&1 || { tail -5 $OUT/py8_delphes.log; exit 3; }
source $PROJECT/scripts/setup_stack.sh >/dev/null 2>&1
python3 -P $PROJECT/p2/lib/scripts/slim_gentruth.py $SCR/full.root $OUT/${NAME} > $OUT/slim.log 2>&1 || { tail -5 $OUT/slim.log; exit 4; }
cp $LHE $OUT/events.lhe.gz
[ "$KEEP" = 1 ] && cp $SCR/full.root $OUT/full.root
grep -E "^ \| sum" $OUT/py8_delphes.log | tail -1 > $OUT/py8_sum.txt; cat $OUT/py8_sum.txt; ls -la $OUT | tail -5
