#!/usr/bin/env python3
"""WH single_r3 Phase-03 Delphes object validation (adapted from p2/lib/scripts/smoke_analysis.py, patch 003).
Needs a Delphes file WITH the Particle branch (full record).  NOT an analysis selection; numbers are validation only.
Usage: python3 -I smoke_wh.py <delphes_full.root> <sigma_fb_of_input_before_Bgg> <outdir>
Checks: gen H->gamma gamma closure; prompt W-decay lepton -> reco e/mu efficiency (pT>15, |eta|<2.5/2.4, dR<0.1);
H photons -> reco photon efficiency; m_gg peak; MET vs GenMET (resolution, response); M_T(l,MET);
VBS jets (reco vs GenJet response, m_jj, |deta_jj|); b-tag rate on selected jets; illustrative 1-lepton cutflow.
"""
import sys, json, os
import numpy as np, uproot, awkward as ak

fn, sigma_fb, outdir = sys.argv[1], float(sys.argv[2]), sys.argv[3]
os.makedirs(outdir, exist_ok=True)
t = uproot.open(fn)["Delphes"]
A = lambda k: t[k].array()
w = ak.to_numpy(A("Event/Event.Weight")[:, 0]); N = len(w); sw = w.sum()
pid, st, m1, d1, d2 = A("Particle/Particle.PID"), A("Particle/Particle.Status"), A("Particle/Particle.M1"), A("Particle/Particle.D1"), A("Particle/Particle.D2")
ppt, peta, pphi = A("Particle/Particle.PT"), A("Particle/Particle.Eta"), A("Particle/Particle.Phi")
apid = abs(pid)

def dphi(a, b): return (a - b + np.pi) % (2 * np.pi) - np.pi

# ---------------- gen H closure and gen-level objects (event loop; small files only)
nH = nHaa = nHoth = 0
gl_pt, gl_eta, gl_phi, gl_pid, gl_ev = [], [], [], [], []      # charged lepton from W decay (first-copy daughters of W)
gph_pt, gph_eta, gph_phi, gph_ev = [], [], [], []               # photons from H decay
ntau = 0
for ev in range(N):
    p = ak.to_numpy(pid[ev]); a = ak.to_numpy(d1[ev]); b = ak.to_numpy(d2[ev]); mo = ak.to_numpy(m1[ev])
    for i in np.where(p == 25)[0]:
        if a[i] < 0: continue
        dau = list(range(a[i], b[i] + 1)) if b[i] >= a[i] else [a[i]]
        if any(p[k] == 25 for k in dau): continue
        nH += 1
        if sorted(p[k] for k in dau) == [22, 22]:
            nHaa += 1
            for k in dau:
                gph_pt.append(ppt[ev][k]); gph_eta.append(peta[ev][k]); gph_phi.append(pphi[ev][k]); gph_ev.append(ev)
        else: nHoth += 1
    # leptons whose mother is a W (LHE-level W decay, hard process copy)
    for i in np.where((np.abs(p) == 11) | (np.abs(p) == 13) | (np.abs(p) == 15))[0]:
        if mo[i] >= 0 and abs(p[mo[i]]) == 24:
            if abs(p[i]) == 15: ntau += 1; continue
            # follow to the last copy (status 1) through same-pid daughters
            k = i
            for _ in range(50):
                if a[k] >= 0 and a[k] < len(p) and p[a[k]] == p[k]: k = a[k]
                else: break
            gl_pt.append(ppt[ev][k]); gl_eta.append(peta[ev][k]); gl_phi.append(pphi[ev][k]); gl_pid.append(p[k]); gl_ev.append(ev)
gl_pt, gl_eta, gl_phi, gl_pid, gl_ev = map(np.asarray, (gl_pt, gl_eta, gl_phi, gl_pid, gl_ev))
gph_pt, gph_eta, gph_phi, gph_ev = map(np.asarray, (gph_pt, gph_eta, gph_phi, gph_ev))

