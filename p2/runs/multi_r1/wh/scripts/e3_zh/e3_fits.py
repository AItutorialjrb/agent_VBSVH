#!/usr/bin/env python3
"""E3 cross-check fits on a COPY of the v14 model (E3_ZH_prompt.md Step 5; human decision 2026-12-24: replacement model).
Frozen code (stat_lib, vh_build, e1/coup_run_v13, e1/vh_coup_v13, and the E2 in-memory patch scripts/e2/e2_fits.py) is imported / exec'd unchanged.
Nothing under combination/, work/stat, work/sel, work/e1, work/e2 or the paper is written; outputs go to work/e3_zh/fits/.
Modes:
  zhws <yields_new.json> <closure_summary.json> : writes work/e3_zh/fits/vh_ws_e3/zh_channel_inputs.json = copy of combination/vh_ws_v4/zh_channel_inputs.json with
        (defs a and b) zaajj_* rows / 1.128369 (frozen off-shell factor removed) and nuisance zh_offshell dropped; resid_<row> = R x (row / 1.128369),
        R = (F-A-B)/A of Step 1 (final cuts), same nuisances as the row + 'e3_resid' (x2 / x0.5, the frozen convention for a 100 % normalisation
        uncertainty, cf. zh_ggzh_norm); e3g_qcd / e3g_ew = G rows (frozen continuum template method, from e3_yields.py), nuisances as the existing
        Z+gg+jj rows (scale_prompt_qcd / scale_prompt_ew with the same envelope, lumi, pheff, lepeff, zh_int_zaa for EW, own zh_norm_ 10 %), own staterror
        'mcstat_e3' (renamed after the build), no zh_offshell (not corrected), no generator-mjj twin (mmjj 0).
  mgg <L> <zh|both> <nominal|e3|e2e3> [--band 1|2|3] : expected Z0 and asymptotic mu95 (def a, common mu) -> work/e3_zh/fits/mgg_<L>_<which>_<model>[_b<band>].json
  lam <L> : Z(lambda_WZ=-1), kZ-sign convention, ZH and VH, models nominal / e3 / e2e3, each with the frozen coupling code and with the lamfix
        (QCD lost-lepton event counted once; reports/lamfix/e2_lamfix.py patch) -> work/e3_zh/fits/lam_<L>.json"""
import sys, os, json, time, shutil, glob, numpy as np
P2 = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2"; WH = os.environ.get("E3FIT_WH", f"{P2}/runs/multi_r1/wh"); WHS = f"{WH}/scripts"
OUT = f"{WH}/work/e3_zh/fits"; VH4 = os.environ.get("E3FIT_VH4", f"{P2}/combination/vh_ws_v4"); VHE3 = f"{OUT}/vh_ws_e3"
os.environ.update(E2FIT_WH=WH, E2FIT_VHWS=VH4, STAT_V14="1", STAT_TABLE="table_v14", STAT_YIELDS="yields_v14", STAT_WH=WH, VH_WS=VH4)   # v14 model env as scripts/e2/e2_fits.py (fix 2026-12-25: mgg mode previously ran without it)
sys.path.insert(0, WHS); os.makedirs(OUT, exist_ok=True)
OFF = 1.128369377995218
mode = sys.argv[1]

def zhws(yf, cf):
    Y = json.load(open(yf)); C = json.load(open(cf)); R = C["final"]["resid_FmAmB_over_A"][0]; Z = json.load(open(f"{VH4}/zh_channel_inputs.json"))
    G = {"e3g_qcd": "G_QCD_Zajj_Zlla", "e3g_ew": "G_EW_Zajj_Zlla"}
    for d in Z["defs"]:
        S = Z["defs"][d]["samples"]; rows = [k for k in S if k.startswith("zaajj_")]; assert len(rows) == 4, rows
        for k in rows:
            v = S[k]; assert "zh_offshell" in v["nuis"]
            v["nominal"] = [x/OFF for x in v["nominal"]]; v["mcstat"] = [x/OFF for x in v["mcstat"]]; v["nuis"].pop("zh_offshell")
            for f in ("yield_window_500", "yield_bins_121_129_500", "mc_window_500"): v[f] = v[f]/OFF
            v["e3_note"] = "E3: frozen off-shell/FSR factor 1.128369 removed (replacement model, human decision 2026-12-24)"
            r = json.loads(json.dumps(v)); r["nominal"] = [x*R for x in v["nominal"]]; r["mcstat"] = [x*R for x in v["mcstat"]]
            for f in ("yield_window_500", "yield_bins_121_129_500", "mc_window_500"): r[f] = v[f]*R
            r["nuis"]["e3_resid"] = dict(norm_up=2.0, norm_down=0.5); r["process"] = "resid(" + v["process"] + ")"; r["e3_note"] = f"E3 residual (F-A-B)/A = {R:.4f} (Step 1, final cuts) x on-shell row; 100 % unc. (x2/x0.5)"
            S["resid_" + k] = r
        for nm, smp in G.items():
            y = Y["rows"][smp]; ref = S["zaajj_qcd" if "QCD" in smp else "zaajj_ew_is2"]
            nu = {kk: vv for kk, vv in ref["nuis"].items() if kk.startswith("scale_") or kk in ("lumi", "pheff", "lepeff", "zh_int_zaa")}
            nu[f"zh_norm_{smp}"] = dict(norm_up=1.1, norm_down=1/1.1)
            S[nm] = dict(role="background", mu="none", process=smp, class_label="Zgg (QCD+EW)", nominal=y["template"], mcstat=y["template_mcstat"], nuis=nu,
                         yield_window_500=y["y"], mc_window_500=y["mcstat"], method=y["method"], raw_win=y["raw_win"], raw_wide=y["raw_wide"], f_win=y["f_win"],
                         e3_note="E3 G row: Z -> l l gamma decay photon + one production photon (frozen continuum template method)")
    Z["version"] = "E1-v14 + E3 (copy; replacement model)"; Z["e3"] = dict(resid_R=R, offshell_removed=OFF, yields=yf, closure=cf)
    os.makedirs(VHE3, exist_ok=True)
    for f in glob.glob(f"{VH4}/*"):
        b = os.path.basename(f)
        if os.path.isfile(f) and b != "zh_channel_inputs.json" and not b.startswith(("VH_workspace", "WH_workspace", "ZH_workspace")): shutil.copy(f, f"{VHE3}/{b}")
    json.dump(Z, open(f"{VHE3}/zh_channel_inputs.json", "w"), indent=0)
    for d in Z["defs"]:
        S = Z["defs"][d]["samples"]; print(d, "b(window) =", round(sum(v["yield_window_500"] for v in S.values() if v["role"] != "signal" and "yield_window_500" in v), 5),
              {k: round(v["yield_window_500"], 5) for k, v in S.items() if k.startswith(("zaajj", "resid", "e3g"))})

