#!/usr/bin/env python3
"""E1-L1: skim of the enriched HF samples with the 05a skim (scripts/skim.py, qlep mode: real2 photons + DIRECT Delphes lepton rows, kind 0).  Usage: l1_skim.py <sample> <out_dir> <slim.root> [...]"""
import sys, os
sys.path.insert(0, "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/scripts"); import skim
skim.CFG["Q_aabbj"] = ("qlep", None, 0); skim.CFG["Q_aaccj"] = ("qlep", None, 0)
s, od = sys.argv[1:3]; os.makedirs(od, exist_ok=True)
for f in sys.argv[3:]: skim.run(s, f, f"{od}/{os.path.basename(f)[:-5]}.npz", None)
