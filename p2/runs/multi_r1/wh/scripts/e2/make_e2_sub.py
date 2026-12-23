#!/usr/bin/env python3
"""E2 job submit files. Usage: make_e2_sub.py test|prod  -> work/e2/condor/e2_<kind>.sub (never rewritten).
test: 1 job x 2000 events per sample (J=101) -> work/e2/test/<sample>/, keeps LHE + full Delphes (Particle) for the photon-origin check; prod: QCD 100 x 2000 (J=200..299), EW 50 x 2000 (J=200..249) -> p2/production/e2/<sample>/.
Executable: scripts/e1/run_job_e1.sh MODE slim (identical to lib run_job.sh), same PY8 card / Delphes slim_v1 card as B_*_Waajj_nomjj.
Submission (EosSubmit schedd): bash -lc 'module load lxbatch/eossubmit; condor_q -nobatch; condor_submit <file>'."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seeds_e2 as S
E = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"; PROD = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/production/e2"
GPK = {s: f"{E}/work/e2/gridpacks/{s}_gridpack_s{S.seed(s, 100)}.tar.gz" for s in ("D_QCD_Wajj_Wlva", "D_EW_Wajj_Wlva")}
CFG = {"D_QCD_Wajj_Wlva": ("py8_generic.cmnd", "longlunch", 4000), "D_EW_Wajj_Wlva": ("py8_generic_dipole.cmnd", "longlunch", 4000)}   # as B_QCD / B_EW_Waajj_nomjj
PLAN = {"test": [("D_QCD_Wajj_Wlva", 1, 2000, 101), ("D_EW_Wajj_Wlva", 1, 2000, 101)],
        "prod": [("D_QCD_Wajj_Wlva", 100, 2000, 200), ("D_EW_Wajj_Wlva", 50, 2000, 200)]}
HDR = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {E}/scripts/e1/run_job_e1.sh
arguments = $(sample) $(gp) $(nev) $(seed) $(cmnd) $(odir) $(klhe) $(kfull) slim
transfer_input_files = {LIB}/scripts/setup_stack.sh, {LIB}/scripts/run_py8_delphes.sh, {LIB}/scripts/slim_gentruth.py, {E}/scripts/e1/e1_trace.py, {E}/scripts/rate_genuine.py, {LIB}/cards/phase03_smoke/py8_common_CP5.cmnd, {E}/cards/$(cmnd), {LIB}/cards/phase04_candidates/delphes_card_CMS_slim_v1.tcl
output = {E}/work/e2/condor/$(sample)_$(seed).out
error = {E}/work/e2/condor/$(sample)_$(seed).err
log = {E}/work/e2/condor/LOGNAME
request_cpus = 1
request_memory = $(mem)
+JobFlavour = "$(flav)"
max_retries = 1
success_exit_code = 0
queue sample, gp, cmnd, nev, seed, odir, flav, mem, klhe, kfull from (
"""
if __name__ == "__main__":
    kind = sys.argv[1]; out = f"{S.WH}/work/e2/condor/e2_{kind}.sub"; assert not os.path.exists(out), "submit file exists: never rewritten"
    njobs = sum(p[1] for p in PLAN[kind]); assert njobs <= 160, "budget: at most 160 production jobs"
    rows = []; seeds = []
    for s, nj, nev, J0 in PLAN[kind]:
        assert os.path.exists(GPK[s].replace("/eos/user/r/rjiang", "/eos/home-r/rjiang")), f"gridpack missing {GPK[s]}"
        cm, fl, mem = CFG[s]; od = f"{E}/work/e2/test/{s}" if kind == "test" else f"{PROD}/{s}"
        os.makedirs(od.replace("/eos/user/r/rjiang", "/eos/home-r/rjiang"), exist_ok=True)
        for j in range(nj): sd = S.seed(s, J0+j); seeds.append(sd); k = 1 if kind == "test" else 0; rows.append(f"  {s} {GPK[s]} {cm} {nev} {sd} {od} {fl} {mem} {k} {k}\n")
    S.check(seeds); open(out, "w").write(HDR.replace("LOGNAME", f"e2_{kind}.log") + "".join(rows) + ")\n"); print(out, len(rows), "jobs, seeds", min(seeds), max(seeds))