def e2ns():
    """frozen E2 in-memory patch (scripts/e2/e2_fits.py up to its mode dispatch), for the 'e2e3' model"""
    src = open(f"{WHS}/e2/e2_fits.py").read(); src = src[:src.index('if mode == "rows":')]; ns = dict(__name__="e2_fits_e3", __file__=f"{WHS}/e2/e2_fits.py")
    av = sys.argv; sys.argv = [av[0], "mgg"]; exec(src, ns); sys.argv = av; return ns

def rename_e3_staterror(model):
    import pyhf
    spec = json.loads(json.dumps(model._spec_for_ws)); n = 0
    for ch in spec["channels"]:
        for smp in ch["samples"]:
            if smp["name"].startswith("zh_e3g_"):
                for m_ in smp["modifiers"]:
                    if m_["type"] == "staterror": m_["name"] = "mcstat_e3"; n += 1
    assert n == 2, n
    new = pyhf.Model(spec, poi_name=model.config.poi_name, validate=False); new._spec_for_ws = spec; b = new.config.suggested_bounds()
    for nm in new.config.par_map:
        if nm in model.config.par_map:
            so, sn = model.config.par_slice(nm), new.config.par_slice(nm)
            for i, j in zip(range(so.start, so.stop), range(sn.start, sn.stop)): b[j] = model._bounds[i]
    new._bounds = b; return new

def build(L, which, model):
    import vh_build as VB
    zf = f"{(VH4 if model in ('nominal', 'nominal14') else VHE3)}/zh_channel_inputs.json"   # nominal14 = nominal rerun after the env fix (new output names)
    if model == "e2e3" and which == "both":
        ns = e2ns(); ns["patch_mgg"](); m = ns["add_e2_mods"](VB.make(L, "a", "common", which, zhfile=zf))
    else: m = VB.make(L, "a", "common", which, zhfile=zf)
    if model not in ("nominal", "nominal14"): m = rename_e3_staterror(m)
    b = list(m._bounds)
    for n_ in m.config.par_map:
        if n_.startswith("mu"): b[m.config.par_slice(n_).start] = (0.0, 100.0)   # as vh_run.py / e2_fits z0mu
    m._bounds = b; return m

def band_mu95(m, band):
    """verbatim logic of stat_lib.mu95_expected for one band index (as scripts/e2/e2_fits.py --band)"""
    import stat_lib as SL
    d = SL.asimov(m, 0.0); scan = np.geomspace(0.3, 100.0, 16); c = np.array([SL._cls_set(m, d, mu)[band] for mu in scan]); lm = np.log(scan)
    if not (c.min() < 0.05 < c.max()): return float(scan[-1]) if c.min() > 0.05 else float(scan[0])
    kk = np.nonzero((c[:-1] >= 0.05) & (c[1:] < 0.05))[0]
    if len(kk) == 0: return float(np.exp(np.interp(0.05, c[::-1], lm[::-1])))
    k0 = int(kk[0]); fine = np.geomspace(scan[k0], scan[k0+1], 9); cf = np.array([SL._cls_set(m, d, mu)[band] for mu in fine]); return float(np.exp(np.interp(0.05, cf[::-1], np.log(fine)[::-1])))

def zh_yields(m):
    out = {}
    for ch in m._spec_for_ws["channels"]:
        if ch["name"] != "ZH": continue
        for smp in ch["samples"]: out[smp["name"]] = float(np.sum(smp["data"]))
    return out

