#!/usr/bin/env python3
"""Parton-level (LHE) kinematic audit for Phase 01 (validation only, labelled LHE-level; never a yield).
Usage: python3 -P lhe_kin.py <events.lhe.gz> [<more>...]  -> JSON on stdout
For each file: fractions (unweighted events; MG5 unweighted LHE => equal |w|) of
  m_jj in [60,110] GeV (V->jj resonance region, Higgsstrahlung-like), m_jj>500 & |deta|>2.5 (VBF-like), and for
  events with an external b: fraction with m(W,b) within 15 GeV of m_t (resonant top) ; initial-state class fractions.
"""
import sys, gzip, json, math

def m(p):
    return math.sqrt(max(p[3] ** 2 - p[0] ** 2 - p[1] ** 2 - p[2] ** 2, 0.0))
def add(a, b): return [a[i] + b[i] for i in range(4)]
def eta(p):
    pt = math.hypot(p[0], p[1]); return math.asinh(p[2] / pt) if pt > 0 else 0.0

res = {}
for fn in sys.argv[1:]:
    n = nres = nvbf = nb = nbtop = nneg = 0; ini = {}
    ev = None
    with gzip.open(fn, "rt") as f:
        for line in f:
            if line.startswith("<event"):
                ev = []; head = True; continue
            if line.startswith("</event"):
                n += 1
                if wgt < 0: nneg += 1
                parts = [(pid, st, p) for pid, st, p in ev]
                fin = [x for x in parts if x[1] == 1]
                jets = [x for x in fin if abs(x[0]) <= 5 or x[0] == 21]
                W = [x for x in parts if abs(x[0]) == 24]
                inc = tuple(sorted(("g" if x[0] == 21 else ("b" if abs(x[0]) == 5 else ("qbar" if x[0] < 0 else "q"))) for x in parts if x[1] == -1))
                ini[inc] = ini.get(inc, 0) + 1
                if len(jets) >= 2:
                    pj = add(jets[0][2], jets[1][2]); mjj = m(pj); de = abs(eta(jets[0][2]) - eta(jets[1][2]))
                    if 60 < mjj < 110: nres += 1
                    if mjj > 500 and de > 2.5: nvbf += 1
                bs = [x for x in fin if abs(x[0]) == 5]
                if bs:
                    nb += 1
                    if W:
                        wp = W[-1][2]
                        if any(abs(m(add(wp, b[2])) - 173.0) < 15 for b in bs): nbtop += 1
                ev = None; continue
            if ev is not None:
                tok = line.split()
                if head:
                    wgt = float(tok[2]); head = False; continue
                if len(tok) >= 10 and not line.startswith("<") and not line.startswith("#"):
                    try:
                        pid, st = int(tok[0]), int(tok[1]); p = [float(tok[6]), float(tok[7]), float(tok[8]), float(tok[9])]
                        ev.append((pid, st, p))
                    except ValueError:
                        pass
    res[fn.split("/")[-2]] = dict(n=n, n_negative_weight=nneg, frac_mjj_60_110=nres / n, frac_vbf_mjj500_deta2p5=nvbf / n,
                                  frac_with_external_b=nb / n, frac_b_events_with_mWb_near_mt=(nbtop / nb if nb else None),
                                  initial_state_frac={"-".join(k): round(v / n, 4) for k, v in sorted(ini.items(), key=lambda kv: -kv[1])[:6]})
print(json.dumps(res, indent=1))
