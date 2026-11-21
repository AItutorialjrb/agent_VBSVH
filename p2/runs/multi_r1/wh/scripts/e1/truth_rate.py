#!/usr/bin/env python3
"""E1-D13(c): generator-level per-jet probability of a hadron-decay (non-prompt-flag) status-1 photon with pT>20 GeV within dR<0.2 of the GenJet, no isolation/ID, vs the Delphes genuine isolated-photon rate (same denominator definition as rate_genuine.py: GenJet pT>25,|eta|<2.5, no prompt lepton dR<0.4, n_prompt_photons==0).
Counts per [barrel,endcap] x jet-pT bin; also fraction of those photon-carrying jets that have a reco isolated Photon (pT>20, dR<0.2) = Delphes isolation x ID x reconstruction efficiency for in-jet photons.
Usage: truth_rate.py <out.json> <slim.root> [...]"""
import sys, json, numpy as np, uproot, awkward as ak
PT = [25, 35, 50, 75, 100, 150, 1000]; nb = 6
def dphi(a, b): return (a-b+np.pi) % (2*np.pi)-np.pi
den = np.zeros((2, nb)); tru = np.zeros((2, nb)); trureco = np.zeros((2, nb)); tru40 = np.zeros((2, nb))
for f in sys.argv[2:]:
    T = uproot.open(f)["Delphes"]; G = uproot.open(f[:-5]+"_gen.root")["GenTruth"]
    a = T.arrays(["GenJet.PT", "GenJet.Eta", "GenJet.Phi", "Photon.PT", "Photon.Eta", "Photon.Phi"], library="ak"); g = G.arrays(["n_prompt_photons", "gph_pt", "gph_eta", "gph_phi", "gph_prompt", "glep_pt", "glep_eta", "glep_phi", "glep_prompt"], library="ak")
    sel = np.nonzero(ak.to_numpy(g["n_prompt_photons"]) == 0)[0]
    L = {k: ak.to_list(g[k][sel]) for k in g.fields if k != "n_prompt_photons"}; A = {k: ak.to_list(a[k][sel]) for k in a.fields}
    for n in range(len(sel)):
        gp = [(q, e, p) for q, e, p, pr in zip(L["gph_pt"][n], L["gph_eta"][n], L["gph_phi"][n], L["gph_prompt"][n]) if (not pr) and q > 20]
        pl = [(e, p) for e, p, q, r in zip(L["glep_eta"][n], L["glep_phi"][n], L["glep_pt"][n], L["glep_prompt"][n]) if r and q > 10]
        ph = [(q, e, p) for q, e, p in zip(A["Photon.PT"][n], A["Photon.Eta"][n], A["Photon.Phi"][n]) if q > 20 and abs(e) < 2.5]
        for q, e, p in zip(A["GenJet.PT"][n], A["GenJet.Eta"][n], A["GenJet.Phi"][n]):
            if q <= 25 or abs(e) >= 2.5 or any(np.hypot(e-le, dphi(p, lp)) < 0.4 for le, lp in pl): continue
            ie = 0 if abs(e) < 1.5 else 1; ip = int(np.digitize(q, PT)-1)
            if not 0 <= ip < nb: continue
            den[ie, ip] += 1
            m = [x for x in gp if np.hypot(e-x[1], dphi(p, x[2])) < 0.2]
            if m:
                tru[ie, ip] += 1
                if any(np.hypot(e-x[1], dphi(p, x[2])) < 0.2 for x in ph): trureco[ie, ip] += 1
json.dump(dict(den=den.tolist(), truth=tru.tolist(), truth_and_reco=trureco.tolist(), pt_edges=PT, n_files=len(sys.argv)-2), open(sys.argv[1], "w"))
r = lambda x: np.where(den > 0, x/np.maximum(den, 1), 0)
print("P_truth barrel %", np.round(100*r(tru)[0], 3), "endcap", np.round(100*r(tru)[1], 3)); print("reco/truth barrel", np.round(np.where(tru > 0, trureco/np.maximum(tru, 1), 0)[0], 4))
