#!/usr/bin/env python3
"""E1-P1 summary. Usage: p1_summary.py <out.json> <sample>=<dir> ... (dirs hold *_trace.json from e1_trace.py; test dirs and production dirs may be passed as different samples).
Non-prompt photon sample = reco Photon pT>PTMIN(20), |eta|<2.5, NOT matched (dR<0.1) to a prompt-flag generator photon.  Classes: genuine (pi0 / eta / other hadron), artefact (subclasses), e_gamma, other.
Fractions: Clopper-Pearson 68 % and 95 %.  Binning: pT [20,25,35,50,100,1000], |eta| barrel (<1.5) / endcap.  Veto study on the lepton-free subset (no prompt lepton within dR<0.2, as in 05a sec. 1):
 veto keeps a photon if R = sum pT(gen photons within dR<0.2)/pT_reco >= RCUT; truth label genuine / artefact from the Particle record; keep rate of genuine and leak rate of artefacts (both CP), RCUT in (0.3,0.5,0.7),
 per sample, pT bin, eta bin.  Decision rule (E1_plan sec. 2): confirm if 95 % CP upper limit of the artefact leak rate at pT>20 < 5 % AND 95 % CP lower limit of the genuine keep rate > 90 %."""
import sys, json, glob, numpy as np
from scipy.stats import beta
PTMIN = 20.0; PTB = [20, 25, 35, 50, 100, 1000]; RC = (0.3, 0.5, 0.7)
def cp(k, n, cl):
    if n == 0: return (0.0, 1.0)
    a = 1-cl; return (float(beta.ppf(a/2, k, n-k+1)) if k > 0 else 0.0, float(beta.ppf(1-a/2, k+1, n-k)) if k < n else 1.0)
def frac(k, n): return dict(k=int(k), n=int(n), f=(k/n if n else None), cp68=cp(k, n, 0.682689492), cp95=cp(k, n, 0.95))
def classes(rows):
    out = {}
    keys = {"genuine": lambda r: r["cls"] == "genuine", "genuine_pi0": lambda r: r["cls"] == "genuine" and r["sub"] == "pi0", "genuine_eta": lambda r: r["cls"] == "genuine" and r["sub"] == "eta",
            "genuine_other_hadron": lambda r: r["cls"] == "genuine" and r["sub"] == "other_hadron", "artefact": lambda r: r["cls"] == "artefact", "e_gamma": lambda r: r["cls"] == "e_gamma", "other": lambda r: r["cls"] == "other"}
    for s in ("charged_hadron", "neutral_hadron", "photon_underfill", "mixed", "no_refs"): keys["artefact_" + s] = (lambda s: lambda r: r["cls"] == "artefact" and r["sub"] == s)(s)
    n = len(rows)
    for k, fn in keys.items(): out[k] = frac(sum(1 for r in rows if fn(r)), n)
    return out
def main():
    out = {"ptmin": PTMIN, "samples": {}}
    for arg in sys.argv[2:]:
        name, d = arg.split("="); rows = []; nev = 0; nfile = 0
        for f in sorted(glob.glob(d + "/*_trace.json")):
            j = json.load(open(f)); nfile += 1; nev += j["n_events"]
            rows += [r for r in j["photons"] if r["pt"] > PTMIN and not r["prompt_match"]]
        S = dict(n_files=nfile, n_events=nev, n_nonprompt_photons=len(rows), nonprompt_per_event=len(rows)/max(nev, 1)); S["classes"] = classes(rows)
        S["classes_pt"] = {f"{PTB[i]}-{PTB[i+1]}": classes([r for r in rows if PTB[i] <= r["pt"] < PTB[i+1]]) for i in range(len(PTB)-1)}
        S["classes_eta"] = {"barrel": classes([r for r in rows if abs(r["eta"]) < 1.5]), "endcap": classes([r for r in rows if abs(r["eta"]) >= 1.5])}
        lf = [r for r in rows if not r["lep_match"] and r["cls"] != "e_gamma"]; S["n_lepton_free"] = len(lf); S["classes_lepton_free"] = classes(lf)
        gen = [r for r in lf if r["cls"] == "genuine"]; art = [r for r in lf if r["cls"] == "artefact"]; S["veto"] = {}
        for rc in RC:
            V = {}
            for lab, sel in (("all", lambda r: True), ("barrel", lambda r: abs(r["eta"]) < 1.5), ("endcap", lambda r: abs(r["eta"]) >= 1.5), *[(f"pt{PTB[i]}-{PTB[i+1]}", (lambda i: lambda r: PTB[i] <= r["pt"] < PTB[i+1])(i)) for i in range(len(PTB)-1)]):
                g = [r for r in gen if sel(r)]; a = [r for r in art if sel(r)]
                V[lab] = dict(n_genuine=len(g), n_artefact=len(a), genuine_keep=frac(sum(1 for r in g if r["R"] >= rc), len(g)), artefact_leak=frac(sum(1 for r in a if r["R"] >= rc), len(a)),
                              artefact_leak_by_sub={s: frac(sum(1 for r in a if r["sub"] == s and r["R"] >= rc), sum(1 for r in a if r["sub"] == s)) for s in ("charged_hadron", "neutral_hadron", "photon_underfill", "mixed", "no_refs")})
            S["veto"][f"R>={rc}"] = V
        S["in_jet_fraction_genuine"] = frac(sum(1 for r in gen if r["dRjet"] < 0.4), len(gen)); S["in_jet_fraction_artefact"] = frac(sum(1 for r in art if r["dRjet"] < 0.4), len(art))
        S["f_ref_median"] = dict(genuine=float(np.median([r["f_ref"] for r in gen])) if gen else None, artefact=float(np.median([r["f_ref"] for r in art])) if art else None)
        out["samples"][name] = S
    # pooled over all samples
    allg = [(s, rc) for s in out["samples"] for rc in ["R>=0.5"]]
    P = {}
    for rc in RC:
        kg = ng = ka = na = 0
        for s in out["samples"].values():
            v = s["veto"][f"R>={rc}"]["all"]; kg += v["genuine_keep"]["k"]; ng += v["genuine_keep"]["n"]; ka += v["artefact_leak"]["k"]; na += v["artefact_leak"]["n"]
        P[f"R>={rc}"] = dict(genuine_keep=frac(kg, ng), artefact_leak=frac(ka, na))
    out["pooled_veto_all_pt"] = P
    v5 = P["R>=0.5"]; out["decision"] = dict(rule="95% CP upper limit of artefact leak < 5% and 95% CP lower limit of genuine keep > 90% (pooled, pT>20, R>=0.5)",
        leak_upper95=v5["artefact_leak"]["cp95"][1], keep_lower95=v5["genuine_keep"]["cp95"][0], confirmed=bool(v5["artefact_leak"]["cp95"][1] < 0.05 and v5["genuine_keep"]["cp95"][0] > 0.90))
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    for n, s in out["samples"].items():
        print(n, "events", s["n_events"], "nonprompt photons pT>20:", s["n_nonprompt_photons"], {k: (v["k"], round(v["f"], 3) if v["f"] is not None else None) for k, v in s["classes"].items() if v["k"]})
    print("decision", out["decision"])
if __name__ == "__main__": main()
