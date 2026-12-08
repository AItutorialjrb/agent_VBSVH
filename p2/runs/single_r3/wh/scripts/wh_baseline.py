#!/usr/bin/env python3
"""WH single_r3 Phase-02/03 loose WH-like baseline on slim Delphes (+GenTruth friend) files. Validation/ledger use only.
Pre-declared (NOT optimised) baseline B0, fixed before looking at any background:
  exactly 1 lepton  (e: pT>15,|eta|<2.5 ; mu: pT>15,|eta|<2.4), no 2nd lepton with pT>10 in the same acceptance
  >=2 photons pT>20, |eta|<2.5 excl. 1.4442-1.566, dR(gamma,lepton)>0.4 ; 100 < m_gg < 180
  >=2 jets pT>25, |eta|<4.7, dR>0.4 to lepton and the two photons ; tag jets = leading two
  MET > 30 GeV ; 0 b-tagged selected jets with |eta|<2.5 ; VBS: m_jj > 500, |deta_jj| > 2.5 ; window: 120 < m_gg < 130
Usage: python3 -P wh_baseline.py <label> <sigma_fb> <k_BR> <L_fb> <file1.root,file2.root,...|@listfile>
sigma_fb = generator cross section of the sample (before k); events are weighted sigma*k*L*w/sum(w) (signed MC weights).
Also classifies, for events passing 'exactly 1 lepton', the generator-level fate of additional prompt leptons
(out of acceptance pT<10 or |eta|>2.5 vs in acceptance but not reconstructed)."""
import sys, os, json, numpy as np, awkward as ak, uproot
GPT = float(os.environ.get("GPT", "20"))   # photon pT threshold; B0 = 20, B0g25 = 25 (inside VBS-biased generator cuts)

label, sigma, k, L, files = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
files = [l.strip() for l in open(files[1:])] if files.startswith("@") else files.split(",")

def dphi(a, b): return (a - b + np.pi) % (2 * np.pi) - np.pi
def mass2(pt1, eta1, phi1, pt2, eta2, phi2):
    return np.sqrt(np.maximum(2 * pt1 * pt2 * (np.cosh(eta1 - eta2) - np.cos(phi1 - phi2)), 0))

