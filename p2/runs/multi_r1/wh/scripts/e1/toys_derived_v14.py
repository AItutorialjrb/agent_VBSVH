"""Derived toy quantities for T10 from toys_summary_v14.json (no new toys): unclipped toy Z0 = Phi^-1(1-p_mid) per channel (tie-free p_mid, exact-tie convention; the tie-width-1e-6 value is kept as a caveat field), Z0 toy band (range), asymptotic/toy-1, mu95 toy fit minus asymptotic in sigma_fit. Output: work/stat/toys_derived_v14.json"""
import json
from scipy.stats import norm
D="/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh/work/stat"
t=json.load(open(f"{D}/toys_summary_v14.json")); o={"q0":{},"mu95":{}}
for l,v in t["q0"].items():
    if "Z0_toy_median" in v: o["q0"][l]=dict(Z0_unclipped=v["Z0_unclipped"], Z0_unclipped_tie1e6=v["Z0_unclipped_tie1e6"], p_mid=v["p_mid_at_median"], p_mid_tie1e6=v["p_mid_tie1e6"], toy_over_asym_minus1=v["Z0_toy_median"]/v["Z0_asimov"]-1, asym_below_toy=1-v["Z0_asimov"]/v["Z0_toy_median"] if v["Z0_toy_median"]>0 else None, Z0_band=v["Z0_toy_range"], asym_over_toy_minus1=v["Z0_asimov"]/v["Z0_toy_median"]-1 if v["Z0_toy_median"]>0 else None, toy_minus_asym=v["Z0_toy_median"]-v["Z0_asimov"])
from scipy.stats import norm as _n
for l,v in t["q0"].items():
    if l in o["q0"]:
        pm=v["p_mid_at_median"]; N=v["ntoys_null"]; o["q0"][l]["null_mc_err_Z"]=float((pm*(1-pm)/N)**0.5/_n.pdf(_n.isf(pm))); o["q0"][l]["asym_inside_band"]=int(v["Z0_toy_range"][0]<=v["Z0_asimov"]<=v["Z0_toy_range"][1]); o["q0"][l]["pc_q0_lt1em6_sb"]=100*v["frac_q0_lt_1em6_sb"]
for l,v in t["mu95"].items(): o["mu95"][l]=dict(toy_minus_asym_sigma_fit=(v["mu95_toy_fit"]-v["mu95_asymptotic"])/v["mu95_toy_fit_err"])
json.dump(o,open(f"{D}/toys_derived_v14.json","w"),indent=1); print(o)