if mode == "zhws":
    zhws(sys.argv[2], sys.argv[3])
elif mode == "mgg":
    import stat_lib as SL
    L, which, model = float(sys.argv[2]), sys.argv[3], sys.argv[4]; band = int(sys.argv[sys.argv.index("--band")+1]) if "--band" in sys.argv else None
    t0 = time.time(); m = build(L, which, model); res = dict(lumi=L, which=which, model=model, definition="a", mode="common", npar=len(m.config.suggested_init()), zh_sample_totals=zh_yields(m))
    if band is None or band == 2: res["Z0"] = SL.z0_asimov(m)[0]
    if band is None: res["mu95"] = SL.mu95_expected(m)
    else: res["band"] = band; res["mu95_band"] = band_mu95(m, band)
    res["sec"] = time.time()-t0; print({k: v for k, v in res.items() if k != "zh_sample_totals"}, flush=True)
    json.dump(res, open(f"{OUT}/mgg_{int(L)}_{which}_{model}" + (f"_b{band}" if band else "") + ".json", "w"), indent=1, default=float)
elif mode == "lam":
    L = float(sys.argv[2]); A = open(f"{WHS}/e1/coup_run_v13.py").read().split("res = dict(no_br=")[0]
    V = open(f"{WHS}/e1/vh_coup_v13.py").read(); V = V[V.index("exec(_src)")+len("exec(_src)"):V.index("KZ = -1.0 if KZNEG")]
    K0 = 'elif key == "efqcd_ll":'; assert A.count(K0) == 1
    FIX = A.replace(K0, 'elif key == "ll": m &= t["ncls1"] == 0\n        elif key == "eg": m &= t["ncls1"] >= 1\n        ' + K0)   # reports/lamfix/e2_lamfix.py, verbatim
    e2 = json.load(open(f"{WH}/work/e2/fits/lam_{int(L)}.json")); T = np.array(e2["e2_template_total"]); TE = np.array(e2["e2_template_err"])   # frozen E2 mT template (E2_fits.md)
    os.environ.update(STAT_V14="1", STAT_TABLE="table_v14", STAT_YIELDS="yields_v14", STAT_WH=WH)
    res = dict(lumi=L, convention="kZ-sign primary (kZ=-1, kW=-lambda)", e2_template=T.tolist())
    for code, src in (("frozen", A), ("lamfix", FIX)):
        for model in ("nominal", "e3", "e2e3"):
            os.environ["VH_WS"] = VH4 if model == "nominal" else VHE3
            sys.argv = [sys.argv[0], "--kz-neg"] + ([] if L == 500.0 else ["--lumi", str(L)])
            ns = dict(__name__="coup_e3", __file__=f"{WHS}/e1/coup_run_v13.py"); exec(src, ns); exec(V, ns); assert ns["KZNEG"] and ns["LUM"] == L
            KZ = -1.0; VHFit = ns["VHFit"]; chW, chZ = ns["chW"], ns["chZ"]
            class VHFitE2(VHFit):   # = scripts/e2/e2_fits.py lam VHFitE2 (template variant)
                def __init__(s, chans, use, e2, e2err):
                    super().__init__(chans, use); s.e2 = e2; s.e2err = e2err; s.ip = s.cl.index(("WH", "prompt_irreducible")); s.sp = [c for c in s.ch if c["name"] == "WH"][0]["sigma"]["prompt_irreducible"]
                def nbase(s): return len(s.cl)+2+sum(s.nb)
                def npar(s): return s.nbase()+2+len(s.e2)
                def mu(s, th, kW, kZ):
                    out = super().mu(th[:s.nbase()], kW, kZ); n0 = s.nbase(); tn, tf = th[n0], th[n0+1]; g = th[n0+2:n0+2+len(s.e2)]
                    add = s.e2*(1+s.sp*th[s.ip])*(1+0.05*tn)*(1+0.10*max(tf, 0.0)) + s.e2err*g
                    return np.concatenate([out[:len(s.e2)]+add, out[len(s.e2):]])
            def zl(f):
                data = f.mu(np.zeros(f.npar()), 1.0, 1.0); base = f.prof(data, 1.0, 1.0); return float(np.sqrt(max(f.prof(data, -1.0*KZ, KZ)-base, 0.0)))
            r = dict(zh_bkg=float(chZ["bkgc"]["zh_bkg"].sum()), zh_sigma=float(chZ["sigma"]["zh_bkg"]), wh_bkg=float(sum(chW["bkgc"].values()).sum()))
            r["ZH"] = zl(VHFit([chW, chZ], ("ZH",)))
            r["VH"] = zl(VHFitE2([chW, chZ], ("WH", "ZH"), T, TE)) if model == "e2e3" else zl(VHFit([chW, chZ], ("WH", "ZH")))
            if model == "nominal": r["WH"] = zl(VHFit([chW, chZ], ("WH",)))
            res[f"{code}_{model}"] = r; print(code, model, r, flush=True)
    json.dump(res, open(f"{OUT}/lam_{int(L)}.json", "w"), indent=1, default=float)
