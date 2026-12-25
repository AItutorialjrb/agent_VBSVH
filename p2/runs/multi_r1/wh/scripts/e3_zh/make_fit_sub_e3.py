#!/usr/bin/env python3
"""E3 fit submit files (Step 5). Usage: make_fit_sub_e3.py <kind> -> work/e3_zh/condor/e3_fit_<kind>.sub (never rewritten). One mu95 band per job (as E2 cluster 1057102).
repro: VH (both) 500 nominal, bands 1/2/3 (Step 5.1 reproduction of Z0 0.4745 / mu95 5.995; also the test of the job machinery)
prod : VH (both) 500/1000/3000 x e3/e2e3 x bands 1/2/3 (18 jobs). ZH-only fits run interactively (< 10 min). Budget: 40 fit jobs."""
import sys, os
E = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"; H = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"
PLAN = {"repro": [(500, "both", "nominal", b) for b in (1, 2, 3)],
        "repro2": [(500, "both", "nominal14", b) for b in (1, 2, 3)],   # rerun after the e3_fits.py v14-env fix (repro ran with the stat_lib default WH table)
        "zh": [(L, "zh", "e3", 0) for L in (500, 1000, 3000)],   # ZH-only E3 fits, unsplit (band 0): > 10 min interactively
        "zh2": [(L, "zh", "e3", 0) for L in (500, 1000, 3000)],   # resubmission: cluster 1065510 failed at staging (job_fit_e3.sh comment bug, exit 12)
        "prod": [(L, "both", m, b) for L in (500, 1000, 3000) for m in ("e3", "e2e3") for b in (1, 2, 3)]}
kind = sys.argv[1]; out = f"{H}/work/e3_zh/condor/e3_fit_{kind}.sub"; assert not os.path.exists(out), "submit file exists: never rewritten"
done = [f for f in os.listdir(f"{H}/work/e3_zh/condor") if f.startswith("e3_fit_") and f.endswith(".sub")]
nprev = sum(sum(1 for l in open(f"{H}/work/e3_zh/condor/{f}") if l.startswith("  ")) for f in done); assert nprev + len(PLAN[kind]) <= 40, "budget: 40 fit jobs"
for L, w, m, b in PLAN[kind]: assert not os.path.exists(f"{H}/work/e3_zh/fits/mgg_{L}_{w}_{m}" + (f"_b{b}" if b else "") + ".json"), f"result exists: {L} {w} {m} {b}"
hdr = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {E}/scripts/e3_zh/job_fit_e3.sh
arguments = $(lumi) $(which) $(model) $(band)
transfer_input_files = {LIB}/scripts/setup_stack.sh
output = {E}/work/e3_zh/condor/fit_$(lumi)_$(which)_$(model)_b$(band).out
error = {E}/work/e3_zh/condor/fit_$(lumi)_$(which)_$(model)_b$(band).err
log = {E}/work/e3_zh/condor/e3_fit_{kind}.log
request_cpus = 1
request_memory = 4000
+JobFlavour = "tomorrow"
max_retries = 1
success_exit_code = 0
queue lumi, which, model, band from (
"""
open(out, "w").write(hdr + "".join(f"  {L} {w} {m} {b}\n" for L, w, m, b in PLAN[kind]) + ")\n"); print(out, len(PLAN[kind]), "jobs; previous fit jobs", nprev)
