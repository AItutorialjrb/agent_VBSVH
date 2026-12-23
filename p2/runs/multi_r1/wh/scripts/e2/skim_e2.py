#!/usr/bin/env python3
"""E2 skim wrapper: runs the UNCHANGED frozen scripts/skim.py::run on E2 slim files, with the two new samples registered in skim.CFG at run time
as ("real2", None, 1), i.e. exactly the B_*_Waajj_nomjj mode (no npr condition, kind-0 rows, all 145 LHE weights kept).
Usage: python3 -P skim_e2.py <sample> <out_dir> <slim.root> [...]  -> <out_dir>/skim_<sample>__<base>.npz/.json (skips existing)"""
import sys, os
sys.path.insert(0, "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/scripts"); import skim
for s in ("D_QCD_Wajj_Wlva", "D_EW_Wajj_Wlva"): skim.CFG[s] = skim.CFG["B_QCD_Waajj_nomjj"]
assert skim.CFG["B_QCD_Waajj_nomjj"] == skim.CFG["B_EW_Waajj_nomjj"] == ("real2", None, 1)
smp, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
for f in sys.argv[3:]:
    o = f"{od}/skim_{smp}__{os.path.basename(f)[:-5]}.npz"
    if os.path.exists(o): continue
    skim.run(smp, f, o); print("ok", o, flush=True)
