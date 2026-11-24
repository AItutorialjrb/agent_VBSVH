#!/usr/bin/env python3
"""E1-L1/L3: per-jet probability of a reco ISOLATED NON-PROMPT lepton (Delphes Electron/Muon collection, IsolationVarRhoCorr<0.15, matched dR<0.1 to a status-1 generator lepton with prompt flag False)
within dR<0.4 of a GenJet (pT>25, |eta|<2.5, no prompt lepton within dR<0.4).  Per [e,mu] x lepton pT threshold (15, 25) x [barrel/endcap jet] x jet-pT bin; x = pT_lep/pT_jet histogram.  Usage: lep_rate.py <slim.root> <out.json>"""
import sys, json, numpy as np, uproot, awkward as ak
PT = [25, 35, 50, 75, 100, 150, 1000]; nb = 6; THR = (15, 25)
def dphi(a, b): return (a-b+np.pi) % (2*np.pi)-np.pi
f, out = sys.argv[1:3]; T = uproot.open(f)["Delphes"]; G = uproot.open(f[:-5]+"_gen.root")["GenTruth"]
a = T.arrays(["GenJet.PT", "GenJet.Eta", "GenJet.Phi", "Electron.PT", "Electron.Eta", "Electron.Phi", "Electron.IsolationVarRhoCorr", "Muon.PT", "Muon.Eta", "Muon.Phi", "Muon.IsolationVarRhoCorr"], library="ak")
g = G.arrays(["glep_pt", "glep_eta", "glep_phi", "glep_pid", "glep_prompt"], library="ak")
den = np.zeros((2, nb)); num = np.zeros((2, 2, 2, nb)); xh = np.zeros((2, 2, nb, 10))   # [flav][thr][eta][pt]
nl = ak.to_numpy(ak.num(a["Electron.PT"]) + ak.num(a["Muon.PT"])); ng = ak.to_numpy(ak.num(g["glep_pt"]))
# jets of events without any reco lepton and without any generator lepton still count in the denominator
A = {k: ak.to_list(a[k]) for k in a.fields}; L = {k: ak.to_list(g[k]) for k in g.fields}
for n in range(len(A["GenJet.PT"])):
    gl = list(zip(L["glep_eta"][n], L["glep_phi"][n], L["glep_pt"][n], L["glep_pid"][n], L["glep_prompt"][n]))
    pl = [(e, p) for e, p, q, d, r in gl if r and q > 10]
    leps = [(0 if True else 0, A["Electron.PT"][n][k], A["Electron.Eta"][n][k], A["Electron.Phi"][n][k], A["Electron.IsolationVarRhoCorr"][n][k]) for k in range(len(A["Electron.PT"][n]))] if False else []
    E = [(A["Electron.PT"][n][k], A["Electron.Eta"][n][k], A["Electron.Phi"][n][k], A["Electron.IsolationVarRhoCorr"][n][k]) for k in range(len(A["Electron.PT"][n])) if abs(A["Electron.Eta"][n][k]) < 2.5 and A["Electron.IsolationVarRhoCorr"][n][k] < 0.15]
    M = [(A["Muon.PT"][n][k], A["Muon.Eta"][n][k], A["Muon.Phi"][n][k], A["Muon.IsolationVarRhoCorr"][n][k]) for k in range(len(A["Muon.PT"][n])) if abs(A["Muon.Eta"][n][k]) < 2.4 and A["Muon.IsolationVarRhoCorr"][n][k] < 0.15]
    npl = [(e, p, abs(d)) for e, p, q, d, r in gl if (not r) and q > 5]
    def nonprompt(lep, pidabs): return any(abs(lep[1]-e) < 0.5 and np.hypot(lep[1]-e, dphi(lep[2], p)) < 0.1 and d == pidabs for e, p, d in npl)
    for q, e, p in zip(A["GenJet.PT"][n], A["GenJet.Eta"][n], A["GenJet.Phi"][n]):
        if q <= 25 or abs(e) >= 2.5 or any(np.hypot(e-le, dphi(p, lp)) < 0.4 for le, lp in pl): continue
        ie = 0 if abs(e) < 1.5 else 1; ip = int(np.digitize(q, PT)-1)
        if not 0 <= ip < nb: continue
        den[ie, ip] += 1
        for fl, coll, pid in ((0, E, 11), (1, M, 13)):
            m = [l for l in coll if np.hypot(e-l[1], dphi(p, l[2])) < 0.4 and nonprompt(l, pid)]
            if not m: continue
            lead = max(m, key=lambda z: z[0])
            for it, th in enumerate(THR):
                if lead[0] > th:
                    num[fl, it, ie, ip] += 1
                    xh[fl, it, ip, min(int(lead[0]/q/0.15), 9)] += 1
json.dump(dict(file=f, n_events=T.num_entries, den=den.tolist(), num=num.tolist(), xh=xh.tolist(), thr=THR, pt_edges=PT), open(out, "w"))
