#!/bin/bash
# F3 toys, E1 model.  Usage: job_toys_v13.sh q0 <WH|ZH|VH> <seed> <N> | qmu <WH|ZH|VH> <mu> <seed> <N> <sb|b> | lam1 <kzneg|kw> <seed> <N>
# Seeds are passed in explicitly (scripts/e1/toy_seeds_v13.py); outputs work/e1/toys_v14/ (file names contain the seed).
KIND=$1; shift; EOSURL=root://eosuser.cern.ch; B=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; W=$B/runs/multi_r1/wh
WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd "$WD" || exit 10; source setup_stack.sh || exit 11
mkdir -p wh/work/sel wh/work/bgmodel wh/work/stat wh/work/toys wh/scripts wh/vh_ws wh/config
for f in work/sel/table_v14.npz work/sel/table_v14_meta.json work/sel/lhe_rows_v14.npz work/sel/lhe_rows.npz work/sel/table_K.npz work/sel/table_K_meta.json work/bgmodel/yields_v14.json; do xrdcp -f -s $EOSURL/$W/$f wh/$f || exit 12; done
for f in $(xrdfs $EOSURL ls $B/combination/vh_ws_v4 | grep -E "json$" | grep -v -E "[.]sys[.]|preD21"); do xrdcp -f -s $EOSURL/$f wh/vh_ws/$(basename $f) || exit 13; done
xrdcp -f -s $EOSURL/$W/config/lostlep_qcd.json wh/config/ 2>/dev/null; cp *.py wh/scripts/
export STAT_WH=$PWD/wh VH_WS=$PWD/wh/vh_ws STAT_V14=1 STAT_TABLE=table_v14 STAT_YIELDS=yields_v14
case $KIND in
 q0) python3 -P wh/scripts/toys.py q0 wh/vh_ws/$1_workspace.json mu $2 $3 ${4:-sb} || exit 14;;
 qmu) python3 -P wh/scripts/toys.py qmu wh/vh_ws/$1_workspace.json mu $2 $3 $4 $5 || exit 14;;
 lam1) fl=""; [ $1 = kzneg ] && fl="--kz-neg"; python3 -P wh/scripts/vh_coup_v13.py $fl --toys-lam1 $3 --seed $2 || exit 14;;
esac
for f in wh/work/toys/*; do [ -f "$f" ] && xrdcp -f -s $f $EOSURL/$W/work/e1/toys_v14/$(basename $f) || exit 15; done
exit 0
