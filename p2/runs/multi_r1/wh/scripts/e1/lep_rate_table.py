#!/usr/bin/env python3
"""E1-L: aggregate lep_rate JSONs (work/e1/L/lr/<sample>/*.json) into per-jet non-prompt-lepton rate tables with exact central Clopper-Pearson 68.27 % errors.
Classes W (F_Wjjjj) and TT (T_ttjj_1l); per flavour [e,mu], lepton-pT threshold [15,25], |eta| [barrel,endcap], jet-pT bin; pooled over |eta| and jet pT as well (single rate) because counts are small.  Usage: lep_rate_table.py <out.json>"""
import sys, json, glob, numpy as np
from scipy.stats import beta, norm
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/L/lr"; a = 2*(1-norm.cdf(1.0))
def cp(k, n): return (float(beta.ppf(a/2, k, n-k+1)) if k > 0 else 0.0, float(beta.ppf(1-a/2, k+1, n-k)) if n else 1.0)
out = {}
for cls, s in (("W", "F_Wjjjj"), ("TT", "T_ttjj_1l")):
    den = np.zeros((2, 6)); num = np.zeros((2, 2, 2, 6)); xh = np.zeros((2, 2, 6, 10)); nf = 0; nev = 0
    for f in glob.glob(f"{W}/{s}/*.json"):
        d = json.load(open(f)); den += np.array(d["den"]); num += np.array(d["num"]); xh += np.array(d["xh"]); nf += 1; nev += d["n_events"]
    o = dict(files=nf, events=nev, jets=float(den.sum()), pt_edges=[25, 35, 50, 75, 100, 150, 1000], den=den.tolist(), num=num.tolist(), xh=xh.tolist(), pooled={})
    for fl, fn in ((0, "e"), (1, "mu")):
        for it, th in enumerate((15, 25)):
            k = float(num[fl, it].sum()); n = float(den.sum()); lo, hi = cp(k, n); o["pooled"][f"{fn}_pt{th}"] = dict(k=k, n=n, rate=k/n if n else 0, lo=lo, hi=hi)
            for ip in range(6):
                kk = float(num[fl, it, :, ip].sum()); nn = float(den[:, ip].sum()); l_, h_ = cp(kk, nn); o["pooled"][f"{fn}_pt{th}_jetpt{ip}"] = dict(k=kk, n=nn, rate=kk/nn if nn else 0, lo=l_, hi=h_)
    out[cls] = o; print(cls, nf, "files", int(nev), "events", int(den.sum()), "jets", {k: (int(v["k"]), "%.2e" % v["rate"]) for k, v in o["pooled"].items() if "jetpt" not in k})
json.dump(out, open(sys.argv[1], "w"), indent=1)
