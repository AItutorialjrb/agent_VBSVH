#!/bin/bash
# Interactive MG5 smoke run (tiny). Adapted from lib/scripts/mg5_smoke.sh (paths -> wh/).
# Usage: scripts/mg5_run.sh <card path relative to wh/cards, no .mg5> <seed> [timeout_s]
set -o pipefail
WH=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r3/wh
PROJECT=/eos/home-r/rjiang/vbs_zh_codex_starter
CARD=$1; SEED=$2; TMO=${3:-900}; NAME=$(basename "$CARD")
[ -n "$CARD" ] && [ -n "$SEED" ] || { echo "usage: $0 card seed [timeout]"; exit 2; }
SCR=${SMOKE_SCRATCH:-/tmp/$USER/wh_r3_smoke}; mkdir -p "$SCR"
OUT=$SCR/$NAME; DEST=$WH/work/smoke/$NAME
[ -e "$OUT" ] && { echo "scratch $OUT exists; refusing to overwrite"; exit 3; }
mkdir -p "$DEST"
source $PROJECT/scripts/setup_stack.sh >/dev/null
sed -e "s#OUTDIR#$OUT#g" -e "s#SEED#$SEED#g" $WH/cards/$CARD.mg5 > "$DEST/$NAME.run.mg5"
T0=$(date +%s)
( cd "$SCR" && timeout "$TMO" mg5_aMC "$DEST/$NAME.run.mg5" ) > "$DEST/mg5.log" 2>&1
RC=$?; T1=$(date +%s)
echo "card=$CARD seed=$SEED rc=$RC wall_s=$((T1-T0)) host=$(hostname) stack=$VBSZH_STACK_TAG utc=$(date -u +%FT%TZ)" > "$DEST/status.txt"
cp -r "$OUT/Cards" "$DEST/" 2>/dev/null
cp "$OUT/SubProcesses/subproc.mg" "$DEST/" 2>/dev/null
ls -d "$OUT"/SubProcesses/P*/ 2>/dev/null | wc -l > "$DEST/n_subproc_dirs.txt"
for f in "$OUT"/Events/run_01*/*banner.txt "$OUT"/Events/run_01*/*.lhe.gz "$OUT"/crossx.html; do [ -f "$f" ] && cp "$f" "$DEST/"; done
ls "$OUT"/*gridpack*.tar.gz >/dev/null 2>&1 && cp "$OUT"/*gridpack*.tar.gz "$DEST/"
grep -E "Cross-section :|Nb of events :" "$DEST/mg5.log" | tail -2 >> "$DEST/status.txt"
grep -E "Total: [0-9]+ processes|^INFO: Total" "$DEST/mg5.log" | head -3 >> "$DEST/status.txt"
cat "$DEST/status.txt"
