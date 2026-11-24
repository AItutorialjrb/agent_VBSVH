#!/usr/bin/env python3
"""E1-D24 reference points only (k_eq per channel, k_refs.json = E1-D24): WH rows use k_eq(WH), ZH rows k_eq(ZH); VH uses both.  Based on k_scan.py (E1-D18 k scan).  E1-D18 k scan: expected sensitivity versus a per-photon fake-rate factor k (one-fake rows x k, two-fake rows x k^2; ZH one-fake rows x k) for WH, ZH, VH at 500 fb-1 (model v14: nominal = Delphes genuine-in-jet rate, k = 1).
Quantities: Z0 (PL, full systematics), mu95 expected [-1s, median, +1s] (method: mu95_expected(refine=False), 16-point coarse grid; the headline z0mu uses the refined grid: offset at k = 1 WH 6.47 vs 6.40, ZH 32.68 vs 32.27, VH 6.16 vs 6.00), and the lambda_WZ = -1 exclusion Z (reduced coupling model of vh_coup_v13, kZ-sign primary convention).  Grid: 15 hand-chosen points 1..200 (plotted on a log axis; not log-spaced) plus the reference points of k_refs.json
(E1-D14 calibrated effective per-photon k = K c_r with +-1 sigma and the E1-D15 HIGH value; REFERENCE ONLY, never nominal).  Usage: k_scan_d24.py <wh|zh|both> <out.json>"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
which, outf = sys.argv[1:3]
_s = open(os.path.join(HERE, "scan_v14.py")).read().split("res = dict(which=")[0]; sys_argv_save = sys.argv; exec(_s)   # model(), run()
sys.argv = [sys.argv[0], "--kz-neg"]
_c = open(os.path.join(HERE, "vh_coup_v13.py")).read().split("lamg = np.round")[0]; exec(_c)       # coupling definitions: chW, chZ, VHFit, bkg_bins, CLS, class_sigma, zb ...
use = {"wh": ("WH",), "zh": ("ZH",), "both": ("WH", "ZH")}[which]; KR = json.load(open(os.path.join(HERE, "k_refs.json")))
zfake = sum(np.array(v["nominal"]) for n, v in zs.items() if n.startswith("fake1"))*k_
def lam_m1(k, kz=None):
    kz = k if kz is None else kz
    fs = {"fake1_qcd": k, "fake1_ew": k, "fake2": k*k}; Gk = bkg_bins(var, edges, fs); bk = {c: np.array([sum(Gk[g][0][i] for g in Gk if CLS[g] == c) for i in range(4)]) for c in sorted(set(CLS.values()))}
    cw = dict(name="WH", co=co_wh+co_zhwh, bkgc=bk, err=np.sqrt(np.array([sum(Gk[g][1][i]**2 for g in Gk) for i in range(4)])), sigma=sg_); cz = dict(name="ZH", co=co_z, bkgc={"zh_bkg": zb+(kz-1.0)*zfake}, err=zerr, sigma={"zh_bkg": max(zsig_rel, 0.05)})
    f = VHFit([cw, cz], use); data = f.mu(np.zeros(f.npar()), 1.0, 1.0); base = f.prof(data, 1.0, 1.0); q = max(f.prof(data, 1.0, -1.0)-base, 0.0)   # lambda = kW/kZ = -1 at kZ = -1 (kW = +1... see vh_coup: kW = -lambda*kZ)
    q = max(f.prof(data, -1.0*(-1.0), -1.0)-base, 0.0); return float(np.sqrt(q))
LABS = ("k_ref_minus1sigma", "k_ref", "k_ref_plus1sigma", "k_high_E1D15")
res = dict(which=which, lumi=500.0, labels=LABS, k_refs=KR, rows=[])
for lab in LABS:
    kw, kz = float(KR["W"][lab]), float(KR["Z"][lab])
    wf = {"fake1_qcd": kw, "fake1_ew": kw, "fake2": kw*kw}; zf = {"fake1_qcd": kz, "fake1_ew": kz}
    try: z, mu = run(model(wf, zf))
    except Exception as e: z, mu = float("nan"), [float("nan")]*3; print("fit failed", lab, e)
    zl = lam_m1(kw, kz); res["rows"].append(dict(label=lab, kW=kw, kZ=kz, Z0=z, mu95=mu, Z_lambda_m1=zl)); print(which, lab, round(kw, 3), round(kz, 3), round(z, 4), [round(x, 2) for x in mu], round(zl, 3), flush=True)
    json.dump(res, open(outf, "w"), indent=1)

if which == "both":   # common reduction-factor scan: both channels' references k_eq / r (r = required fake-yield reduction relative to the reference, per photon rate)
    res["r_rows"] = []
    for r_ in (1.25, 1.5, 2.0, 3.0, 5.0, 8.0):
        kw, kz = float(KR["W"]["k_ref"])/r_, float(KR["Z"]["k_ref"])/r_
        wf = {"fake1_qcd": kw, "fake1_ew": kw, "fake2": kw*kw}; zf = {"fake1_qcd": kz, "fake1_ew": kz}
        z, mu = run(model(wf, zf)); zl = lam_m1(kw, kz); res["r_rows"].append(dict(r=r_, kW=kw, kZ=kz, Z0=z, mu95=mu, Z_lambda_m1=zl)); print("r", r_, round(z, 4), [round(x, 2) for x in mu], round(zl, 3), flush=True)
        json.dump(res, open(outf, "w"), indent=1)
