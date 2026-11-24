#!/usr/bin/env python3
"""E1-L3: ZH non-prompt-lepton background = one PROMPT lepton + one NON-PROMPT lepton forming an OSSF pair in the ZH Z window, with the frozen ZH SR selection, from frozen WH samples with real photon pairs.
Usage: l3_np.py <out.json> <rates.json> <sample> [sample ...]   (rates.json = lep_rate_table.py output; WH slim files of p2/production/wh read-only)
ZH SR (zh_check ff2_nominal optimum; scripts/analysis/ntuple.py, final_analysis.py masks): leptons pT>15 (|eta|<2.5 e, <2.4 mu, Delphes isolated collections, NO extra isolation cut: E1 L3 v3), OS same flavour, best pair closest to mZ, |mll-mZ|<25;
 photons (prompt-matched, real) pT>25 with pT/mgg > 1/3 and 1/4 (leading/subleading), |eta|<2.5 outside 1.4442-1.566, dR>0.4 to leptons; mllgg>100; jets pT>25 |eta|<4.7 dR>0.4 to leptons and photons: mjj>500, |deta_jj|>3.5 (>=2 jets);
 wide region 105<mgg<165, window = 124.975 +- 2*2.067 GeV (zh resolution), events at 500 fb-1 = L*1e3*k*sum(w_pb)/N_gen (SAMPLES.csv).
Two estimates per sample:
 (D) DIRECT: events with two reco leptons forming the OSSF pair in the Z window with >=1 lepton not matched to a prompt generator lepton (all non-prompt sources of the chain: heavy flavour; light-hadron decays in flight are not simulated, L2).
 (R) RATE: events with exactly one reco lepton (prompt) and no direct pair: every reco jet (pT>25, |eta|<2.5, dR>0.4 to the lepton and photons) can be the second lepton (same flavour, pT = x pT_jet, x from the measured histogram) with weight r_l(flavour, pT>15) x 0.5 (charge)
 x per-jet rate of table class W or TT (pooled, E1_L3 report); the converted jet is removed from the jet list.  Light-hadron muons are covered by the same table (zero in the chain) and by the L2 bound added separately in the report."""
import sys, json, re, glob, numpy as np, uproot, awkward as ak
import os
SMP = json.load(open(os.environ.get("L3_SAMP", "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/L/l3_samples.json")))
MZ = 91.1876; MU, SG = 124.975, 2.067; LUM = 500.0
def dphi(a, b): return (a-b+np.pi) % (2*np.pi)-np.pi
def dr(e1, p1, e2, p2): return float(np.hypot(e1-e2, dphi(p1, p2)))
def v4(pt, eta, phi): return np.array([pt*np.cos(phi), pt*np.sin(phi), pt*np.sinh(eta), pt*np.cosh(eta)])
def minv(*vs):
    s = sum(vs); return float(np.sqrt(max(s[3]**2-s[0]**2-s[1]**2-s[2]**2, 0.0)))
def fidg(e): a = abs(e); return a < 2.5 and not (1.4442 < a < 1.566)
out, ratef = sys.argv[1:3]; samples = sys.argv[3:]; RT = json.load(open(ratef)); res = {}
def rate(cls, fl, ip):   # pooled-over-eta rate in the jet-pT bin; falls back to the fully pooled rate if the bin has < 3 counts
    p = RT[cls]["pooled"]; k = f"{fl}_pt15_jetpt{ip}"; r = p[k]
    return r["rate"] if r["k"] >= 3 else p[f"{fl}_pt15"]["rate"]
def xdraw(cls, fl, ip, rng):
    h = np.array(RT[cls]["xh"])[0 if fl == "e" else 1, 0, ip]; h = h if h.sum() > 0 else np.array(RT[cls]["xh"])[0 if fl == "e" else 1, 0].sum(0)
    c = np.cumsum(h)/h.sum(); k = min(int(np.searchsorted(c, rng.random())), 9); return (k+0.5)*0.15
