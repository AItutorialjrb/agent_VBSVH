#!/bin/bash
# validation-only short LO run: run_val_p02.sh <sample>; seed from registry (VAL02_<sample>); 3 in parallel via xargs; login-node tiny runs
WH=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r2/wh
export SMOKE_SCRATCH=${SMOKE_SCRATCH:-/tmp/rjiang/vbszh_p02b}
$WH/scripts/mg5_run_p02.sh $1 $(python3 $WH/scripts/seeds.py VAL02_$1) ${2:-2400}
