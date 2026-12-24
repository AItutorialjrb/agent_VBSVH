#!/usr/bin/env python3
"""E2 fit submit files (E2_fit_prompt.md step 5). Usage: make_fit_sub.py test|prod -> work/e2/condor/e2_fit_<kind>.sub (never rewritten).
test: mgg 500 both (the slowest 500 fb^-1 task); prod: mgg 1000/3000 x wh/both (mgg 500 wh runs interactively, < 10 min)."""
import sys, os
E = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"; H = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"
PLAN = {"test": [(500, "both", "")], "prod": [(L, w, b) for L in (1000, 3000) for w in ("wh", "both") for b in (1, 2, 3)]}   # prod: with-E2 only, one mu95 band per job (test job took 5.7 h for nominal + E2); nominal at 1000/3000 = frozen v14 results
kind = sys.argv[1]; out = f"{H}/work/e2/condor/e2_fit_{kind}.sub"; assert not os.path.exists(out), "submit file exists: never rewritten"
for L, w, b in PLAN[kind]: assert not os.path.exists(f"{H}/work/e2/fits/mgg_{L}_{w}" + (f"_e2_b{b}" if b else "") + ".json"), f"result exists: {L} {w} {b}"
hdr = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {E}/scripts/e2/job_fit_e2.sh
arguments = $(lumi) $(which) $(band)
transfer_input_files = {LIB}/scripts/setup_stack.sh
output = {E}/work/e2/condor/fit_$(lumi)_$(which)_b$(band).out
error = {E}/work/e2/condor/fit_$(lumi)_$(which)_b$(band).err
log = {E}/work/e2/condor/e2_fit_{kind}.log
request_cpus = 1
request_memory = 4000
+JobFlavour = "workday"
max_retries = 1
success_exit_code = 0
queue lumi, which, band from (
"""
open(out, "w").write(hdr + "".join(f"  {L} {w} {b}\n" for L, w, b in PLAN[kind]) + ")\n"); print(out, len(PLAN[kind]), "jobs")
