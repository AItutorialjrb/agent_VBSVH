#!/bin/bash
# Parse audit of one card: scripts/run_parse.sh <card-basename>. Output: work/p01/parse/<card>.log. No output/launch commands in card.
WH=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r2/wh
source /eos/home-r/rjiang/vbs_zh_codex_starter/p2/lib/scripts/setup_stack.sh >/dev/null
S=$(mktemp -d); cd $S
timeout 900 mg5_aMC $WH/cards/phase01/$1.mg5 > $WH/work/p01/parse/$1.log 2>&1; echo "rc=$?" >> $WH/work/p01/parse/$1.log
rm -rf $S
