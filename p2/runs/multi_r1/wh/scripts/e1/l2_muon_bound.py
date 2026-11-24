#!/usr/bin/env python3
"""E1-L2: (i) what the generator/Delphes chain does with pi/K: count of status-1 vs all pi+-/K+-/K_L in the full generator record; (ii) PHYSICAL UPPER BOUND on the per-jet probability that a light hadron gives an isolated muon with pT>25 GeV by decay in flight.
Per final-state charged pi/K (status 1) with pT>25 GeV, |eta|<2.4 (the muon takes at most the hadron pT: upper bound) : P_decay = [1-exp(-R m/(pT c tau))] x BR(->mu nu), R = 1.3 m (ECAL inner radius: later decays do not give a reconstructed muon track), 3-D length = R p/pT cancels.
 c tau(pi) = 7.8045 m, c tau(K) = 3.712 m, BR(pi->mu nu) = 0.99988, BR(K->mu nu) = 0.6356 (PDG).  Gen-level isolation of the hadron (sum pT of all other status-1 particles with pT>0.5 within dR<0.4, excluding neutrinos) / pT < 0.15 (the muon iso of the analysis).
 NO muon-ID/kink/impact-parameter suppression is applied (upper bound).  Normalised per GenJet (pT>25, |eta|<2.5, no prompt lepton within 0.4) of the same events.  Usage: l2_muon_bound.py <out.json> <full.root> [...]"""
import sys, json, numpy as np, uproot, awkward as ak
R = 1.3; CT = {211: 7.8045, 321: 3.712, 130: 15.34}; M = {211: 0.13957, 321: 0.49368, 130: 0.49761}; BR = {211: 0.99988, 321: 0.6356, 130: 0.2704}   # K_L -> pi mu nu 0.2704
def dphi(a, b): return (a-b+np.pi) % (2*np.pi)-np.pi
res = dict(files=[], njets=0, sum_P=0.0, sum_P_iso=0.0, sum_P2_iso=0.0, n_hadrons=0, n_iso_hadrons=0, n_status1={}, n_all={}); S = {}
for f in sys.argv[2:]:
    T = uproot.open(f)["Delphes"]; a = T.arrays(["Particle.PID", "Particle.Status", "Particle.PT", "Particle.Eta", "Particle.Phi", "GenJet.PT", "GenJet.Eta"], library="ak"); N = len(a["GenJet.PT"])
    pid = a["Particle.PID"]; st = a["Particle.Status"]
    for p in (211, 321, 130, 310, 13):
        m = abs(pid) == p; res["n_all"][p] = res["n_all"].get(p, 0) + int(ak.sum(m)); res["n_status1"][p] = res["n_status1"].get(p, 0) + int(ak.sum(m & (st == 1)))
    res["njets"] += int(ak.sum((a["GenJet.PT"] > 25) & (abs(a["GenJet.Eta"]) < 2.5)))
    pt = ak.to_numpy(ak.flatten(a["Particle.PT"])); 
    for i in range(N):
        P = ak.to_numpy(pid[i]); s = ak.to_numpy(st[i]); q = ak.to_numpy(a["Particle.PT"][i]); e = ak.to_numpy(a["Particle.Eta"][i]); ph = ak.to_numpy(a["Particle.Phi"][i])
        fin = (s == 1) & (np.abs(P) != 12) & (np.abs(P) != 14) & (np.abs(P) != 16) & (q > 0.5)
        cand = np.nonzero(fin & ((np.abs(P) == 211) | (np.abs(P) == 321) | (np.abs(P) == 130)) & (q > 25) & (np.abs(e) < 2.4))[0]
        for c in cand:
            pc = abs(int(P[c])); Pd = (1-np.exp(-R*M[pc]/(q[c]*CT[pc])))*BR[pc]
            d = np.hypot(e-e[c], dphi(ph, ph[c])); iso = (q[fin & (d < 0.4)].sum() - q[c])/q[c]
            res["sum_P"] += float(Pd); res["n_hadrons"] += 1
            if iso < 0.15: res["sum_P_iso"] += float(Pd); res["sum_P2_iso"] += float(Pd)**2; res["n_iso_hadrons"] += 1
    res["files"].append(f.split("/")[-1])
res["per_jet_bound_noiso"] = res["sum_P"]/max(res["njets"], 1); res["per_jet_bound_iso"] = res["sum_P_iso"]/max(res["njets"], 1); res["per_jet_bound_iso_stat"] = float(np.sqrt(res["sum_P2_iso"]))/max(res["njets"], 1); res["n_iso_hadrons_per_jet"] = res["n_iso_hadrons"]/max(res["njets"], 1); res["n_hadrons_per_jet"] = res["n_hadrons"]/max(res["njets"], 1)
json.dump(res, open(sys.argv[1], "w"), indent=1); print({k: res[k] for k in ("njets", "n_hadrons", "n_iso_hadrons", "n_hadrons_per_jet", "n_iso_hadrons_per_jet", "per_jet_bound_noiso", "per_jet_bound_iso", "per_jet_bound_iso_stat")})
