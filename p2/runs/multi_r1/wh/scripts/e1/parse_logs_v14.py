#!/usr/bin/env python3
"""E1: recover results from condor stdout where the json staging failed (output path / name bugs found 2026-11-23): F1 ranking (f1_<nuisance>.out) -> work/stat/vh_rankvh_v14.json ; scans (m14_scan_<which>.out) -> work/stat/scan_v14_<which>.json.  The values are the printed results of the unchanged scripts (rankvh1.py, scan_v14.py)."""
import json, glob, os, re, ast
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; C = f"{W}/work/e1/condor"; rows = []
for f in sorted(glob.glob(f"{C}/f1_*.out")):
    for l in open(f):
        if l.startswith("{'removed'"):
            r = ast.literal_eval(l.strip()); r['mu95_band'] = r['mu95']; r['mu95'] = r['mu95'][1]; rows.append(r)   # mu95 = median (as the old rankvh format)
json.dump(dict(model="v14", source="stdout of rankvh1.py jobs (cluster 931325)", rows=rows), open(f"{W}/work/stat/vh_rankvh_v14.json", "w"), indent=1); print("rank rows", len(rows))
for w in ("wh", "zh", "both"):
    p = f"{C}/m14_scan_{w}.out"
    if not os.path.exists(p): continue
    sc = []; rob = []
    for l in open(p):
        m = re.match(r"^(\w+) (photon|lepton) ([\d.]+) ([\d.]+) (\[.*\])", l)
        if m: sc.append(dict(kind=m.group(2), f=float(m.group(3)), Z0=float(m.group(4)), mu95=ast.literal_eval(m.group(5))))
        m = re.match(r"^robustness ([\d.]+) (\[.*\])", l)
        if m: rob.append(dict(label="ZH NPL class at the 95 % MC-stat UL (0.1328 events) as NOMINAL yield", Z0=float(m.group(1)), mu95=ast.literal_eval(m.group(2))))
    json.dump(dict(which=w, lumi=500.0, scans=sc, robustness=rob, source=f"stdout of scan_v14.py ({p})"), open(f"{W}/work/stat/scan_v14_{w}.json", "w"), indent=1); print(w, len(sc), len(rob))
