#!/usr/bin/env python3
"""Writes work/e1/condor/e1_gridpacks.sub (gridpack jobs, seed J=100 per sample) with seed assertion. Submit: condor_submit work/e1/condor/e1_gridpacks.sub (after condor_q check)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seeds_e1 as S
E = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"
GP = {"Wa13": (8, 16000, "tomorrow"), "Zlla13": (8, 16000, "tomorrow"), "Wjj13": (8, 16000, "workday"), "Zjj13": (8, 16000, "workday"), "tta1l13": (4, 8000, "workday"), "tta2l13": (4, 8000, "workday")}
t = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {LIB}/scripts/condor/make_gridpack.sh
arguments = $(card) $(gseed) {E}/work/e1/gridpacks $(ncore)
transfer_input_files = {LIB}/scripts/setup_stack.sh, {E}/cards/e1/$(card).mg5
output = {E}/work/e1/condor/gp_$(card).out
error = {E}/work/e1/condor/gp_$(card).err
log = {E}/work/e1/condor/e1_gridpacks.log
request_cpus = $(ncore)
request_memory = $(mem)
request_disk = 20000000
+JobFlavour = "$(flav)"
max_retries = 1
queue card, gseed, ncore, mem, flav from (
"""
seeds = []
for s, (nc, mem, fl) in GP.items(): sd = S.seed(s, 100); seeds.append(sd); t += f"  {s} {sd} {nc} {mem} {fl}\n"
S.check(seeds); open(f"{S.WH}/work/e1/condor/e1_gridpacks.sub", "w").write(t + ")\n"); print(seeds)
