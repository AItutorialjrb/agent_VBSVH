#!/bin/bash
# waits until none of the given clusters is in the queue (prints DONE) or any of them is held (prints HELD <ids>)
CL="$@"; while true; do
  out=$(bash -lc "module load lxbatch/eossubmit; condor_q -name bigbird103.cern.ch rjiang -af ClusterId ProcId JobStatus" 2>/dev/null)
  mine=$(echo "$out" | awk -v c="$CL" 'BEGIN{n=split(c,a," ");for(i=1;i<=n;i++)s[a[i]]=1} ($1 in s)')
  [ -z "$mine" ] && { echo DONE; exit 0; }
  h=$(echo "$mine" | awk '$3==5{print $1"."$2}' | head -20 | tr '\n' ' '); [ -n "$h" ] && { echo "HELD $h"; exit 0; }
  sleep 120; done
