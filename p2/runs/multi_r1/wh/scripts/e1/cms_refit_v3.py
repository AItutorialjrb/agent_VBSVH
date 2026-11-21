#!/usr/bin/env python3
"""E1-D12 per-photon refit, VERSION 3 (E1-D14: N_CMS = K (c_r Y1 + c_r^2 Y2), K = prompt-closure factor of the group; refit.json / refit_v2.json are kept).  Usage: cms_refit_v2.py <p2dir> <out.json> <jet_pt_syst.json>
Inputs: calib2_{A,B,Z}.json (cms_calib.py on skim2_* = cms_skim_v2.py, rates_v2 = exact Clopper-Pearson).
GROUP LEVEL = POOLED SOLVE: for each group (W = enu+munu, Z = ee+mumu, ALL) N_g = sum_ch N_CMS, Y1_g = sum Y1, Y2_g = sum Y2 and c solves N_g = c Y1_g + c^2 Y2_g (flat), c_y = N_g/(Y1_g+Y2_g), binned: the same per pT(gg) bin
 with pooled bin contents.  The Z group is merged to 3 bins (0-40, 40-80, 80+ GeV): the last CMS bin holds ~1 event and must not drive anything.  The W group keeps 4 bins (0-40, 40-80, 80-180, 180+).
Uncertainties by toys (20000): CMS stat independent per channel/bin, CMS syst relative of the channel with ONE common nuisance, MC stat of Y1/Y2 independent per channel/bin, rate stat common (bin-by-bin relative error of cms_calib rate_stat_quad;
 Y2 relative rate error = 2x).  Extrapolation (relative, quadrature): channel spread max|c_ch/c_group - 1| (flat per-channel c), merging scale (qCut 15/25, from c_final.json: unchanged inputs), pairing spread (A vs B, pooled bins vs the inclusive ratio),
 GenJet->reco jet pT mismatch (jet_pt_syst.json, F10).  The pT dependence is carried by the binned nominal and by high = max(binned, flat, yield-level)."""
import sys, json, numpy as np
P, out, JS = sys.argv[1:4]; SIGC = json.load(open(f"{P}/../p2diag/sig_closure.json"))["closure"]; rng = np.random.default_rng(20261122); NT = 20000
CH = ["enugg", "munugg", "eegg", "mumugg"]; GR = {"W": ["enugg", "munugg"], "Z": ["eegg", "mumugg"]}
ONE = ("Wa13", "Zlla13", "tta1l13", "tta2l13"); TWO = ("Wjj13", "Zjj13")
HEP = {"enugg": "Figure_2_upper_left", "munugg": "Figure_2_upper_right", "eegg": "Figure_2_bottom_left", "mumugg": "Figure_2_bottom_right"}
CF = json.load(open(f"{P}/c_final.json")); F10 = json.load(open(JS))["rel_syst"]
def solve(N, Y1, Y2):
    N = np.maximum(np.asarray(N, float), 0.0); Y1 = np.asarray(Y1, float); Y2 = np.asarray(Y2, float)
    return np.where(Y2 > 0, (-Y1 + np.sqrt(Y1**2 + 4*Y2*N))/(2*np.maximum(Y2, 1e-30)), N/np.maximum(Y1, 1e-30))
def merge_last(a):   # [.., 4] -> [.., 3] (bins 3 and 4 merged)
    a = np.asarray(a); return np.concatenate([a[..., :2], (a[..., 2] + a[..., 3])[..., None]], axis=-1)
# K per group (prompt closure, sig_closure.json) and its relative uncertainty: e/mu spread (+) K_W-K_Z difference (+) CMS signal stat+syst (+) MC stat
def Kgrp(chs):
    cms = sum(SIGC[c]["cms"] for c in chs); ours = sum(SIGC[c]["ours"] for c in chs); K = cms/ours
    em = [SIGC[c]["cms"]/SIGC[c]["ours"] for c in chs]; d_em = abs(em[0]-em[1])/(em[0]+em[1])
    cs = np.hypot(sum(SIGC[c]["cms_stat"]**2 for c in chs)**0.5, sum(SIGC[c]["cms_syst"] for c in chs))/cms; mc = np.sqrt(sum(SIGC[c]["mc"]**2 for c in chs))/ours
    return K, d_em, cs, mc
