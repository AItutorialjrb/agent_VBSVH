#!/usr/bin/env python3
"""E1 seed allocator (brief_E1): seed = 2_000_000 + 100_000*7 + 1000*sample_index + J (R=7, index<100, J<1000).
J convention: 100 gridpack, 101 test job, >=200 production jobs (>=700 top-up).  check() asserts uniqueness inside the request and against every seed
found in p2/production/wh/SAMPLES.csv (mg_seed_range, file names), the file names of p2/production/{wh,e1} and of the frozen ZH production (repo-root production/),
and config/seeds_used_preG1.txt.  Toy seeds use a separate scheme (see scripts/e1/toy_seeds.py, later)."""
import os, re, glob
ROOT = "/eos/home-r/rjiang/vbs_zh_codex_starter"; WH = f"{ROOT}/p2/runs/multi_r1/wh"; R = 7
REG = {"P1_Wjets": 1, "P1_ttjj": 2, "P1_Wajjj": 3,
       "Wa13": 10, "Zlla13": 11, "tta1l13": 12, "tta2l13": 13, "Wjj13": 14, "Zjj13": 15, "Wjj13rate": 16, "Zlla13q15": 17, "Zlla13q25": 18, "Wa13q15": 19, "Wa13q25": 20, "Wgg13": 21, "Zllgg13": 22, "Q_aabbj": 30, "Q_aaccj": 31}
def seed(sample, J):
    assert 0 <= J < 1000 and REG[sample] < 100
    return 2_000_000 + 100_000*R + 1000*REG[sample] + J
def _used():
    s = set()
    for l in open(f"{WH}/config/seeds_used_preG1.txt"):
        if l.strip() and not l.startswith("#"): s.add(int(l.split()[0]))
    txt = open(f"{ROOT}/p2/production/wh/SAMPLES.csv").read()
    for m in re.finditer(r"_s(\d{6,9})", txt): s.add(int(m.group(1)))
    for m in re.finditer(r"(\d{7,9})\.\.(\d{7,9})", txt): s |= set(range(int(m.group(1)), int(m.group(2))+1)) if int(m.group(2))-int(m.group(1)) < 2000 else set()
    for d in (f"{ROOT}/p2/production/wh", f"{ROOT}/production", f"{ROOT}/p2/production/e1"):
        if os.path.isdir(d):
            for sub in os.scandir(d):
                if sub.is_dir():
                    for f in os.scandir(sub.path):
                        m = re.search(r"_s(\d{6,9})", f.name)
                        if m: s.add(int(m.group(1)))
    return s
def check(seeds):
    seeds = list(seeds); assert len(set(seeds)) == len(seeds), "duplicate seed in request"
    clash = set(seeds) & _used(); assert not clash, f"collision with used seeds: {sorted(clash)[:10]}"
    assert all(2_700_000 <= v < 2_800_000 for v in seeds); return True
if __name__ == "__main__":
    u = _used(); print(len(u), "used seeds loaded; E1 range 2.7M-2.8M clashes:", sorted(x for x in u if 2_700_000 <= x < 2_800_000)[:10])
