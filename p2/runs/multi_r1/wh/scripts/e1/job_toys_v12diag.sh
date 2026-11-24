#!/bin/bash
# Item 13 diagnosis: v12 (final-round) WH workspace thrown with the v14 toy code and seed scheme: q0 s+b (mu=1) and null (mu=0), 1000 toys each, one job.  Usage: job_toys_v12diag.sh <seed_sb> <seed_null>
EOSURL=root://eosuser.cern.ch; B=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; W=$B/runs/multi_r1/wh
WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd "$WD" || exit 10; source setup_stack.sh || exit 11
mkdir -p wh/scripts wh/work/toys wh/vh_ws; cp toys.py wh/scripts/; xrdcp -f -s $EOSURL/$B/combination/vh_ws/WH_workspace.json wh/vh_ws/WH_workspace.json || exit 13
export STAT_WH=$PWD/wh
python3 -P wh/scripts/toys.py q0 wh/vh_ws/WH_workspace.json mu $1 1000 sb || exit 14
python3 -P wh/scripts/toys.py q0 wh/vh_ws/WH_workspace.json mu $2 1000 null || exit 14
for f in wh/work/toys/*; do xrdcp -f -s $f $EOSURL/$W/work/e1/toys_v12diag/$(basename $f) || exit 15; done; exit 0