def selZH(l1, l2, phs, jets):
    """l1,l2 = (pt,eta,phi,flav); phs = [(pt,eta,phi),(...)] leading two; jets list (pt,eta,phi,m) already free of the consumed jet -> (wide, window)"""
    if abs(minv(v4(*l1[:3]), v4(*l2[:3])) - MZ) >= 25: return False, False
    g1, g2 = phs[0], phs[1]
    if g1[0] <= 25 or g2[0] <= 25: return False, False
    mgg = minv(v4(*g1), v4(*g2))
    if not (105 < mgg < 165): return False, False
    if not (g1[0]/mgg > 1/3 and g2[0]/mgg > 0.25): return False, False
    if minv(v4(*l1[:3]), v4(*l2[:3]), v4(*g1), v4(*g2)) <= 100: return False, False
    J = [j for j in jets if j[0] > 25 and abs(j[1]) < 4.7 and all(dr(j[1], j[2], x[1], x[2]) > 0.4 for x in (l1, l2, g1, g2))]
    J.sort(reverse=True)
    if len(J) < 2: return False, False
    a, b = J[0], J[1]; pa = np.array([a[0]*np.cos(a[2]), a[0]*np.sin(a[2]), a[0]*np.sinh(a[1]), np.sqrt((a[0]*np.cosh(a[1]))**2+a[3]**2)]); pb = np.array([b[0]*np.cos(b[2]), b[0]*np.sin(b[2]), b[0]*np.sinh(b[1]), np.sqrt((b[0]*np.cosh(b[1]))**2+b[3]**2)])
    mjj = minv(pa, pb)
    if not (mjj > 500 and abs(a[1]-b[1]) > 3.5): return False, False
    return True, bool(abs(mgg-MU) < 2*SG)
