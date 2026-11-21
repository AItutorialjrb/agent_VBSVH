#!/usr/bin/env python3
"""E1-P2 final: combine calib_{A,B,Z}.json (cms_calib.py per rate table) and the merging-scale (qCut 15/25) variation into c with uncertainties. Usage: cms_final.py <p2dir> <out.json>
Pairing (E1-D9): c_T = N_CMS / Y_T(rate table T) is applied only to yields built with table T: A = 13 TeV W+2j (this study), B = 05a 13.6 TeV W+4j (WH model), Z = ZH-erratum Z gamma+jets table (ZH model).
c uncertainty components: (1) MC stat (+ rate-table stat, fully correlated up/dn) + CMS stat + CMS syst per channel, combined over the channels with the PDG scale factor (cms_calib 'combined', fake-factor nominal);
 (2) extrapolation to the VBS region: (a) channel spread = max_ch |c_ch/c-1|, (b) kinematic spread = rms over the 4 pT(gg) bins of (c_bin/c-1) weighted with the CMS yield, (c') pairing spread A vs B (largest bin deviation of c_B,bin/c_A,bin from the inclusive ratio, all bins: conservative), (c) merging-scale variation = max over qCut 15/25 of |Y_q/Y_19-1| (per-LHE-event yields of the same selection, W and Z samples pooled by CMS yield share) with its stat. Total = quadrature of (1) and (2).
The direct-count (artefact-included) c is a VARIANT only (the CMS estimate is data-driven and has no Delphes artefacts)."""
import sys, json, glob, os, numpy as np
P, out = sys.argv[1:3]; R = {}
CH = ["enugg", "munugg", "eegg", "mumugg"]
for T in "ABZ":
    d = json.load(open(f"{P}/calib_{T}.json")); cm = d["combined"]["ff_nom"]; ch = d["channels"]
    c = cm["c"]; e1 = cm["err_scaled"]
    cb = []; w = []
    for k in CH:
        s = ch[k]["shape"]; cc = [x for x in s["c_bin"] if x is not None]; cb.append(np.array([x if x is not None else np.nan for x in s["c_bin"]])/ch[k]["ff_nom"]["c"]["c"] - 1.0); w.append(np.array(s["cms"]))
    # kinematic spread: yield-weighted rms of c_bin/c_channel - 1 (shape only: channel normalisation removed)
    num = sum(np.nansum(wi*bi**2) for wi, bi in zip(w, cb)); den = sum(np.nansum(wi[~np.isnan(bi)]) for wi, bi in zip(w, cb)); kin = float(np.sqrt(num/den))
    R[T] = dict(c=c, c_err_stat_syst=e1, rel_stat_syst=e1/c, chi2=cm["chi2"], ndof=cm["ndof"], scale=cm["scale"], channel_spread=cm["spread_max_rel"], kin_spread=kin,
                c_W=d["combined"]["ff_nom"].get("c_W"), c_Z=d["combined"]["ff_nom"].get("c_Z"), per_channel={k: ch[k]["ff_nom"].get("c") for k in CH}, e1d1={k: ch[k]["e1d1"] for k in CH},
                variant_direct_genuine=d["combined"].get("dir_gen"), variant_direct_incl_artefacts=d["combined"].get("dir_all"), yields={k: dict(ff=ch[k]["ff_nom"], up=ch[k]["ff_up"]["y"], dn=ch[k]["ff_dn"]["y"], dir_gen=ch[k]["dir_gen"], dir_all=ch[k]["dir_all"], cms=ch[k]["cms"], shape=ch[k]["shape"]) for k in CH})
# pairing spread (E1-D9): c_T is paired with its rate table; in the CMS region the two pairings agree by construction (bin-integrated). In the pT(gg) bins they differ by r_bin = c_B,bin/c_A,bin relative to the inclusive c_B/c_A; the largest relative deviation (all bins, and bins carrying >= 5 % of the CMS yield) measures how different the VBS fake yields of the two pairings can be (VBS jets are harder than the CMS inclusive region).
pair = {}
for ch in CH:
    sa = np.array(R["A"]["yields"][ch]["shape"]["c_bin"], float); sb = np.array(R["B"]["yields"][ch]["shape"]["c_bin"], float); cm = np.array(R["A"]["yields"][ch]["shape"]["cms_frac"])
    ri = R["B"]["per_channel"][ch]["c"]/R["A"]["per_channel"][ch]["c"]; rb = sb/sa/ri-1.0
    pair[ch] = dict(r_bin_rel=rb.tolist(), max_all=float(np.nanmax(np.abs(rb))), max_ge5pct=float(np.nanmax(np.abs(rb[cm >= 0.05]))))
R["pairing_spread"] = dict(per_channel=pair, max_all=max(v["max_all"] for v in pair.values()), max_ge5pct=max(v["max_ge5pct"] for v in pair.values()))
# merging scale: per-LHE-event yields (sum w f / N_gen) of the nominal production and the qCut variants, table B
def per_event(skimdir, metadir, sample):
    sy = sy2 = ng = 0.0
    for jf in sorted(glob.glob(f"{skimdir}/{sample}/*.json")):
        seed = jf.split("_s")[-1][:-5]; ng += json.load(open(f"{metadir}/{sample}/{sample}_s{seed}.json"))["n_lhe"]
        z = np.load(jf[:-5] + ".npz"); m = z["kind"] == 1
        if m.any(): wf = z["w"][m]*z["f"][m][:, 0]; sy += wf.sum(); sy2 += (wf**2).sum()
    return sy/ng, np.sqrt(sy2)/ng
qv = {}
for base in ("Wa13", "Zlla13"):
    for T in ("B",):
        y0, e0 = per_event(f"{P}/skim_{T}", "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/e1", base)
        for q in ("15", "25"):
            y, e = per_event(f"{P}/skim_q/{T}", f"/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/e1/test", f"{base}q{q}")
            qv[f"{base}_q{q}"] = dict(ratio=y/y0, stat=float(np.hypot(e/y, e0/y0))*y/y0, y_nom=y0, y_var=y)
dq = max(abs(v["ratio"]-1.0)+v["stat"] for v in qv.values())    # conservative: |deviation| + 1 sigma stat
for T in "ABZ":
    r = R[T]; r["merging_scale_unc"] = dq; r["extrap_unc"] = float(np.sqrt(r["channel_spread"]**2 + r["kin_spread"]**2 + dq**2 + R["pairing_spread"]["max_all"]**2)); r["rel_total"] = float(np.hypot(r["rel_stat_syst"], r["extrap_unc"])); r["c_unc_total"] = r["c"]*r["rel_total"]
R["merging_scale"] = qv
json.dump(R, open(out, "w"), indent=1)
for T in "ABZ": r = R[T]; print(T, "c=%.3f +- %.3f (stat+syst %.1f%%, extrap %.1f%% [chan %.1f, kin %.1f, qCut %.1f]) total %.1f%%" % (r["c"], r["c_unc_total"], 100*r["rel_stat_syst"], 100*r["extrap_unc"], 100*r["channel_spread"], 100*r["kin_spread"], 100*dq, 100*r["rel_total"]))
print(qv)
