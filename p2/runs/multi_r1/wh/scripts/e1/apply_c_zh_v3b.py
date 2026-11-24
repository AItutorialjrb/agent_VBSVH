#!/usr/bin/env python3
"""E1-D14 (v3, refit_v3.json): ZH one-fake rows with K_Z x c_r(pT(gg)) replacing kappa; low = c_r(1-u) with K=1; high = max(E1-D12 literal, K(1+dK) variants +1 sigma): ZH fake-photon rows (frozen ZH F_QCD_Zajj + F_EW_Zajj; ONE-fake only: the frozen ZH production has no Z+jets sample, a two-fake ZH row stays unestimated) with the per-photon c of the Z group (CMS Z channels, ZH-erratum rate table Z, refit.json) replacing kappa = 0.956.
Method (proxy, stated): the ZH erratum nominal (zh_check/out/ff2_nominal.json: F_QCD 0.0072 + F_EW 0.0009 events at 500 fb-1 at kappa 0.956, incl. generator-mjj factor and the L1 shape fit) is rescaled by the weighted mean of c(pT(gg))/0.956 over the fake-factor rows (ff_expand, rate table Z) that pass the ZH optimum selection (zwin 25, mllgg>100, g pT>25 with pT/mgg ratios, mjj>500, |deta|>3.5, 105<mgg<165 wide region).
Variants: nominal c binned; low c_b(1-u_b); high = max{binned+u, flat c(1+u), yield-level c_y(1+u)}.  Usage: apply_c_zh.py <refit.json> <out.json>"""
import sys, json, glob, numpy as np
ZC = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/combination/zh_check"
exec(open(f"{ZC}/zh_ffmod_lib.py").read())
refit = json.load(open(sys.argv[1])); G = refit["Z"]["groups"]["Z"]; out = sys.argv[2]; KK = G["K"]; DK = G["K_rel_unc"]; LIT = json.load(open("/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/p2/zh_rows_v2.json"))["totals_events_500fb"]
cb = np.array(G["c_bin"]); ub = np.array(G["c_bin_rel_total"]); cf = G["c_flat"]; uf = G["flat_rel_total"]; cy = G["c_y"]; uy = G["y_rel_total"]; EDG = np.array(list(G['bin_edges'][:-1]) + [1e9]); NB = len(G['c_bin']); K0 = 0.956
RT = json.load(open("/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/p2/rates_v2/rate_Z.json")); RATE = np.array(RT["nom_W"]).T       # [pT, eta]
PX = np.array(RT["x_hist_W"]).sum(0); PX = PX/PX.sum()
cfg = dict(zwin=25.0, mllgg=100.0, gpt=25.0, ratio=[1/3, 0.25], mjj=500.0, deta=3.5); MZ = 91.1876; WIDE = (105., 165.)
def load_ffm(sample):
    A = {}; off = 0
    for f in sorted(glob.glob(f"{ZC}/out/{sample}__c[0-9][0-9][0-9]_ffm.npz")):
        d = np.load(f)
        for k in d.files:
            if k != "nev_total": A.setdefault(k, []).append(d[k] + (off if k == "evt" else 0))
        off += 10**8
    return {k: np.concatenate(v) for k, v in A.items()}
nom = json.load(open(f"{ZC}/out/ff2_nominal.json")); res = {"group": "Z", "table": "Z", "kappa_old": K0, "c_bin": cb.tolist(), "u_bin": ub.tolist(), "c_flat": cf, "c_y": cy, "samples": {}}
base = {"F_QCD_llajj_vbs": 0.0072, "F_EW_llajj_vbs": 0.0009}   # ZH_erratum.md: kappa=0.956 nominal at 500 fb-1 (QCD, EW)
tot = {k: 0.0 for k in ("nom", "low", "hi_bin", "hi_flat", "hi_y", "old")}
for s, b0 in base.items():
    d = ff_expand(load_ffm(s), rate=RATE, px=PX, kappa=1.0)
    m = (d["mgg"] > WIDE[0]) & (d["mgg"] < WIDE[1]) & (np.abs(d["mll"]-MZ) < cfg["zwin"]) & (d["mllgg"] > cfg["mllgg"]) & (d["g1pt"] > cfg["gpt"]) & (d["g2pt"] > cfg["gpt"]) & (d["g1pt"]/d["mgg"] > cfg["ratio"][0]) & (d["g2pt"]/d["mgg"] > cfg["ratio"][1]) & (d["mjj"] > cfg["mjj"]) & (d["detajj"] > cfg["deta"]) & (d["nj"] >= 2)
    w = d["wr"][m]; ib = np.clip(np.digitize(d["ptgg"][m], EDG)-1, 0, NB-1); sw = w.sum()
    fac = lambda c_: float((w*c_).sum()/(sw*K0)) if sw > 0 else float("nan")
    F = dict(nom=fac(KK*cb[ib]), low=fac(cb[ib]*(1-ub[ib])), hi_bin=fac(KK*(1+DK)*cb[ib]*(1+ub[ib])), hi_flat=fac(KK*(1+DK)*cf*(1+uf)), hi_y=fac(KK*(1+DK)*cy*(1+uy)))
    res["samples"][s] = dict(n_rows=int(m.sum()), n_events=int(len(np.unique(d["evt"][m]))), sum_w=float(sw), base_kappa0956=b0, factor_vs_kappa=F, mean_ptgg=float(np.average(d["ptgg"][m], weights=w)) if sw > 0 else None, bin_share=[float(w[ib == k].sum()/sw) if sw > 0 else None for k in range(NB)])
    tot["old"] += b0
    for k in F: tot[k] += b0*F[k]
cand = {"hi_bin": tot["hi_bin"], "hi_flat": tot["hi_flat"], "hi_y": tot["hi_y"], "lit_hi_bin": LIT["hi_bin"], "lit_hi_flat": LIT["hi_flat"], "lit_hi_y": LIT["hi_y"]}; tot["high_variant"] = max(cand, key=cand.get); tot["high"] = cand[tot["high_variant"]]; tot["high_variants"] = cand; res["totals_events_500fb"] = tot   # E1-D15 single variant
# direct-count variant of the frozen ZH row: 0.0590 events at 500 fb-1 (ZH_erratum: frozen direct count with artefacts)
res["direct_count_frozen_500fb"] = 0.0590
json.dump(res, open(out, "w"), indent=1)
print({k: v for k, v in tot.items() if not isinstance(v, dict)})
