#!/bin/bash
# validation-only interactive LO runs, 3 in parallel (login node, tiny). Usage: run_validation_batch.sh sample...
WH=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r2/wh
export SMOKE_SCRATCH=${SMOKE_SCRATCH:?set scratch dir}
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c "$WH/scripts/mg5_run_wh.sh {} \$(python3 $WH/scripts/seeds.py {}) 3000"
