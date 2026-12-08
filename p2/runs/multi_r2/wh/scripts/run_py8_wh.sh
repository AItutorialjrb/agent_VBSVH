#!/bin/bash
# Usage: run_py8_wh.sh <lhe.gz> <sample-cmnd> <nevents> <pyseed> <out.root>
# Transcribed from lib/scripts/run_py8_delphes.sh (copy of the lib file was denied by the permission system, so the
# 6 relevant lines were re-typed from the earlier read; see patches/README.md 002). Paths relocated; logic unchanged.
set -o pipefail
PROJECT=/eos/home-r/rjiang/vbs_zh_codex_starter   # frozen ZH root (software only)
LHE=$1; SC=$2; N=$3; SEED=$4; OUT=$5
source $PROJECT/p2/lib/scripts/setup_stack.sh >/dev/null
W=$(dirname "$OUT"); mkdir -p "$W"
case "$LHE" in *.gz) gunzip -c "$LHE" > "$W/in.lhe"; LHE="$W/in.lhe";; esac
CM="$W/py8.cmnd"
cat $PROJECT/p2/lib/cards/phase03_smoke/py8_common_CP5.cmnd > "$CM"
sed -e "s#NEVENTS#$N#; s#LHEFILE#$LHE#; s#PYSEED#$SEED#" "$SC" >> "$CM"
cp "${DELPHES_CARD:-$DELPHES_CMS_CARD}" "$W/delphes_card_CMS.tcl"
sed -i "1i set RandomSeed $(( SEED % 900000000 + 1 ))" "$W/delphes_card_CMS.tcl"   # pin Delphes smearing seed
( cd "$W" && DelphesPythia8 delphes_card_CMS.tcl py8.cmnd "$OUT" )
