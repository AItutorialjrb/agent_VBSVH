#!/usr/bin/env python3
"""E1-P2 skim: CMS-SMP-19-013 (arXiv:2105.12780, JHEP 10 (2021) 174) object + event selection applied to slim Delphes files, with the H1 (05a) fake-photon models.
Usage: cms_skim.py <sample> <slim.root> <out.npz> [--rates work/e1/p2/rate_table13.json]
CMS selection implemented (arXiv:2105.12780, printed page numbers; PDF page = printed + 2):
 Sec. 4 'Event selection' (printed p. 4-5): electrons pT>15, |eta|<1.44 or 1.57<|eta|<2.50, isolated; muons pT>15, |eta|<2.4, isolated; photons pT>20, |eta|<1.44 or 1.57<|eta|<2.5, isolated;
  W candidate = exactly one electron (muon) above 35 (30) GeV and no additional different-flavour lepton or OSSF pair (F9 fix);
  Z candidate = an OS same-flavour pair, leading e (mu) pT>35 (30), other >15, m_ll>55 GeV (additional leptons do not veto a Z candidate: F9 fix);
  >=2 photons, all photons separated from each other and from every lepton by dR>0.4; photons discarded if |m(e,gamma)-mZ|<5 GeV or |m(e,gamma,gamma)-mZ|<5 GeV (electron channels).
  No jet requirement, no MET requirement, no m(gg) window (inclusive 'at least two photons').
 Delphes substitutions (stated limitations): isolation = Delphes IsolationVarRhoCorr<0.15 (leptons), photon collection already isolated (PTRatioMax 0.12, dR 0.5); medium photon ID / tight lepton ID efficiencies are the Delphes card efficiencies (photon 0.95/0.85, electron 0.95/0.85, muon card), no data/MC scale factors, no pile-up.
Models (as in scripts/skim.py, 05a sec. 2): kind 1 = one-fake (n_prompt_photons==1: leading prompt photon + one reco jet pT>25,|eta|<2.5 converted, weight = fake factor f(jet pT,|eta|), x=pT_gamma/pT_jet drawn from the measured x histogram, photon pT>20);
 kind 2 = two-fake (n_prompt_photons==0, pairs of converted jets, weight f_a f_b);  kind 3 / 4 = DIRECT Delphes counterparts (genuine in-jet photon / including artefacts) with weight 1.
 Overlap removal (CMS Sec. 3 printed p. 3: single-photon samples keep events with exactly one selected generator photon; diphoton ones >=2): one-fake rows require n_prompt_photons==1, two-fake n_prompt_photons==0.
Row columns: evt, kind, w (Event.Weight pb, signed), f[6] (nom,up,dn,all,r03,r07), chan (0 e-nu,1 mu-nu,2 ee,3 mumu), lep (pt0, eta0, phi0, pt1, eta1, mll), ph (2 x [pt, eta, phi, cls, parent jet pt, x]), ptgg, njet30, met."""
import sys, os, re, json, numpy as np, uproot, awkward as ak
CFG = {"Wgg13": "real2", "Zllgg13": "real2", "Wa13": "fake1", "Zlla13": "fake1", "tta1l13": "fake1", "tta2l13": "fake1", "Wjj13": "fake2", "Zjj13": "fake2"}
RATECLS = {"Wgg13": "W", "Zllgg13": "W", "Wa13": "W", "Zlla13": "W", "tta1l13": "W", "tta2l13": "W", "Wjj13": "W", "Zjj13": "W"}   # E1-D: tt-class rate not re-measured at 13 TeV -> W-class rate (05a: W and tt rates agree within stat)
MZ = 91.1876; PTG = 20.0; JETPT = float(os.environ.get("E1_JETPT", "25.0")); NOCHKQ = os.environ.get("E1_NOCHKQ", "0") == "1"; JSMEAR = float(os.environ.get("E1_JSMEAR", "0")); JSCALE = float(os.environ.get("E1_JSCALE", "1.0"))   # E1-P F10: rate looked up at pT_reco*JSCALE/r, r~N(1,JSMEAR) (GenJet -> reco jet pT mismatch)   # E1-D13(b) knobs (jet threshold for conversion; drop the redundant photon pT>20 check on the converted photon)
def dphi(a, b): return (a-b+np.pi) % (2*np.pi)-np.pi
def dr(e1, p1, e2, p2): return float(np.hypot(e1-e2, dphi(p1, p2)))
def fid(eta): a = abs(eta); return a < 1.44 or 1.57 < a < 2.5
def v4(pt, eta, phi): return np.array([pt*np.cos(phi), pt*np.sin(phi), pt*np.sinh(eta), pt*np.cosh(eta)])
def minv(*vs):
    s = sum(vs); return float(np.sqrt(max(s[3]**2-s[0]**2-s[1]**2-s[2]**2, 0.0)))
