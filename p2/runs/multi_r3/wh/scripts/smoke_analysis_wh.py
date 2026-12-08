#!/usr/bin/env python3
"""Phase 03 Delphes object validation for W(->l nu) H(->gamma gamma) j j samples (stock CMS card, full output with Particle branch).
Usage: python3 -I smoke_analysis_wh.py <delphes_full.root> <sigma_fb_before_BR> <outdir> [tag]
Writes <outdir>/obj_validation.json (+png). NOT an analysis selection; the cutflow at the end is illustrative only."""
import sys, json, os
import numpy as np, uproot, awkward as ak
fn, sigma_fb, outdir = sys.argv[1], float(sys.argv[2]), sys.argv[3]
tag = sys.argv[4] if len(sys.argv) > 4 else os.path.basename(fn)
os.makedirs(outdir, exist_ok=True)
t = uproot.open(fn)["Delphes"]; N = t.num_entries
A = lambda k: t[k].array()
w = ak.to_numpy(A("Event/Event.Weight")[:, 0]); sw = w.sum()
pid, st, m1, d1, d2 = (A(f"Particle/Particle.{v}") for v in ("PID", "Status", "M1", "D1", "D2"))
ppt, peta, pphi = (A(f"Particle/Particle.{v}") for v in ("PT", "Eta", "Phi"))
dphi = lambda a, b: (a - b + np.pi) % (2*np.pi) - np.pi
dR = lambda e1, p1, e2, p2: np.hypot(e1 - e2, dphi(p1, p2))
def minv(pts, etas, phis, ms=0.0):
    px = sum(p*np.cos(f) for p, f in zip(pts, phis)); py = sum(p*np.sin(f) for p, f in zip(pts, phis))
    pz = sum(p*np.sinh(e) for p, e in zip(pts, etas)); E = sum(np.sqrt((p*np.cosh(e))**2 + ms**2) for p, e in zip(pts, etas))
    return np.sqrt(max(E**2 - px**2 - py**2 - pz**2, 0.0))
# ---- gen truth: H -> gamma gamma closure, W-lepton, last-copy objects
nH = nHaa = nHother = 0; genlep = []   # per event: list of (flavour, pt, eta, phi)
genph = []
for i in range(N):
    p, s, a, b, m = (ak.to_numpy(x[i]) for x in (pid, st, d1, d2, m1))
    for k in np.where(p == 25)[0]:
        if a[k] < 0: continue
        dau = [p[j] for j in range(a[k], b[k]+1)] if b[k] >= a[k] else [p[a[k]]]
        if 25 in dau: continue
        nH += 1
        if sorted(dau) == [22, 22]: nHaa += 1
        else: nHother += 1
    L = []; G = []
    for k in np.where((s == 1) & ((np.abs(p) == 11) | (np.abs(p) == 13)))[0]:
        j, anc = m[k], False
        for _ in range(30):            # hadron-free ancestry walk to a W
            if j < 0: break
            if abs(p[j]) == 24: anc = True; break
            if abs(p[j]) > 100 and abs(p[j]) not in (2212,): break
            j = m[j]
        if anc: L.append((abs(p[k]), float(ak.to_numpy(ppt[i])[k]), float(ak.to_numpy(peta[i])[k]), float(ak.to_numpy(pphi[i])[k])))
    genlep.append(L)
    # H photons (daughters of last-copy H)
    for k in np.where(p == 25)[0]:
        if a[k] < 0: continue
        dau = list(range(a[k], b[k]+1)) if b[k] >= a[k] else [a[k]]
        if any(p[j] == 25 for j in dau): continue
        G.append([(float(ak.to_numpy(ppt[i])[j]), float(ak.to_numpy(peta[i])[j]), float(ak.to_numpy(pphi[i])[j])) for j in dau if p[j] == 22])
    genph.append(G[0] if G else [])
# ---- reco objects
O = lambda n, ex=(): {v: A(f"{n}/{n}.{v}") for v in ("PT", "Eta", "Phi") + tuple(ex)}
el, mu, ph, jt = O("Electron", ("Charge",)), O("Muon", ("Charge",)), O("Photon"), O("Jet", ("Mass", "BTag"))
gj = O("GenJet", ("Mass",))
met, metphi = ak.to_numpy(A("MissingET/MissingET.MET")[:, 0]), ak.to_numpy(A("MissingET/MissingET.Phi")[:, 0])
gmet, gmetphi = ak.to_numpy(A("GenMissingET/GenMissingET.MET")[:, 0]), ak.to_numpy(A("GenMissingET/GenMissingET.Phi")[:, 0])
res = {"file": fn, "tag": tag, "N": N, "sigma_fb_before_BR": sigma_fb, "gen_H_last_copies": nH, "gen_H_to_aa": nHaa, "gen_H_other": nHother}
# MET: reco vs gen invisible (components), events with a W-lepton in acceptance irrelevant (global MET)
dx = met*np.cos(metphi) - gmet*np.cos(gmetphi); dy = met*np.sin(metphi) - gmet*np.sin(gmetphi)
def rms68(x): q = np.percentile(x, [16, 84]); return float((q[1]-q[0])/2)
res["MET"] = {"gen_MET_median": float(np.median(gmet)), "reco_MET_median": float(np.median(met)), "dMETx_sigma68": rms68(dx), "dMETy_sigma68": rms68(dy),
              "dMET_mean_x": float(dx.mean()), "dMET_mean_y": float(dy.mean()),
              "frac_reco_MET_gt30_given_gen_gt30": float(((met > 30) & (gmet > 30)).sum() / max((gmet > 30).sum(), 1)),
              "ratio_median_reco_over_gen_given_gen_gt30": float(np.median(met[gmet > 30]/gmet[gmet > 30])) if (gmet > 30).any() else None}
