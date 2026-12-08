#!/usr/bin/env python3
"""Collect MG5 cross sections / diagram counts from work/smoke/*/{status.txt,mg5.log} -> work/smoke/xs_summary.json (fb)."""
import re, glob, json, os
out = {}
for d in sorted(glob.glob("work/smoke/*/")):
    n = os.path.basename(d.rstrip("/")); st = os.path.join(d, "status.txt")
    if not os.path.exists(st): continue
    s = open(st).read(); m = re.search(r"Cross-section :\s+(\S+) \+- (\S+) pb", s); rc = re.search(r"rc=(\d+)", s); wall = re.search(r"wall_s=(\d+)", s)
    log = open(os.path.join(d, "mg5.log"), errors="ignore").read()
    dg = re.findall(r"Total: (\d+) processes with (\d+) diagrams", log)
    nev = re.search(r"Nb of events :\s+(\d+)", s)
    out[n] = dict(rc=int(rc.group(1)) if rc else None, wall_s=int(wall.group(1)) if wall else None,
                  sigma_fb=float(m.group(1))*1000 if m else None, err_fb=float(m.group(2))*1000 if m else None,
                  n_proc=int(dg[-1][0]) if dg else None, n_diag=int(dg[-1][1]) if dg else None, n_events=int(nev.group(1)) if nev else None)
json.dump(out, open("work/smoke/xs_summary.json", "w"), indent=1)
for k, v in out.items(): print(f"{k:28s} rc={v['rc']} sigma={v['sigma_fb']} +- {v['err_fb']} fb  proc/diag={v['n_proc']}/{v['n_diag']} nev={v['n_events']} wall={v['wall_s']}s")
