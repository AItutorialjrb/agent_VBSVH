#!/usr/bin/env python3
"""E1 MODEL BLOCK step 1: work/sel/table_v12.npz (+meta) -> work/sel/table_v13.npz (+meta), columns w (nominal), wlo, whi (E1-D14/D15/D16 low/high variants), whf.
 fake_photon_1 rows: w x K c_b(pT(gg)) ; fake_photon_2 rows: w x K c_b(pT(gg))^2   (refit_v3.json, W group, table B, bins 0/40/80/180/inf)  [E1-D14 nominal]
   wlo = w x (c_b (1-u_b))^p (K = 1) ; whi = w x K(1+dK)(c_flat(1+u_flat))^p (the single largest variant, wh_rows_v3b.json: hi_flat in PRE/VBS/PEAK)  [E1-D15]
 nonprompt_lepton light misID rows (kind 5 of Q_aajjj, H_VBFH_jj, H_ggF_jj): w_misid x (f_e+f_mu)/FNOM = (2e-5+4.6e-7)/4e-5 (E1-L2; the factorised HF part of 05a is REMOVED, whf = 0), wlo = 0.3 x, whi = 3 x (D36 envelope)
 NEW heavy-flavour rows (E1-L1): kind-5 rows of Q_aabbj, Q_aaccj in the VBS block region with weight = wev x p_jet(e)+p_jet(mu) (lep_rate in the same sample, per jet-pT bin) x kappa (closure factor 7.1): nominal; wlo = uncorrected; whi = kappa (1+2 sigma_kappa)
 All other rows unchanged (wlo = whi = w)."""
import sys, os, json, re, glob, numpy as np
sys.path.insert(0, "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/scripts"); import bgmodel as B
from bgmodel import *
W = WH; t = dict(np.load(f"{W}/work/sel/table_v12.npz")); meta = json.load(open(f"{W}/work/sel/table_v12_meta.json")); CID = meta["classes"]
R3 = json.load(open(f"{W}/work/e1/p2/refit_v3.json")); G = R3["B"]["groups"]["W"]; K = G["K"]; DK = G["K_rel_unc"]; cb = np.array(G["c_bin"]); ub = np.array(G["c_bin_rel_total"]); cf = G["c_flat"]; uf = G["flat_rel_total"]
EDG = np.array(list(G["bin_edges"][:-1]) + [1e9]); ib = np.clip(np.digitize(t["ptgg"], EDG)-1, 0, len(cb)-1)
n = len(t["w"]); wlo = t["w"].copy(); whi = t["w"].copy(); w = t["w"].copy(); whf = np.zeros(n)
for cls, p in (("fake_photon_1", 1), ("fake_photon_2", 2)):
    m = t["cls"] == CID[cls]
    w[m] = t["w"][m]*K*cb[ib[m]]**p; wlo[m] = t["w"][m]*(cb[ib[m]]*(1-ub[ib[m]]))**p; whi[m] = t["w"][m]*K*(1+DK)*(cf*(1+uf))**p