def obj(name, extra=()):
    return {v: A(f"{name}/{name}.{v}") for v in ("PT", "Eta", "Phi") + tuple(extra)}
ph = obj("Photon"); el = obj("Electron", ("Charge",)); mu = obj("Muon", ("Charge",)); jt = obj("Jet", ("Mass", "BTag"))
gj = obj("GenJet")
met = ak.to_numpy(A("MissingET/MissingET.MET")[:, 0]); metphi = ak.to_numpy(A("MissingET/MissingET.Phi")[:, 0])
gmet = ak.to_numpy(A("GenMissingET/GenMissingET.MET")[:, 0]); gmetphi = ak.to_numpy(A("GenMissingET/GenMissingET.Phi")[:, 0])

def match_eff(gpt, geta, gphi, gev, R, acc, ptcut=15.0):
    """fraction of gen objects in acceptance with a reco object of collection R within dR<0.1"""
    sel = acc & (gpt > ptcut); n = int(sel.sum()); k = 0
    for i in np.where(sel)[0]:
        e = gev[i]; re, rp = ak.to_numpy(R["Eta"][e]), ak.to_numpy(R["Phi"][e])
        if len(re) and np.min(np.hypot(re - geta[i], dphi(rp, gphi[i]))) < 0.1: k += 1
    return n, k, (k / n if n else float("nan"))

ise, ism = np.abs(gl_pid) == 11, np.abs(gl_pid) == 13
eff_e = match_eff(gl_pt[ise], gl_eta[ise], gl_phi[ise], gl_ev[ise], el, np.abs(gl_eta[ise]) < 2.5)
eff_m = match_eff(gl_pt[ism], gl_eta[ism], gl_phi[ism], gl_ev[ism], mu, np.abs(gl_eta[ism]) < 2.4)
gacc = (np.abs(gph_eta) < 2.5) & ~((np.abs(gph_eta) > 1.4442) & (np.abs(gph_eta) < 1.566))
eff_g = match_eff(gph_pt, gph_eta, gph_phi, gph_ev, ph, gacc, 20.0)
# gen electrons reconstructed as photons (e->gamma or FSR-merged), dR<0.1
eg = match_eff(gl_pt[ise], gl_eta[ise], gl_phi[ise], gl_ev[ise], ph, np.abs(gl_eta[ise]) < 2.5)

# ---------------- reco selection objects (as ZH ntuple.py object definitions, 1-lepton variant)
gsel = (ph["PT"] > 20) & (abs(ph["Eta"]) < 2.5) & ~((abs(ph["Eta"]) > 1.4442) & (abs(ph["Eta"]) < 1.566))
P = {k: v[gsel] for k, v in ph.items()}
E = {k: v[(el["PT"] > 15) & (abs(el["Eta"]) < 2.5)] for k, v in el.items()}
M = {k: v[(mu["PT"] > 15) & (abs(mu["Eta"]) < 2.4)] for k, v in mu.items()}
J = {k: v[(jt["PT"] > 25) & (abs(jt["Eta"]) < 4.7)] for k, v in jt.items()}
nlep = ak.to_numpy(ak.num(E["PT"]) + ak.num(M["PT"]))
f2 = lambda v: ak.to_numpy(ak.fill_none(ak.pad_none(v, 2)[:, :2], 0.0))
def mpair(o):
    pt, eta, phi = f2(o["PT"]), f2(o["Eta"]), f2(o["Phi"])
    px = pt[:, 0] * np.cos(phi[:, 0]) + pt[:, 1] * np.cos(phi[:, 1]); py = pt[:, 0] * np.sin(phi[:, 0]) + pt[:, 1] * np.sin(phi[:, 1])
    pz = pt[:, 0] * np.sinh(eta[:, 0]) + pt[:, 1] * np.sinh(eta[:, 1]); e = pt[:, 0] * np.cosh(eta[:, 0]) + pt[:, 1] * np.cosh(eta[:, 1])
    return np.sqrt(np.maximum(e**2 - px**2 - py**2 - pz**2, 0)), pt, eta
