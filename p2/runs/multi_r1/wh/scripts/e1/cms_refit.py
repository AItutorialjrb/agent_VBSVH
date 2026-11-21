#!/usr/bin/env python3
"""E1-D12 per-photon refit.  Usage: cms_refit.py <p2dir> <out.json>
Per CMS channel and rate table T (A 13 TeV W+2j, B 05a W+4j, Z ZH-erratum): N_CMS = c*Y1 + c^2*Y2 (Y1 = one-fake yield: Wa13+Zlla13+tta1l13+tta2l13; Y2 = two-fake yield: Wjj13+Zjj13; FF nominal, 137 fb-1),
 solved per channel (flat c), per pT(gg) bin of CMS Figure 2 (HEPData ins1865855; edges 0/40/80/180/300+ GeV; c_b), and the yield-level alternative c_y = N_CMS/(Y1+Y2).
Uncertainties by toys (20000): CMS stat (independent per channel and bin) and CMS syst (relative syst of the channel, ONE common nuisance across channels and bins: conservative), MC stat of Y1,Y2 (per bin from h2), rate stat of the table
 (bin-by-bin uncorrelated, relative error from cms_calib 'rate_stat_quad'; Y2 relative error taken as 2x that of Y1: stated approximation).  Group combination (W = enu+munu, Z = ee+mumu, ALL): inverse-variance weights from the toy std of each channel, scale factor sqrt(chi2/ndof) if > 1.
Extrapolation systematics (relative, added in quadrature): channel spread max|c_ch/c-1| inside the group, merging-scale (qCut 15/25) variation, pairing spread (A vs B), and for the binned c the toy bin uncertainty; the pT dependence is carried by the nominal being binned and 'high' = max(binned, flat, yield-level)."""
import sys, json, numpy as np
P, out = sys.argv[1:3]; rng = np.random.default_rng(20261121); NT = 20000
CH = ["enugg", "munugg", "eegg", "mumugg"]; GR = {"W": ["enugg", "munugg"], "Z": ["eegg", "mumugg"], "ALL": CH}
ONE = ("Wa13", "Zlla13", "tta1l13", "tta2l13"); TWO = ("Wjj13", "Zjj13")
HEP = {"enugg": "Figure_2_upper_left", "munugg": "Figure_2_upper_right", "eegg": "Figure_2_bottom_left", "mumugg": "Figure_2_bottom_right"}
CF = json.load(open(f"{P}/c_final.json"))
def solve(N, Y1, Y2):
    Y1 = np.asarray(Y1, float); Y2 = np.asarray(Y2, float)
    return np.where(Y2 > 0, (-Y1 + np.sqrt(Y1**2 + 4*Y2*N))/(2*np.maximum(Y2, 1e-30)), N/np.maximum(Y1, 1e-30))
