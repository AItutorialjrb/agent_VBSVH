#!/usr/bin/env python3
"""E2 cross-check fits (E2_fit_prompt.md). The frozen v14 model code (stat_lib / vh_build / coup_run_v13 / vh_coup_v13) is IMPORTED or exec'd unchanged; the E2 rows are
added IN MEMORY to a copy of the model. Nothing under work/stat, work/sel, combination/vh_ws_v4 or the paper is written. Outputs go to work/e2/fits/.
Environment (as job_model14.sh): STAT_V14=1 STAT_TABLE=table_v14 STAT_YIELDS=yields_v14 STAT_WH=<wh> VH_WS=p2/combination/vh_ws_v4 (set below).
Modes:
  rows                 : E2 table rows (same sel_tables row body as table_v14, class prompt_irreducible, k = 0.960076, N_gen = sum n_lhe) -> work/e2/fits/e2_rows.npz
  mgg <L> <wh|both>    : expected Z0 and asymptotic mu95 (def a, common mu) nominal and with E2 -> work/e2/fits/mgg_<L>_<which>.json
  lam <L>              : Z(lambda_WZ=-1), kZ-sign convention, WH / ZH / VH, nominal and with E2 -> work/e2/fits/lam_<L>.json
E2 model (prompt):
  m_gg: groups e2_qcd (D_QCD_Wajj_Wlva), e2_ew (D_EW_Wajj_Wlva); generic build() modifiers (lumi, pheff x2, lepeff, tau_r, mcstat) + scale_prompt_qcd / scale_prompt_ew with the B_QCD / B_EW
        envelope (same parameter, i.e. correlated), ps_qcd (e2_qcd, as prompt_qcd), e2_norm 5 % (decay-chain closure), e2_ptfeed +10 % one-sided; own staterror 'mcstat_e2'; frozen smoothing applies.
  lambda: E2 mT(Wgg) template = final cuts without the m_gg window, normalised to the in-window yield; enters the WH channel with the prompt_irreducible class nuisance (correlated),
        x (1 + 0.05 th_n)(1 + 0.10 max(th_f, 0)), own per-bin Barlow-Beeston gamma (error = template x (rel. stat of the in-window yield (+) rel. stat of the no-window bin))."""
import sys, os, json, glob, textwrap, time, numpy as np
P2 = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2"; WH = os.environ.get("E2FIT_WH", f"{P2}/runs/multi_r1/wh"); WHS = f"{WH}/scripts"; OUT = f"{WH}/work/e2/fits"   # E2FIT_WH / E2FIT_VHWS: staged copies on a batch node
os.environ.update(STAT_V14="1", STAT_TABLE="table_v14", STAT_YIELDS="yields_v14", STAT_WH=WH, VH_WS=os.environ.get("E2FIT_VHWS", f"{P2}/combination/vh_ws_v4"))
sys.path.insert(0, WHS); os.makedirs(OUT, exist_ok=True)
E2S = ("D_QCD_Wajj_Wlva", "D_EW_Wajj_Wlva"); E2G = {"e2_qcd": "D_QCD_Wajj_Wlva", "e2_ew": "D_EW_Wajj_Wlva"}
mode = sys.argv[1]

def make_rows():
    import bgmodel as B
    from bgmodel import regions, LUMI
    Y = json.load(open(f"{WH}/work/bgmodel/yields.json")); RTAU = Y["regions"]["VBS"]["r_tau"]
    src = open(f"{WHS}/sel_tables.py").read(); body = textwrap.dedent(src[src.index("        lep, ph, j, met = D"):src.index("        if (c in (\"signal\", \"tau_feeddown\")")])
    B.SK = f"{WH}/work/e2/skim"; cols_all = {}
    for s in E2S:
        files = sorted(glob.glob(f"{P2}/production/e2/{s}/{s}_s*.json")); n = sum(json.load(open(f))["n_lhe"] for f in files)
        B.SAMP[s] = dict(B.SAMP["B_QCD_Waajj_nomjj"], sample=s, N_generated_LHE=str(n), files_glob=f"{s}/{s}_s*.root", k="0.960076")
        D = B.load(s); R, d = regions(D); cols = {}; meta = {"samples": []}
        def add(k, v): cols.setdefault(k, []).append(v)
        kind = D["kind"]; w = D["w"]*D["norm"]*LUMI*D["cfac"][:, 0]; m = R["VBS"] & (kind == 0); whf = np.zeros(len(w)); w = w*(1+RTAU)
        env = dict(D=D, m=m, w=w, whf=whf, s=s, c="prompt_irreducible", d=d, sid=0, meta=meta, CID={"prompt_irreducible": 1}, add=add, kind=kind, np=np, KMODE=False, TAUC=set(), RTAU=RTAU, LUMI=LUMI)
        exec(compile(body, "sel_body", "exec"), env); t = {k: np.concatenate(v) for k, v in cols.items()}; t["name"] = np.array([s]*len(t["w"]))
        for k, v in t.items(): cols_all.setdefault(k, []).append(v)
        print(s, "N_gen", n, "VBS rows", len(t["w"]), "sum w", t["w"].sum(), flush=True)
    np.savez(f"{OUT}/e2_rows.npz", **{k: np.concatenate(v) for k, v in cols_all.items()})

