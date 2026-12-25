#!/bin/bash
# E3 ntupling (interactive, single-threaded): the UNCHANGED frozen scripts/analysis/ntuple.py (direct mode) + skim_npz.py on the E3 production,
# 10 slim files per chunk, written ONLY to work/e3_zh/ntuples/<sample>__cNNN.npz (never to the frozen work/final_ntuples). Skips existing chunks.
# Usage: scripts/envrun.sh bash scripts/e3_zh/ntuple_e3.sh <sample>
set -o pipefail; S=$1; P=/eos/home-r/rjiang/vbs_zh_codex_starter; D=$P/p2/production/e3_zh/$S; O=$P/p2/runs/multi_r1/wh/work/e3_zh/ntuples; mkdir -p $O
T=$(mktemp -d); mapfile -t F < <(ls $D/${S}_s*.root | grep -v _gen.root | sort)
for ((i=0; i<${#F[@]}; i+=10)); do
  c=$(printf "%03d" $((i/10))); [ -e $O/${S}__c$c.npz ] && continue
  L=$(IFS=,; echo "${F[*]:i:10}")
  python3 -P $P/scripts/analysis/ntuple.py $T/raw.npz direct "$L" >/dev/null || exit 12
  python3 -P $P/scripts/analysis/skim_npz.py $T/raw.npz $T/out.npz || exit 13
  cp $T/out.npz $O/${S}__c$c.npz || exit 14
done; rm -rf $T; echo "done $S $(ls $O/${S}__c*.npz | wc -l) chunks"
