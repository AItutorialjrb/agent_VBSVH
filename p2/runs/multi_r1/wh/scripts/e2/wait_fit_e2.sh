#!/bin/bash
# E2 FIT waiter (copy of wait_e2.sh: 6 h timeout, fit logs only) (one at a time; E1-D17 liveness + timeout rule). Usage: wait_e2.sh <label> <cluster> [cluster...]
# Polls every 900 s.  Each poll: condor_q (EosSubmit schedd) for the clusters -> counts idle/running/held. A failed query is never read as an empty queue.
# Liveness: running jobs must show JobStatus 2 with RemoteHost set; while the cluster is in the queue its condor user log must change at least every 4 h,
#   otherwise STALE is reported (exit 3). Held -> HELD (exit 2). Clusters gone -> condor_history exit codes summarised -> DONE (exit 0).
# Timeout 6 h -> TIMEOUT (exit 4) + ledger entry (p2/metrics/ledger.csv, event waiter_timeout).
LABEL=$1; shift; CL="$@"; T0=$(date +%s); W=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh; LEDGER=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/metrics/ledger.csv
SID=${E2_SESSION:-unknown}; LOGS=$(ls $W/work/e2/condor/e2_fit_*.log 2>/dev/null)
q(){ bash -lc "module load lxbatch/eossubmit >/dev/null 2>&1; condor_q -name bigbird103.cern.ch rjiang -af ClusterId ProcId JobStatus RemoteHost" 2>/dev/null; }
last_change=$(date +%s); last_sig=""
while true; do
  now=$(date +%s)
  if [ $((now-T0)) -gt 21600 ]; then
    echo "$(date -u +%FT%TZ),WH,multi,multi_r1,orchestrator,claude-opus-5-5,E2,waiter_timeout,yes,$SID,E2 waiter $LABEL timed out after 6 h on clusters $CL" >> $LEDGER; echo "TIMEOUT $LABEL"; exit 4; fi
  out=$(q); rc=$?
  if [ $rc -ne 0 ] || ! bash -lc "module load lxbatch/eossubmit >/dev/null 2>&1; condor_q -name bigbird103.cern.ch -totals rjiang" >/dev/null 2>&1; then echo "$(date -u +%FT%TZ) condor_q failed, retry" ; sleep 300; continue; fi
  mine=$(echo "$out" | awk -v c="$CL" 'BEGIN{n=split(c,a," ");for(i=1;i<=n;i++)s[a[i]]=1} ($1 in s)')
  if [ -z "$mine" ]; then
    for c in $CL; do bash -lc "module load lxbatch/eossubmit >/dev/null 2>&1; condor_history -name bigbird103.cern.ch $c -af ProcId ExitCode JobStatus" 2>/dev/null | awk -v c=$c '{n++; if($2!=0||$3!=4) bad++} END{print "cluster",c,"jobs",n,"nonzero_or_not_completed",bad+0}'; done
    echo "DONE $LABEL"; exit 0; fi
  ni=$(echo "$mine" | awk '$3==1' | wc -l); nr=$(echo "$mine" | awk '$3==2 && $4!="undefined"' | wc -l); nh=$(echo "$mine" | awk '$3==5' | wc -l)
  sig=$(stat -c %Y $LOGS 2>/dev/null | sort -n | tail -1)
  [ "$sig" != "$last_sig" ] && { last_change=$now; last_sig=$sig; }
  echo "$(date -u +%FT%TZ) $LABEL idle=$ni running=$nr held=$nh log_mtime=$sig"
  [ "$nh" -gt 0 ] && { echo "HELD $LABEL $(echo "$mine" | awk '$3==5{print $1"."$2}' | tr '\n' ' ')"; exit 2; }
  [ $((now-last_change)) -gt 14400 ] && { echo "STALE $LABEL: no condor log update for 4 h"; exit 3; }
  sleep 900
done
