#!/usr/bin/env python3
"""Collate Phase-02 short LO sigma runs -> work/p02/p02_numbers.md/json: sigma_MG5 [fb], BR ledger factor k, sigma*k, N_req=max(50k, sigma*k*3000), twin ratios."""
import json, glob, os, re
WH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
led = json.load(open(f"{WH}/config/br_ledger.json"))["samples"]
res = {}
for d in sorted(glob.glob(f"{WH}/work/p02/val/*/status.txt")):
    n = d.split("/")[-2]; t = open(d).read()
    m = re.search(r"Cross-section :\s+([-0-9.eE+]+) \+- ([0-9.eE+-]+) pb", t)
    rc = re.search(r"rc=(\d+) wall_s=(\d+)", t)
    if m: res[n] = dict(sigma_fb=float(m.group(1)) * 1e3, err_fb=float(m.group(2)) * 1e3, rc=int(rc.group(1)), wall_s=int(rc.group(2)))
    else: res[n] = dict(sigma_fb=None, err_fb=None, rc=int(rc.group(1)) if rc else None, wall_s=int(rc.group(2)) if rc else None)
def key(n):
    for k in led:
        if n == k or n.startswith(k + "_") : return k
    return None
rows = []
for n, r in res.items():
    k = key(n); kk = led[k]["k"] if k else None
    r["k"] = kk
    if r["sigma_fb"] is not None and kk is not None:
        r["sigma_k_fb"] = r["sigma_fb"] * kk; r["N_req"] = max(50000, r["sigma_fb"] * kk * 3000)
json.dump(res, open(f"{WH}/work/p02/p02_numbers.json", "w"), indent=1)
L = ["| run | sigma_MG5 [fb] | err | k (BR ledger) | sigma*k [fb] | sigma*k*3000 | N_req | rc | wall [s] |", "|---|---|---|---|---|---|---|---|---|"]
for n, r in res.items():
    if r["sigma_fb"] is None: L.append(f"| {n} | n/a | | | | | | {r['rc']} | {r['wall_s']} |"); continue
    sk = r.get("sigma_k_fb")
    L.append(f"| {n} | {r['sigma_fb']:.5g} | {r['err_fb']:.2g} | {r['k'] if r['k'] is None else format(r['k'],'.4g')} | {sk if sk is None else format(sk,'.4g')} | {'' if sk is None else format(sk*3000,'.4g')} | {'' if sk is None else format(r['N_req'],'.4g')} | {r['rc']} | {r['wall_s']} |")
L.append("")
for a, b in (("B_EW_Wggjj", "B_EW_Wggjj"), ("B_QCD_Wggjj", "B_QCD_Wggjj"), ("F_QCD_Wgjj", "F_QCD_Wgjj"), ("F_EW_Wgjj", "F_EW_Wgjj"), ("F_QCD_Zgjj_ll", "F_QCD_Zgjj_ll")):
    x, y = res.get(a + "_biased"), res.get(b + "_nomjj")
    if x and y and x["sigma_fb"] and y["sigma_fb"]:
        r = x["sigma_fb"] / y["sigma_fb"]; e = r * ((x["err_fb"] / x["sigma_fb"]) ** 2 + (y["err_fb"] / y["sigma_fb"]) ** 2) ** .5
        L.append(f"twin {a}: sigma(mmjj>400)/sigma(no cut) = {r:.4f} +- {e:.4f}")
open(f"{WH}/work/p02/p02_numbers.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
