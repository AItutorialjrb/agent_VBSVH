#!/usr/bin/env python3
"""E1 D45 retraining-trigger check: share of lost-lepton and non-prompt classes in the selected background at the FROZEN cut-based selection (selection_final.json), v12 table vs v13 table; trigger if |relative change| > 30 %.
Also reports the cut-based rescan on table_v13 (scan_v13.json, pre-declared grid/criteria) vs the frozen choice.  Writes work/sel/selection_v13_d45.json"""
import json, numpy as np
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; sel = json.load(open(f"{W}/work/sel/selection_final.json")); cb = sel["cut_based"]["cuts"]; out = {}
for tag, tn in (("v12", "table_v12"), ("v13", "table_v13")):
    t = dict(np.load(f"{W}/work/sel/{tn}.npz")); meta = json.load(open(f"{W}/work/sel/{tn}_meta.json")); cid = meta["classes"]
    m = (t["mjj"] > cb["mjj"]) & (t["deta"] > cb["deta"]) & (t["ptgg"] > cb["ptgg"]) & (t["met"] > cb["met"]) & (t["mt"] > cb["mt"]) & (t["ptl"] > cb["ptl"]) & (np.abs(t["mgg"]-125) < cb["hw"]) & (t["zstar"] < cb["zs"]); sig = t["cls"] == cid["signal"]
    b = t["w"][m & ~sig].sum(); s = t["w"][m & sig].sum(); cl = {c: float(t["w"][m & (t["cls"] == i)].sum()) for c, i in cid.items()}
    out[tag] = dict(s=float(s), b=float(b), classes=cl, shares={c: v/b for c, v in cl.items() if c != "signal"})
out["rel_change_share"] = {c: (out["v13"]["shares"][c]/out["v12"]["shares"][c]-1.0) if out["v12"]["shares"][c] > 0 else None for c in out["v12"]["shares"]}
out["D45_classes"] = {c: out["rel_change_share"][c] for c in ("lost_lepton_egamma", "nonprompt_lepton")}; out["D45_trigger_fired"] = any(abs(v) > 0.30 for v in out["D45_classes"].values())
sc = json.load(open(f"{W}/work/sel/scan_v13.json")); out["rescan_v13"] = dict(chosen=sc["chosen"], zmax=sc["Zmax"], frozen_cuts=cb); json.dump(out, open(f"{W}/work/sel/selection_v13_d45.json", "w"), indent=1, default=float)
print({k: out[k] for k in ("D45_classes", "D45_trigger_fired")}); print("v12 b %.3f v13 b %.3f; rescan chosen %s" % (out["v12"]["b"], out["v13"]["b"], sc["chosen"]["cuts"]))
