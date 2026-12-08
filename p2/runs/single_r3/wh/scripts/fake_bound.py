#!/usr/bin/env python3
"""WH single_r3 Phase-02 parametrised fake bounds on slim Delphes test-job files (NOT data-driven; scenarios only).
Modes (same B0 object definitions as wh_baseline.py, photon pT>25 to stay inside the VBS-biased generator cuts):
  ff2 : events with 1 lepton (+veto), GenTruth n_prompt_photons==0; every pair of selected-jet candidates (pT>20,|eta|<2.5)
        may fake both photons; weight f(j1) f(j2).  (W+jets, tt semileptonic)
  ff1 : 1 lepton, n_prompt_photons<=1, exactly one reco photon (the prompt one); every jet may fake the second photon.
  fl  : 0 reco leptons; every jet (pT>15,|eta|<2.4) may fake one lepton, prob f_l (flat); requires >=2 reco photons.
f(j->gamma) = 1e-3 (pT/50)^-0.5 (x2 endcap), fake pT = 0.85 pT(jet) (central value of ZH x~N(0.85,0.10)); f_l = 1e-4 (nominal).
Scenario ranges (ZH, reports/02 §4): f_j->gamma x{0.3,1,3} (double fakes scale squared), f_l in [3e-5, 1e-3] (linear).
Remaining jets (pT>25, |eta|<4.7, dR>0.4 to lepton/photons) give the VBS tag jets; MET>30; 0 b-tags; 120<mgg<130.
Usage: python3 -P fake_bound.py <mode> <label> <sigma_fb> <k> <L> <file.root,...>"""
import sys, json, itertools, numpy as np, awkward as ak, uproot

mode, label, sigma, k, L, files = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6].split(",")
FL = 1e-4
def fj(pt, eta): return 1e-3 * (pt / 50.0) ** -0.5 * (2.0 if abs(eta) > 1.479 else 1.0)
def dphi(a, b): return (a - b + np.pi) % (2 * np.pi) - np.pi
def m2(a, b): return np.sqrt(max(2 * a[0] * b[0] * (np.cosh(a[1] - b[1]) - np.cos(a[2] - b[2])), 0))
def dr(a, b): return np.hypot(a[1] - b[1], dphi(a[2], b[2]))
def gacc(eta): return abs(eta) < 2.5 and not (1.4442 < abs(eta) < 1.566)
S = dict(pre=0.0, vbs=0.0, win=0.0); S2 = dict(pre=0.0, vbs=0.0, win=0.0); NC = dict(pre=0, vbs=0, win=0); sw = 0.0; N = 0
for f in files:
    a = uproot.open(f)["Delphes"].arrays(["Event.Weight", "Electron.PT", "Electron.Eta", "Electron.Phi", "Muon.PT", "Muon.Eta", "Muon.Phi",
        "Photon.PT", "Photon.Eta", "Photon.Phi", "Jet.PT", "Jet.Eta", "Jet.Phi", "Jet.BTag", "MissingET.MET"], library="ak")
    npr = ak.to_numpy(uproot.open(f[:-5] + "_gen.root")["GenTruth"].arrays(["n_prompt_photons"], how=dict)["n_prompt_photons"])
    w = ak.to_numpy(a["Event.Weight"][:, 0]); sw += w.sum(); N += len(w)
    for i in range(len(w)):
        if a["MissingET.MET"][i][0] < 30: continue
        lep = [(p, e, h) for p, e, h in zip(a["Electron.PT"][i], a["Electron.Eta"][i], a["Electron.Phi"][i]) if p > 10 and abs(e) < 2.5] + \
              [(p, e, h) for p, e, h in zip(a["Muon.PT"][i], a["Muon.Eta"][i], a["Muon.Phi"][i]) if p > 10 and abs(e) < 2.4]
        jets = [(p, e, h, b) for p, e, h, b in zip(a["Jet.PT"][i], a["Jet.Eta"][i], a["Jet.Phi"][i], a["Jet.BTag"][i])]
        pho = [(p, e, h) for p, e, h in zip(a["Photon.PT"][i], a["Photon.Eta"][i], a["Photon.Phi"][i]) if p > 25 and gacc(e)]
        combos = []   # (weight factor, photons, lepton, jets removed)
        if mode in ("ff1", "ff2"):
            if len(lep) != 1 or lep[0][0] < 15: continue
            l = lep[0]; pho = [g for g in pho if dr(g, l) > 0.4]
            if mode == "ff2" and npr[i] == 0 and len(pho) == 0:
                cand = [j for j in jets if 0.85 * j[0] > 25 and gacc(j[1]) and dr(j, l) > 0.4]
                for j1, j2 in itertools.combinations(cand, 2):
                    combos.append((fj(j1[0], j1[1]) * fj(j2[0], j2[1]), [(0.85 * j1[0], j1[1], j1[2]), (0.85 * j2[0], j2[1], j2[2])], l, {j1, j2}))
            if mode == "ff1" and npr[i] <= 1 and len(pho) == 1:
                cand = [j for j in jets if 0.85 * j[0] > 25 and gacc(j[1]) and dr(j, l) > 0.4 and dr(j, pho[0]) > 0.4]
                for j1 in cand: combos.append((fj(j1[0], j1[1]), [pho[0], (0.85 * j1[0], j1[1], j1[2])], l, {j1}))
        else:  # fl
            if len(lep) != 0 or len(pho) < 2: continue
            for j1 in jets:
                if j1[0] > 15 and abs(j1[1]) < 2.4 and dr(j1, pho[0]) > 0.4 and dr(j1, pho[1]) > 0.4:
                    combos.append((FL, pho[:2], j1[:3], {j1}))
        for wf, gg, l, used in combos:
            mgg = m2(gg[0], gg[1])
            if not (100 < mgg < 180): continue
            tj = [j for j in jets if j not in used and j[0] > 25 and abs(j[1]) < 4.7 and dr(j, l) > 0.4 and all(dr(j, g) > 0.4 for g in gg)]
            if len(tj) < 2 or any((b & 1) and abs(e) < 2.5 for p, e, h, b in tj): continue
            ww = w[i] * wf
            S["pre"] += ww; S2["pre"] += ww ** 2; NC["pre"] += 1
            if m2(tj[0], tj[1]) > 500 and abs(tj[0][1] - tj[1][1]) > 2.5:
                S["vbs"] += ww; S2["vbs"] += ww ** 2; NC["vbs"] += 1
                if 120 < mgg < 130: S["win"] += ww; S2["win"] += ww ** 2; NC["win"] += 1
norm = sigma * k * L / sw
out = dict(label=label, mode=mode, N=N, sigma_fb=sigma, k=k, L=L, f_l_nominal=FL,
           **{f"y_{s}": S[s] * norm for s in S}, **{f"mcstat_{s}": np.sqrt(S2[s]) * norm for s in S}, **{f"ncomb_{s}": NC[s] for s in NC},
           scenario_scale=dict(ff2=[0.09, 1, 9], ff1=[0.3, 1, 3], fl=[0.3, 1, 10])[mode])
print(json.dumps(out, default=float))
