#!/bin/bash
# E2 fit condor wrapper. Usage: job_fit_e2.sh <lumi> <wh|both> [band 1|2|3: with-E2 only, one mu95 band]. Stages the frozen v14 inputs read-only (xrdcp from EOS) into the scratch dir, runs scripts/e2/e2_fits.py mgg,
# copies ONLY work/e2/fits/mgg_<L>_<which>.json back to EOS (new file in work/e2/fits; -f not used: never overwrites).
L=$1; WHICH=$2; BAND=$3; X=root://eosuser.cern.ch; B=/eos/user/r/rjiang/vbs_zh_codex_starter/p2; W=$B/runs/multi_r1/wh
WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd "$WD" || exit 10; source setup_stack.sh >/dev/null 2>&1 || exit 11
S=$WD/wh; mkdir -p $S/scripts/e1 $S/scripts/e2 $S/work/sel $S/work/bgmodel $S/work/e2/fits $S/config $WD/vh_ws
for f in work/sel/table_v14.npz work/sel/table_v14_meta.json work/sel/lhe_rows.npz work/sel/table_K.npz work/sel/table_K_meta.json work/bgmodel/yields_v14.json work/e2/fits/e2_rows.npz config/lostlep_qcd.json \
         scripts/stat_lib.py scripts/vh_build.py scripts/llcfg.py scripts/e1/coup_run_v13.py scripts/e1/vh_coup_v13.py scripts/e2/e2_fits.py; do xrdcp -s $X/$W/$f $S/$f || exit 12; done
xrdcp -s $X/$B/combination/vh_ws_v4/zh_channel_inputs.json $WD/vh_ws/ || exit 13
export E2FIT_WH=$S E2FIT_VHWS=$WD/vh_ws OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
if [ -n "$BAND" ]; then OF=mgg_${L}_${WHICH}_e2_b${BAND}.json; python3 -P $S/scripts/e2/e2_fits.py mgg $L $WHICH --band $BAND || exit 14
else OF=mgg_${L}_${WHICH}.json; python3 -P $S/scripts/e2/e2_fits.py mgg $L $WHICH || exit 14; fi
xrdcp -s $S/work/e2/fits/$OF $X/$W/work/e2/fits/$OF || exit 15
echo "done OK"; exit 0
