#!/bin/bash
# E1-L1 skim job: args <sample> <start> <stop>; copies slim+gen files [start,stop) of production/e1/<sample>, runs l1_skim.py (05a skim, qlep mode), stages npz/json to work/e1/L/skim/<sample>/ ; non-zero exit on failure
set -o pipefail; S=$1; A=$2; B=$3; EOSURL=root://eosuser.cern.ch; WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd $WD
ROOT=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; PROD=$ROOT/production/e1/$S; OUT=$ROOT/runs/multi_r1/wh/work/e1/L/skim/$S; NFAIL=0
export PROJECT=$WD/proj; mkdir -p $PROJECT/scripts; cp setup_stack.sh $PROJECT/scripts/; source $PROJECT/scripts/setup_stack.sh || exit 11
mkdir -p scripts; cp skim.py scripts/
FILES=$(xrdfs $EOSURL ls $PROD | grep -E "_s[0-9]+\.root$" | sort | sed -n "$((A+1)),${B}p")
for f in $FILES; do
  b=$(basename $f .root); xrdcp -s $EOSURL/$f $b.root && xrdcp -s $EOSURL/${f%.root}_gen.root ${b}_gen.root || { echo "copy fail $f"; NFAIL=$((NFAIL+1)); continue; }
  python3 -P l1_skim_local.py $S sk $b.root > sk.log 2>&1 || { echo "skim fail $b"; tail -3 sk.log; NFAIL=$((NFAIL+1)); rm -f $b.root ${b}_gen.root; continue; }
  for x in npz json; do xrdcp -s -f sk/$b.$x $EOSURL/$OUT/$b.$x || NFAIL=$((NFAIL+1)); done; rm -rf $b.root ${b}_gen.root sk
done; echo "done nfail=$NFAIL"; [ $NFAIL = 0 ] || exit 1
