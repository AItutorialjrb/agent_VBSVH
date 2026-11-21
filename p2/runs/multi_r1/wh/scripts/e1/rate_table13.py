#!/usr/bin/env python3
"""E1-P2: aggregate per-job rate JSONs (scripts/rate_genuine.py output; 05a definition) into a W-class rate table for the 13 TeV samples, same format as work/bgmodel/rate_table.json (read by cms_skim.py).
Usage: rate_table13.py <out.json> <dir_or_glob> [...]   (every *_rate.json found; in-job files from Wjj13rate and offline files from slim Wjj13/Zjj13 may be mixed -> pass distinct dirs; duplicates by file name are an error)
Variants per [barrel,endcap] x jet-pT bin: nom = genuine in-jet photons (R>=0.5), up/dn = +- Clopper-Pearson 68 % half-width, all = genuine + artefact, r03/r07 veto cuts 0.3/0.7.
Also writes even/odd job-seed closure (chi2/ndof) into the json ('closure') and the total counts."""
import sys, json, glob, os, re, numpy as np
from scipy.stats import beta
PT = [25, 35, 50, 75, 100, 150, 1000]; XB = np.linspace(0, 1.5, 16)
def cp(k, n): return (float(beta.ppf(0.16, k, n-k+1)) if k > 0 else 0.0, float(beta.ppf(0.84, k+1, n-k)) if n else 1.0)
files = []
for a in sys.argv[2:]: files += sorted(glob.glob(a + "/*_rate.json")) if os.path.isdir(a) else sorted(glob.glob(a))
names = [os.path.basename(f) for f in files]; assert len(set(names)) == len(names), "duplicate rate file names"
R = []
for f in files:
    d = json.load(open(f)); d["seed"] = int(re.search(r"_s(\d+)_rate\.json", f).group(1)) if "_rate.json" in f else int(re.search(r"_s(\d+)", f).group(1)); R.append(d)
def tot(L, key, k=None): return sum((np.array(d[key]) if k is None else np.array(d[key])[k] for d in L), np.zeros((6, 15)) if key == "xh" else np.zeros((2, 6)))
def table(L):
    den = tot(L, "den"); g = [tot(L, "num_gen", k) for k in range(3)]; a = tot(L, "num_art"); xh = tot(L, "xh"); out = {}
    rate = lambda num: np.where(den > 0, num/np.maximum(den, 1), 0.0); nom = rate(g[1])
    err = np.array([[0.5*(cp(g[1][i, j], den[i, j])[1]-cp(g[1][i, j], den[i, j])[0]) if den[i, j] > 0 else 0 for j in range(6)] for i in range(2)])
    out.update(nom_W=nom.tolist(), up_W=(nom+err).tolist(), dn_W=np.maximum(nom-err, 0).tolist(), all_W=rate(g[1]+a).tolist(), r03_W=rate(g[0]).tolist(), r07_W=rate(g[2]).tolist(),
               den_W=den.tolist(), num_gen_W=g[1].tolist(), num_art_W=a.tolist(), x_hist_W=xh.tolist()); return out, den, g
out = {"pt_edges": PT, "x_edges": XB.tolist(), "eta_bins": [[0, 1.5], [1.5, 2.5]], "n_files": {"W": len(R)}, "n_events": int(sum(d["n_events"] for d in R))}
t, den, g = table(R); out.update(t)
# TT-class keys required by cms_skim (not used: RATECLS maps every sample to W)
for k in list(t): out[k.replace("_W", "_TT")] = t[k]
clo = {}
for a_, b_ in ((0, 1), (1, 0)):
    A, _, _ = table([d for d in R if d["seed"] % 2 == a_]); B = [d for d in R if d["seed"] % 2 == b_]
    dB = tot(B, "den"); obs = tot(B, "num_gen", 1); pred = np.array(A["nom_W"])*dB; sig = np.sqrt(np.maximum(pred, 1e-9)+(dB*0.5*(np.array(A["up_W"])-np.array(A["dn_W"])))**2)
    z = np.where(dB > 0, (obs-pred)/sig, 0); clo[f"measure_{'even' if a_ == 0 else 'odd'}"] = dict(chi2=float((z**2).sum()), ndof=int((dB > 0).sum()))
out["closure"] = clo; json.dump(out, open(sys.argv[1], "w"), indent=1)
print("files", len(R), "events", out["n_events"], "genuine total", int(g[1].sum()), "jets", int(den.sum())); print("barrel rate %", np.round(np.array(out["nom_W"])[0]*100, 5)); print("endcap rate %", np.round(np.array(out["nom_W"])[1]*100, 5)); print(clo)
