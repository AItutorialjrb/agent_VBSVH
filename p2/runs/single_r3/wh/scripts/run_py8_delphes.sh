#!/bin/bash
# WH single_r3 copy of p2/lib/scripts/run_py8_delphes.sh (patch 002): common CP5 cmnd read from p2/lib (or $COMMON_CMND),
# default Delphes card = lib slim_v1 card (physics identical to stock CMS card), seed pinning unchanged.
# Usage: run_py8_delphes.sh <lhe.gz> <sample-cmnd> <nevents> <pyseed> <out.root>
set -o pipefail
LIB=${LIB:-/eos/home-r/rjiang/vbs_zh_codex_starter/p2/lib}
LHE=$1; SC=$2; N=$3; SEED=$4; OUT=$5
source $LIB/scripts/setup_stack.sh >/dev/null
W=$(dirname "$OUT"); mkdir -p "$W"
case "$LHE" in *.gz) gunzip -c "$LHE" > "$W/in.lhe"; LHE="$W/in.lhe";; esac
CM="$W/py8.cmnd"
cat ${COMMON_CMND:-$LIB/cards/phase03_smoke/py8_common_CP5.cmnd} > "$CM"
sed -e "s#NEVENTS#$N#; s#LHEFILE#$LHE#; s#PYSEED#$SEED#" "$SC" >> "$CM"
cp "${DELPHES_CARD:-$LIB/cards/phase04_candidates/delphes_card_CMS_slim_v1.tcl}" "$W/delphes_card_CMS.tcl"
sed -i "1i set RandomSeed $(( SEED % 900000000 + 1 ))" "$W/delphes_card_CMS.tcl"
( cd "$W" && DelphesPythia8 delphes_card_CMS.tcl py8.cmnd "$OUT" )
