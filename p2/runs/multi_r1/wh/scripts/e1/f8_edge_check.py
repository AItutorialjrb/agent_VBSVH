#!/usr/bin/env python3
"""F8: explicit F2 edge assertion on the EXISTING outputs (no refits).  Rule: (i) NO kW edge touch at all: no cell with q < 2.30 / 5.99 (2D) on the first/last kW row and no profiled 1-D kW interval (q < 1 / 3.84) reaching the first/last kW grid point;
(ii) a kZ edge touch is allowed ONLY as the declared unbounded case, i.e. the map extends to |kZ| = 10 on both sides and the touch is on the |kZ| = 10 columns.  Reads every work/stat/couplings*_v14.json (map2d of the WH model; maps WH/ZH/VH of the VH model)."""
import json, glob, numpy as np
S = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/stat"; out = {}; ok_all = True
for f in sorted(glob.glob(f"{S}/couplings*_v14.json")):
    d = json.load(open(f)); maps = {"map2d": d["map2d"]} if "map2d" in d else dict(d.get("maps", {}))
    for lab, m in maps.items():
        q = np.array(m["q"]); kW = np.array(m["kW"]); kZ = np.array(m["kZ"]); r = {}
        kw_touch = [nm for nm, cut in (("2D68", 2.30), ("2D95", 5.99)) if ((q <= cut)[0, :].any() or (q <= cut)[-1, :].any())] + [nm for nm, cut in (("kW68", 1.0), ("kW95", 3.84)) if ((q.min(axis=1) <= cut)[0] or (q.min(axis=1) <= cut)[-1])]
        kz_touch = [nm for nm, cut in (("2D68", 2.30), ("2D95", 5.99)) if ((q <= cut)[:, 0].any() or (q <= cut)[:, -1].any())] + [nm for nm, cut in (("kZ68", 1.0), ("kZ95", 3.84)) if ((q.min(axis=0) <= cut)[0] or (q.min(axis=0) <= cut)[-1])]
        kz10 = abs(kZ[0]) >= 10.0 - 1e-9 and abs(kZ[-1]) >= 10.0 - 1e-9
        ok = (not kw_touch) and ((not kz_touch) or kz10); ok_all &= ok
        out[f"{f.split('/')[-1]}::{lab}"] = dict(kW_range=[float(kW[0]), float(kW[-1])], kZ_range=[float(kZ[0]), float(kZ[-1])], kW_edge_touch=kw_touch, kZ_edge_touch=kz_touch, declared_unbounded=bool(kz_touch) and kz10, PASS=bool(ok))
json.dump(dict(rule=__doc__, all_pass=bool(ok_all), maps=out), open(f"{S}/f2_edge_check_v14.json", "w"), indent=1, default=lambda o: bool(o) if hasattr(o, "dtype") else str(o)); print("maps", len(out), "all pass", ok_all, "unbounded in kZ:", sum(v["declared_unbounded"] for v in out.values()), "kW touches:", sum(bool(v["kW_edge_touch"]) for v in out.values()))