def run(sample, slim, outnpz, ratefile=None):
    mode = CFG[sample]; seed = int(re.search(r"_s(\d+)\.root", slim).group(1)); rng = np.random.default_rng(seed + 777)
    RT = json.load(open(ratefile)); rc = RATECLS[sample]
    PTE = np.array(RT["pt_edges"]); XE = np.array(RT["x_edges"]); XH = np.array(RT["x_hist_"+rc], float); FV = {k: np.array(RT[k+"_"+rc]) for k in ("nom", "up", "dn", "all", "r03", "r07")}
    def ptbin(pt): return min(max(int(np.digitize(pt, PTE)-1), 0), len(PTE)-2)
    def frates(pt, eta):
        if JSMEAR > 0: pt = pt/max(rng.normal(1.0, JSMEAR), 0.3)
        pt = pt*JSCALE; ie = 0 if abs(eta) < 1.5 else 1; ib = ptbin(pt); return np.array([FV[k][ie, ib] for k in ("nom", "up", "dn", "all", "r03", "r07")])
    def drawx(pt):
        h = XH[ptbin(pt)]
        if h.sum() <= 0: h = XH.sum(0)
        c = np.cumsum(h)/h.sum(); k = min(int(np.searchsorted(c, rng.random())), len(XE)-2); return 0.5*(XE[k]+XE[k+1])
    T = uproot.open(slim)["Delphes"]; G = uproot.open(slim[:-5]+"_gen.root")["GenTruth"]; N = T.num_entries
    br = ["Electron.PT", "Electron.Eta", "Electron.Phi", "Electron.Charge", "Electron.IsolationVarRhoCorr", "Muon.PT", "Muon.Eta", "Muon.Phi", "Muon.Charge", "Muon.IsolationVarRhoCorr",
          "Photon.PT", "Photon.Eta", "Photon.Phi", "Jet.PT", "Jet.Eta", "Jet.Phi", "MissingET.MET", "Event.Weight"]
    a = T.arrays(br, library="ak"); g = G.arrays(["n_prompt_photons", "gph_pt", "gph_eta", "gph_phi", "gph_prompt", "glep_pt", "glep_eta", "glep_phi", "glep_prompt"], library="ak")
    w = ak.to_numpy(ak.firsts(a["Event.Weight"])).astype(float); npr = ak.to_numpy(g["n_prompt_photons"]); met = ak.to_numpy(ak.fill_none(ak.firsts(a["MissingET.MET"]), 0.0))
    el = (a["Electron.PT"] > 15) & (abs(a["Electron.Eta"]) < 2.5) & (a["Electron.IsolationVarRhoCorr"] < 0.15); mu = (a["Muon.PT"] > 15) & (abs(a["Muon.Eta"]) < 2.4) & (a["Muon.IsolationVarRhoCorr"] < 0.15)
    nl = ak.to_numpy(ak.sum(el, axis=1) + ak.sum(mu, axis=1))
    nj = ak.to_numpy(ak.sum((a["Jet.PT"] > JETPT) & (abs(a["Jet.Eta"]) < 2.5), axis=1))
    cf = {"n_events": int(N), "sum_w": float(w.sum())}
    def stage(name, m): cf[name] = [int(m.sum()), float(w[m].sum())]
    allm = np.ones(N, bool); stage("all", allm)
    base = (npr >= 2) if mode == "real2" else ((npr == 1) if mode == "fake1" else (npr == 0)); stage("npr_condition (overlap removal)", base)
    m1 = base & (nl >= 1); stage("at least 1 selected lepton pT>15", m1)
    m2 = m1 & (nj >= (0 if mode == "real2" else 1 if mode == "fake1" else 2)); stage("jets available for conversion", m2)
    idx = np.nonzero(m2)[0]
    S = {k: ak.to_list(a[k][idx]) for k in br if k != "Event.Weight"}; GG = {k: ak.to_list(g[k][idx]) for k in g.fields if k != "n_prompt_photons"}
    rows = {k: [] for k in ("evt", "kind", "w", "f", "chan", "lep", "ph", "ptgg", "njet30", "met")}; nrow = {k: 0 for k in range(0, 5)}; ev_rows = set(); cat = {"W": 0, "Z": 0}
    for n, i in enumerate(idx):
        L = [(S["Electron.PT"][n][k], S["Electron.Eta"][n][k], S["Electron.Phi"][n][k], -int(S["Electron.Charge"][n][k]), 11) for k in range(len(S["Electron.PT"][n])) if S["Electron.PT"][n][k] > 15 and abs(S["Electron.Eta"][n][k]) < 2.5 and S["Electron.IsolationVarRhoCorr"][n][k] < 0.15 and fid(S["Electron.Eta"][n][k])]
        L += [(S["Muon.PT"][n][k], S["Muon.Eta"][n][k], S["Muon.Phi"][n][k], -int(S["Muon.Charge"][n][k]), 13) for k in range(len(S["Muon.PT"][n])) if S["Muon.PT"][n][k] > 15 and abs(S["Muon.Eta"][n][k]) < 2.4 and S["Muon.IsolationVarRhoCorr"][n][k] < 0.15]
        # NB the electron fiducial (gap) cut is applied to selected leptons; electrons in the gap are not counted as additional leptons by CMS' selection (not selected)
        L.sort(reverse=True); chan = None; mll = 0.0
        thr = {11: 35.0, 13: 30.0}
        # F9 (paper Sec. 4, printed p. 5): W candidate = exactly one electron (muon) above 35 (30) GeV, and NO additional different-flavour lepton or OSSF pair (pT>15) in the event;
        # Z candidate = an OSSF opposite-sign pair with the leading lepton above 35/30, the other >15, mll>55; additional leptons do NOT veto a Z candidate (the text only excludes them from the W sample).
        nhigh = sum(1 for l in L if l[0] > thr[l[4]]); ossf = any(a_[4] == b_[4] and a_[3]*b_[3] < 0 for i_, a_ in enumerate(L) for b_ in L[i_+1:]); difflav = len(set(l[4] for l in L)) > 1
        Lall = list(L); pair = None
        for b_ in L[1:]:
            if b_[4] == L[0][4] and b_[3]*L[0][3] < 0: pair = b_; break
        if len(L) >= 2 and pair is not None and L[0][0] > thr[L[0][4]] and pair[0] > 15:
            mll = minv(v4(*L[0][:3]), v4(*pair[:3]))
            if mll > 55: chan = 2 if L[0][4] == 11 else 3; cat["Z"] += 1; L = [L[0], pair]
        elif nhigh == 1 and not ossf and not difflav and L[0][0] > thr[L[0][4]]: chan = 0 if L[0][4] == 11 else 1; cat["W"] += 1; L = [L[0]]
        if chan is None: continue
        els = [l for l in L if l[4] == 11]
        gp = list(zip(GG["gph_pt"][n], GG["gph_eta"][n], GG["gph_phi"][n], GG["gph_prompt"][n])); gl = [(e, p) for e, p, q, r in zip(GG["glep_eta"][n], GG["glep_phi"][n], GG["glep_pt"][n], GG["glep_prompt"][n]) if r and q > 10]
        def zveto(ph):   # CMS: photon discarded if |m(e,gamma)-mZ|<5
            return any(abs(minv(v4(*e_[:3]), v4(*ph[:3])) - MZ) < 5.0 for e_ in els)
        def ok_lep(ph): return all(dr(ph[1], ph[2], l[1], l[2]) > 0.4 for l in Lall)
        P = []
        for k in range(len(S["Photon.PT"][n])):
            q, e, p = S["Photon.PT"][n][k], S["Photon.Eta"][n][k], S["Photon.Phi"][n][k]
            if q <= PTG or not fid(e): continue
            if any(pr and dr(e, p, ge, gf) < 0.1 for _, ge, gf, pr in gp): cls = 0
            elif any(dr(e, p, le, lp) < 0.2 for le, lp in gl): cls = 1
            else: R = sum(gq for gq, ge, gf, _ in gp if dr(e, p, ge, gf) < 0.2)/q; cls = 2 if R >= 0.5 else 3
            P.append((q, e, p, cls, 0.0, 0.0))
        P.sort(reverse=True)
        Jall = sorted([(S["Jet.PT"][n][k], S["Jet.Eta"][n][k], S["Jet.Phi"][n][k]) for k in range(len(S["Jet.PT"][n])) if S["Jet.PT"][n][k] > JETPT and abs(S["Jet.Eta"][n][k]) < 2.5], reverse=True)
        nj30 = sum(1 for j in Jall if j[0] > 30)
        def emit(kind, phs, f6):
            phs = sorted(phs, reverse=True)
            a_, b_ = phs[0], phs[1]
            if dr(a_[1], a_[2], b_[1], b_[2]) <= 0.4: return
            if not (ok_lep(a_) and ok_lep(b_)): return
            if zveto(a_) or zveto(b_): return
            if any(abs(minv(v4(*e_[:3]), v4(*a_[:3]), v4(*b_[:3])) - MZ) < 5.0 for e_ in els): return
            ptgg = float(np.hypot(a_[0]*np.cos(a_[2])+b_[0]*np.cos(b_[2]), a_[0]*np.sin(a_[2])+b_[0]*np.sin(b_[2])))
            rows["evt"].append(int(i)); rows["kind"].append(kind); rows["w"].append(w[i]); rows["f"].append(f6); rows["chan"].append(chan)
            l1 = L[1] if len(L) > 1 else (0.0, 0.0, 0.0, 0, 0)
            rows["lep"].append([L[0][0], L[0][1], L[0][2], l1[0], l1[1], mll]); rows["ph"].append([list(a_), list(b_)]); rows["ptgg"].append(ptgg); rows["njet30"].append(nj30); rows["met"].append(met[i])
            nrow[kind] += 1; ev_rows.add(int(i))
        ONE = np.ones(6)
        real = [x for x in P if x[3] == 0 and ok_lep(x) and not zveto(x)]; gen = [x for x in P if x[3] == 2]; npn = [x for x in P if x[3] in (2, 3)]
        def jcand(excl):
            return [j for j in Jall if j[0] > JETPT and all(dr(j[1], j[2], x[1], x[2]) > 0.4 for x in Lall+excl)]
        if mode == "real2":
            if len(real) >= 2: emit(0, real[:2], ONE)
        elif mode == "fake1":
            if not real: continue
            r0 = real[0]
            for j in jcand([r0]):
                x = drawx(j[0]); q = x*j[0]
                if (q <= PTG and not NOCHKQ) or not fid(j[1]): continue
                emit(1, [r0, (q, j[1], j[2], 2, j[0], x)], frates(j[0], j[1]))
            if gen: emit(3, [r0, gen[0]], ONE)
            if npn: emit(4, [r0, npn[0]], ONE)
        else:
            cand = jcand([]); xs = {id(j): drawx(j[0]) for j in cand}
            for a_i in range(len(cand)):
                for b_i in range(a_i+1, len(cand)):
                    ja, jb = cand[a_i], cand[b_i]
                    qa, qb = xs[id(ja)]*ja[0], xs[id(jb)]*jb[0]
                    if qa <= PTG or qb <= PTG or not fid(ja[1]) or not fid(jb[1]): continue
                    emit(2, [(qa, ja[1], ja[2], 2, ja[0], xs[id(ja)]), (qb, jb[1], jb[2], 2, jb[0], xs[id(jb)])], frates(ja[0], ja[1])*frates(jb[0], jb[1]))
            if len(gen) >= 2: emit(3, gen[:2], ONE)
            if len(npn) >= 2: emit(4, npn[:2], ONE)
    out = dict(evt=np.array(rows["evt"], np.int32), kind=np.array(rows["kind"], np.int8), w=np.array(rows["w"]), f=np.array(rows["f"]).reshape(-1, 6), chan=np.array(rows["chan"], np.int8),
               lep=np.array(rows["lep"], np.float32).reshape(-1, 6), ph=np.array(rows["ph"], np.float32).reshape(-1, 2, 6), ptgg=np.array(rows["ptgg"], np.float32), njet30=np.array(rows["njet30"], np.int16), met=np.array(rows["met"], np.float32))
    cf["lepton_category_events"] = cat; cf["rows_by_kind"] = nrow; cf["events_with_row"] = len(ev_rows); cf["sum_w_events_with_row"] = float(w[sorted(ev_rows)].sum()) if ev_rows else 0.0
    np.savez_compressed(outnpz, **out); json.dump(dict(sample=sample, file=slim, seed=seed, mode=mode, cutflow=cf), open(outnpz[:-4]+".json", "w"))
if __name__ == "__main__":
    rf = sys.argv[sys.argv.index("--rates")+1] if "--rates" in sys.argv else None
    run(sys.argv[1], sys.argv[2], sys.argv[3], rf)