mgg, ptg, _ = mpair(P); c2g = ak.to_numpy(ak.num(P["PT"]) >= 2)
mjj, ptj, etaj = mpair(J); c2j = ak.to_numpy(ak.num(J["PT"]) >= 2); detajj = np.abs(etaj[:, 0] - etaj[:, 1])
# leading lepton (e or mu) for M_T
lpt = np.where(ak.to_numpy(ak.num(E["PT"])) > 0, f2(E["PT"])[:, 0], 0.0); lphi = f2(E["Phi"])[:, 0]
mpt0 = f2(M["PT"])[:, 0]; use_m = mpt0 > lpt
lpt = np.where(use_m, mpt0, lpt); lphi = np.where(use_m, f2(M["Phi"])[:, 0], lphi)
mt = np.sqrt(np.maximum(2 * lpt * met * (1 - np.cos(dphi(lphi, metphi))), 0))
nb = ak.to_numpy(ak.sum((J["BTag"] & 1) & (abs(J["Eta"]) < 2.5), axis=1))
njet_sel = ak.to_numpy(ak.num(J["PT"])); njet_c = ak.to_numpy(ak.num(J["PT"][abs(J["Eta"]) < 2.5]))

# MET resolution vs GenMET (Delphes GenMissingET = invisible generator particles)
dmx = met * np.cos(metphi) - gmet * np.cos(gmetphi); dmy = met * np.sin(metphi) - gmet * np.sin(gmetphi)
q = lambda x: np.percentile(x, [16, 50, 84])
res68 = lambda x: float((q(x)[2] - q(x)[0]) / 2)
resp = (met[gmet > 30] / gmet[gmet > 30])
# jet response vs GenJet (leading 2 selected jets, dR<0.2)
jr = []
for e in range(N):
    rpt, re_, rp = ak.to_numpy(J["PT"][e])[:2], ak.to_numpy(J["Eta"][e])[:2], ak.to_numpy(J["Phi"][e])[:2]
    gpt_, ge, gp = ak.to_numpy(gj["PT"][e]), ak.to_numpy(gj["Eta"][e]), ak.to_numpy(gj["Phi"][e])
    for a_, b_, c_ in zip(rpt, re_, rp):
        if len(gpt_) == 0: continue
        dr = np.hypot(ge - b_, dphi(gp, c_)); i = int(np.argmin(dr))
        if dr[i] < 0.2: jr.append(a_ / gpt_[i])
jr = np.asarray(jr)

steps = [("all", np.ones(N, bool)), ("exactly 1 lepton (e/mu pT>15)", nlep == 1), ("+ >=2 photons pT>20", (nlep == 1) & c2g),
         ("+ 100<mgg<180", (nlep == 1) & c2g & (mgg > 100) & (mgg < 180)), ("+ >=2 jets pT>25", (nlep == 1) & c2g & (mgg > 100) & (mgg < 180) & c2j),
         ("+ 0 b-tags (|eta|<2.5)", (nlep == 1) & c2g & (mgg > 100) & (mgg < 180) & c2j & (nb == 0)),
         ("+ mjj>500 & |deta|>2.5 (illustrative)", (nlep == 1) & c2g & (mgg > 100) & (mgg < 180) & c2j & (nb == 0) & (mjj > 500) & (detajj > 2.5))]
