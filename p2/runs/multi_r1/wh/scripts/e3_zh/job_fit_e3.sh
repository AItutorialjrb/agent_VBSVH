#!/bin/bash
# E3 fit condor wrapper (from scripts/e2/job_fit_e2.sh). Usage: job_fit_e3.sh <lumi> <zh|both> <nominal|e3|e2e3> [band 1|2|3]
# Stages the frozen v14 inputs read-only (xrdcp) into the scratch dir, runs scripts/e3_zh/e3_fits.py mgg, copies ONLY the result json to work/e3_zh/fits (no -f: never overwrites).
L=$1; WHICH=$2; MODEL=$3; BAND=$4; X=root://eosuser.cern.ch; B=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; W=$B/runs/multi_r1/wh
[ "$BAND" = 0 ] && BAND=   # band 0 = unsplit (Z0 + all mu95 bands; ZH-only fits)
WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd "$WD" || exit 10; source setup_stack.sh >/dev/null 2>&1 || exit 11
S=$WD/wh; mkdir -p $S/scripts/e1 $S/scripts/e2 $S/scripts/e3_zh $S/work/sel $S/work/bgmodel $S/work/e2/fits $S/work/e3_zh/fits/vh_ws_e3 $S/config $WD/vh_ws
for f in work/sel/table_v14.npz work/sel/table_v14_meta.json work/sel/lhe_rows.npz work/sel/table_K.npz work/sel/table_K_meta.json work/bgmodel/yields_v14.json work/e2/fits/e2_rows.npz config/lostlep_qcd.json \
         scripts/stat_lib.py scripts/vh_build.py scripts/llcfg.py scripts/e1/coup_run_v13.py scripts/e1/vh_coup_v13.py scripts/e2/e2_fits.py scripts/e3_zh/e3_fits.py; do xrdcp -s $X/$W/$f $S/$f || exit 12; done
xrdcp -s $X/$B/combination/vh_ws_v4/zh_channel_inputs.json $WD/vh_ws/ || exit 13
case "$MODEL" in nominal*) ;; *) { xrdcp -s $X/$W/work/e3_zh/fits/vh_ws_e3/zh_channel_inputs.json $S/work/e3_zh/fits/vh_ws_e3/ || exit 13; } ;; esac
export E3FIT_WH=$S E3FIT_VH4=$WD/vh_ws OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
OF=mgg_${L}_${WHICH}_${MODEL}${BAND:+_b$BAND}.json
python3 -P $S/scripts/e3_zh/e3_fits.py mgg $L $WHICH $MODEL ${BAND:+--band $BAND} || exit 14
xrdcp -s $S/work/e3_zh/fits/$OF $X/$W/work/e3_zh/fits/$OF || exit 15
echo "done OK"; exit 0
