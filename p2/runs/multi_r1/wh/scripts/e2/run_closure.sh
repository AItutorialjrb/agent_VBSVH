#!/bin/bash
# E2 Step 1: zero-jet closure (A, B, F), short interactive MG5 runs in a private MG5 copy under /tmp (shared install untouched).
# Usage: bash scripts/e2/run_closure.sh   -> work/e2/closure/<card>.log(.gz), <card>_xsec.txt, <card>_procs.txt
set -o pipefail
W=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh; O=$W/work/e2/closure; mkdir -p $O
T=/tmp/rjiang/e2_closure; mkdir -p $T; cd $T || exit 1
[ -d MG5_aMC_v3.6.3 ] || tar xzf /eos/user/r/rjiang/vbs_zh_codex_starter/software/install/MG5_aMC_v3.6.3_install.tgz || exit 2
export MG5_HOME=$T/MG5_aMC_v3.6.3; source /eos/home-r/rjiang/vbs_zh_codex_starter/p2/lib/scripts/setup_stack.sh || exit 3
SEEDS=$(cd $W && python3 -c "import sys;sys.path.insert(0,'scripts/e2');import seeds_e2 as S;l=[S.seed(x,100) for x in ('A_close_p','B_close_p','F_close_p')];S.check(l);print(*l)") || exit 4
set -- $SEEDS
for pair in "E2_close_A $1" "E2_close_B $2" "E2_close_F $3"; do
  set -- $pair; C=$1; S=$2
  [ -f $O/${C}_xsec.txt ] && { echo "$C done, skip"; continue; }
  sed -e "s#OUTDIR#$T/proc_$C#g" -e "s#SEED#$S#g" $W/cards/e2/$C.mg5 > $C.mg5
  t0=$(date +%s); nice -n 10 mg5_aMC $C.mg5 > $C.log 2>&1; rc=$?
  { echo "card=$C seed=$S rc=$rc wall_s=$(( $(date +%s)-t0 )) host=$(hostname) utc=$(date -u +%FT%TZ)"; grep -E "Cross-section :|Nb of events :" $C.log | tail -2; } > $O/${C}_xsec.txt
  ls $T/proc_$C/SubProcesses | grep '^P' > $O/${C}_procs.txt
  for d in $T/proc_$C/SubProcesses/P*/; do echo "$(basename $d) $(grep -c 'DIAGRAM' $d/matrix*.f 2>/dev/null | awk -F: '{s+=$NF}END{print s}')"; done > $O/${C}_ndiag.txt
  cp $T/proc_$C/Cards/run_card.dat $O/${C}_run_card.dat; cp $T/proc_$C/Cards/param_card.dat $O/${C}_param_card.dat
  gzip -c $C.log > $O/$C.log.gz
done
echo ALLDONE