KG = {}
for g, chs in (("W", ["enugg", "munugg"]), ("Z", ["eegg", "mumugg"])): KG[g] = Kgrp(chs)
d_wz = abs(KG["W"][0]-KG["Z"][0])/(KG["W"][0]+KG["Z"][0])
KUNC = {g: dict(K=v[0], d_em=v[1], d_WZ=float(d_wz), d_cms=float(v[2]), d_mc=float(v[3]), rel=float(np.sqrt(v[1]**2+d_wz**2+v[2]**2+v[3]**2))) for g, v in KG.items()}
R = {"K": KUNC}
for T in "ABZ":
    d = json.load(open(f"{P}/calib2_{T}.json")); R[T] = {"channels": {}, "groups": {}}; TOY = {}
    for ch in CH:
        hv = json.load(open(f"/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/hepdata/{HEP[ch]}.json")); hb = np.array([float(v["y"][-1]["value"]) for v in hv["values"]]); hs = np.array([float(v["y"][-1]["errors"][0]["symerror"]) for v in hv["values"]])
        cm = d["channels"][ch]["cms"]; Ncms = cm["N"]; rsyst = cm["syst"]/cm["N"]; rstat = cm["stat"]/cm["N"]; S = d["samples"]
        g = lambda keys, f: sum(np.array(S[s]["channels"][ch]["ff_nom"][f], float) for s in keys)
        Y1 = g(ONE, "y"); Y2 = g(TWO, "y"); h1 = g(ONE, "h"); h2 = g(TWO, "h"); m1 = np.sqrt(sum(np.array(S[s]["channels"][ch]["ff_nom"]["h2"]) for s in ONE)); m2 = np.sqrt(sum(np.array(S[s]["channels"][ch]["ff_nom"]["h2"]) for s in TWO))
        rr = d["channels"][ch]["e1d1"]["rate_stat_rel"]; mcrel = d["channels"][ch]["ff_nom"]["mc"]/max(Y1+Y2, 1e-9)
        TOY[ch] = dict(Ncms=Ncms, rsyst=rsyst, rstat=rstat, Y1=Y1, Y2=Y2, h1=h1, h2=h2, m1=m1, m2=m2, rr=rr, mcrel=mcrel, hb=hb, hs=hs)
        R[T]["channels"][ch] = dict(N_cms=Ncms, Y1=float(Y1), Y2=float(Y2), c_flat=float(solve(Ncms/KUNC["W" if ch in ("enugg", "munugg") else "Z"]["K"], Y1, Y2)), c_y=float(Ncms/KUNC["W" if ch in ("enugg", "munugg") else "Z"]["K"]/(Y1+Y2)), share_two_fake_in_CMS=float(solve(Ncms/KUNC["W" if ch in ("enugg", "munugg") else "Z"]["K"], Y1, Y2)**2*Y2/(Ncms/KUNC["W" if ch in ("enugg", "munugg") else "Z"]["K"])))
    zs = rng.standard_normal(NT); zr = rng.standard_normal(NT)     # common CMS-syst and rate nuisances
    T_ = {}
    for ch in CH:
        t = TOY[ch]; z = rng.standard_normal((NT, 5)); zb = rng.standard_normal((NT, 4)); zm1 = rng.standard_normal((NT, 4)); zm2 = rng.standard_normal((NT, 4)); zmc = rng.standard_normal(NT)
        N = t["Ncms"]*(1 + t["rstat"]*z[:, 0] + t["rsyst"]*zs); Y1 = t["Y1"]*(1 + t["rr"]*zr + t["mcrel"]*zmc); Y2 = t["Y2"]*(1 + 2*t["rr"]*zr)
        hb = np.maximum(t["hb"][None, :]*(1 + (t["hs"]/t["hb"])[None, :]*zb + t["rsyst"]*zs[:, None]), 0); h1 = t["h1"][None, :]*(1 + t["rr"]*zr[:, None]) + t["m1"][None, :]*zm1; h2 = t["h2"][None, :]*(1 + 2*t["rr"]*zr[:, None]) + t["m2"][None, :]*zm2
        T_[ch] = dict(N=N, Y1=Y1, Y2=Y2, hb=hb, h1=np.maximum(h1, 1e-12), h2=np.maximum(h2, 0.0))
    for gname, chs in GR.items():
        Kg = KUNC[gname]["K"]; zK = np.exp(KUNC[gname]["rel"]*rng.standard_normal(NT))
        nom = lambda k: sum(np.array(TOY[c][k]) for c in chs); Ng = sum(TOY[c]["Ncms"] for c in chs); Y1g = sum(TOY[c]["Y1"] for c in chs); Y2g = sum(TOY[c]["Y2"] for c in chs)
        hbn, h1n, h2n = nom("hb")/Kg, nom("h1"), nom("h2"); Ng = Ng/Kg; zt = lambda k: sum(T_[c][k] for c in chs)
        hbt, h1t, h2t = zt("hb")/(Kg*zK[:, None]), zt("h1"), zt("h2")
        if gname == "Z": hbn, h1n, h2n, hbt, h1t, h2t = merge_last(hbn), merge_last(h1n), merge_last(h2n), merge_last(hbt), merge_last(h1t), merge_last(h2t)
        cflat = float(solve(Ng, Y1g, Y2g)); cy = float(Ng/(Y1g+Y2g)); cbin = solve(hbn, h1n, h2n)
        cf_t = solve(zt("N")/(Kg*zK), zt("Y1"), zt("Y2")); cy_t = zt("N")/(Kg*zK)/(zt("Y1")+zt("Y2")); cb_t = solve(hbt, h1t, h2t)
        cvs = np.array([R[T]["channels"][c]["c_flat"] for c in chs])/Kg**0.0; spread = float(np.max(np.abs(cvs/cflat-1)))
        R[T]["groups"][gname] = dict(K=Kg, K_rel_unc=KUNC[gname]["rel"], channels=chs, N=float(Ng), Y1=float(Y1g), Y2=float(Y2g), c_flat=cflat, c_flat_sig=float(cf_t.std()), c_y=cy, c_y_sig=float(cy_t.std()), c_bin=cbin.tolist(), c_bin_sig=cb_t.std(0).tolist(), n_bins=int(len(cbin)),
                                     bin_edges=[0, 40, 80, 180, 300] if gname != "Z" else [0, 40, 80, 300], N_bins=hbn.tolist(), Y1_bins=h1n.tolist(), Y2_bins=h2n.tolist(), channel_spread=spread,
                                     pooled_vs_mean_check=dict(inverse_variance_mean_of_channels=float(np.average(cvs, weights=1/np.array([np.std(solve(T_[c]["N"], T_[c]["Y1"], T_[c]["Y2"])) for c in chs])**2))))