def ext_load():
    """load() of the frozen model + E2 rows appended (new sample ids), columns missing in the E2 rows filled with neutral values (wlo = whi = w, whf = 0, cls = prompt)"""
    import stat_lib as SL
    t, meta, Y = SL._orig_load(); e = dict(np.load(f"{OUT}/e2_rows.npz")); meta = json.loads(json.dumps(meta)); ns = len(meta["samples"]); n = len(e["w"])
    sid = np.array([ns + E2S.index(x) for x in e["name"]], dtype=t["sid"].dtype); meta["samples"] = list(meta["samples"]) + list(E2S)
    fill = dict(sid=sid, cls=np.full(n, meta["classes"]["prompt_irreducible"]), kind=np.zeros(n), whf=np.zeros(n), wlo=e["w"], whi=e["w"], ncls1=e.get("ncls1", np.zeros(n)), qcddir=np.zeros(n, bool), fold=np.zeros(n), evt=np.zeros(n))
    out = {}
    for k in t:
        v = e[k] if (k in e and k not in fill) else fill.get(k)
        assert v is not None, f"E2 rows lack column {k}"
        out[k] = np.concatenate([t[k], np.asarray(v).astype(t[k].dtype)])
    return out, meta, Y

def patch_mgg():
    import stat_lib as SL, vh_build as VB
    SL._orig_load = SL.load; SL.load = ext_load; VB.load = ext_load
    for g, s in E2G.items(): SL.GROUPS[g] = ([s], None); SL.ALLGROUPS[g] = ([s], None); SL.TAUG.add(g)

def add_e2_mods(model):
    """post-build: extra E2 modifiers, own staterror name; rebuild the pyhf model with the bounds of the frozen build copied by parameter name"""
    import stat_lib as SL, pyhf
    Y = SL.load()[2]; spec = json.loads(json.dumps(model._spec_for_ws)); scq = SL.scale_unc(Y, ["B_QCD_Waajj_nomjj"]); sce = SL.scale_unc(Y, ["B_EW_Waajj_nomjj"]); found = []
    for ch in spec["channels"]:
        for smp in ch["samples"]:
            if smp["name"] not in E2G: continue
            found.append(smp["name"]); mods = smp["modifiers"]
            for m_ in mods:
                if m_["type"] == "staterror": m_["name"] = "mcstat_e2"
            lo, hi = scq if smp["name"] == "e2_qcd" else sce
            assert not any(m_["name"].startswith("scale_") for m_ in mods)
            mods.append(dict(name="scale_prompt_qcd" if smp["name"] == "e2_qcd" else "scale_prompt_ew", type="normsys", data=dict(hi=hi, lo=lo)))
            if smp["name"] == "e2_qcd": mods.append(dict(name="ps_qcd", type="normsys", data=dict(hi=1.45, lo=0.55)))
            mods.append(dict(name="e2_norm", type="normsys", data=dict(hi=1.05, lo=0.95))); mods.append(dict(name="e2_ptfeed", type="normsys", data=dict(hi=1.10, lo=1.0)))
    assert sorted(found) == sorted(E2G), found
    new = pyhf.Model(spec, poi_name=model.config.poi_name, validate=False); new._spec_for_ws = spec; b = new.config.suggested_bounds()
    for nm in new.config.par_map:
        if nm in model.config.par_map:
            so, sn = model.config.par_slice(nm), new.config.par_slice(nm)
            for i, j in zip(range(so.start, so.stop), range(sn.start, sn.stop)): b[j] = model._bounds[i]
    new._bounds = b; return new

def z0mu(m):
    import stat_lib as SL
    b = list(m._bounds)
    for n_ in m.config.par_map:
        if n_.startswith("mu"): b[m.config.par_slice(n_).start] = (0.0, 100.0)   # as vh_run.py z0mu
    m._bounds = b; t0 = time.time(); z = SL.z0_asimov(m)[0]; mu = SL.mu95_expected(m); return dict(Z0=z, mu95=mu, npar=len(m.config.suggested_init()), sec=time.time()-t0)

