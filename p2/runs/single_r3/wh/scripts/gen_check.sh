#!/bin/bash
# generate-only syntax/diagram check of a WH card (no output/launch): wh/work/gencheck/<card>.log
RUN=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/single_r3/wh; LIB=/eos/home-r/rjiang/vbs_zh_codex_starter/p2/lib
C=$1; D=$RUN/work/gencheck; mkdir -p $D /tmp/$USER/whs3_gc/$C
source $LIB/scripts/setup_stack.sh >/dev/null
sed -n '/^import model/,/^output/p' $RUN/cards/gridpack/$C.mg5 | grep -v '^output' > $D/$C.gen.mg5
echo "set automatic_html_opening False" | cat - $D/$C.gen.mg5 > /tmp/$USER/whs3_gc/$C/in.mg5
( cd /tmp/$USER/whs3_gc/$C && timeout ${2:-900} mg5_aMC in.mg5 ) > $D/$C.log 2>&1
echo "card=$C rc=$? $(grep '^Total:' $D/$C.log | tail -1)" > $D/$C.status
rm -rf /tmp/$USER/whs3_gc/$C
cat $D/$C.status