for s in samples:
    rng = np.random.default_rng(777 + len(s)); k = SMP[s]["k"]; Ngen = SMP[s]["N"]; import os
    files = sorted(glob.glob(f"{os.environ.get('L3_LOCAL', '/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/wh')}/{s}/{s}_s*[0-9].root"))
    files = [f for f in files if not f.endswith("_gen.root")]
    acc = {key: np.zeros(2) for key in ("D", "R_W", "R_TT", "R_LIGHT")}; acc2 = {key: np.zeros(2) for key in acc}; nraw = {key: np.zeros(2, int) for key in acc}; nev = 0; sumw = 0.0
    for f in files:
        T = uproot.open(f)["Delphes"]; G = uproot.open(f[:-5]+"_gen.root")["GenTruth"]; N = T.num_entries; nev += N
        br = ["Electron.PT", "Electron.Eta", "Electron.Phi", "Electron.Charge", "Electron.IsolationVarRhoCorr", "Muon.PT", "Muon.Eta", "Muon.Phi", "Muon.Charge", "Muon.IsolationVarRhoCorr", "Photon.PT", "Photon.Eta", "Photon.Phi", "Jet.PT", "Jet.Eta", "Jet.Phi", "Jet.Mass", "Event.Weight"]
        a = T.arrays(br, library="ak"); g = G.arrays(["gph_pt", "gph_eta", "gph_phi", "gph_prompt", "glep_pt", "glep_eta", "glep_phi", "glep_pid", "glep_prompt"], library="ak")
        w = ak.to_numpy(ak.firsts(a["Event.Weight"])).astype(float); sumw += w.sum()
        nl = ak.to_numpy(ak.sum(a["Electron.PT"] > 15, axis=1) + ak.sum(a["Muon.PT"] > 15, axis=1))
        ngam = ak.to_numpy(ak.sum(a["Photon.PT"] > 25, axis=1)); idx = np.nonzero((nl >= 1) & (ngam >= 2))[0]
        A = {kk: ak.to_list(a[kk][idx]) for kk in br if kk != "Event.Weight"}; GG = {kk: ak.to_list(g[kk][idx]) for kk in g.fields}
        for n, i in enumerate(idx):
            gp = list(zip(GG["gph_pt"][n], GG["gph_eta"][n], GG["gph_phi"][n], GG["gph_prompt"][n])); gl = [(e, p, d, r) for e, p, q, d, r in zip(GG["glep_eta"][n], GG["glep_phi"][n], GG["glep_pt"][n], GG["glep_pid"][n], GG["glep_prompt"][n]) if q > 5]
            P = sorted([(A["Photon.PT"][n][j], A["Photon.Eta"][n][j], A["Photon.Phi"][n][j]) for j in range(len(A["Photon.PT"][n])) if A["Photon.PT"][n][j] > 25 and fidg(A["Photon.Eta"][n][j]) and any(pr and dr(A["Photon.Eta"][n][j], A["Photon.Phi"][n][j], ge, gf) < 0.1 for _, ge, gf, pr in gp)], reverse=True)
            if len(P) < 2: continue
            Ls = []
            for fl, c, pid in (("e", "Electron", 11), ("mu", "Muon", 13)):
                for j in range(len(A[c+".PT"][n])):
                    pt, eta, ph = A[c+".PT"][n][j], A[c+".Eta"][n][j], A[c+".Phi"][n][j]
                    if pt > 15 and abs(eta) < (2.5 if fl == "e" else 2.4):
                        prompt = any(r and d == pid and dr(eta, ph, ge, gf) < 0.1 for ge, gf, d, r in gl); Ls.append((pt, eta, ph, fl, -int(A[c+".Charge"][n][j]), prompt))
            P = [p for p in P if all(dr(p[1], p[2], l[1], l[2]) > 0.4 for l in Ls)]
            if len(P) < 2: continue
            J = [(A["Jet.PT"][n][j], A["Jet.Eta"][n][j], A["Jet.Phi"][n][j], A["Jet.Mass"][n][j]) for j in range(len(A["Jet.PT"][n])) if A["Jet.PT"][n][j] > 25 and abs(A["Jet.Eta"][n][j]) < 4.7]
            wev = w[i]*LUM*1e3*k/Ngen
            # (D) direct pair: FROZEN best-pair choice (ntuple.py best_pair): per flavour the OS pair closest to mZ, then the flavour with the smaller |mll-mZ|; needs >= 1 non-prompt lepton in the pair
            best = None
            for fl_ in ("e", "mu"):
                cand = [(abs(minv(v4(*a_[:3]), v4(*b_[:3])) - MZ), a_, b_) for i_, a_ in enumerate(Ls) for b_ in Ls[i_+1:] if a_[3] == fl_ and b_[3] == fl_ and a_[4]*b_[4] < 0]
                if cand:
                    c_ = min(cand, key=lambda z: z[0])
                    if best is None or c_[0] < best[0]: best = c_
            hit = False
            if best is not None and not (best[1][5] and best[2][5]):
                ok = selZH(best[1], best[2], P[:2], J)
                if ok[0]: hit = True; acc["D"][0] += wev; acc2["D"][0] += wev**2; nraw["D"][0] += 1
                if ok[1]: acc["D"][1] += wev; acc2["D"][1] += wev**2; nraw["D"][1] += 1
            if hit or len(Ls) != 1 or not Ls[0][5]: continue
            # (R) rate-based second lepton from a jet
            l1 = Ls[0]; fl = l1[3]
            for cls in ("W", "TT", "LIGHT"):
                for jt in J:
                    if jt[0] <= 25 or abs(jt[1]) >= 2.5 or dr(jt[1], jt[2], l1[1], l1[2]) <= 0.4 or any(dr(jt[1], jt[2], p[1], p[2]) <= 0.4 for p in P[:2]): continue
                    ip = int(np.clip(np.digitize(jt[0], RT["W"]["pt_edges"])-1, 0, 5)); r = (rate(cls, fl, ip) if cls != "LIGHT" else {"e": 2e-5, "mu": 4.6e-7}[fl])*0.5   # LIGHT: electron 2e-5 (ATLAS EPJC 72 (2012) 1909), muon 4.6e-7 (decay-in-flight bound, E1_L2)
                    x = xdraw("W" if cls == "LIGHT" else cls, fl, ip, rng); l2 = (x*jt[0], jt[1], jt[2], fl)
                    if l2[0] <= 15: continue
                    ok = selZH(l1, l2, P[:2], [j for j in J if j is not jt])
                    key = "R_"+cls
                    for st in (0, 1):
                        if ok[st]: acc[key][st] += wev*r; acc2[key][st] += (wev*r)**2; nraw[key][st] += 1
    res[s] = dict(n_files=len(files), n_events=nev, sum_w=sumw, k=k, N_gen=Ngen, **{key: dict(wide=float(acc[key][0]), wide_stat=float(np.sqrt(acc2[key][0])), window=float(acc[key][1]), window_stat=float(np.sqrt(acc2[key][1])), raw_wide=int(nraw[key][0]), raw_window=int(nraw[key][1])) for key in acc},
                  unit_event_weight=float((sumw/nev)*LUM*1e3*k/Ngen) if nev else None)
    print(s, {kk: (round(v["wide"], 6), v["raw_wide"], round(v["window"], 6), v["raw_window"]) for kk, v in ((x, res[s][x]) for x in acc)}, flush=True)
json.dump(res, open(out, "w"), indent=1)
