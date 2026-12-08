#!/usr/bin/env python3
"""Build config/phase02_ledger.json (sample registry for Phase 02) and work/p02/ledger_table.md from cards json, numbers, BR ledger, registry.
N policy: N_req = max(50k, sigma*k*3000 fb^-1); N_cap = 1.0e6 (largest ZH per-sample production, T_tta 1.04M); N_plan = min(N_req, N_cap);
shortfall flag if N_req > N_cap. sigma from short LO runs (500 events, req_acc 0.05, validation only); where the run timed out, ESTIMATE from the
W/Z ratio of measured Wgamma/Zgamma LO cross sections applied to frozen ZH Zgg numbers (labelled)."""
import json, os
WH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
num = json.load(open(f"{WH}/work/p02/p02_numbers.json")); led = json.load(open(f"{WH}/config/br_ledger.json"))["samples"]
reg = json.load(open(f"{WH}/config/sample_registry.json"))["samples"]; cards = json.load(open(f"{WH}/config/phase02_cards.json"))
rWZ_qcd = num["F_QCD_Wgjj_nomjj"]["sigma_fb"] / num["F_QCD_Zgjj_ll_nomjj"]["sigma_fb"]
rWZ_qcd_b = num["F_QCD_Wgjj_biased"]["sigma_fb"] / num["F_QCD_Zgjj_ll_biased"]["sigma_fb"]
EST = {  # sigma [fb] ESTIMATES for timed-out runs (frozen ZH Zgg sigma x W/Z ratio of measured Vgamma jj cross sections)
 "B_QCD_Wggjj_biased": 0.03556 * rWZ_qcd_b, "B_QCD_Wggjj_nomjj": 0.2728 * rWZ_qcd, "B_EW_Wggjj_biased": (0.01663 + 0.01576 + 0.00677) * rWZ_qcd_b,
 "B_EW_Wggjj_nomjj": (0.01663 + 0.01576 + 0.00677) * rWZ_qcd_b * 1.8, "B_QCD_WggjjFSR_biased": 0.03556 * rWZ_qcd_b * 0.3, "B_EW_WggjjFSR_biased": (0.01663 + 0.01576 + 0.00677) * rWZ_qcd_b * 0.3,
}
MANUAL = {"T_ttjj_1l": (9.0445e4, 3.8e2, "MG5 'Current estimate of cross-section' (integration finished, event unweighting/combine hit my 1500 s timeout); no LHE")}
out = {}
def kfor(n):
    for k in led:
        if n == k or n.startswith(k + "_"): return k
rows = []
for n in sorted(cards):
    r = num.get(n, {}); k = kfor(n); kk = led[k]["k"] if k else None
    sig = r.get("sigma_fb"); src = "short LO run (validation, 500 ev)"
    if sig is None and n in MANUAL: sig = MANUAL[n][0]; r = dict(r, err_fb=MANUAL[n][1]); src = MANUAL[n][2]
    if sig is None and n in EST: sig = EST[n]; src = "ESTIMATE (run timed out at 2400 s)"
    if sig is None: src = "NOT AVAILABLE (run timed out / not run)"
    rec = dict(idx=reg.get(n), desc=cards[n]["desc"], process=cards[n]["procs"], cuts=cards[n]["cuts"], k=kk, k_factors=led[k]["factors"] if k else None,
               sigma_fb=sig, sigma_err_fb=r.get("err_fb"), sigma_source=src, wall_s=r.get("wall_s"), rc=r.get("rc"))
    if sig is not None and kk is not None:
        nreq = max(50000, sig * kk * 3000); rec["N_req"] = nreq; rec["N_plan"] = min(nreq, 1e6); rec["N_shortfall"] = nreq > 1e6
        rec["seed_first"] = 2_200_000 + 1000 * rec["idx"]
    out[n] = rec
json.dump(out, open(f"{WH}/config/phase02_ledger.json", "w"), indent=1)
L = ["| sample (idx) | sigma_MG5 [fb] | source | k | sigma*k*3000 | N_req | N_plan | shortfall | seed (J=0) |", "|---|---|---|---|---|---|---|---|---|"]
for n, r in out.items():
    f = lambda x, p=4: "n/a" if x is None else format(x, f".{p}g")
    L.append(f"| {n} ({r['idx']}) | {f(r['sigma_fb'])} +- {f(r['sigma_err_fb'],2)} | {r['sigma_source']} | {f(r['k'])} | {f(r['sigma_fb']*r['k']*3000) if r['sigma_fb'] and r['k'] else 'n/a'} | {f(r.get('N_req'),3)} | {f(r.get('N_plan'),3)} | {'YES' if r.get('N_shortfall') else 'no'} | {r.get('seed_first')} |")
open(f"{WH}/work/p02/ledger_table.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