# leptons: efficiency for gen W-leptons with pT>25, |eta|<2.4(2.5), matched dR<0.1
eff = {}
for fl, name, O_, etamax in ((11, "electron", el, 2.5), (13, "muon", mu, 2.4)):
    n = k = 0; ptres = []
    for i in range(N):
        for (f, pt, eta, phi) in genlep[i]:
            if f != fl or pt < 25 or abs(eta) > etamax: continue
            n += 1
            rp, re_, rf = ak.to_numpy(O_["PT"][i]), ak.to_numpy(O_["Eta"][i]), ak.to_numpy(O_["Phi"][i])
            if len(rp) and (dR(re_, rf, eta, phi) < 0.1).any():
                kk = np.argmin(dR(re_, rf, eta, phi)); k += 1; ptres.append(rp[kk]/pt - 1)
    eff[name] = {"n_gen_in_acc_pt25": n, "n_reco_matched_dR01": k, "eff": k/max(n, 1), "eff_err": float(np.sqrt(max(k, 1)*(1-k/max(n, 1)))/max(n, 1)) if n else None,
                 "pt_resolution_sigma68": rms68(ptres) if ptres else None}
res["lepton_eff"] = eff
# photons: efficiency for H photons with pT>20 |eta|<2.5 (crack excluded), matched dR<0.1; mgg
oketa = lambda e: abs(e) < 2.5 and not (1.4442 < abs(e) < 1.566)
n = k = 0; mgg_gen_n = 0; mgg = []; ptres = []
for i in range(N):
    gp = [g for g in genph[i] if g[0] > 20 and oketa(g[1])]
    rp, re_, rf = (ak.to_numpy(ph[v][i]) for v in ("PT", "Eta", "Phi"))
    for g in gp:
        n += 1
        if len(rp) and (dR(re_, rf, g[1], g[2]) < 0.1).any():
            kk = np.argmin(dR(re_, rf, g[1], g[2])); k += 1; ptres.append(rp[kk]/g[0] - 1)
    sel = [(rp[j], re_[j], rf[j]) for j in range(len(rp)) if rp[j] > 20 and oketa(re_[j])]
    if len(sel) >= 2:
        sel = sorted(sel, reverse=True)[:2]; mgg.append(minv([s[0] for s in sel], [s[1] for s in sel], [s[2] for s in sel]))
mgg = np.array(mgg); core = mgg[(mgg > 110) & (mgg < 140)]
q = np.percentile(core, [16, 50, 84]) if len(core) else (0, 0, 0)
res["photon"] = {"eff_matched_dR01": k/max(n, 1), "n_gen_photons_acc": n, "pt_resolution_sigma68": rms68(ptres) if ptres else None,
                 "n_events_ge2_reco_photons_pt20": int(len(mgg)), "mgg_median_110_140": float(q[1]), "mgg_halfwidth68": float((q[2]-q[0])/2),
                 "mgg_frac_120_130": float(((mgg > 120) & (mgg < 130)).sum()/max(len(mgg), 1))}
# jets: reco jets pT>25 |eta|<4.7; leading-two (by pT) mjj reco vs GenJet matched; VBS variables
rjets = []; mjj_r = []; dEta = []; mjj_g = []; ratio = []; njets = []
for i in range(N):
    J = [(a, b, c, d) for a, b, c, d in zip(*(ak.to_numpy(jt[v][i]) for v in ("PT", "Eta", "Phi", "Mass"))) if a > 25 and abs(b) < 4.7]
    njets.append(len(J))
    if len(J) < 2: continue
    J = sorted(J, reverse=True)
    def mm(j1, j2): return minv([j1[0], j2[0]], [j1[1], j2[1]], [j1[2], j2[2]], 0.0)
    mjj_r.append(mm(J[0], J[1])); dEta.append(abs(J[0][1]-J[1][1]))
    G = [(a, b, c) for a, b, c in zip(*(ak.to_numpy(gj[v][i]) for v in ("PT", "Eta", "Phi"))) if a > 20]
    mt = []
    for j in J[:2]:
        d = [dR(g[1], g[2], j[1], j[2]) for g in G]
        mt.append(G[int(np.argmin(d))] if d and min(d) < 0.3 else None)
    if mt[0] is not None and mt[1] is not None and mt[0] != mt[1]:
        mg = minv([mt[0][0], mt[1][0]], [mt[0][1], mt[1][1]], [mt[0][2], mt[1][2]])
        mjj_g.append(mg); ratio.append(mm(J[0], J[1])/mg - 1)
