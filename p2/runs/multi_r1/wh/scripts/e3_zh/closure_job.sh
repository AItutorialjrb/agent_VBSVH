#!/bin/bash
# E3 Step 1 HTCondor job: one MG5 LO run (no gridpack) of a zero-jet closure card; adapted from p2/lib/scripts/condor/make_gridpack.sh.
# Args: <card> <seed> <eos_out_dir> <ncores>. Stages <card>_s<seed>.lhe.gz, <card>_status.txt, <card>_mg5.log.gz, <card>_procs.txt, <card>_run_card.dat.
set -o pipefail
CARD=$1; SEED=$2; OUTDIR=$3; NC=${4:-4}; EOSURL=root://eosuser.cern.ch
WD=${_CONDOR_SCRATCH_DIR:-$PWD}; cd "$WD" || exit 10
trap 'find "$WD" -maxdepth 1 -type f ! -name "_condor_*" ! -name ".*" ! -name condor_exec.exe -newer "$WD/.e3_t0" -delete 2>/dev/null' EXIT
touch "$WD/.e3_t0"
xrdfs $EOSURL stat "$OUTDIR/${CARD}_s${SEED}.lhe.gz" >/dev/null 2>&1 && { echo "exists, skip"; exit 0; }
export PROJECT=$WD/proj; mkdir -p $PROJECT/scripts; cp setup_stack.sh $PROJECT/scripts/
xrdcp -s $EOSURL//eos/user/r/rjiang/vbs_zh_codex_starter/software/install/MG5_aMC_v3.6.3_install.tgz mg5.tgz && tar xzf mg5.tgz || exit 11
export MG5_HOME=$WD/MG5_aMC_v3.6.3; source $PROJECT/scripts/setup_stack.sh || exit 12
sed -e "s#OUTDIR#$WD/proc#g" -e "s#SEED#$SEED#g" -e "s#set nb_core 4#set nb_core $NC#" "$CARD.mg5" > run.mg5
T0=$(date +%s); mg5_aMC run.mg5 > mg5.log 2>&1; RC=$?
echo "card=$CARD seed=$SEED rc=$RC wall_s=$(( $(date +%s)-T0 )) host=$(hostname) ncore=$NC utc=$(date -u +%FT%TZ)" > ${CARD}_status.txt
grep -E "Cross-section :|Nb of events :" mg5.log | tail -2 >> ${CARD}_status.txt
gzip -c mg5.log > ${CARD}_mg5.log.gz
for d in proc/SubProcesses/P*/; do echo "$(basename $d) $(grep -c 'DIAGRAM' $d/matrix*.f 2>/dev/null | awk -F: '{s+=$NF}END{print s}')"; done > ${CARD}_procs.txt
cp proc/Cards/run_card.dat ${CARD}_run_card.dat 2>/dev/null
L=$(ls proc/Events/run_01/unweighted_events.lhe.gz 2>/dev/null | head -1); [ -n "$L" ] && mv "$L" ${CARD}_s${SEED}.lhe.gz
for f in ${CARD}_status.txt ${CARD}_mg5.log.gz ${CARD}_procs.txt ${CARD}_run_card.dat ${CARD}_s${SEED}.lhe.gz; do
  F="-f"; [ "$f" = "${CARD}_s${SEED}.lhe.gz" ] && F=""
  [ -f "$f" ] && { xrdcp -s $F "$f" "$EOSURL/$OUTDIR/$f" || exit 16; }
done
[ $RC = 0 ] && [ -n "$L" ] || exit 15
