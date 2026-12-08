#!/bin/bash
# parse audit: run_parse_p02.sh <card-name> (cards/phase02/parse/<name>.mg5 -> work/p02/parse/<name>.log)
WH=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r2/wh
source /eos/home-r/rjiang/vbs_zh_codex_starter/p2/lib/scripts/setup_stack.sh >/dev/null
S=$(mktemp -d); cd $S
timeout 1200 mg5_aMC $WH/cards/phase02/parse/$1.mg5 > $WH/work/p02/parse/$1.log 2>&1; echo "rc=$?" >> $WH/work/p02/parse/$1.log
rm -rf $S
