#!/usr/bin/env python3
"""Merge chunked k-scan outputs k_scan_both_<i>.json (model14) into k_scan_both.json (rows sorted by k; first chunk supplies grid/refs)."""
import json, glob
M = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/model14"; fs = sorted(glob.glob(f"{M}/k_scan_both_[0-9].json")); D = [json.load(open(f)) for f in fs]
out = dict(D[0]); out["rows"] = sorted([r for d in D for r in d["rows"]], key=lambda r: r["k"]); out["merged_from"] = fs; json.dump(out, open(f"{M}/k_scan_both.json", "w"), indent=1); print(len(out["rows"]), "rows")