def e2_yield_summary(m):
    """E2 sample totals in the model (100-180 and the +-3.5 GeV window, after smoothing)"""
    import stat_lib as SL
    wf = np.array([max(0.0, min(SL.EDGES[i+1], 128.5)-max(SL.EDGES[i], 121.5))/2.0 for i in range(SL.NB)]); out = {}
    for ch in m._spec_for_ws["channels"]:
        for smp in ch["samples"]:
            if smp["name"] in E2G or smp["name"] in ("prompt_qcd", "prompt_ew"): d = np.array(smp["data"]); out[smp["name"]] = dict(total_100_180=float(d.sum()), window_approx=float((d*wf).sum()))
    return out

if mode == "rows":
    make_rows()
elif mode == "mgg" and "--band" in sys.argv:   # split job (fits > 6 h otherwise): with-E2 model only, ONE mu95 band (1 = -1 sigma, 2 = median (+ Z0), 3 = +1 sigma), same grid/refine algorithm as stat_lib.mu95_expected
    L, which = float(sys.argv[2]), sys.argv[3]; band = int(sys.argv[sys.argv.index("--band")+1]); import vh_build as VB, stat_lib as SL
    patch_mgg(); m = add_e2_mods(VB.make(L, "a", "common", which)); b = list(m._bounds)
    for n_ in m.config.par_map:
        if n_.startswith("mu"): b[m.config.par_slice(n_).start] = (0.0, 100.0)
    m._bounds = b; t0 = time.time(); res = dict(lumi=L, which=which, band=band, model="with_e2", npar=len(m.config.suggested_init()))
    if band == 2: res["Z0"] = SL.z0_asimov(m)[0]
    d = SL.asimov(m, 0.0); scan = np.geomspace(0.3, 100.0, 16); c = np.array([SL._cls_set(m, d, mu)[band] for mu in scan]); lm = np.log(scan)   # verbatim logic of mu95_expected for index `band`
    if not (c.min() < 0.05 < c.max()): v = float(scan[-1]) if c.min() > 0.05 else float(scan[0])
    else:
        kk = np.nonzero((c[:-1] >= 0.05) & (c[1:] < 0.05))[0]
        if len(kk) == 0: v = float(np.exp(np.interp(0.05, c[::-1], lm[::-1])))
        else: k0 = int(kk[0]); fine = np.geomspace(scan[k0], scan[k0+1], 9); cf = np.array([SL._cls_set(m, d, mu)[band] for mu in fine]); v = float(np.exp(np.interp(0.05, cf[::-1], np.log(fine)[::-1])))
    res.update(mu95_band=v, sec=time.time()-t0, e2_model_yields=e2_yield_summary(m)); print(res, flush=True)
    json.dump(res, open(f"{OUT}/mgg_{int(L)}_{which}_e2_b{band}.json", "w"), indent=1, default=float)
elif mode == "mgg":
    L, which = float(sys.argv[2]), sys.argv[3]; import vh_build as VB
    res = dict(lumi=L, which=which, definition="a", mode="common")
    m = VB.make(L, "a", "common", which); res["nominal"] = z0mu(m); print("nominal", res["nominal"], flush=True)
    patch_mgg(); m = add_e2_mods(VB.make(L, "a", "common", which)); res["e2_model_yields"] = e2_yield_summary(m); res["with_e2"] = z0mu(m); print("with_e2", res["with_e2"], flush=True)
    json.dump(res, open(f"{OUT}/mgg_{int(L)}_{which}.json", "w"), indent=1, default=float)
