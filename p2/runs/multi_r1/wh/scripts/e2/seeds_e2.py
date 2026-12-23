#!/usr/bin/env python3
"""E2 seed allocator (E2_prompt.md; SPEC 3.4): seed = 2_000_000 + 100_000*8 + 1000*sample_index + J (P=2, R=8; R=7 is E1).
J: 100 closure run / gridpack, 101 test job, >=200 production.  check() asserts uniqueness inside the request and against all used seeds
(reuses the E1 collector, which scans SAMPLES.csv, p2/production/{wh,e1}, repo-root production/, seeds_used_preG1.txt) plus p2/production/e2 and work/e2/seeds_used.txt."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e1"))
import seeds_e1 as E1
ROOT = E1.ROOT; WH = E1.WH; R = 8
REG = {"A_close_p": 1, "A_close_m": 2, "B_close_p": 3, "B_close_m": 4, "F_close_p": 5, "F_close_m": 6,
       "D_QCD_Wajj_Wlva": 10, "D_EW_Wajj_Wlva": 11}
LOG = f"{WH}/work/e2/seeds_used.txt"
def seed(sample, J):
    assert 0 <= J < 1000 and REG[sample] < 100
    return 2_000_000 + 100_000*R + 1000*REG[sample] + J
def _used():
    s = E1._used(); d = f"{ROOT}/p2/production/e2"
    if os.path.isdir(d):
        for sub in os.scandir(d):
            if sub.is_dir():
                for f in os.scandir(sub.path):
                    m = re.search(r"_s(\d{6,9})", f.name)
                    if m: s.add(int(m.group(1)))
    if os.path.exists(LOG): s |= {int(l.split()[0]) for l in open(LOG) if l.strip()}
    return s
def check(seeds, register=True):
    seeds = list(seeds); assert len(set(seeds)) == len(seeds), "duplicate seed in request"
    assert all(2_800_000 <= v < 2_900_000 for v in seeds), "seed outside the R=8 range"
    clash = set(seeds) & _used(); assert not clash, f"collision with used seeds: {sorted(clash)[:10]}"
    if register:
        with open(LOG, "a") as f: f.write("".join(f"{v}\n" for v in seeds))
    return True
if __name__ == "__main__":
    u = _used(); print(len(u), "used seeds; in 2.8M-2.9M:", sorted(x for x in u if 2_800_000 <= x < 2_900_000)[:20])