steps = ["all", "1 lepton + veto", ">=2 photons", "100<mgg<180", ">=2 jets", "MET>30", "b-veto", "VBS mjj>500 |deta|>2.5", "120<mgg<130"]
W = np.zeros(len(steps)); W2 = np.zeros(len(steps)); NR = np.zeros(len(steps), int)
fate = dict(out_of_acc=0, in_acc_not_reco=0, no_extra_prompt=0)
sumw_all = 0.0; ntot = 0; cols = {}
for f in files:
    t = uproot.open(f)["Delphes"]
    a = t.arrays(["Event.Weight", "Electron.PT", "Electron.Eta", "Electron.Phi", "Muon.PT", "Muon.Eta", "Muon.Phi",
                  "Photon.PT", "Photon.Eta", "Photon.Phi", "Jet.PT", "Jet.Eta", "Jet.Phi", "Jet.BTag", "MissingET.MET"], how=dict)
    g = uproot.open(f[:-5] + "_gen.root")["GenTruth"].arrays(["glep_pt", "glep_eta", "glep_prompt", "glep_pid"], how=dict)
    w = ak.to_numpy(a["Event.Weight"][:, 0]).astype(float); n = len(w); ntot += n; sumw_all += w.sum()
    ep, ee, eph = a["Electron.PT"], a["Electron.Eta"], a["Electron.Phi"]; mp, me, mph = a["Muon.PT"], a["Muon.Eta"], a["Muon.Phi"]
    tight_e = (ep > 15) & (abs(ee) < 2.5); tight_m = (mp > 15) & (abs(me) < 2.4)
    loose_n = ak.to_numpy(ak.sum((ep > 10) & (abs(ee) < 2.5), 1) + ak.sum((mp > 10) & (abs(me) < 2.4), 1))
    nt = ak.to_numpy(ak.sum(tight_e, 1) + ak.sum(tight_m, 1))
    c1 = (nt == 1) & (loose_n == 1)
    # the lepton
    lpt = np.where(ak.to_numpy(ak.sum(tight_e, 1)) == 1, ak.to_numpy(ak.fill_none(ak.max(ak.where(tight_e, ep, -1), 1), -1)), ak.to_numpy(ak.fill_none(ak.max(ak.where(tight_m, mp, -1), 1), -1)))
    isel = lambda m_, x: ak.to_numpy(ak.fill_none(ak.firsts(x[m_]), -9.0))
    leta = np.where(ak.to_numpy(ak.sum(tight_e, 1)) == 1, isel(tight_e, ee), isel(tight_m, me))
    lphi = np.where(ak.to_numpy(ak.sum(tight_e, 1)) == 1, isel(tight_e, eph), isel(tight_m, mph))
    gp, ge, gph = a["Photon.PT"], a["Photon.Eta"], a["Photon.Phi"]
    gsel = (gp > GPT) & (abs(ge) < 2.5) & ~((abs(ge) > 1.4442) & (abs(ge) < 1.566)) & (np.hypot(ge - leta, dphi(gph, lphi)) > 0.4)
    P = ak.zip({"pt": gp[gsel], "eta": ge[gsel], "phi": gph[gsel]}); P2 = ak.pad_none(P, 2)
    c2g = ak.to_numpy(ak.num(P) >= 2)
    g1, g2 = P2[:, 0], P2[:, 1]
    f0 = lambda x: ak.to_numpy(ak.fill_none(x, 0.0))
    mgg = mass2(f0(g1.pt), f0(g1.eta), f0(g1.phi), f0(g2.pt), f0(g2.eta), f0(g2.phi))
    jp, je, jph, jb = a["Jet.PT"], a["Jet.Eta"], a["Jet.Phi"], a["Jet.BTag"]
    clean = (np.hypot(je - leta, dphi(jph, lphi)) > 0.4)
    for gg in (g1, g2):
        clean = clean & (np.hypot(je - ak.fill_none(gg.eta, 99.0), dphi(jph, ak.fill_none(gg.phi, 0.0))) > 0.4)
    jsel = (jp > 25) & (abs(je) < 4.7) & clean
    J = ak.pad_none(ak.zip({"pt": jp[jsel], "eta": je[jsel], "phi": jph[jsel]}), 2)
    c2j = ak.to_numpy(ak.num(jp[jsel]) >= 2)
    mjj = mass2(f0(J[:, 0].pt), f0(J[:, 0].eta), f0(J[:, 0].phi), f0(J[:, 1].pt), f0(J[:, 1].eta), f0(J[:, 1].phi))
    deta = np.abs(f0(J[:, 0].eta) - f0(J[:, 1].eta))
    nb = ak.to_numpy(ak.sum(jsel & ((jb & 1) == 1) & (abs(je) < 2.5), 1))
    met = ak.to_numpy(a["MissingET.MET"][:, 0])
    cuts = [np.ones(n, bool), c1]
    cuts.append(cuts[-1] & c2g); cuts.append(cuts[-1] & (mgg > 100) & (mgg < 180)); cuts.append(cuts[-1] & c2j)
    cuts.append(cuts[-1] & (met > 30)); cuts.append(cuts[-1] & (nb == 0)); cuts.append(cuts[-1] & (mjj > 500) & (deta > 2.5))
    cuts.append(cuts[-1] & (mgg > 120) & (mgg < 130))
    for i, c in enumerate(cuts):
        W[i] += w[c].sum(); W2[i] += (w[c] ** 2).sum(); NR[i] += int(c.sum())
    # generator fate of extra prompt leptons for 1-lepton events
    pr = g["glep_prompt"] & ((abs(g["glep_pid"]) == 11) | (abs(g["glep_pid"]) == 13))
    gpt, geta = g["glep_pt"][pr], g["glep_eta"][pr]
    ngen = ak.to_numpy(ak.num(gpt)); nacc = ak.to_numpy(ak.sum((gpt > 10) & (abs(geta) < 2.5), 1))
    for i in np.where(c1)[0]:
        if ngen[i] <= 1: fate["no_extra_prompt"] += 1
        elif nacc[i] < ngen[i]: fate["out_of_acc"] += 1
        else: fate["in_acc_not_reco"] += 1
norm = sigma * k * L / sumw_all
cf = [dict(step=s, raw=int(NR[i]), yield_=float(W[i] * norm), mcstat=float(np.sqrt(W2[i]) * norm)) for i, s in enumerate(steps)]
out = dict(label=label, photon_pt_min=GPT, sigma_fb=sigma, k=k, L_fb=L, n_files=len(files), N=ntot, w_evt=sigma * k * L / ntot, cutflow=cf, lost_lepton_fate_1lep=fate)
print(json.dumps(out))
