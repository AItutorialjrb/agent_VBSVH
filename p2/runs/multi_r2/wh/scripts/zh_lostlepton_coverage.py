#!/usr/bin/env python3
"""Read-only coverage test of FROZEN ZH GenTruth ntuples for the WH 'one lost lepton' backgrounds.
Per sample: generator-level (post-PY8) e/mu with pT>5 (as stored by ZH slim_gentruth). Counts
 n_events; n(>=1 lepton |eta|>2.5), n(lepton 5<pT<10) -> proves generator did not cut leptons;
 lost-lepton topology T1: exactly one prompt lepton pT>25,|eta|<2.5 and NO other prompt lepton with pT>10,|eta|<2.5
 (second lepton outside acceptance, softer, or absent above pT>5), with the second lepton actually present (pT>5) in the record or not.
Also n_prompt_photons>=2 fraction. Output work/p02/zh_coverage.json. Usage: python3 -P zh_lostlepton_coverage.py"""
import glob, json, re, sys, numpy as np, awkward as ak, uproot
ZH = "/eos/home-r/rjiang/vbs_zh_codex_starter/production/final"
out = {}
for s in ["K_EW_ZHjj_lam_p000", "B_EW_zaajj_vbs_is1h", "B_EW_zaajj_vbs_is2", "B_EW_zaajj_vbs_is3", "B_QCD_zaajj_vbs", "B_QCD_zaajj_nomjj", "H_ggZH_py8dec", "H_ZH_tautau"]:
    fs = sorted(glob.glob(f"{ZH}/{s}/*_gen.root"))
    N = 0; c = dict(lep_etagt25=0, lep_pt5_10=0, two_lep=0, T1=0, T1_second_present=0, T1_second_etagt25=0, T1_second_pt5_10=0, T1_second_absent=0, photons2=0, T1_photons2=0)
    xs = []
    for f in fs:
        j = json.load(open(f.replace("_gen.root", ".json")))
        xs.append(float(j["lhe_init_xsec_pb_err_pb_max_lprup"].split()[0]))
        t = uproot.open(f)["GenTruth"]
        pt, eta, pr = t["glep_pt"].array(), t["glep_eta"].array(), t["glep_prompt"].array()
        npg = t["n_prompt_photons"].array()
        P = pr
        lpt, leta = pt[P], eta[P]
        N += len(lpt)
        c["lep_etagt25"] += int(ak.sum(ak.any(abs(leta) > 2.5, axis=1)))
        c["lep_pt5_10"] += int(ak.sum(ak.any(lpt < 10, axis=1)))
        c["two_lep"] += int(ak.sum(ak.num(lpt) >= 2))
        good = (lpt > 25) & (abs(leta) < 2.5)
        other = (lpt > 10) & (abs(leta) < 2.5)
        T1 = (ak.sum(good, axis=1) == 1) & (ak.sum(other, axis=1) == 1)
        # T1 requires exactly one acceptance lepton (pt>10) which is the pT>25 one
        c["T1"] += int(ak.sum(T1))
        rest = lpt[T1]
        nonacc = ak.num(rest) - 1
        c["T1_second_present"] += int(ak.sum(nonacc >= 1)); c["T1_second_absent"] += int(ak.sum(nonacc == 0))
        r_eta = leta[T1]; r_pt = lpt[T1]
        sec_eta = ak.sum((abs(r_eta) > 2.5) & (r_pt > 10), axis=1) >= 1
        sec_pt = ak.sum((r_pt < 10), axis=1) >= 1
        c["T1_second_etagt25"] += int(ak.sum(sec_eta)); c["T1_second_pt5_10"] += int(ak.sum(sec_pt))
        c["photons2"] += int(ak.sum(npg >= 2)); c["T1_photons2"] += int(ak.sum(T1 & (npg >= 2)))
    out[s] = dict(n_files=len(fs), n_events=N, sigma_lhe_pb_mean=float(np.mean(xs)), sigma_lhe_pb_spread=float(np.std(xs)), **c)
    print(s, out[s], flush=True)
json.dump(out, open("/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r2/wh/work/p02/zh_coverage.json", "w"), indent=1)
