#!/usr/bin/env python3
"""E2 Step 2: writes work/e2/condor/e2_gridpacks.sub (gridpack jobs, J=100) with seed assertion (seeds registered on write).
Submit only after `condor_q` shows no E2 gridpack job: condor_submit work/e2/condor/e2_gridpacks.sub"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seeds_e2 as S
E = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"
GP = {"D_QCD_Wajj_Wlva": (8, 16000, "tomorrow"), "D_EW_Wajj_Wlva": (8, 16000, "tomorrow")}
t = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {LIB}/scripts/condor/make_gridpack.sh
arguments = $(card) $(gseed) {E}/work/e2/gridpacks $(ncore)
transfer_input_files = {LIB}/scripts/setup_stack.sh, {E}/cards/e2/$(card).mg5
output = {E}/work/e2/condor/gp_$(card).out
error = {E}/work/e2/condor/gp_$(card).err
log = {E}/work/e2/condor/e2_gridpacks.log
request_cpus = $(ncore)
request_memory = $(mem)
request_disk = 20000000
+JobFlavour = "$(flav)"
max_retries = 1
queue card, gseed, ncore, mem, flav from (
"""
out = f"{S.WH}/work/e2/condor/e2_gridpacks.sub"; assert not os.path.exists(out), "submit file exists: never rewritten"
seeds = []
for s, (nc, mem, fl) in GP.items(): sd = S.seed(s, 100); seeds.append(sd); t += f"  {s} {sd} {nc} {mem} {fl}\n"
S.check(seeds); open(out, "w").write(t + ")\n"); print(seeds)