FNOM = 4e-5; FL = (2e-5+4.6e-7)/FNOM; m = t["cls"] == CID["nonprompt_lepton"]
wm = t["w"][m]-t["whf"][m]; w[m] = wm*FL; wlo[m] = 0.3*wm*FL; whi[m] = 3*wm*FL; whf[m] = 0.0
# new heavy-flavour rows
F1 = json.load(open(f"{W}/work/e1/L/l1_fact.json")); PR = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/e1"; SK1 = f"{W}/work/e1/L/skim"; PTE = np.array([25, 35, 50, 75, 100, 150, 1000])
obs = sum(F1[s]["closure_superset"][f]["observed"] for s in ("Q_aabbj", "Q_aaccj") for f in ("e", "mu")); prd = sum(F1[s]["closure_superset"][f]["pred"] for s in ("Q_aabbj", "Q_aaccj") for f in ("e", "mu")); nobs = sum(F1[s]["closure_superset"][f]["n_observed_rows"] for s in ("Q_aabbj", "Q_aaccj") for f in ("e", "mu"))
KAP = obs/prd; SKAP = 1/np.sqrt(nobs); src = open(f"{W}/scripts/sel_tables.py").read(); body = src[src.index("        lep, ph, j, met = D"):src.index("        if (c in (\"signal\", \"tau_feeddown\")")]
import textwrap; body = textwrap.dedent(body)
cols = {}; meta2 = dict(meta); meta2["samples"] = list(meta["samples"])
def add(k, v): cols.setdefault(k, []).append(v)
LH = {}; c = "nonprompt_lepton"
for s in ("Q_aabbj", "Q_aaccj"):
    parts = []; ng = 0
    for jf in sorted(glob.glob(f"{SK1}/{s}/*.json")):
        seed = re.search(r"_s(\d+)\.json", jf).group(1); ng += json.load(open(f"{PR}/{s}/{s}_s{seed}.json"))["n_lhe"]; parts.append(np.load(jf[:-5]+".npz"))
    D = {k: np.concatenate([p[k] for p in parts]) for k in parts[0].files}; nn = len(D["w"]); D["norm"] = np.full(nn, 1e3/ng); D["cfac"] = np.ones((nn, 3)); D["dirname"] = np.full(nn, s)
    Rg, d = regions(D); m = Rg["VBS"] & (D["kind"] == 5); kind = D["kind"]
    ipb = np.clip(np.digitize(D["lep"][:, 0]/0.85, PTE)-1, 0, 5); pj = np.array(F1[s]["rates"]["e"]["per_bin_rate"])[ipb]+np.array(F1[s]["rates"]["mu"]["per_bin_rate"])[ipb]
    wbase = D["w"].astype(float)*D["norm"]*LUMI*pj; w_ = wbase*KAP; whf_ = w_.copy(); sid = len(meta2["samples"]); meta2["samples"].append(s)
    ww, whf0 = w_, whf_
    env = dict(D=D, m=m, w=ww, whf=whf0, s=s, c=c, d=d, sid=sid, meta=meta2, CID=CID, add=add, kind=kind, np=np, KMODE=False, TAUC=set(), RTAU=0.0, LUMI=LUMI)
    exec(compile(body, "sel_body", "exec"), env)
    nm = int(m.sum()); wlo = np.concatenate([wlo, wbase[m]]); whi = np.concatenate([whi, wbase[m]*KAP*(1+2*SKAP)]); w = np.concatenate([w, w_[m]]); whf = np.concatenate([whf, whf0[m]])
    print(s, "rows", nm, "sum w nominal", float(w_[m].sum()), flush=True)
new = {k: np.concatenate(v) for k, v in cols.items() if not k.startswith("lhe_")}
out = {k: np.concatenate([t[k], new[k].astype(t[k].dtype)]) for k in t}
assert len(out["w"]) == len(w); out["w"] = w; out["wlo"] = wlo; out["whi"] = whi; out["whf"] = whf
np.savez_compressed(f"{W}/work/sel/table_v13.npz", **out); meta2["e1"] = dict(K=K, dK=DK, kappa_closure=KAP, sigma_kappa=SKAP, FL=FL); json.dump(meta2, open(f"{W}/work/sel/table_v13_meta.json", "w"), indent=1)
import shutil; shutil.copy(f"{W}/work/sel/lhe_rows_v12.npz", f"{W}/work/sel/lhe_rows_v13.npz")
for cls in ("fake_photon_1", "fake_photon_2", "nonprompt_lepton"):
    mm = out["cls"] == CID[cls]; print(cls, "VBS-region sum w: v12 %.4g -> v13 nominal %.4g (low %.4g, high %.4g)" % (t["w"][t["cls"] == CID[cls]].sum(), out["w"][mm].sum(), out["wlo"][mm].sum(), out["whi"][mm].sum()))
