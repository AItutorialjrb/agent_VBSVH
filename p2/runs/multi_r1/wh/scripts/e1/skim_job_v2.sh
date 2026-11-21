#!/bin/bash
# E1-P2 skim job v2 (cms_skim_v2.py: F9 lepton categories, F10 knobs; rate tables rates_v2; outputs skim2_*; non-zero exit on any failure): args <sample> <start> <stop> ; for slim files [start,stop) of production/e1/<sample> (sorted), runs cms_skim_v2.py with the three rate tables
# (A = 13 TeV W+2j, B = 05a 13.6 TeV W+4j, Z = ZH-erratum table) and stages npz/json to work/e1/p2/skim_<T>/<sample>/ . Files are copied locally first (xrdcp).
set -o pipefail; NFAIL=0; S=$1; A=$2; B=$3; EOSURL=root://eosuser.cern.ch; WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd $WD
ROOT=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; PROD=$ROOT/production/e1/$S; OUT=$ROOT/runs/multi_r1/wh/work/e1/p2
export PROJECT=$WD/proj; mkdir -p $PROJECT/scripts; cp setup_stack.sh $PROJECT/scripts/; source $PROJECT/scripts/setup_stack.sh || exit 11
FILES=$(xrdfs $EOSURL ls $PROD | grep -E "_s[0-9]+\.root$" | sort | sed -n "$((A+1)),${B}p")
for f in $FILES; do
  b=$(basename $f .root); xrdcp -s $EOSURL/$f $b.root && xrdcp -s $EOSURL/${f%.root}_gen.root ${b}_gen.root || { echo "copy fail $f"; NFAIL=$((NFAIL+1)); continue; }
  for T in A B Z; do
    python3 -P cms_skim_v2.py $S $b.root ${b}__$T.npz --rates rate_$T.json > skim_$T.log 2>&1 || { echo "skim fail $T $b"; tail -3 skim_$T.log; NFAIL=$((NFAIL+1)); continue; }
    for x in npz json; do mv ${b}__$T.$x $b.$T.$x 2>/dev/null; done
    for x in npz json; do xrdcp -s -f $b.$T.$x $EOSURL/$OUT/skim2_$T/$S/$b.$x || { echo "stage fail $T $b"; NFAIL=$((NFAIL+1)); }; done
  done; rm -f $b.root ${b}_gen.root $b.*.npz $b.*.json
done; echo "done nfail=$NFAIL"; [ $NFAIL = 0 ] || exit 1
