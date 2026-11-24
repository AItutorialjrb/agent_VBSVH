#!/usr/bin/env python3
"""F1/F3 condor submit files (E1 model).  Writes work/e1/condor/e1_f1_test14.sub, e1_f1_all14.sub, e1_f3_test14.sub, e1_f3_all14.sub.  Seeds: scripts/e1/toy_seeds_v13.py.
F1: one job per nuisance (+ 'none'), flavour tomorrow (1 day wall).  F3: 250 toys per job, 4 jobs per point -> 1000 toys per (channel, hypothesis, mu point); mu points = (0.6, 0.8, 1.0, 1.2, 1.5) x the asymptotic mu95 of the E1 model
(from vh_z0mu_500_a_*_v14.json); q0 (Z0): 4 jobs per channel; lambda=-1 (VH coupling) toys: 10 jobs x 200 per convention.  Test jobs use job index 900+ (unique seeds)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import toy_seeds_v13 as T
E_ = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"; S = f"{E_}/scripts"; W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"
TESTONLY = "--test-only" in sys.argv
names = ["none"] + [l.strip() for l in open(f"{W}/work/e1/rank_v14/nuisances.txt") if l.strip()]
def sub(exe, files, tag, rows, flavour="tomorrow", mem=6000):
    return f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {exe}
arguments = $(args)
transfer_input_files = {files}
output = {E_}/work/e1/condor/{tag}_$(name).out
error = {E_}/work/e1/condor/{tag}_$(name).err
log = {E_}/work/e1/condor/e1_{tag}.log
request_cpus = 1
request_memory = {mem}
+JobFlavour = "{flavour}"
max_retries = 1
queue name, args from (
""" + "".join(f"  {n} {a}\n" for n, a in rows) + ")\n"
F1files = ", ".join([f"{LIB}/scripts/setup_stack.sh"]+[f"{S}/{x}" for x in ("stat_lib.py", "stat_run.py", "vh_build.py", "vh_run.py", "llcfg.py", "toys.py")]+[f"{S}/e1/rankvh1.py"])
if not TESTONLY: open(f"{W}/work/e1/condor/e1_f1_all14.sub", "w").write(sub(f"{S}/e1/job_model14.sh", F1files, "f1", [(n, f"rankvh1.py {n}") for n in names]))
open(f"{W}/work/e1/condor/e1_f1_test14.sub", "w").write(sub(f"{S}/e1/job_model14.sh", F1files, "f1t", [("fakerate", "rankvh1.py fakerate")]))
F3files = ", ".join([f"{LIB}/scripts/setup_stack.sh"]+[f"{S}/{x}" for x in ("stat_lib.py", "stat_run.py", "vh_build.py", "vh_run.py", "llcfg.py", "toys.py", "coup_run.py")]+[f"{S}/e1/{x}" for x in ("vh_coup_v13.py", "coup_run_v13.py")])
TESTONLY = "--test-only" in sys.argv
try: MU95 = {c: json.load(open(f"{W}/work/e1/model14/vh_z0mu_500_a_{w}_v14.json"))["mu95"][1] for c, w in (("WH", "wh"), ("ZH", "zh"), ("VH", "both"))}
except FileNotFoundError:
    assert TESTONLY, "v14 asymptotic mu95 not available: bulk F3 subs need it"; MU95 = {"WH": 7.34, "ZH": 33.82, "VH": 6.85}   
FR = (0.6, 0.8, 1.0, 1.2, 1.5); seeds = []; rows = []; CH = {"WH": 0, "ZH": 1, "VH": 2}   # (test jobs use v13 mu numbers: any positive mu works)
for ch, c in CH.items():
    for j in range(4): sd = T.seed(c, 0, j); seeds.append(sd); rows.append((f"q0_{ch}_{j}", f"q0 {ch} {sd} 250"))
    for k, fr in enumerate(FR):
        mu = round(fr*MU95[ch], 3)
        for hyp, base in (("sb", 1), ("b", 11)):
            for j in range(4): sd = T.seed(c, base+k, j); seeds.append(sd); rows.append((f"qmu_{ch}_{hyp}_mu{mu}_{j}", f"qmu {ch} {mu} {sd} 250 {hyp}"))
for conv, kind in (("kzneg", 20), ("kw", 21)):
    for j in range(10): sd = T.seed(3, kind, j); seeds.append(sd); rows.append((f"lam1_{conv}_{j}", f"lam1 {conv} {sd} 200"))
T.check(seeds); toy_exe = f"{S}/e1/job_toys_v14.sh"
if not TESTONLY: open(f"{W}/work/e1/condor/e1_f3_all14.sub", "w").write(sub(toy_exe, F3files, "f3", rows, "tomorrow", 6000))
test = [("q0_VH_test", f"q0 VH {T.seed(2, 0, 900)} 20"), ("qmu_VH_sb_test", f"qmu VH {round(MU95['VH'], 3)} {T.seed(2, 3, 900)} 20 sb"), ("lam1_kzneg_test", f"lam1 kzneg {T.seed(3, 20, 900)} 10")]
T.check(seeds+[T.seed(2, 0, 900), T.seed(2, 3, 900), T.seed(3, 20, 900)]); open(f"{W}/work/e1/condor/e1_f3_test14.sub", "w").write(sub(toy_exe, F3files, "f3t", test, "longlunch", 6000))
print("F1 jobs", len(names), "F3 jobs", len(rows), "seeds unique", len(set(seeds)) == len(seeds), "range", min(seeds), max(seeds))
