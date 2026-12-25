#!/usr/bin/env python3
"""E3 Step 1: generator-level (LHE, status-1) cross section after two cut sets.
  orig : the cuts of the frozen 1.128 (scripts/theory/lhe_theory.py kind 'zaa0', copied verbatim): first two leptons 66<mll<116;
         two leading photons, pT2>25, pT1/mgg>1/3, pT2/mgg>1/4, 105<mgg<145, mllgg>100 (no lepton pT/eta/dR cut beyond the generator).
  final: frozen ZH final photon/lepton/m_ll/m_llgg/m_gg cuts (ntuple.py objects + final.json optimum, no jets):
         e pT>15 |eta|<2.5, mu pT>15 |eta|<2.4; photons pT>25, |eta|<2.5 outside 1.4442-1.566, dR(gamma, each lepton)>0.4;
         pT1/mgg>1/3, pT2/mgg>0.25; |mll-mZ|<25; mllgg>100; 120.841<mgg<129.109; plus dR(l,l)>0.4 (the F/B generator drll, so
         that all samples share it).
sigma(cut) = sigma_MG5 x sum_w(pass)/sum_w(all) (unweighted LO events; same as lhe_theory's sum_w/n_events up to the constant XWGTUP).
Usage: python3 -P closure_lhe.py <out.json> <label>=<lhe.gz>[,<lhe2.gz>] ..."""
import sys, gzip, json, numpy as np
MZ = 91.1876; WIN = (120.84146689706931, 129.10863520770278)
def p4(t): return np.array([float(t[9]), float(t[6]), float(t[7]), float(t[8])])
def m(*ps): s = sum(ps); return np.sqrt(max(s[0]**2 - s[1]**2 - s[2]**2 - s[3]**2, 0))
def pt(p): return np.hypot(p[1], p[2])
def eta(p): return np.arcsinh(p[3]/max(pt(p), 1e-9))
def phi(p): return np.arctan2(p[2], p[1])
def dr(a, b): d = abs(phi(a) - phi(b)); d = min(d, 2*np.pi - d); return np.hypot(eta(a) - eta(b), d)
def orig(parts):   # lhe_theory.py region(), kind == 'zaa0'
    l = [p for i, p in parts if abs(i) in (11, 13)]
    if len(l) < 2 or not (66 < m(l[0], l[1]) < 116): return False
    a = sorted([p for i, p in parts if i == 22], key=lambda p: -pt(p))
    if len(a) < 2: return False
    mg = m(a[0], a[1])
    return pt(a[1]) > 25 and pt(a[0])/mg > 1/3 and pt(a[1])/mg > 1/4 and 105 < mg < 145 and m(l[0], l[1], a[0], a[1]) > 100
def final(parts):
    l = [(i, p) for i, p in parts if abs(i) in (11, 13)]
    if len(l) != 2 or l[0][0] != -l[1][0]: return False
    for i, p in l:
        if pt(p) <= 15 or abs(eta(p)) >= (2.5 if abs(i) == 11 else 2.4): return False
    L = [p for i, p in l]
    if dr(L[0], L[1]) <= 0.4 or abs(m(*L) - MZ) >= 25: return False
    a = sorted([p for i, p in parts if i == 22], key=lambda p: -pt(p))
    if len(a) < 2: return False
    for g in a[:2]:
        ae = abs(eta(g))
        if pt(g) <= 25 or ae >= 2.5 or 1.4442 < ae < 1.566 or min(dr(g, x) for x in L) <= 0.4: return False
    mg = m(a[0], a[1])
    return pt(a[0])/mg > 1/3 and pt(a[1])/mg > 0.25 and WIN[0] < mg < WIN[1] and m(L[0], L[1], a[0], a[1]) > 100
def run(files):
    S = dict(all=[0, 0.0, 0.0], orig=[0, 0.0, 0.0], final=[0, 0.0, 0.0]); xs = []
    for f in files:
        ev = None; hdr = None; init = 0
        for line in gzip.open(f, "rt"):
            if line.startswith("<init>"): init = 1; continue
            if init:
                t = line.split()
                if line.startswith("</init>"): init = 0
                elif init == 1: init = 2
                elif len(t) >= 3 and not line.lstrip().startswith("<"): xs.append((float(t[0]), float(t[1])))
                continue
            if line.startswith("<event"): ev = []; hdr = None; continue
            if ev is None: continue
            if line.startswith("</event") or line.lstrip().startswith("<"):
                if line.startswith("</event"):
                    for k, ok in (("all", True), ("orig", orig(ev)), ("final", final(ev))):
                        if ok: S[k][0] += 1; S[k][1] += hdr; S[k][2] += hdr*hdr
                    ev = None
                continue
            t = line.split()
            if hdr is None: hdr = float(t[2]); continue
            if len(t) == 13 and int(t[1]) == 1: ev.append((int(t[0]), p4(t)))
    sig = sum(x for x, e in xs)/len(files)*1e3; sige = np.sqrt(sum(e*e for x, e in xs))/len(files)*1e3   # fb (mean over files)
    out = dict(files=files, sigma_gen_fb=sig, sigma_gen_err_fb=sige, n_all=S["all"][0])
    for k in ("orig", "final"):
        n, w, w2 = S[k]; f = w/S["all"][1]; ef = np.sqrt(f*(1 - f)/S["all"][0])   # binomial (unweighted events)
        out[k] = dict(n=n, eff=f, eff_err=ef, sigma_fb=sig*f, sigma_err_fb=sig*f*np.hypot(ef/max(f, 1e-30), sige/sig))
    return out
if __name__ == "__main__":
    R = {}
    for a in sys.argv[2:]:
        lab, fl = a.split("=", 1); R[lab] = run(fl.split(",")); r = R[lab]
        print(lab, f"sigma_gen {r['sigma_gen_fb']:.5g} fb N {r['n_all']}", *(f"{k}: n={r[k]['n']} sigma={r[k]['sigma_fb']:.5g}+-{r[k]['sigma_err_fb']:.2g}" for k in ("orig", "final")), flush=True)
    json.dump(R, open(sys.argv[1], "w"), indent=1)
