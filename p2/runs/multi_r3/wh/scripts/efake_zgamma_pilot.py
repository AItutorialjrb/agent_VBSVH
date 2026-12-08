#!/usr/bin/env python3
"""e->gamma fake pilot for WH single-lepton SR: Z(->ee) gamma + 2j (LO, loose cuts). One reco electron is the lepton (pT>25), the other reco
electron (pT>20) is declared a fake photon with probability f_e (nominal 2%; scenarios 1/2/5% as frozen-ZH YAML), the second photon is a real reco photon.
Regions (illustrative, NOT optimised): PRE = 1 lepton (other e removed) + 2 photons + MET>30 + >=2 tag jets pT>30; VBS = + mjj>500,|deta|>2.5;
PEAK = VBS + 120<mgg<130. usage: efake_zgamma_pilot.py <slim.root> <sigma_fb> <out.json> [lumi=500]"""
import sys, json, numpy as np, awkward as ak, uproot
fn, sigma, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; L = float(sys.argv[4]) if len(sys.argv) > 4 else 500.0
t = uproot.open(fn)["Delphes"]; N = t.num_entries; A = lambda k: t[k].array()
ept, eeta, ephi = A("Electron/Electron.PT"), A("Electron/Electron.Eta"), A("Electron/Electron.Phi")
gpt, geta, gphi = A("Photon/Photon.PT"), A("Photon/Photon.Eta"), A("Photon/Photon.Phi")
jpt, jeta, jphi = A("Jet/Jet.PT"), A("Jet/Jet.Eta"), A("Jet/Jet.Phi"); met = ak.to_numpy(A("MissingET/MissingET.MET")[:, 0])
mpt, meta = A("Muon/Muon.PT"), A("Muon/Muon.Eta")
dphi = lambda a, b: (a-b+np.pi) % (2*np.pi)-np.pi
ok = lambda e: abs(e) < 2.5 and not (1.4442 < abs(e) < 1.566)
def lv(pt, eta, phi): return np.array([pt*np.cos(phi), pt*np.sin(phi), pt*np.sinh(eta), pt*np.cosh(eta)])
def mm(a, b): s = a+b; return np.sqrt(max(s[3]**2-s[0]**2-s[1]**2-s[2]**2, 0))
cnt = dict(PRE=0, VBS=0, PEAK=0); n2e = 0
for i in range(N):
    E = sorted([(ept[i][k], eeta[i][k], ephi[i][k]) for k in range(len(ept[i])) if ept[i][k] > 20 and abs(eeta[i][k]) < 2.5], reverse=True)
    nmu = sum(1 for k in range(len(mpt[i])) if mpt[i][k] > 25 and abs(meta[i][k]) < 2.4)
    if len(E) < 2 or E[0][0] < 25 or nmu > 0: continue
    n2e += 1
    lep, fk = E[0], E[1]
    if not ok(fk[1]): continue
    real = [(gpt[i][k], geta[i][k], gphi[i][k]) for k in range(len(gpt[i])) if gpt[i][k] > 20 and ok(geta[i][k]) and np.hypot(geta[i][k]-fk[1], dphi(gphi[i][k], fk[2])) > 0.1]
    if not real or met[i] <= 30: continue
    J = sorted([(jpt[i][k], jeta[i][k], jphi[i][k]) for k in range(len(jpt[i])) if jpt[i][k] > 30 and abs(jeta[i][k]) < 4.7 and np.hypot(jeta[i][k]-fk[1], dphi(jphi[i][k], fk[2])) > 0.4 and np.hypot(jeta[i][k]-lep[1], dphi(jphi[i][k], lep[2])) > 0.4], reverse=True)
    if len(J) < 2: continue
    cnt["PRE"] += 1
    if mm(lv(*J[0]), lv(*J[1])) > 500 and abs(J[0][1]-J[1][1]) > 2.5:
        cnt["VBS"] += 1
        if 120 < mm(lv(*real[0]), lv(*fk)) < 130: cnt["PEAK"] += 1
res = dict(file=fn, N=N, sigma_fb=sigma, lumi=L, n_events_with_lepton_and_second_electron=n2e, counts=cnt)
for r in cnt:
    res[f"yield_{r}_per_unit_fe"] = cnt[r]*sigma*L/N                      # events at lumi for f_e = 1
    res[f"yield_{r}_fe2pct"] = cnt[r]*sigma*L/N*0.02
    res[f"yield_{r}_fe1to5pct_range"] = [cnt[r]*sigma*L/N*0.01, cnt[r]*sigma*L/N*0.05]
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))
