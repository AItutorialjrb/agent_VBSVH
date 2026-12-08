#!/bin/bash
# WH Phase 03 condor test job: chains the unmodified lib scripts make_gridpack.sh (gridpack build + stage-out)
# and run_job.sh (gridpack -> LHE -> PY8 -> Delphes slim card -> slim_gentruth -> stage-out).
# Args: <card> <gridpack_seed> <event_seed> <py_cmnd_basename> <nevents> <eos_out_dir> <ncore> <keep_full> <keep_lhe>
CARD=$1; GS=$2; ES=$3; CMND=$4; NEV=$5; OUT=$6; NC=$7; KF=${8:-0}; KL=${9:-1}
bash make_gridpack.sh "$CARD" "$GS" "$OUT" "$NC" || { echo "make_gridpack failed rc=$?"; exit 21; }
bash run_job.sh "$CARD" "$OUT/${CARD}_gridpack_s${GS}.tar.gz" "$NEV" "$ES" "$CMND" "$OUT" "$KL" "$KF" || { echo "run_job failed rc=$?"; exit 22; }
