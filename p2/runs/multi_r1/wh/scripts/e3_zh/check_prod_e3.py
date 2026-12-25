#!/usr/bin/env python3
"""E3 Step 3 production check: per sample, expected seeds (seeds_e3, J=200..), presence of slim root + json, 'done OK' in the job .out, n_lhe = n_delphes = 2000,
seed uniqueness, gridpack sha identical to the test job, sigma (inverse-variance mean of the LHE init sigma, as final_analysis tier1_sigma; also mean PY8 sum line).
Usage: python3 -P check_prod_e3.py <out.json>"""
import sys, os, json, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import seeds_e3 as S
WH = S.WH; PROD = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/e3_zh"; NJ = {"G_QCD_Zajj_Zlla": 100, "G_EW_Zajj_Zlla": 50}
T = json.load(open(f"{WH}/work/e3_zh/test_check.json")); res = {}
for s, nj in NJ.items():
    exp = [S.seed(s, 200+j) for j in range(nj)]; js = sorted(glob.glob(f"{PROD}/{s}/{s}_s*.json")); J = [json.load(open(f)) for f in js]
    seeds = [j["mg_seed"] for j in J]; miss = sorted(set(exp)-set(seeds)); extra = sorted(set(seeds)-set(exp))
    noroot = [sd for sd in seeds if not os.path.exists(f"{PROD}/{s}/{s}_s{sd}.root")]
    notok = [sd for sd in exp if not (os.path.exists(f"{WH}/work/e3_zh/condor/{s}_{sd}.out") and "done OK" in open(f"{WH}/work/e3_zh/condor/{s}_{sd}.out").read())]
    badn = [j["mg_seed"] for j in J if not (j["n_lhe"] == j["n_delphes"] == 2000)]
    sha = sorted({j["gridpack_sha256"] for j in J})
    x = np.array([[float(v) for v in j["lhe_init_xsec_pb_err_pb_max_lprup"].split()[:2]] for j in J]); w = 1/x[:, 1]**2
    sig = 1e3*(x[:, 0]*w).sum()/w.sum(); sige = 1e3/np.sqrt(w.sum())
    py = np.array([float(j["pythia_sum_line"].split("|")[-2].split()[0])*1e12 for j in J])   # mb -> fb
    r = dict(n_jobs=len(J), n_expected=nj, missing=miss, extra=extra, duplicates=len(seeds)-len(set(seeds)), no_root=noroot, not_done_ok=notok, bad_counts=badn,
             gridpack_sha=sha, sha_as_test=(sha == [T[s]["gridpack_sha256"]]), n_events=int(sum(j["n_delphes"] for j in J)),
             sigma_lhe_ivw_fb=sig, sigma_lhe_ivw_err_fb=sige, sigma_py8_mean_fb=float(py.mean()), py8_over_lhe=float(py.mean()/sig),
             disk_bytes=int(sum(os.path.getsize(f) for f in glob.glob(f"{PROD}/{s}/*"))))
    r["PASS"] = bool(not miss and not extra and not r["duplicates"] and not noroot and not notok and not badn and r["sha_as_test"] and abs(r["py8_over_lhe"]-1) < 0.01)
    res[s] = r; print(s, r, flush=True)
json.dump(res, open(sys.argv[1], "w"), indent=1)
