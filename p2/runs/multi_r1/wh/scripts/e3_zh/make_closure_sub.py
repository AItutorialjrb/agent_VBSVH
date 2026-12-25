#!/usr/bin/env python3
"""E3 Step 1: writes work/e3_zh/condor/e3_closure.sub (4 zero-jet MG5 runs, J=100), seeds asserted and registered on write.
Submit only after condor_q shows no E3 job: condor_submit work/e3_zh/condor/e3_closure.sub"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seeds_e3 as S
E = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"
RUNS = {"E3_close_A": "A_close", "E3_close_B": "B_close", "E3_close_F": "F_close", "E3_close_Aorig": "Aorig_close"}
t = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {E}/scripts/e3_zh/closure_job.sh
arguments = $(card) $(gseed) {E}/work/e3_zh/closure 4
transfer_input_files = {LIB}/scripts/setup_stack.sh, {E}/cards/e3_zh/$(card).mg5
output = {E}/work/e3_zh/condor/cl_$(card).out
error = {E}/work/e3_zh/condor/cl_$(card).err
log = {E}/work/e3_zh/condor/e3_closure.log
request_cpus = 4
request_memory = 8000
request_disk = 10000000
+JobFlavour = "workday"
max_retries = 1
queue card, gseed from (
"""
os.makedirs(f"{S.WH}/work/e3_zh/condor", exist_ok=True); os.makedirs(f"{S.WH}/work/e3_zh/closure", exist_ok=True)
out = f"{S.WH}/work/e3_zh/condor/e3_closure.sub"; assert not os.path.exists(out), "submit file exists: never rewritten"
seeds = []
for c, s in RUNS.items(): sd = S.seed(s, 100); seeds.append(sd); t += f"  {c} {sd}\n"
S.check(seeds); open(out, "w").write(t + ")\n"); print(seeds)
