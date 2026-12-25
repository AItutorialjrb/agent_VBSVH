#!/usr/bin/env python3
"""E3 overlap diagnostic: the selected G-row and B-row events split by generator n_prompt_photons (npr; the frozen F_*_Zajj rows keep npr <= 1).
Runs scripts/e3_zh/e3_yields.py in-process (same arguments) and then counts raw / weighted events at the full selection in the window and in the wide range.
Usage: python3 -P e3_npr_split.py <out.json> <e3_yields.py args...>"""
import sys, json, numpy as np
out = sys.argv[1]; Y = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/scripts/e3_zh/e3_yields.py"
sys.argv = [Y, "/dev/null"] + sys.argv[2:]; g = dict(__name__="e3y"); exec(compile(open(Y).read(), Y, "exec"), g)
res = {}
for sid in g["REG"]:
    d = g["DATA"][sid]; pre, lg, jb, vbs, win, wide = g["masks"](d, g["OPT"]); full = pre & lg & jb & vbs; w = g["REG"][sid]["w_evt_fb"]*500.0
    r = {}
    for nm, m in (("win", full & win), ("wide", full & wide)):
        npr = d["npr"][m].astype(int); r[nm] = {f"npr{k}": int((npr == k).sum()) for k in range(4)}; r[nm]["npr_le1_frac_raw"] = float((npr <= 1).mean()) if len(npr) else None
    res[sid] = r; print(sid, r, flush=True)
json.dump(res, open(out, "w"), indent=1)