cut = [{"step": s, "n": int(m.sum()), "sigma_fb": float(sigma_fb * w[m].sum() / sw), "sigma_err_fb": float(sigma_fb * np.sqrt((w[m] ** 2).sum()) / sw)} for s, m in steps]
core = mgg[c2g & (mgg > 110) & (mgg < 140)]
g16, g50, g84 = q(core) if len(core) else (0, 0, 0)
res = {"file": fn, "N": N, "sum_w": float(sw), "gen_H_last_copies": nH, "gen_H_to_aa": nHaa, "gen_H_other": nHoth,
       "gen_W_leptons_e_mu": int(len(gl_pid)), "gen_W_taus": ntau,
       "eff_e_reco_given_gen_pt15_eta2p5": eff_e, "eff_mu_reco_given_gen_pt15_eta2p4": eff_m, "frac_gen_e_reco_as_photon_dR0p1": eg,
       "eff_photon_reco_given_H_photon_pt20_acc": eff_g,
       "mgg_median_110_140": float(g50), "mgg_halfwidth68": float((g84 - g16) / 2), "mgg_frac_120_130": float(((core > 120) & (core < 130)).sum() / max(len(core), 1)),
       "MET_gen_median": float(np.median(gmet)), "MET_reco_median": float(np.median(met)),
       "MET_dx_res68_GeV": res68(dmx), "MET_dy_res68_GeV": res68(dmy), "MET_dx_median_GeV": float(np.median(dmx)),
       "MET_response_median_genMET_gt30": float(np.median(resp)) if len(resp) else None,
       "MT_median_1lep": float(np.median(mt[nlep == 1])) if (nlep == 1).any() else None,
       "frac_MT_gt_100_1lep": float((mt[nlep == 1] > 100).mean()) if (nlep == 1).any() else None,
       "jet_response_median": float(np.median(jr)) if len(jr) else None, "jet_response_res68": res68(jr) if len(jr) else None,
       "mjj_median_2j": float(np.median(mjj[c2j])), "frac_mjj_gt500_given2j": float((mjj[c2j] > 500).mean()),
       "detajj_median_2j": float(np.median(detajj[c2j])), "frac_events_with_btag": float((nb > 0).mean()),
       "btag_per_central_jet": float(nb.sum() / max(njet_c.sum(), 1)), "nlep_hist": np.bincount(nlep, minlength=4)[:4].tolist(), "cutflow": cut}
json.dump(res, open(os.path.join(outdir, "smoke_wh_summary.json"), "w"), indent=1, default=float)
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 3, figsize=(13, 7))
    ax[0, 0].hist(mgg[c2g], bins=60, range=(100, 150)); ax[0, 0].set_xlabel(r"$m_{\gamma\gamma}$ [GeV] ($\geq$2 photons)")
    ax[0, 1].hist(dmx, bins=60, range=(-60, 60), histtype="step", label="x"); ax[0, 1].hist(dmy, bins=60, range=(-60, 60), histtype="step", label="y")
    ax[0, 1].set_xlabel(r"$E_T^{miss}$ reco $-$ gen component [GeV]"); ax[0, 1].legend()
    ax[0, 2].hist(mt[nlep == 1], bins=50, range=(0, 200)); ax[0, 2].set_xlabel(r"$M_T(\ell, E_T^{miss})$ [GeV] (1 lepton)")
    ax[1, 0].hist(jr, bins=60, range=(0.4, 1.6)); ax[1, 0].set_xlabel(r"$p_T$(reco jet)/$p_T$(GenJet), tag jets")
    ax[1, 1].hist(mjj[c2j], bins=50, range=(0, 3000)); ax[1, 1].set_xlabel(r"$m_{jj}$ [GeV] (leading 2 jets)")
    ax[1, 2].hist(detajj[c2j], bins=40, range=(0, 9)); ax[1, 2].set_xlabel(r"$|\Delta\eta_{jj}|$")
    for a in ax.flat: a.set_ylabel("events (unweighted MC)")
    fig.suptitle(os.path.basename(os.path.dirname(fn)) + ": Delphes object validation (smoke test, not a result)"); fig.tight_layout()
    for ext in ("png", "pdf"): fig.savefig(os.path.join(outdir, f"smoke_wh_validation.{ext}"), dpi=90)
except Exception as e:
    print("plot skipped:", e)
print(json.dumps({k: v for k, v in res.items() if k != "cutflow"}, default=float))
for c in cut: print(f"{c['step']:42s} n={c['n']:5d}  sigma={c['sigma_fb']:.4g} +- {c['sigma_err_fb']:.2g} fb")
