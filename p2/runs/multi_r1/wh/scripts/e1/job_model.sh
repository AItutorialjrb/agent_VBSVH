#!/bin/bash
# E1 model-block condor wrapper (E1 model: STAT_V13=1, table_v13, yields_v13, vh_ws_v3).  Usage: job_model.sh <script (relative to scripts/ or scripts/e1/)> [args...]
# stages inputs from EOS, runs the script, copies work/stat/*_v13.json and work/e1/model/out/* back to EOS (xrdcp -f: regenerated analysis results, not production data);
# for 'vh_run.py ws' the workspaces are written to p2/combination/vh_ws_v3.
SCR=$1; shift 1; EOSURL=root://eosuser.cern.ch; B=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; W=$B/runs/multi_r1/wh
WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd "$WD" || exit 10; source setup_stack.sh || exit 11
mkdir -p wh/work/sel wh/work/bgmodel wh/work/stat wh/work/toys wh/work/e1/model/out wh/scripts/e1 wh/vh_ws wh/config
for f in work/sel/table_v13.npz work/sel/table_v13_meta.json work/sel/lhe_rows_v13.npz work/sel/table_K.npz work/sel/table_K_meta.json work/bgmodel/yields_v13.json; do xrdcp -f -s $EOSURL/$W/$f wh/$f || exit 12; done
for f in $(xrdfs $EOSURL ls $B/combination/vh_ws_v3 | grep -E "json$|ANALYSIS_COMMIT"); do xrdcp -f -s $EOSURL/$f wh/vh_ws/$(basename $f) || exit 13; done
xrdcp -f -s $EOSURL/$W/config/lostlep_qcd.json wh/config/ 2>/dev/null
cp *.py wh/scripts/
export STAT_WH=$PWD/wh VH_WS=$PWD/wh/vh_ws STAT_V13=1 STAT_TABLE=table_v13 STAT_YIELDS=yields_v13
S=wh/scripts/$(basename $SCR)
python3 -P $S "$@" || exit 14
for f in wh/work/stat/*v13*.json wh/work/toys/* wh/work/e1/model/out/*; do [ -f "$f" ] && xrdcp -f -s $f $EOSURL/$W/work/e1/model/$(basename $f); done
if [ "$(basename $SCR)" = "vh_run.py" ] && [ "$1" = "ws" ]; then for f in wh/vh_ws/*_workspace*.json; do xrdcp -f -s $f $EOSURL/$B/combination/vh_ws_v3/$(basename $f); done; fi
exit 0