for gname in GR:
    ra = np.array(R["A"]["groups"][gname]["c_bin"]); rb = np.array(R["B"]["groups"][gname]["c_bin"]); incl = R["B"]["groups"][gname]["c_flat"]/R["A"]["groups"][gname]["c_flat"]
    pr = float(np.max(np.abs(rb/ra/incl-1))); [R[T]["groups"][gname].__setitem__("pairing_rel", pr) for T in "ABZ"]
for T in "ABZ":
    for gname in GR:
        gp = R[T]["groups"][gname]; dq = CF[T]["merging_scale_unc"]; ext = float(np.sqrt(gp["channel_spread"]**2 + dq**2 + gp["pairing_rel"]**2 + F10**2))
        gp.update(extrap_rel=ext, merging_scale_rel=dq, jet_pt_mismatch_rel=F10)
        cb = np.array(gp["c_bin"]); sb = np.array(gp["c_bin_sig"]); gp["c_bin_rel_total"] = np.hypot(sb/cb, ext).tolist(); gp["flat_rel_total"] = float(np.hypot(gp["c_flat_sig"]/gp["c_flat"], ext)); gp["y_rel_total"] = float(np.hypot(gp["c_y_sig"]/gp["c_y"], ext))
json.dump(R, open(out, "w"), indent=1)
for T in "ABZ":
    for g in ("W", "Z"):
        q = R[T]["groups"][g]; print(T, g, "c_flat %.1f+-%.1f c_y %.1f+-%.1f bins" % (q["c_flat"], q["c_flat_sig"], q["c_y"], q["c_y_sig"]), np.round(q["c_bin"], 1).tolist(), "sig", np.round(q["c_bin_sig"], 1).tolist(), "ext %.2f (chan %.2f pair %.2f F10 %.3f)" % (q["extrap_rel"], q["channel_spread"], q["pairing_rel"], F10))