R = {}
for T in "ABZ":
    d = json.load(open(f"{P}/calib_{T}.json")); R[T] = {"channels": {}}
    for ch in CH:
        hv = json.load(open(f"/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/hepdata/{HEP[ch]}.json")); hb = np.array([float(v["y"][-1]["value"]) for v in hv["values"]]); hs = np.array([float(v["y"][-1]["errors"][0]["symerror"]) for v in hv["values"]])
        cm = d["channels"][ch]["cms"]; Ncms = cm["N"]; rsyst = cm["syst"]/cm["N"]; rstat = cm["stat"]/cm["N"]
        S = d["samples"]; g = lambda keys, f: sum(np.array(S[s]["channels"][ch]["ff_nom"][f], float) for s in keys)
        Y1 = g(ONE, "y"); Y2 = g(TWO, "y"); h1 = g(ONE, "h"); h2 = g(TWO, "h"); m1 = np.sqrt(sum(np.array(S[s]["channels"][ch]["ff_nom"]["h2"]) for s in ONE)); m2 = np.sqrt(sum(np.array(S[s]["channels"][ch]["ff_nom"]["h2"]) for s in TWO))
        rr = d["channels"][ch]["e1d1"]["rate_stat_rel"]
        # nominal
        c_flat = float(solve(Ncms, Y1, Y2)); c_y = Ncms/(Y1+Y2); c_bin = solve(hb, h1, h2)
        # toys
        zs = rng.standard_normal(NT); zst = rng.standard_normal((NT, 1)); zr = rng.standard_normal(NT)      # zs, zr common (syst, rate) ; zst independent
        zm1 = rng.standard_normal((NT, 4)); zm2 = rng.standard_normal((NT, 4)); zmt = rng.standard_normal(NT)
        Nt = Ncms*(1 + rstat*zst[:, 0] + rsyst*zs); Y1t = Y1*(1 + rr*zr + (d["channels"][ch]["ff_nom"]["mc"]/max(Y1+Y2, 1e-9))*zmt); Y2t = Y2*(1 + 2*rr*zr)
        cf_t = solve(Nt, Y1t, Y2t); cy_t = Nt/(Y1t+Y2t)
        hbt = hb[None, :]*(1 + (hs/hb)[None, :]*rng.standard_normal((NT, 4)) + rsyst*zs[:, None]); h1t = h1[None, :]*(1 + rr*zr[:, None]) + m1[None, :]*zm1; h2t = h2[None, :]*(1 + 2*rr*zr[:, None]) + m2[None, :]*zm2
        cb_t = solve(np.maximum(hbt, 0.0), np.maximum(h1t, 1e-12), np.maximum(h2t, 0.0))
        R[T]["channels"][ch] = dict(N_cms=Ncms, Y1=float(Y1), Y2=float(Y2), Y2_over_Y1=float(Y2/Y1), c_flat=c_flat, c_flat_sig=float(cf_t.std()), c_y=float(c_y), c_y_sig=float(cy_t.std()),
                                    c_bin=c_bin.tolist(), c_bin_sig=cb_t.std(0).tolist(), n_cms_bins=hb.tolist(), Y1_bins=h1.tolist(), Y2_bins=h2.tolist(), share_two_fake_in_CMS=float(c_flat**2*Y2/Ncms),
                                    toy=dict(cf=cf_t[:2000].tolist(), cy=cy_t[:2000].tolist(), cb=cb_t[:2000].tolist()), toy_syst=zs[:2000].tolist())
    # group combination (weights from nominal sigmas; common syst handled in the toys of the combination)
    R[T]["groups"] = {}
    for gname, chs in GR.items():
        def comb(key, sig, bins=False):
            cv = np.array([R[T]["channels"][c][key] for c in chs]); sg = np.array([R[T]["channels"][c][sig] for c in chs]); w = 1/sg**2
            cm = (cv*w).sum(0)/w.sum(0)
            toys = np.array([R[T]["channels"][c]["toy"]["cb" if bins else ("cf" if key == "c_flat" else "cy")] for c in chs])            # [ch, toy] or [ch, toy, bin]
            wt = w[:, None] if not bins else w[:, None, :]
            ct = (toys*wt).sum(0)/w.sum(0) if not bins else (toys*wt).sum(0)/w.sum(0)
            chi2 = (((cv-cm)/sg)**2).sum(0); nd = len(chs)-1; scale = np.sqrt(np.maximum(chi2/nd, 1.0))
            return cm, ct.std(0)*scale, chi2, scale
        cF, sF, chi, sc = comb("c_flat", "c_flat_sig"); cY, sY, _, _ = comb("c_y", "c_y_sig"); cB, sB, chib, scb = comb("c_bin", "c_bin_sig", True)
        cvs = np.array([R[T]["channels"][c]["c_flat"] for c in chs]); spread = float(np.max(np.abs(cvs/cF-1)))
        R[T]["groups"][gname] = dict(channels=chs, c_flat=float(cF), c_flat_sig=float(sF), chi2_flat=float(chi), scale_flat=float(sc), c_y=float(cY), c_y_sig=float(sY), c_bin=cB.tolist(), c_bin_sig=sB.tolist(), scale_bin=scb.tolist(), channel_spread=spread)
for T in "ABZ":
    for gname in GR:
        gp = R[T]["groups"][gname]
        bad = ~np.isfinite(np.array(gp["c_bin"]))
        for b_ in range(4):
            if bad[b_]: gp["c_bin"][b_] = gp["c_bin"][b_-1]; gp["c_bin_sig"][b_] = gp["c_bin_sig"][b_-1]; gp.setdefault("c_bin_fallback", []).append(b_)
        dq = CF[T]["merging_scale_unc"]; pr = CF["pairing_spread"]["max_all"]
        ext = float(np.sqrt(gp["channel_spread"]**2 + dq**2 + pr**2)); gp.update(extrap_rel=ext, merging_scale_rel=dq, pairing_rel=pr)
        # per-bin total relative uncertainty and the three variants (nominal, low = -1 sigma, high = +1 sigma)
        cb = np.array(gp["c_bin"]); sb = np.array(gp["c_bin_sig"]); ub = np.hypot(sb/cb, ext); gp["c_bin_rel_total"] = ub.tolist()
        gp["flat_rel_total"] = float(np.hypot(gp["c_flat_sig"]/gp["c_flat"], ext)); gp["y_rel_total"] = float(np.hypot(gp["c_y_sig"]/gp["c_y"], ext))
for T in "ABZ":
    for c in CH: R[T]["channels"][c].pop("toy"); R[T]["channels"][c].pop("toy_syst")
json.dump(R, open(out, "w"), indent=1)
for T in "ABZ":
    for gname in ("W", "Z", "ALL"):
        g = R[T]["groups"][gname]; print(T, gname, "c_flat %.1f+-%.1f  c_y %.1f+-%.1f  c_bin" % (g["c_flat"], g["c_flat_sig"], g["c_y"], g["c_y_sig"]), np.round(g["c_bin"], 1).tolist(), "extrap %.2f" % g["extrap_rel"])
    print(T, {c: (round(R[T]["channels"][c]["Y2_over_Y1"], 4), round(R[T]["channels"][c]["share_two_fake_in_CMS"], 3), round(R[T]["channels"][c]["c_flat"], 1), round(R[T]["channels"][c]["c_y"], 1)) for c in CH})
