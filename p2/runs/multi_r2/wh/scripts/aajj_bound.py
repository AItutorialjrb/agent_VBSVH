#!/usr/bin/env python3
"""Bound for gamma gamma jj + non-prompt lepton: N = sigma * eps_VBS(m_gg 120-130, VBS jets mjj>500 |deta|>3, from LHE) * L * f_l * eps_MET.
f_l in {3e-5,1e-4,1e-3} (ZH nonprompt scenarios, event-level, NOT data driven), eps_MET=0.1 assumed (fake-lepton events lack real MET). Usage: aajj_bound.py <lhe.gz> <sigma_fb>"""
import sys, math, json
sys.path.insert(0, __file__.rsplit("/", 1)[0]); from fake_bounds import events, kin, minv
path, sig = sys.argv[1], float(sys.argv[2]); n = k = 0
for ev in events(path):
    n += 1
    ph = [(p[2], p[3], p[4], p[5]) for p in ev if p[1] == 1 and p[0] == 22]
    jt = [(p[2], p[3], p[4], p[5]) for p in ev if p[1] == 1 and (abs(p[0]) <= 5 or p[0] == 21)]
    if len(ph) < 2 or len(jt) < 2: continue
    m = minv(ph[0], ph[1]); a, b = kin(*ph[0]), kin(*ph[1])
    if not (120 < m < 130 and max(a[0], b[0]) / m > 0.35 and min(a[0], b[0]) / m > 0.25): continue
    ok = any(minv(x, y) > 500 and abs(kin(*x)[1] - kin(*y)[1]) > 3 and kin(*x)[0] > 25 and kin(*y)[0] > 25 for i, x in enumerate(jt) for y in jt[i+1:])
    k += ok
eps = k / n; out = dict(n_lhe=n, n_pass=k, eps=eps, eps_ul95_if_zero=3.0 / n if k == 0 else None,
  N_500={f: sig * (eps if k else 3.0 / n) * 500 * f * 0.1 for f in (3e-5, 1e-4, 1e-3)})
print(json.dumps(out))
