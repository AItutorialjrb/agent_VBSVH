#!/usr/bin/env python3
"""Parton-level (LHE) PROXY upper-bound estimate for double-fake backgrounds (NOT a yield; Phase 02 bound only).
Model (SPEC/ZH fake scenarios, NOT data-driven): per-jet fake prob f(pT)=f0*(pT/50)^-0.5 (x2 if |eta|>1.44), f0=1e-3,
scenario multiplier {0.3,1,3}; fake photon pT = x*pT(jet), x~N(0.85,0.10) trunc [0.5,1] (40 draws per pair, fixed seed);
double fake probability = f1*f2. Two fakes must form m_gg in [120,130], pT/m_gg>0.35/0.25, |eta|<2.5; the two other partons are VBS tags
(pT>25, |eta|<4.7, mjj>500, |deta|>3.0); one e/mu with pT>25,|eta|<2.5 (tau counted x0.35); sum neutrino pT>25. Illustrative cuts, not optimised.
Usage: fake_bounds.py <lhe.gz> <sigma_k_fb (sigma x BR ledger factor)> <label>   -> prints N_exp at L=500 per scenario, MC-effective counts."""
import gzip, sys, itertools, json, math, numpy as np
rng = np.random.default_rng(12345)
def events(path):
    op = gzip.open if path.endswith(".gz") else open
    ev = None
    with op(path, "rt") as f:
        for line in f:
            if line.startswith("<event>"): ev = []; hdr = True; continue
            if line.startswith("</event>"): yield ev; ev = None; continue
            if ev is None: continue
            t = line.split()
            if hdr: hdr = False; continue
            if len(t) >= 13:
                ev.append((int(t[0]), int(t[1]), *[float(x) for x in t[6:11]]))
def kin(px, py, pz, E):
    pt = math.hypot(px, py); p = math.sqrt(px*px + py*py + pz*pz)
    eta = 0.5 * math.log((p + pz + 1e-12) / (p - pz + 1e-12)); return pt, eta
def minv(a, b):
    E = a[3] + b[3]; px = a[0] + b[0]; py = a[1] + b[1]; pz = a[2] + b[2]
    return math.sqrt(max(E*E - px*px - py*py - pz*pz, 0))
def fprob(pt, eta, f0=1e-3):
    return min(0.1, f0 * (pt / 50.0) ** -0.5 * (2 if abs(eta) > 1.44 else 1))
def run(path, sk, label, L=500.0):
    S = [0.3, 1.0, 3.0]; tot = np.zeros(3); n = 0; sw = np.zeros(3); sw2 = np.zeros(3); nsel = 0; nev = 0
    for ev in events(path):
        nev += 1
        partons = [(p[2], p[3], p[4], p[5]) for p in ev if p[1] == 1 and (abs(p[0]) <= 5 or p[0] == 21)]
        lep = [p for p in ev if p[1] == 1 and abs(p[0]) in (11, 13, 15)]
        nu = [p for p in ev if p[1] == 1 and abs(p[0]) in (12, 14, 16)]
        wl = 0.0
        for p in lep:
            pt, eta = kin(*p[2:6])
            if pt > 25 and abs(eta) < 2.5: wl = max(wl, 0.35 if abs(p[0]) == 15 else 1.0)
        met = math.hypot(sum(p[2] for p in nu), sum(p[3] for p in nu))
        if wl == 0 or met < 25 or len(partons) < 4: continue
        w_ev = 0.0
        for (i, j) in itertools.combinations(range(len(partons)), 2):
            a, b = partons[i], partons[j]
            rest = [partons[k] for k in range(len(partons)) if k not in (i, j)]
            ka, kb = kin(*a), kin(*b)
            if abs(ka[1]) > 2.5 or abs(kb[1]) > 2.5: continue
            tags = [(kin(*r), r) for r in rest]
            ok = [(t, r) for t, r in tags if t[0] > 25 and abs(t[1]) < 4.7]
            best = 0.0
            for (t1, r1), (t2, r2) in itertools.combinations(ok, 2):
                if minv(r1, r2) > 500 and abs(t1[1] - t2[1]) > 3.0: best = 1.0
            if best == 0.0: continue
            x = np.clip(rng.normal(0.85, 0.10, (40, 2)), 0.5, 1.0)
            ptA = x[:, 0] * ka[0]; ptB = x[:, 1] * kb[0]
            # photon four-vectors scaled by x
            def sc(p, xx): return (p[0]*xx, p[1]*xx, p[2]*xx, p[3]*xx)
            m = np.array([minv(sc(a, xx[0]), sc(b, xx[1])) for xx in x])
            lead = np.maximum(ptA, ptB); sub = np.minimum(ptA, ptB)
            good = (m > 120) & (m < 130) & (lead / m > 0.35) & (sub / m > 0.25)
            pw = good.mean()
            if pw > 0: w_ev += pw * fprob(*ka) * fprob(*kb)
        if w_ev > 0: nsel += 1
        for s in range(3):
            v = wl * w_ev * S[s] ** 2; sw[s] += v; sw2[s] += v * v
    wgt = sk * L / max(nev, 1)
    return dict(label=label, n_lhe=nev, n_events_with_support=nsel, N_exp_500=[float(wgt * x) for x in sw],
                N_exp_err=[float(wgt * math.sqrt(x)) for x in sw2], scenarios=S,
                ul95_if_no_support=(3.0 / nev * sk * L * 1e-3 * 1e-3 if nsel == 0 else None))
if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], float(sys.argv[2]), sys.argv[3]), indent=1))
