#!/bin/bash
# E1 model-block condor wrapper (E1 model: STAT_V14=1, table_v14, yields_v14, vh_ws_v4).  Usage: job_model.sh <script (relative to scripts/ or scripts/e1/)> [args...]
# stages inputs from EOS, runs the script, copies work/stat/*_v13.json and work/e1/model14/out/* back to EOS (xrdcp -f: regenerated analysis results, not production data);
# for 'vh_run.py ws' the workspaces are written to p2/combination/vh_ws_v4.
SCR=$1; shift 1; EOSURL=root://eosuser.cern.ch; B=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; W=$B/runs/multi_r1/wh
WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd "$WD" || exit 10; source setup_stack.sh || exit 11
mkdir -p wh/work/sel wh/work/bgmodel wh/work/stat wh/work/toys wh/work/e1/model14/out wh/scripts/e1 wh/vh_ws wh/config
for f in work/sel/table_v14.npz work/sel/table_v14_meta.json work/sel/lhe_rows_v14.npz work/sel/lhe_rows.npz work/sel/table_K.npz work/sel/table_K_meta.json work/bgmodel/yields_v14.json; do xrdcp -f -s $EOSURL/$W/$f wh/$f || exit 12; done
for f in $(xrdfs $EOSURL ls $B/combination/vh_ws_v4 | grep -E "json$|ANALYSIS_COMMIT" | grep -v -E "[.]sys[.]|workspace|preD21"); do xrdcp -f -s $EOSURL/$f wh/vh_ws/$(basename $f) || exit 13; done
xrdcp -f -s $EOSURL/$W/config/lostlep_qcd.json wh/config/ 2>/dev/null
cp *.py wh/scripts/; cp k_refs.json wh/scripts/ 2>/dev/null
mkdir -p work/e1/model14/out; export STAT_WH=$PWD/wh VH_WS=$PWD/wh/vh_ws STAT_V14=1 STAT_TABLE=table_v14 STAT_YIELDS=yields_v14
S=wh/scripts/$(basename $SCR)
python3 -P $S "$@" || exit 14
for f in wh/work/stat/*v1[34]*.json wh/work/toys/* wh/work/e1/model14/out/* work/e1/model14/out/*; do [ -f "$f" ] && xrdcp -f -s $f $EOSURL/$W/work/e1/model14/$(basename $f); done
if [ "$(basename $SCR)" = "vh_run.py" ] && [ "$1" = "ws" ]; then for f in wh/vh_ws/*_workspace*.json; do xrdcp -f -s $f $EOSURL/$B/combination/vh_ws_v4/$(basename $f); done; fi
exit 0