mjj_r, dEta, ratio = map(np.array, (mjj_r, dEta, ratio))
res["jets"] = {"n_jets_mean": float(np.mean(njets)), "frac_ge2_jets_pt25": float((np.array(njets) >= 2).mean()),
               "mjj_median_lead2": float(np.median(mjj_r)), "frac_mjj_gt500": float((mjj_r > 500).mean()), "frac_mjj_60_110": float(((mjj_r > 60) & (mjj_r < 110)).mean()),
               "frac_deta_gt2p5": float((dEta > 2.5).mean()), "mjj_resolution_sigma68_vs_genjets": rms68(ratio) if len(ratio) else None, "mjj_median_bias": float(np.median(ratio)) if len(ratio) else None,
               "n_matched_pairs": int(len(ratio))}
# illustrative cutflow: exactly one lepton pT>25, MET>30, >=2 photons, >=2 jets with mjj>500 & deta>2.5
def sel_lep(i):
    L = [("e", a) for a, b in zip(ak.to_numpy(el["PT"][i]), ak.to_numpy(el["Eta"][i])) if a > 25 and abs(b) < 2.5] + [("m", a) for a, b in zip(ak.to_numpy(mu["PT"][i]), ak.to_numpy(mu["Eta"][i])) if a > 25 and abs(b) < 2.4]
    return L
steps = {k: np.zeros(N, bool) for k in ("all", "1 lepton pT>25", "+MET>30", "+>=2 gamma pT>20", "+>=2 jets pT>25", "+mjj>500,|deta|>2.5")}
ig = 0; im = 0
for i in range(N):
    steps["all"][i] = True
    if len(sel_lep(i)) != 1: continue
    steps["1 lepton pT>25"][i] = True
    if met[i] <= 30: continue
    steps["+MET>30"][i] = True
    rp, re_ = ak.to_numpy(ph["PT"][i]), ak.to_numpy(ph["Eta"][i])
    if sum(1 for a, b in zip(rp, re_) if a > 20 and oketa(b)) < 2: continue
    steps["+>=2 gamma pT>20"][i] = True
    J = sorted([(a, b, c) for a, b, c in zip(*(ak.to_numpy(jt[v][i]) for v in ("PT", "Eta", "Phi"))) if a > 25 and abs(b) < 4.7], reverse=True)
    if len(J) < 2: continue
    steps["+>=2 jets pT>25"][i] = True
    if minv([J[0][0], J[1][0]], [J[0][1], J[1][1]], [J[0][2], J[1][2]]) > 500 and abs(J[0][1]-J[1][1]) > 2.5: steps["+mjj>500,|deta|>2.5"][i] = True
res["cutflow_illustrative"] = [{"step": s, "n": int(m.sum()), "sigma_fb_before_BR": float(sigma_fb*w[m].sum()/sw), "err_fb": float(sigma_fb*np.sqrt((w[m]**2).sum())/sw)} for s, m in steps.items()]
json.dump(res, open(os.path.join(outdir, "obj_validation.json"), "w"), indent=1)
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(16, 3.4))
    ax[0].hist(mgg, bins=50, range=(100, 150)); ax[0].set_xlabel("m_gg [GeV] (>=2 photons)")
    ax[1].hist(dx, bins=60, range=(-60, 60), alpha=.6, label="x"); ax[1].hist(dy, bins=60, range=(-60, 60), alpha=.6, label="y"); ax[1].legend(); ax[1].set_xlabel("MET reco - gen invisible [GeV]")
    ax[2].hist(mjj_r, bins=50, range=(0, 3000)); ax[2].set_xlabel("m_jj lead-2 [GeV]")
    ax[3].hist(ratio, bins=60, range=(-0.5, 0.5)); ax[3].set_xlabel("mjj reco / GenJet - 1")
    fig.suptitle(f"{tag}: smoke validation (not a result)"); fig.tight_layout(); fig.savefig(os.path.join(outdir, "obj_validation.png"), dpi=90)
except Exception as e: print("plot skipped:", e)
print(json.dumps({k: v for k, v in res.items() if k not in ("cutflow_illustrative",)}, indent=1))
for c in res["cutflow_illustrative"]: print(f"{c['step']:28s} n={c['n']:5d} sigma={c['sigma_fb_before_BR']:.4g} +- {c['err_fb']:.2g} fb")
