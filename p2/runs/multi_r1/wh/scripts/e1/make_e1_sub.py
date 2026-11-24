#!/usr/bin/env python3
"""Writes E1 job submit files.  Usage: make_e1_sub.py test|prod <name> ; rows defined in PLAN below.  Output: work/e1/condor/e1_<kind>_<name>.sub
Seeds: seeds_e1.seed(sample, J) (J=101 test, >=200 prod), asserted unique/clash-free.  Executable: scripts/e1/run_job_e1.sh (lib wrapper + MODE).
Submission (EosSubmit schedd): bash -lc 'module load lxbatch/eossubmit; condor_q -name bigbird103.cern.ch -nobatch; condor_submit <file>'."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seeds_e1 as S
E = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"; PROD = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/production/e1"
OLD = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/gridpacks"
GPK = {"P1_Wjets": f"{OLD}/F_Wjjjj_gridpack_s2126100.tar.gz", "P1_ttjj": f"{OLD}/T_ttjj_1l_gridpack_s2127100.tar.gz", "P1_Wajjj": f"{OLD}/F_QCD_Wajjj_nomjj_gridpack_s2145100.tar.gz"}
for s, J in (("Wa13", 10), ("Zlla13", 11), ("tta1l13", 12), ("tta2l13", 13), ("Wjj13", 14), ("Zjj13", 15), ("Wjj13rate", 16)):
    base = {"Wjj13rate": "Wjj13"}.get(s, s); GPK[s] = f"{E}/work/e1/gridpacks/{base}_gridpack_s{S.seed(base, 100)}.tar.gz"
for s_ in ("Q_aabbj", "Q_aaccj", "Wgg13", "Zllgg13"):
    GPK[s_] = f"{E}/work/e1/gridpacks/{s_}_gridpack_s{S.seed(s_, 100)}.tar.gz"
for s_ in ("Zlla13q15", "Zlla13q25", "Wa13q15", "Wa13q25"):   # merging-scale variants: same gridpack as the nominal, different PY8 qCut (independent LHE seed)
    b = s_.split("q")[0]; GPK[s_] = f"{E}/work/e1/gridpacks/{b}_gridpack_s{S.seed(b, 100)}.tar.gz"
# sample: (cmnd, mode, flavour, mem MB)
CFG = {"Q_aabbj": ("py8_generic.cmnd", "slim", "longlunch", 6000), "Q_aaccj": ("py8_generic.cmnd", "slim", "longlunch", 6000),
       "Wgg13": ("py8_generic.cmnd", "slim", "longlunch", 6000), "Zllgg13": ("py8_generic.cmnd", "slim", "longlunch", 6000),
       "P1_Wjets": ("py8_generic.cmnd", "trace", "longlunch", 6000), "P1_ttjj": ("py8_generic.cmnd", "trace", "longlunch", 6000), "P1_Wajjj": ("py8_generic.cmnd", "trace", "longlunch", 6000),
       "Wa13": ("py8_mlm_wa13.cmnd", "slim", "longlunch", 6000), "Zlla13": ("py8_mlm_wa13.cmnd", "slim", "longlunch", 6000), "tta1l13": ("py8_generic.cmnd", "slim", "longlunch", 6000),
       "tta2l13": ("py8_generic.cmnd", "slim", "longlunch", 6000), "Wjj13": ("py8_generic.cmnd", "slim", "longlunch", 6000), "Zjj13": ("py8_generic.cmnd", "slim", "longlunch", 6000),
       "Zlla13q15": ("py8_mlm_wa13_q15.cmnd", "slim", "longlunch", 6000), "Zlla13q25": ("py8_mlm_wa13_q25.cmnd", "slim", "longlunch", 6000), "Wa13q15": ("py8_mlm_wa13_q15.cmnd", "slim", "longlunch", 6000), "Wa13q25": ("py8_mlm_wa13_q25.cmnd", "slim", "longlunch", 6000),
       "Wjj13rate": ("py8_generic.cmnd", "rate", "longlunch", 8000)}
def sub(kind, name, rows, log):
    hdr = f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {E}/scripts/e1/run_job_e1.sh
arguments = $(sample) $(gp) $(nev) $(seed) $(cmnd) $(odir) 0 0 $(mode)
transfer_input_files = {LIB}/scripts/setup_stack.sh, {LIB}/scripts/run_py8_delphes.sh, {LIB}/scripts/slim_gentruth.py, {E}/scripts/e1/e1_trace.py, {E}/scripts/rate_genuine.py, {LIB}/cards/phase03_smoke/py8_common_CP5.cmnd, {E}/cards/$(cmnd), {LIB}/cards/phase04_candidates/delphes_card_CMS_slim_v1.tcl
output = {E}/work/e1/condor/$(sample)_$(seed).out
error = {E}/work/e1/condor/$(sample)_$(seed).err
log = {E}/work/e1/condor/{log}
request_cpus = 1
request_memory = $(mem)
+JobFlavour = "$(flav)"
max_retries = 1
success_exit_code = 0
on_exit_hold = (ExitCode =?= 19)
on_exit_hold_reason = "gridpack not yet available"
periodic_release = (HoldReasonCode =?= 3) && ((time() - EnteredCurrentStatus) > 1800) && (NumJobStarts < 20)
queue sample, gp, cmnd, nev, seed, odir, mode, flav, mem from (
"""
    return hdr + "".join(rows) + ")\n"
def make(kind, specs):
    """specs: list of (sample, njobs, nev_per_job, J0)"""
    rows = []; seeds = []
    for s, nj, nev, J0 in specs:
        cm, mode, fl, mem = CFG[s]; od = (f"{E}/work/e1/test/{s}" if kind == "test" else (f"{PROD}/{s}" if mode != "rate" else f"{PROD}/{s}"))
        for j in range(nj):
            sd = S.seed(s, J0+j); seeds.append(sd); rows.append(f"  {s} {GPK[s]} {cm} {nev} {sd} {od} {mode} {fl} {mem}\n")
    S.check(seeds); return rows, seeds
if __name__ == "__main__":
    kind, name = sys.argv[1:3]; plan = eval(open(f"{S.WH}/scripts/e1/plan_{name}.py").read())
    rows, seeds = make(kind, plan[kind]); out = f"{S.WH}/work/e1/condor/e1_{kind}_{name}.sub"
    for s, *_ in plan[kind]: os.makedirs(f"{S.WH}/work/e1/test/{s}" if kind == "test" else f"{S.ROOT}/p2/production/e1/{s}", exist_ok=True)
    open(out, "w").write(sub(kind, name, rows, f"e1_{kind}_{name}.log")); print(out, len(rows), "jobs, seeds", min(seeds), max(seeds))
