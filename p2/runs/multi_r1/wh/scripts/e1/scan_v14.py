#!/usr/bin/env python3
"""E1 model block (2): x0.3-x3 scans of the fake-PHOTON and non-prompt-LEPTON classes separately for WH, ZH and VH (common mu), expected Z0 and mu95 at 500 fb-1, E1 model v14 (STAT_V14=1 ..., VH_WS=vh_ws_v4).
photon: per-photon rate x f: WH one-fake groups x f, two-fake x f^2, ZH fake1_qcd/fake1_ew x f.   lepton: WH npl_misid, npl_hf x f; ZH npl x f.
Labelled ROBUSTNESS line (E1-D16): ZH non-prompt-lepton class at the 95 %% UL of the direct estimator (npl yield = UL), in ZH and VH.  Usage: scan_v13.py <which: wh|zh|both> <out.json>"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from vh_build import *
which, outf = sys.argv[1:3]; zf = f"{VW}/zh_channel_inputs.json"; ZJ = json.load(open(zf)); NPL_NOM = float(sum(ZJ["defs"]["a"]["samples"]["npl"]["nominal"])); UL = ZJ["e1_v3"]["npl_high_UL95"]
def model(wh_f=None, zh_f=None):
    t, meta, Y = load(); zs = None
    if which in ("zh", "both"):
        zs = zh_samples(ZJ, "a", 500.0, "common")
        for x in zs:
            nm = x["name"][3:]; f = (zh_f or {}).get(nm, 1.0)
            if f != 1.0: x["data"] = [v*f for v in x["data"]]; [m_.__setitem__("data", [v*f for v in m_["data"]]) for m_ in x["modifiers"] if m_["type"] == "staterror"]
    if which == "zh":
        poi = "mu"; spec = dict(channels=[dict(name="ZH", samples=zs)], observations=[dict(name="ZH", data=[0.0]*len(zs[0]["data"]))], measurements=[dict(name="m", config=dict(poi=poi, parameters=[]))], version="1.0.0")
        mod = pyhf.Model(spec, poi_name=poi, validate=False); mod._bounds = mod.config.suggested_bounds(); mod._spec_for_ws = spec; return mod
    return build(t, meta, Y, lumi=500.0, mu_groups={"sig": "mu", "zhjj_ew": "mu"}, vh=True, poi="mu", zh_samples=zs, fscale=wh_f, shape_sig=sig_templates(t, meta))
def run(m):
    b = list(m._bounds) if hasattr(m, "_bounds") else m.config.suggested_bounds()
    for n_ in m.config.par_map:
        if n_.startswith("mu"): b[m.config.par_slice(n_).start] = (0.0, 100.0)
    m._bounds = b; z, _ = z0_asimov(m); return float(z), [float(x) for x in mu95_expected(m, refine=False)]
res = dict(which=which, lumi=500.0, scans=[], robustness=[]); FAC = [0.3, 0.5, 1.0, 2.0, 3.0]
for kind in ("photon", "lepton"):
    for f in FAC:
        if kind == "photon": wf = {"fake1_qcd": f, "fake1_ew": f, "fake2": f*f}; zfct = {"fake1_qcd": f, "fake1_ew": f}
        else: wf = {"npl_misid": f, "npl_hf": f}; zfct = {"npl": f}
        z, mu = run(model(wf, zfct)); res["scans"].append(dict(kind=kind, f=f, Z0=z, mu95=mu)); print(which, kind, f, round(z, 4), [round(x, 2) for x in mu], flush=True)
if which in ("zh", "both"):
    z, mu = run(model(None, {"npl": UL/NPL_NOM})); res["robustness"].append(dict(label=f"ZH NPL class at the 95 pc MC-stat UL of the direct estimator ({UL:.4f} events) as NOMINAL yield", npl_yield=UL, Z0=z, mu95=mu)); print("robustness", round(z, 4), mu)
json.dump(res, open(outf, "w"), indent=1)
