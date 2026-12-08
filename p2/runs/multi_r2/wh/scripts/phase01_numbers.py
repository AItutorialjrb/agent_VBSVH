#!/usr/bin/env python3
"""Phase 01 numbers: sigma table, closures, WF, BR ledger. Reads work/p01/*/status.txt (MG5 LO, fb) -> work/p01/phase01_numbers.md"""
import re, os, math
D = os.path.join(os.path.dirname(__file__), "..", "work", "p01")
def sig(n):
    s = open(f"{D}/{n}/status.txt").read(); m = re.search(r"Cross-section :\s+(\S+) \+- (\S+) pb", s)
    return 1000*float(m.group(1)), 1000*float(m.group(2))   # fb
def wavg(xs):
    w = [1/e**2 for _, e in xs]; m = sum(x*wi for (x, _), wi in zip(xs, w))/sum(w); return m, 1/math.sqrt(sum(w))
S = {n: sig(n) for n in os.listdir(D) if n.startswith("V_") and os.path.exists(f"{D}/{n}/status.txt") and "Cross" in open(f"{D}/{n}/status.txt").read()}
out = ["| sample | sigma_MG5 [fb] | MC err [fb] | seed |", "|---|---|---|---|"]
import sys; sys.path.insert(0, os.path.dirname(__file__)); import seeds
for n, (x, e) in sorted(S.items()): out.append(f"| {n} | {x:.3f} | {e:.3f} | {seeds.seed(n)} |")
ewp = wavg([S["V_ew_wp_nodecay"], S["V_ew_wp_nodecay_b"]]); ewm = S["V_ew_wm_nodecay"]
qp = wavg([S["V_qcd_wp_nodecay"], S["V_qcd_wp_nodecay_b"]]); qm = S["V_qcd_wm_nodecay"]
dp = wavg([S["V_ew_wp_wlnu"], S["V_ew_wp_wlnu_b"]]); dm = S["V_ew_wm_wlnu"]
cp = wavg([S["V_comb_wp_nodecay"], S["V_comb_wp_nodecay_b"]]); ip = S["V_int_wp_nodecay"]; im = S["V_int_wm_nodecay"]
r = lambda a, b: (a[0]/b[0], a[0]/b[0]*math.hypot(a[1]/a[0], b[1]/b[0]))
GW_card = 2.0476; Gl = 0.2275640799324124; Bmg = 2*Gl/GW_card; Bpdg = 0.1071+0.1063; eB = math.hypot(0.0016, 0.0015)
WF = Bpdg/Bmg; Bg = 0.002270
out += ["", f"W+ EW (wavg 2 seeds) {ewp[0]:.2f}+-{ewp[1]:.2f} fb ; W- EW {ewm[0]:.2f}+-{ewm[1]:.2f} ; EW total {ewp[0]+ewm[0]:.2f}+-{math.hypot(ewp[1],ewm[1]):.2f}",
 f"W+ QCD {qp[0]:.2f}+-{qp[1]:.2f} ; W- QCD {qm[0]:.2f}+-{qm[1]:.2f}",
 f"interference W+ {ip[0]:.4f}+-{ip[1]:.4f} ({100*ip[0]/ewp[0]:.2f}% of EW) ; W- {im[0]:.4f}+-{im[1]:.4f} ({100*im[0]/ewm[0]:.2f}% of EW)",
 f"coherent total W+ (comb, 2 seeds) {cp[0]:.2f}+-{cp[1]:.2f} vs EW+QCD+int {ewp[0]+qp[0]+ip[0]:.2f}+-{math.hypot(ewp[1],qp[1],ip[1]):.2f}: diff {cp[0]-(ewp[0]+qp[0]+ip[0]):.2f} fb, pull {(cp[0]-(ewp[0]+qp[0]+ip[0]))/math.hypot(cp[1],ewp[1],qp[1],ip[1]):.2f}",
 "", f"B_MG5(W->e nu + mu nu) = 2*{Gl:.6f}/{GW_card} = {Bmg:.6f}; B_PDG-like = 0.1071+0.1063 = {Bpdg:.4f} +- {eB:.4f}; WF = {WF:.5f} +- {WF*eB/Bpdg:.5f}",
 f"WF_e = {0.1071/(Gl/GW_card):.4f}, WF_mu = {0.1063/(Gl/GW_card):.4f}"]
for lab, a, b in (("W+ dyn-scale seed1", S["V_ew_wp_wlnu"], S["V_ew_wp_nodecay"]), ("W+ dyn-scale seed2", S["V_ew_wp_wlnu_b"], S["V_ew_wp_nodecay_b"]),
                  ("W- dyn-scale", dm, ewm), ("W+ fixed mu=125", S["V_ew_wp_wlnu_fs"], S["V_ew_wp_nodecay_fs"])):
    q = r(a, b); out.append(f"closure {lab}: sigma_dec/sigma_prod = {q[0]:.4f}+-{q[1]:.4f} vs analytic {Bmg:.4f}: ratio {q[0]/Bmg:.3f}, pull {(q[0]-Bmg)/q[1]:.1f}")
sd = dp[0]+dm[0]; esd = math.hypot(dp[1], dm[1]); k = WF*Bg
out += ["", f"sigma(W->l nu in ME, EW, W+ + W-) = {sd:.3f}+-{esd:.3f} fb (MG5 LO, generator cuts ptj>20,|eta_j|<5,dRjj>0.4)",
 f"k = WF*Bgg = {k:.6e}; sigma*k = {sd*k:.5f} fb ; sigma*k*3000 fb-1 = {sd*k*3000:.1f} events -> N_MC requirement = max(50000, {sd*k*3000:.0f}) = 50000",
 f"(analogue with ZH-style naive 2*Gl/GW*Bgg = {Bmg*Bg:.3e} per undecayed sigma)"]
open(f"{D}/phase01_numbers.md", "w").write("\n".join(out)+"\n"); print("\n".join(out[-17:]))