elif mode == "lam":
    L = float(sys.argv[2]); sys.argv = [sys.argv[0], "--kz-neg"] + ([] if L == 500.0 else ["--lumi", str(L)])
    ns = dict(__name__="coup_e2", __file__=f"{WHS}/e1/coup_run_v13.py")
    exec(open(f"{WHS}/e1/coup_run_v13.py").read().split("res = dict(no_br=")[0], ns)
    vs = open(f"{WHS}/e1/vh_coup_v13.py").read(); vs = vs[vs.index("exec(_src)")+len("exec(_src)"):vs.index("KZ = -1.0 if KZNEG")]
    exec(vs, ns); KZ = -1.0; VHFit = ns["VHFit"]; chW, chZ = ns["chW"], ns["chZ"]; edges = ns["edges"]; LUM = ns["LUM"]; assert ns["KZNEG"] and LUM == L
    # E2 mT(Wgg) template
    e = dict(np.load(f"{OUT}/e2_rows.npz")); sel = (e["mjj"] > 600) & (e["deta"] > 4.0) & (e["ptgg"] > 75) & (e["met"] > 30) & (e["ptl"] > 25); win = sel & (np.abs(e["mgg"]-125) < 3.5)
    kL = L/500.0; w = e["w"]*kL; per = {}
    for s in E2S + ("all",):
        ms = (e["name"] == s) if s != "all" else np.ones(len(w), bool)
        hn, hn2 = np.histogram(e["mtwgg"][sel & ms], bins=edges, weights=w[sel & ms])[0], np.histogram(e["mtwgg"][sel & ms], bins=edges, weights=w[sel & ms]**2)[0]
        hw, hw2 = np.histogram(e["mtwgg"][win & ms], bins=edges, weights=w[win & ms])[0], np.histogram(e["mtwgg"][win & ms], bins=edges, weights=w[win & ms]**2)[0]
        rn = np.histogram(e["mtwgg"][sel & ms], bins=edges)[0]; rw = np.histogram(e["mtwgg"][win & ms], bins=edges)[0]
        Yw = hw.sum(); relw = np.sqrt(hw2.sum())/Yw if Yw > 0 else 0.0; tmpl = hn/hn.sum()*Yw if hn.sum() > 0 else hn*0
        rel_b = np.where(hn > 0, np.sqrt(hn2)/np.maximum(hn, 1e-12), 0.0); err = tmpl*np.sqrt(relw**2+rel_b**2)
        per[s] = dict(template=tmpl, template_err=err, nowin=hn, nowin_err=np.sqrt(hn2), nowin_raw=rn, win=hw, win_err=np.sqrt(hw2), win_raw=rw, Y_win=Yw, Y_nowin=hn.sum())
    # template per sample, summed (each sample normalised to its own in-window yield)
    T = per["D_QCD_Wajj_Wlva"]["template"] + per["D_EW_Wajj_Wlva"]["template"]; TE = np.sqrt(per["D_QCD_Wajj_Wlva"]["template_err"]**2 + per["D_EW_Wajj_Wlva"]["template_err"]**2)
    DW = per["all"]["win"]; DWE = per["all"]["win_err"]
    class VHFitE2(VHFit):
        def __init__(s, chans, use, e2, e2err):
            super().__init__(chans, use); s.e2 = e2; s.e2err = e2err; s.ip = s.cl.index(("WH", "prompt_irreducible")); s.sp = [c for c in s.ch if c["name"] == "WH"][0]["sigma"]["prompt_irreducible"]
        def nbase(s): return len(s.cl)+2+sum(s.nb)
        def npar(s): return s.nbase()+2+len(s.e2)
        def mu(s, th, kW, kZ):
            out = super().mu(th[:s.nbase()], kW, kZ); n0 = s.nbase(); tn, tf = th[n0], th[n0+1]; g = th[n0+2:n0+2+len(s.e2)]
            add = s.e2*(1+s.sp*th[s.ip])*(1+0.05*tn)*(1+0.10*max(tf, 0.0)) + s.e2err*g
            return np.concatenate([out[:len(s.e2)]+add, out[len(s.e2):]])   # WH is the first channel
    def zl(f):
        data = f.mu(np.zeros(f.npar()), 1.0, 1.0); base = f.prof(data, 1.0, 1.0); q = max(f.prof(data, -1.0*KZ, KZ)-base, 0.0); return float(np.sqrt(q))
    res = dict(lumi=L, convention="kZ-sign primary (kZ=-1, kW=-lambda)", edges=edges, nominal={}, with_e2_template={}, with_e2_direct_window={})
    for lab, use in (("WH", ("WH",)), ("ZH", ("ZH",)), ("VH", ("WH", "ZH"))):
        res["nominal"][lab] = zl(VHFit([chW, chZ], use))
        if "WH" in use:
            res["with_e2_template"][lab] = zl(VHFitE2([chW, chZ], use, T, TE)); res["with_e2_direct_window"][lab] = zl(VHFitE2([chW, chZ], use, DW, DWE))
        print(lab, res["nominal"][lab], res["with_e2_template"].get(lab), res["with_e2_direct_window"].get(lab), flush=True)
    res["wh_bkg_bins_nominal"] = (sum(chW["bkgc"].values())).tolist(); res["wh_sig_bins_SM"] = ns["sig_pred"](chW["co"], 1.0, 1.0).tolist(); res["prompt_class_sigma"] = chW["sigma"]["prompt_irreducible"]
    res["e2_bins"] = {s: {k: (v.tolist() if hasattr(v, "tolist") else v) for k, v in d.items()} for s, d in per.items()}; res["e2_template_total"] = T.tolist(); res["e2_template_err"] = TE.tolist()
    json.dump(res, open(f"{OUT}/lam_{int(L)}.json", "w"), indent=1, default=float)
