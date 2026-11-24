#!/usr/bin/env python3
"""F1 (E1): VH nuisance ranking, ONE nuisance per condor job.  Usage: rankvh1.py <nuisance|none|list>  -> work/stat/vh_rankvh1_<nuisance>_v13.json (also staged by job_model.sh)
The VH model is vh_run.make(500, 'a', 'common', 'both') of the E1 model (STAT_V13=1, VH_WS=vh_ws_v3); 'removed' = the nuisance is dropped from the WH part (drop_nuis) and its modifiers removed from the ZH samples.
Z0 (asymptotic, Asimov mu = 1) and mu95 (expected CLs, refined grid) are given for the full model ('none') and for the model without the nuisance.  'list' prints the nuisance names of the model (one per job)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from vh_build import *
name = sys.argv[1]; t, meta, Y = load(); zj = json.load(open(f"{VW}/zh_channel_inputs.json"))
def mk(drop=()):
    zs = [dict(x, modifiers=[q for q in x["modifiers"] if q["name"] not in drop]) for x in zh_samples(zj, "a", 500.0, "common")]
    return build(t, meta, Y, lumi=500.0, mu_groups={"sig": "mu", "zhjj_ew": "mu"}, vh=True, poi="mu", zh_samples=zs, shape_sig=sig_templates(t, meta), drop_nuis=tuple(drop))
if name == "list":
    m = mk(); names = sorted(set(n for n in m.config.par_names if not n.startswith(("mu", "mcstat", "staterror")) and "[" not in n)); print("\n".join(names)); sys.exit(0)
m = mk(() if name == "none" else (name,)); b = list(m._bounds)
for n_ in m.config.par_map:
    if n_.startswith("mu"): b[m.config.par_slice(n_).start] = (0.0, 100.0)
m._bounds = b; z, _ = z0_asimov(m); res = dict(removed=name, Z0=float(z), mu95=[float(x) for x in mu95_expected(m)], npar=len(m.config.suggested_init()))
os.makedirs(f"{WH}/work/stat", exist_ok=True); json.dump(res, open(f"{WH}/work/stat/vh_rankvh1_{name}_v14.json", "w"), indent=1); print(res)
