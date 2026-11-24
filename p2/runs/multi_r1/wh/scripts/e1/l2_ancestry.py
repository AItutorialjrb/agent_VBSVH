#!/usr/bin/env python3
"""E1-L2: ancestry of non-prompt status-1 muons and electrons (pT>10) in full generator records: class of the hadron ancestry (walk M1, priority b > c > tau > light): b hadron, c hadron, tau, light hadron (pi/K/eta/...), other.  Usage: l2_ancestry.py <out.json> <full.root> [...]"""
import sys, json, numpy as np, uproot, awkward as ak
def cls(pid):
    a = abs(pid); d = [int(c) for c in str(a)]
    if a == 15: return "tau"
    if a > 100 and a != 2212 and not (a > 1000 and (a//10) % 10 == 0):
        if a > 1000: top = d[0] if len(d) >= 4 else 0; 
        q = max(d[:-1]) if len(d) > 1 else 0   # heaviest quark digit (hundreds/thousands/..)
        qs = [x for x in d[:-1]]; 
        return "b_hadron" if 5 in qs else ("c_hadron" if 4 in qs else "light_hadron")
    return None
res = {}
for f in sys.argv[2:]:
    T = uproot.open(f)["Delphes"]; a = T.arrays(["Particle.PID", "Particle.Status", "Particle.M1", "Particle.PT"], library="ak")
    for i in range(len(a["Particle.PID"])):
        P = ak.to_numpy(a["Particle.PID"][i]); s = ak.to_numpy(a["Particle.Status"][i]); m1 = ak.to_numpy(a["Particle.M1"][i]); q = ak.to_numpy(a["Particle.PT"][i])
        for k in np.nonzero((s == 1) & ((np.abs(P) == 13) | (np.abs(P) == 11)) & (q > 10))[0]:
            anc = m1[k]; seen = set(); g = 0; first = None
            while anc >= 0 and g < 400:
                c_ = cls(int(P[anc]))
                if c_ is not None:
                    seen.add(c_); first = first or int(P[anc])
                anc = m1[anc]; g += 1
            c = "b_hadron" if "b_hadron" in seen else ("c_hadron" if "c_hadron" in seen else ("tau" if "tau" in seen else ("light_hadron" if "light_hadron" in seen else None)))
            key = ("mu" if abs(P[k]) == 13 else "e") + ":" + (c or "prompt")
            res[key] = res.get(key, 0) + 1
            if c == "light_hadron": res.setdefault("light_pids", {}); res["light_pids"][str(abs(first))] = res["light_pids"].get(str(abs(first)), 0) + 1
json.dump(res, open(sys.argv[1], "w"), indent=1); print(res)
