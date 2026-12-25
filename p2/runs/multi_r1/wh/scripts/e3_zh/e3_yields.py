#!/usr/bin/env python3
"""E3 Step 4: yields with the UNCHANGED frozen ZH analysis code.
The frozen scripts/analysis/final_analysis.py is read and exec'd verbatim in pieces (registry, data loading + off-shell factor + generator-mjj
twin correction, BR ledger, N_MC check, nuisances, effcorr, m_gg resolution, masks/estimate/totals/zeq1/cutflow). In memory only:
 - REG is restricted to the rows needed here (signal + the four Z+gg+jj rows, + the E3 G rows when given), so that the slow optimisation /
   fit sections are not run; the optimum is the frozen one (final.json 'optimum').
 - G rows: k = ZF (Z -> ll in the MG5 decay chain, as B_*_Zaajj), no off-shell factor (the factor is keyed on the B_* names), no generator
   mjj twin (generated with mmjj 0), ovl None (as B_*_Zaajj), kind 'cont'; BR ledger entry ["ZF"]; theory group borrowed from the B rows.
Nothing frozen is written. Usage:
  python3 -P e3_yields.py <out.json> [--g <G_sample>=<sigma_fb>:<npz>[,<npz>...] ...]"""
import sys, os, json, numpy as np
P = "/eos/home-r/rjiang/vbs_zh_codex_starter"; FA = f"{P}/scripts/analysis/final_analysis.py"
out = sys.argv[1]; G = {}
a = sys.argv[2:]
while a:
    if a[0] == "--g": nm, rest = a[1].split("=", 1); sg, fl = rest.split(":", 1); G[nm] = (float(sg), fl.split(",")); a = a[2:]
    else: raise SystemExit(f"bad arg {a[0]}")
src = open(FA).read()
def piece(a, b): i = src.index(a); j = src.index(b) if b else len(src); assert i < j; return src[i:j]
env = dict(__name__="final_analysis_e3"); sys.argv = [FA, "/dev/null"]
KEEP = ["S_EW_ZHjj", "B_QCD_Zaajj_vbs", "B_EW_Zaajj_vbs_is1", "B_EW_Zaajj_vbs_is2", "B_EW_Zaajj_vbs_is3"]
# 1) header + registry (+ the prompt-Zgg sample choice)
exec(compile(src[:src.index("MISSING = [k for k")], FA, "exec"), env)
REG = env["REG"]
for k in list(REG):
    if k not in KEEP: REG.pop(k)
for nm, (sg, ch) in G.items():
    assert all(os.path.exists(c) for c in ch), nm
    REG[nm] = env["R"](ch, sg, env["ZF"], "bkg", "Zgg (QCD+EW)", "other", None, "cont", "E3: Z->llgamma decay photon, mmjj 0")
# 2) data loading ... generator-mjj correction, BR ledger (with G entries), N_MC check, nuisances (with G theory groups), effcorr, resolution, selection
part = piece("MISSING = [k for k", "# ------------------------------------------------------------------ optimisation on expected quantities")
gbr = "".join(f' "{nm}": ("Z->ll(gamma) in MG5 decay chain (E3)", "no H (prompt photons in ME)", ["ZF"]),\n' for nm in G)
gth = "".join(f' "{nm}": ("{"B_QCD_zaajj_vbs" if "QCD" in nm else "B_EW_zaajj_vbs_is2"}", None, "{"th_qcdzaa" if "QCD" in nm else "th_ewzaa"}"),' for nm in G)
part = part.replace(' "F_QCD_Zajj": ("l+l- in ME (gamma*/Z, no decay chain)"', gbr + ' "F_QCD_Zajj": ("l+l- in ME (gamma*/Z, no decay chain)"', 1)
part = part.replace('THMAP = {"S_EW_ZHjj"', 'THMAP = {' + gth + '"S_EW_ZHjj"', 1)
exec(compile(part, FA, "exec"), env)
exec(compile(piece("def cutflow(c, L=500.0):", "CUTFLOW = cutflow(OPT)"), FA, "exec"), env)
F = json.load(open(f"{P}/work/final_ntuples/final.json")); OPT = dict(F["optimum"]); OPT["ratio"] = tuple(OPT["ratio"])
if isinstance(OPT["zwin"], list): OPT["zwin"] = tuple(OPT["zwin"])
estimate, genmjj_corr, effcorr, masks, raw, DATA = env["estimate"], env["genmjj_corr"], env["effcorr"], env["masks"], env["raw"], env["DATA"]
L = 500.0; R = dict(optimum=OPT, resolution=env["RES"], rows={}, cutflow=None, w_evt_fb={k: REG[k]["w_evt_fb"] for k in REG}, N={k: REG[k]["N"] for k in REG},
                    corr={k: REG[k]["corr"] for k in REG}, sigma_fb={k: REG[k]["sig"] for k in REG}, k={k: REG[k]["k"] for k in REG})
for sid in REG:
    y, e, nw, nwd, meth, det = estimate(sid, OPT); gc = genmjj_corr(sid, OPT); f = effcorr(sid, OPT)*gc[0]
    d = DATA[sid]; pre, lg, jb, vbs, win, wide = masks(d, OPT); full = pre & lg & jb & vbs
    R["rows"][sid] = dict(y=y*L*f, mcstat=e*L*f, raw_win=nw, raw_wide=nwd, method=meth, C=gc[0], C_rel=gc[1], details={k: float(v) for k, v in det.items()},
                          y_L0_direct=nw*REG[sid]["w_evt_fb"]*L*f, mc_L0_direct=np.sqrt(nw)*REG[sid]["w_evt_fb"]*L*f,
                          mgg_hist_full_105_165_2GeV=(np.histogram(d["mgg"][full & wide], bins=30, range=(105, 165))[0]*REG[sid]["w_evt_fb"]*L*f).tolist())
    print(f"{sid:22s} y={y*L*f:.5f} +- {e*L*f:.5f} raw_win={nw} raw_wide={nwd} C={gc[0]:.4f} {meth}", flush=True)
R["cutflow"] = env["cutflow"](OPT, L)
json.dump(R, open(out, "w"), indent=1, default=float)
# ---- per-row ZH-channel template with the frozen continuum method (zh_channel_inputs.json::template_method): window yield / exponential window
# fraction x exponential bin integral over 105-165 GeV in 2 GeV bins (frozen fwin = unbinned MLE on the row's m_gg at all cuts, wide range);
# per-bin MC error sqrt(nu_bin e^2 / y)
fwin = env["fwin"]; WIDE = env["WIDE"]; edges = np.arange(105., 165.001, 2.)
for sid in REG:
    d = DATA[sid]; pre, lg, jb, vbs, win, wide = masks(d, OPT); full = pre & lg & jb & vbs
    f, lam = fwin(d["mgg"][full & wide], OPT); r = R["rows"][sid]; y, e = r["y"], r["mcstat"]
    x0 = edges - WIDE[0]; Lw = WIDE[1] - WIDE[0]
    cdf = (x0/Lw) if abs(lam) < 1e-6 else (1 - np.exp(-lam*x0))/(1 - np.exp(-lam*Lw))
    nu = (y/f)*np.diff(cdf); r.update(f_win=f, lam=lam, template=nu.tolist(), template_mcstat=np.sqrt(nu*e**2/y).tolist() if y > 0 else [0.0]*len(nu))
json.dump(R, open(out, "w"), indent=1, default=float)
