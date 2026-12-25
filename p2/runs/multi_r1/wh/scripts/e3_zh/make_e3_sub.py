#!/usr/bin/env python3
"""E3 submit files (never rewritten). Usage: make_e3_sub.py gp|test|prod -> work/e3_zh/condor/e3_<kind>.sub
gp  : gridpacks (J=100), lib make_gridpack.sh, 8 cores, flavour 'tomorrow' -> work/e3_zh/gridpacks/
test: 1 x 2000 events per sample (J=101), keeps LHE + full Delphes -> work/e3_zh/test/<sample>/
prod: QCD 100 x 2000 (J=200..299), EW 50 x 2000 (J=200..249) -> p2/production/e3_zh/<sample>/
Job: p2/lib/scripts/condor/run_job.sh (byte-identical to the frozen ZH scripts/condor/run_job.sh), PY8 py8_generic.cmnd (QCD) /
py8_generic_dipole.cmnd (EW) and delphes_card_CMS_slim_v1.tcl from p2/lib/cards (identical to the frozen ZH cards, as B_QCD/B_EW_zaajj)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seeds_e3 as S
E = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"; PROD = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/production/e3_zh"
SAMP = ("G_QCD_Zajj_Zlla", "G_EW_Zajj_Zlla")
GPK = {s: f"{E}/work/e3_zh/gridpacks/{s}_gridpack_s{S.seed(s, 100)}.tar.gz" for s in SAMP}
CMND = {"G_QCD_Zajj_Zlla": "py8_generic.cmnd", "G_EW_Zajj_Zlla": "py8_generic_dipole.cmnd"}
PLAN = {"test": [("G_QCD_Zajj_Zlla", 1, 2000, 101), ("G_EW_Zajj_Zlla", 1, 2000, 101)],
        "prod": [("G_QCD_Zajj_Zlla", 100, 2000, 200), ("G_EW_Zajj_Zlla", 50, 2000, 200)]}
def loc(p): return p.replace("/eos/user/r/rjiang", "/eos/home-r/rjiang")
GP_HDR = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {LIB}/scripts/condor/make_gridpack.sh
arguments = $(card) $(gseed) {E}/work/e3_zh/gridpacks 8
transfer_input_files = {LIB}/scripts/setup_stack.sh, {E}/cards/e3_zh/$(card).mg5
output = {E}/work/e3_zh/condor/gp_$(card).out
error = {E}/work/e3_zh/condor/gp_$(card).err
log = {E}/work/e3_zh/condor/e3_gp.log
request_cpus = 8
request_memory = 16000
request_disk = 20000000
+JobFlavour = "tomorrow"
max_retries = 1
queue card, gseed from (
"""
JOB_HDR = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {LIB}/scripts/condor/run_job.sh
arguments = $(sample) $(gp) $(nev) $(seed) $(cmnd) $(odir) $(klhe) $(kfull)
transfer_input_files = {LIB}/scripts/setup_stack.sh, {LIB}/scripts/run_py8_delphes.sh, {LIB}/scripts/slim_gentruth.py, {LIB}/cards/phase03_smoke/py8_common_CP5.cmnd, {LIB}/cards/phase03_smoke/$(cmnd), {LIB}/cards/phase04_candidates/delphes_card_CMS_slim_v1.tcl
output = {E}/work/e3_zh/condor/$(sample)_$(seed).out
error = {E}/work/e3_zh/condor/$(sample)_$(seed).err
log = {E}/work/e3_zh/condor/LOGNAME
request_cpus = 1
request_memory = 4000
+JobFlavour = "longlunch"
max_retries = 1
success_exit_code = 0
queue sample, gp, cmnd, nev, seed, odir, klhe, kfull from (
"""
if __name__ == "__main__":
    kind = sys.argv[1]; out = f"{S.WH}/work/e3_zh/condor/e3_{kind}.sub"; assert not os.path.exists(out), "submit file exists: never rewritten"
    os.makedirs(f"{S.WH}/work/e3_zh/condor", exist_ok=True); rows = []; seeds = []
    if kind == "gp":
        os.makedirs(f"{S.WH}/work/e3_zh/gridpacks", exist_ok=True)
        for s in SAMP: sd = S.seed(s, 100); seeds.append(sd); rows.append(f"  {s} {sd}\n")
        S.check(seeds); open(out, "w").write(GP_HDR + "".join(rows) + ")\n"); print(out, seeds); sys.exit()
    njobs = sum(p[1] for p in PLAN[kind]); assert njobs <= 160, "budget: at most 160 production jobs"
    for s, nj, nev, J0 in PLAN[kind]:
        assert os.path.exists(loc(GPK[s])), f"gridpack missing {GPK[s]}"
        od = f"{E}/work/e3_zh/test/{s}" if kind == "test" else f"{PROD}/{s}"; os.makedirs(loc(od), exist_ok=True); k = 1 if kind == "test" else 0
        for j in range(nj): sd = S.seed(s, J0+j); seeds.append(sd); rows.append(f"  {s} {GPK[s]} {CMND[s]} {nev} {sd} {od} {k} {k}\n")
    S.check(seeds); open(out, "w").write(JOB_HDR.replace("LOGNAME", f"e3_{kind}.log") + "".join(rows) + ")\n"); print(out, len(rows), "jobs, seeds", min(seeds), max(seeds))
