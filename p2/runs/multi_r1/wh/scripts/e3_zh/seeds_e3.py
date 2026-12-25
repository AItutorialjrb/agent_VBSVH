#!/usr/bin/env python3
"""E3 seed allocator (E3_ZH_prompt.md; SPEC 3.4): seed = 2_000_000 + 100_000*9 + 1000*sample_index + J (P=2, R=9; R=7 E1, R=8 E2).
J: 100 closure run / gridpack, 101 test job, >=200 production. check() asserts uniqueness in the request and against all used seeds
(E2 collector = E1 collector + p2/production/e2 + work/e2/seeds_used.txt) plus p2/production/e3_zh and work/e3_zh/seeds_used.txt."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e2"))
import seeds_e2 as E2
ROOT = E2.ROOT; WH = E2.WH; R = 9
REG = {"A_close": 1, "B_close": 2, "F_close": 3, "Aorig_close": 4, "G_QCD_Zajj_Zlla": 10, "G_EW_Zajj_Zlla": 11}
LOG = f"{WH}/work/e3_zh/seeds_used.txt"
def seed(sample, J):
    assert 0 <= J < 1000 and REG[sample] < 100
    return 2_000_000 + 100_000*R + 1000*REG[sample] + J
def _used():
    s = E2._used(); d = f"{ROOT}/p2/production/e3_zh"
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
    assert all(2_900_000 <= v < 3_000_000 for v in seeds), "seed outside the R=9 range"
    clash = set(seeds) & _used(); assert not clash, f"collision with used seeds: {sorted(clash)[:10]}"
    if register:
        with open(LOG, "a") as f: f.write("".join(f"{v}\n" for v in seeds))
    return True
if __name__ == "__main__":
    u = _used(); print(len(u), "used seeds; in 2.9M-3.0M:", sorted(x for x in u if 2_900_000 <= x < 3_000_000)[:20])
