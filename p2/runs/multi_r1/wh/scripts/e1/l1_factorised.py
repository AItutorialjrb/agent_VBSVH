#!/usr/bin/env python3
"""E1-L1: loose-to-SR factorisation with closure for heavy-flavour non-prompt leptons in the enriched samples (Q_aabbj, Q_aaccj).  Usage: l1_factorised.py <out.json>
Rate: per-jet probability (lep_rate.py in the same sample, all events, GenJet pT>25, isolated non-prompt reco lepton pT>25 within dR<0.4), per flavour [e,mu], pooled over |eta|, per jet-pT bin (bins with < 3 counts use the pooled rate).
Application: kind-5 rows of the 05a skim (events with no reco lepton pT>10; every jet pT>25 |eta|<2.4 may be the lepton; lepton pT = x pT_jet, x~N(0.85, 0.1)): weight = w x L x 1e3/N_LHE x p_f(pT_lepton/0.85); regions PRE/VBS/PEAK of bgmodel.regions (lepton iso<0.15).
CLOSURE at the skim superset (all rows, no region cuts): predicted rows vs DIRECT kind-0 rows (isolated, iso<0.15) of the same sample.  N_eff of the class = k (rate counts) and the weighted kind-5 rows."""
import sys, json, glob, re, numpy as np
sys.path.insert(0, "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/scripts"); import bgmodel as B
from scipy.stats import beta
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/L"; PR = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/e1"; out = {}
PTE = np.array([25, 35, 50, 75, 100, 150, 1000])
for s in ("Q_aabbj", "Q_aaccj"):
    den = np.zeros((2, 6)); num = np.zeros((2, 2, 2, 6)); nev = 0
    for f in glob.glob(f"{W}/lr_e1/{s}/*.json"):
        d = json.load(open(f)); den += np.array(d["den"]); num += np.array(d["num"]); nev += d["n_events"]
    rate = {}; info = {}
    for fl, fn in ((0, "e"), (1, "mu")):
        K = float(num[fl, 1].sum()); N = float(den.sum()); r = []
        for ip in range(6):
            k = float(num[fl, 1, :, ip].sum()); n = float(den[:, ip].sum()); r.append(k/n if k >= 3 else K/N)
        rate[fn] = np.array(r); lo = float(beta.ppf(0.1587, K, N-K+1)) if K > 0 else 0.0; hi = float(beta.ppf(0.8413, K+1, N-K))
        info[fn] = dict(k=K, n=N, rate=K/N, lo=lo, hi=hi, per_bin_k=[float(num[fl, 1, :, ip].sum()) for ip in range(6)], per_bin_n=[float(den[:, ip].sum()) for ip in range(6)], per_bin_rate=r)
    parts = []; ng = 0
    for jf in sorted(glob.glob(f"{W}/skim/{s}/*.json")):
        seed = re.search(r"_s(\d+)\.json", jf).group(1); ng += json.load(open(f"{PR}/{s}/{s}_s{seed}.json"))["n_lhe"]; parts.append(np.load(jf[:-5]+".npz"))
    D = {k: np.concatenate([p[k] for p in parts]) for k in parts[0].files}; wev = D["w"].astype(float)*B.LUMI*1e3/ng
    R, _ = B.regions(D, iso=True); k5 = D["kind"] == 5; k0 = D["kind"] == 0
    ip = np.clip(np.digitize(D["lep"][:, 0]/0.85, PTE)-1, 0, 5); res = dict(n_lhe=ng, rates=info, regions={}, n_events_rate=nev)
    for rn in ("PRE", "VBS", "PEAK"):
        res["regions"][rn] = {}
        for fn in ("e", "mu"):
            wt = wev*rate[fn][ip]; m = R[rn] & k5; x = wt[m]
            fl_k = info[fn]["k"]; rel_rate = (info[fn]["hi"]-info[fn]["lo"])/2/max(info[fn]["rate"], 1e-30)
            Y = float(x.sum()); st = float(np.sqrt((x**2).sum())); res["regions"][rn][fn] = dict(Y=Y, mc_stat=st, rate_stat=Y*rel_rate, nraw_rows=int(m.sum()), neff_rows=float((wev[m].sum())**2/max((wev[m]**2).sum(), 1e-300)), rate_counts=fl_k, ok_neff10=bool(fl_k >= 10 and m.sum() >= 10))
    # closure at the superset: direct isolated rows vs predicted
    dirm = k0 & (D["lep"][:, 4] < 0.15) & (D["lep"][:, 0] > 25); cl = {}
    for fn, pid in (("e", 11), ("mu", 13)):
        fm = np.abs(D["lep"][:, 3]).astype(int) == pid
        pred = float((wev*rate[fn][ip])[k5].sum()); obs = float(wev[dirm & fm].sum()); nobs = int((dirm & fm).sum())
        cl[fn] = dict(pred=pred, observed=obs, n_observed_rows=nobs, ratio_obs_over_pred=obs/pred if pred > 0 else None, ratio_stat=(obs/pred/np.sqrt(max(nobs, 1))) if pred > 0 else None)
    res["closure_superset"] = cl; out[s] = res
    print(s, {rn: {fn: (round(v["Y"], 5), v["nraw_rows"], v["rate_counts"]) for fn, v in res["regions"][rn].items()} for rn in res["regions"]}, "closure", {k: (round(v["pred"], 4), v["n_observed_rows"], round(v["observed"], 4)) for k, v in cl.items()})
json.dump(out, open(sys.argv[1], "w"), indent=1)
