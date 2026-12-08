#!/usr/bin/env python3
"""Phase 03 condor submission: one test job per production card (gridpack build + 2000-event test + PY8 + slim Delphes).
Usage: p03_submit.py [--dry]   Seeds: SPEC_G0 3.4 via seeds.py; J=0 gridpack build, J=999 test events (J=999 reserved for p03 tests)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__)); import seeds
WH = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r2/wh"      # xrootd-visible path
LIB = "/eos/user/r/rjiang/vbs_zh_codex_starter/p2/lib"
NEV = 2000
HAA_EW, HAA_QCD, GEN, GEND = "py8_ew_haa.cmnd", "py8_qcd_haa.cmnd", "py8_generic.cmnd", "py8_generic_dipole.cmnd"
HEAVY = {"B_EW_Wggjj_biased","B_EW_Wggjj_nomjj","B_QCD_Wggjj_biased","B_QCD_Wggjj_nomjj","B_EW_WggjjFSR_biased",
         "B_QCD_WggjjFSR_biased","F_Wjets_4j","T_ttjj_1l","F_QCD_Wgjjj"}
# card -> (cmnd, keep_full)
S = {"S_EW_WHjj_Wlnu":(HAA_EW,1),"S_EW_WHjj_Wtau":(HAA_EW,0),"H_QCD_WHjj_Wlnu":(HAA_QCD,1),"H_QCD_WHjj_Wtau":(HAA_QCD,0),
     "H_QCD_ZHjj_ll":(HAA_QCD,0),"H_QCD_ZHjj_tautau":(HAA_QCD,0),"H_VBF_Hjj":(HAA_EW,0),"H_ttH_1l":(HAA_QCD,0),
     "H_tHq_1l":(HAA_QCD,0),"H_tHW_1l":(HAA_QCD,0),
     "B_EW_Wggjj_biased":(GEND,0),"B_EW_Wggjj_nomjj":(GEND,0),"B_QCD_Wggjj_biased":(GEN,0),"B_QCD_Wggjj_nomjj":(GEN,0),
     "B_EW_WggjjFSR_biased":(GEND,0),"B_QCD_WggjjFSR_biased":(GEN,0),
     "F_QCD_Wgjj_biased":(GEN,1),"F_QCD_Wgjj_nomjj":(GEN,1),"F_EW_Wgjj_biased":(GEND,1),"F_EW_Wgjj_nomjj":(GEND,1),
     "F_QCD_Wgjjj":(GEN,0),"F_Wjets_4j":(GEN,0),"T_tta_1l":(GEN,0),"T_ttaa_1l":(GEN,0),"T_tWa_1l":(GEN,0),"T_tt_1l":(GEN,0),
     "T_ttjj_1l":(GEN,0),"Q_aajj_nplep":(GEN,0),"F_QCD_Zgjj_ll_biased":(GEN,1),"F_QCD_Zgjj_ll_nomjj":(GEN,1)}
rows=[]; allseeds=[]
for c,(cm,kf) in S.items():
    gs, es = seeds.seed(c,0), seeds.seed(c,999); allseeds += [gs,es]
    assert os.path.exists(f"cards/phase02/prod/{c}.mg5"), c
    rows.append(dict(sample=c,gseed=gs,eseed=es,cmnd=cm,nev=NEV,keep_full=kf,ncore=8,mem=16000,
                     flav="tomorrow" if c in HEAVY else "workday",out=f"{WH}/work/p03/condor/{c}"))
assert len(set(allseeds))==len(allseeds), "duplicate seeds"
hdr=f"""universe = vanilla
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
executable = {WH}/scripts/condor/p03_job.sh
arguments = $(card) $(gseed) $(eseed) $(cmnd) $(nev) $(out) $(ncore) $(kf) 1
transfer_input_files = {LIB}/scripts/setup_stack.sh, {LIB}/scripts/condor/make_gridpack.sh, {LIB}/scripts/condor/run_job.sh, {LIB}/scripts/run_py8_delphes.sh, {LIB}/scripts/slim_gentruth.py, {LIB}/cards/phase03_smoke/py8_common_CP5.cmnd, {LIB}/cards/phase04_candidates/delphes_card_CMS_slim_v1.tcl, {WH}/cards/phase03/$(cmnd), {WH}/cards/phase02/prod/$(card).mg5
output = {WH}/work/p03/condor_logs/$(card).out
error = {WH}/work/p03/condor_logs/$(card).err
log = {WH}/work/p03/condor_logs/p03.log
request_cpus = $(ncore)
request_memory = $(mem)
request_disk = 20000000
+JobFlavour = "$(flav)"
max_retries = 0
queue card, gseed, eseed, cmnd, nev, kf, ncore, mem, flav, out from (
"""
# lib cmnd generic files are not in cards/phase03: copy them there (identical bytes) for transfer
for g in (GEN,GEND):
    d=f"cards/phase03/{g}"
    if not os.path.exists(d): open(d,"wb").write(open(f"/eos/home-r/rjiang/vbs_zh_codex_starter/p2/lib/cards/phase03_smoke/{g}","rb").read())
body="".join(f"  {r['sample']} {r['gseed']} {r['eseed']} {r['cmnd']} {r['nev']} {r['keep_full']} {r['ncore']} {r['mem']} {r['flav']} {r['out']}\n" for r in rows)
open("config/p03_condor.sub","w").write(hdr+body+")\n")
if "--dry" in sys.argv: print(len(rows),"rows; dry"); sys.exit(0)
q=subprocess.run("condor_q -nobatch 2>/dev/null | grep -c p03_job",shell=True,capture_output=True,text=True).stdout.strip()
assert q in("0",""), "p03 jobs already in queue"
for r in rows: os.makedirs(r["out"].replace("/eos/user/","/eos/home-"[:0]+"/eos/home-r/" if False else "/eos/user/"),exist_ok=True)
json.dump({"rows":rows},open("config/p03_rows.json","w"),indent=1)
res=subprocess.run(f"bash -lc 'module load lxbatch/eossubmit; cd {WH}/config; condor_submit p03_condor.sub'",shell=True,capture_output=True,text=True)
print(res.stdout[-600:],res.stderr[-600:])
