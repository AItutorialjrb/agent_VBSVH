#!/bin/bash
# E1-L: lep_rate.py over production/wh/<sample> files [start,stop) (read-only inputs); outputs work/e1/L/lr/<sample>/<file>.json ; non-zero exit on any failure
set -o pipefail; NFAIL=0; S=$1; A=$2; B=$3; EOSURL=root://eosuser.cern.ch; WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd $WD
ROOT=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; PROD=$ROOT/production/e1/$S; OUT=$ROOT/runs/multi_r1/wh/work/e1/L/lr_e1/$S
export PROJECT=$WD/proj; mkdir -p $PROJECT/scripts; cp setup_stack.sh $PROJECT/scripts/; source $PROJECT/scripts/setup_stack.sh || exit 11
FILES=$(xrdfs $EOSURL ls $PROD | grep -E "_s[0-9]+\.root$" | sort | sed -n "$((A+1)),${B}p")
for f in $FILES; do
  b=$(basename $f .root); xrdcp -s $EOSURL/$f $b.root && xrdcp -s $EOSURL/${f%.root}_gen.root ${b}_gen.root || { echo "copy fail $f"; NFAIL=$((NFAIL+1)); continue; }
  python3 -P lep_rate.py $b.root $b.lr.json > lr.log 2>&1 || { echo "fail $b"; tail -3 lr.log; NFAIL=$((NFAIL+1)); rm -f $b.root ${b}_gen.root; continue; }
  xrdcp -s -f $b.lr.json $EOSURL/$OUT/$b.json || { echo "stage fail $b"; NFAIL=$((NFAIL+1)); }; rm -f $b.root ${b}_gen.root $b.lr.json
done; echo "done nfail=$NFAIL"; [ $NFAIL = 0 ] || exit 1
