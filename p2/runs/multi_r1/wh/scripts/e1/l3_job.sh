#!/bin/bash
# E1-L3 job: args <sample> <start> <stop> ; copies slim+gen files [start,stop) of production/wh/<sample> locally, runs l3_np.py (L3_LOCAL), stages JSON to work/e1/L/l3_v3/<sample>_<start>.json
set -o pipefail; S=$1; A=$2; B=$3; EOSURL=root://eosuser.cern.ch; WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd $WD
ROOT=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; PROD=$ROOT/production/wh/$S; OUT=$ROOT/runs/multi_r1/wh/work/e1/L/l3_v3
export PROJECT=$WD/proj; mkdir -p $PROJECT/scripts; cp setup_stack.sh $PROJECT/scripts/; source $PROJECT/scripts/setup_stack.sh || exit 11
mkdir -p loc/$S; FILES=$(xrdfs $EOSURL ls $PROD | grep -E "_s[0-9]+\.root$" | sort | sed -n "$((A+1)),${B}p")
for f in $FILES; do xrdcp -s $EOSURL/$f loc/$S/ && xrdcp -s $EOSURL/${f%.root}_gen.root loc/$S/ || { echo "copy fail $f"; exit 12; }; done
export L3_LOCAL=$WD/loc; export L3_SAMP=$WD/l3_samples.json
python3 -P l3_np.py out.json lep_rate_table.json $S > l3.log 2>&1 || { tail -5 l3.log; exit 13; }
xrdcp -s -f out.json $EOSURL/$OUT/${S}_${A}.json || exit 14; echo done
