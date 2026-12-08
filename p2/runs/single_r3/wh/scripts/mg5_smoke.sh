#!/bin/bash
# WH single_r3 interactive smoke runner (tiny runs only). Adapted from p2/lib/scripts/mg5_smoke.sh (patch 001):
#   card dir = wh/cards/smoke, staging dir = wh/work/m5/<card>, setup from p2/lib (read-only), PROJECT kept = ZH root
#   (only for MG5 install path), scratch in node-local /tmp/$USER/whs3_smoke.
# Usage: mg5_smoke.sh <card-name> <seed> [timeout_s]
set -o pipefail
RUN=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/single_r3/wh
LIB=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/lib
CARD=$1; SEED=$2; TMO=${3:-900}
[ -n "$CARD" ] && [ -n "$SEED" ] || { echo "usage: $0 card seed [timeout]"; exit 2; }
SCR=${SMOKE_SCRATCH:-/tmp/$USER/whs3_smoke}; mkdir -p "$SCR"
OUT=$SCR/$CARD; DEST=$RUN/work/m5/$CARD
[ -e "$OUT" ] && { echo "scratch $OUT exists; refusing to overwrite"; exit 3; }
[ -e "$DEST/status.txt" ] && { echo "$DEST/status.txt exists; refusing to overwrite"; exit 3; }
mkdir -p "$DEST"
source $LIB/scripts/setup_stack.sh >/dev/null
sed -e "s#OUTDIR#$OUT#g" -e "s#SEED#$SEED#g" $RUN/cards/smoke/$CARD.mg5 > "$DEST/$CARD.run.mg5"
T0=$(date +%s)
( cd "$SCR" && timeout "$TMO" mg5_aMC "$DEST/$CARD.run.mg5" ) > "$DEST/mg5.log" 2>&1
RC=$?; T1=$(date +%s)
echo "card=$CARD seed=$SEED rc=$RC wall_s=$((T1-T0)) host=$(hostname) stack=$VBSZH_STACK_TAG utc=$(date -u +%FT%TZ)" > "$DEST/status.txt"
cp -r "$OUT/Cards" "$DEST/" 2>/dev/null
cp "$OUT/SubProcesses/subproc.mg" "$DEST/" 2>/dev/null
ls -d "$OUT"/SubProcesses/P*/ 2>/dev/null | wc -l > "$DEST/n_subproc_dirs.txt"
# diagram count: sum over matrix*.f "DIAGRAM" headers is unreliable; use the generate-step log line
grep -E "Total: .* processes with .* diagrams|processes with .* diagrams generated" "$DEST/mg5.log" > "$DEST/diagrams.txt"
for f in "$OUT"/Events/run_01*/*banner.txt "$OUT"/Events/run_01*/*.lhe.gz; do [ -f "$f" ] && cp "$f" "$DEST/"; done
ls "$OUT"/*gridpack*.tar.gz >/dev/null 2>&1 && cp "$OUT"/*gridpack*.tar.gz "$DEST/"
grep -E "Cross-section :|Nb of events :" "$DEST/mg5.log" | tail -2 >> "$DEST/status.txt"
[ "${KEEP_SCRATCH:-0}" = 1 ] || rm -rf "$OUT"
cat "$DEST/status.txt"
