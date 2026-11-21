#!/usr/bin/env python3
"""E1-P1 tracer: classify every reco Delphes Photon (pT>10, |eta|<2.5; the Photon collection is already isolated: PTRatioMax 0.12 in dR 0.5)
using the FULL generator record (Particle branch) and Photon.Particles (TRefArray of fUniqueID of the particles that deposited energy in the tower).
Usage: e1_trace.py <full.root> <gen.root|-> <out.json> [--pt-min 10] [--thin <thin_full.root>]
Per photon record: file, ev, pt, eta, phi, E, iso, ehad, nref, f_ref = sum E(refs)/E_reco, composition of refs by E (photon-from-hadron, prompt photon, e+-, charged hadron, neutral hadron, mu, other),
 leading-ref pid and its mother pid / first hadron ancestor pid, dR to nearest GenJet (pT>15), GenTruth-proxy R (sum pT of status-1 photons pT>10 |eta|<3 within dR<0.2 / reco pT, as in 05a sec. 1),
 prompt-photon match (dR<0.1 to a prompt-flag gen photon), prompt-lepton match (dR<0.2), class, subclass.
CLASS DEFINITIONS (priority order; fractions are of the energy of the unique referenced particles, E_ref):
 prompt   : reco photon within dR<0.1 of a status-1 photon with prompt flag (no hadron in the mother chain)  -> not a non-prompt photon (counted, not in the fractions)
 e_gamma  : not prompt; a prompt generator e+- (pT>10) within dR<0.2, or e+- carry >= 50 % of E_ref
 artefact : not prompt/e_gamma; f_ref < 0.5 (referenced particles account for < 50 % of the reconstructed energy), or photons-from-hadron carry < 50 % of E_ref (hadron-shower deposit)
 genuine  : photons from hadron decays carry >= 50 % of E_ref and f_ref >= 0.5   (= the 05a truth label 'genuine in-jet photon' plus the f_gamma condition)
   subclass pi0 (111) / eta (221) / other hadron decay (omega, eta', K0, Sigma0, Lambda..., heavy-flavour hadron daughters whose direct mother is not pi0/eta)
 other    : everything else (e.g. muon bremsstrahlung, photons with no referenced particle, prompt-by-record photons failing the dR<0.1 match)
Particles: hadron = |pid|>100, not 2212, not a diquark (4 digits with tens digit 0)."""
import sys, json, numpy as np, uproot, awkward as ak

def dphi(a, b): return (a-b+np.pi) % (2*np.pi)-np.pi
def is_hadron(pid):
    a = abs(pid)
    return a > 100 and a != 2212 and not (a > 1000 and (a//10) % 10 == 0)

def main(argv):
    full, gen, out = argv[:3]; ptmin = 10.0; thin = None
    if "--pt-min" in argv: ptmin = float(argv[argv.index("--pt-min")+1])
    if "--thin" in argv: thin = argv[argv.index("--thin")+1]
    T = uproot.open(full)["Delphes"]; N = T.num_entries
    ph = T.arrays(["Photon.PT", "Photon.Eta", "Photon.Phi", "Photon.E", "Photon.IsolationVarRhoCorr", "Photon.EhadOverEem", "Photon.Particles",
                   "GenJet.PT", "GenJet.Eta", "GenJet.Phi"], library="ak")
    cand = ak.to_numpy(ak.sum((ph["Photon.PT"] > ptmin) & (abs(ph["Photon.Eta"]) < 2.5), axis=1) > 0)
    G = uproot.open(gen)["GenTruth"].arrays(["gph_pt", "gph_eta", "gph_phi", "gph_prompt", "glep_pt", "glep_eta", "glep_phi", "glep_pid", "glep_prompt", "n_prompt_photons"], library="ak") if gen != "-" else None
    rows = []; evsel = np.nonzero(cand)[0]
    name = full.split("/")[-1]
    STEP = 400
    for c0 in range(0, len(evsel), STEP):
        ev = evsel[c0:c0+STEP]
        lo, hi = int(ev[0]), int(ev[-1])+1
        P = T.arrays(["Particle.fUniqueID", "Particle.PID", "Particle.Status", "Particle.M1", "Particle.E", "Particle.Charge"], entry_start=lo, entry_stop=hi, library="ak")
        for i in ev:
            j = int(i)-lo
            uid = ak.to_numpy(P["Particle.fUniqueID"][j]); pid = ak.to_numpy(P["Particle.PID"][j]); m1 = ak.to_numpy(P["Particle.M1"][j]); pE = ak.to_numpy(P["Particle.E"][j]); chg = ak.to_numpy(P["Particle.Charge"][j])
            u2k = {int(u): k for k, u in enumerate(uid)}
            gp = list(zip(G["gph_pt"][i], G["gph_eta"][i], G["gph_phi"][i], G["gph_prompt"][i])) if G is not None else []
            gl = [(e, p, q, d) for e, p, q, d, r in zip(G["glep_eta"][i], G["glep_phi"][i], G["glep_pt"][i], G["glep_pid"][i], G["glep_prompt"][i]) if r and q > 10] if G is not None else []
            gj = [(e, p) for q, e, p in zip(ph["GenJet.PT"][i], ph["GenJet.Eta"][i], ph["GenJet.Phi"][i]) if q > 15]
            for k in range(len(ph["Photon.PT"][i])):
                q, e, p, E = (float(ph["Photon.PT"][i][k]), float(ph["Photon.Eta"][i][k]), float(ph["Photon.Phi"][i][k]), float(ph["Photon.E"][i][k]))
                if q <= ptmin or abs(e) >= 2.5: continue
                tr = ph["Photon.Particles"][i][k]; refs = set()
                for x in ak.to_list(tr.refs) if hasattr(tr, "refs") else []:
                    kk = u2k.get(int(x))
                    if kk is not None: refs.add(kk)
                refs = sorted(refs); Eref = float(sum(pE[kk] for kk in refs))
                comp = dict(g_had=0.0, g_prompt=0.0, e=0.0, chh=0.0, neh=0.0, mu=0.0, oth=0.0); lead = None; Emax = -1.0
                for kk in refs:
                    # first hadron ancestor (None if prompt chain) and direct mother
                    a = int(m1[kk]); anc = None; guard = 0
                    while a >= 0 and guard < 500:
                        if is_hadron(int(pid[a])): anc = int(pid[a]); break
                        a = int(m1[a]); guard += 1
                    mom = int(pid[int(m1[kk])]) if m1[kk] >= 0 else 0
                    ap = abs(int(pid[kk])); en = float(pE[kk])
                    if ap == 22: key = "g_had" if anc is not None else "g_prompt"
                    elif ap == 11: key = "e"
                    elif ap == 13: key = "mu"
                    elif ap > 100 and chg[kk] != 0: key = "chh"
                    elif ap > 100: key = "neh"
                    else: key = "oth"
                    comp[key] += en
                    if en > Emax: Emax = en; lead = dict(pid=int(pid[kk]), mom=mom, anc=anc, E=en, key=key)
                fr = {kk: (v/Eref if Eref > 0 else 0.0) for kk, v in comp.items()}
                f_ref = Eref/E
                dRg = [float(np.hypot(e-ge, dphi(p, gf))) for _, ge, gf, _ in gp]
                R = float(sum(gq for (gq, ge, gf, _), d in zip(gp, dRg) if d < 0.2))/q
                promptm = any(pr and d < 0.1 for (_, _, _, pr), d in zip(gp, dRg))
                lepm = [d_ for d_ in gl if np.hypot(e-d_[0], dphi(p, d_[1])) < 0.2]
                dRjet = float(min([np.hypot(e-je, dphi(p, jp)) for je, jp in gj] or [99.0]))
                if promptm: cl, sub = "prompt", ""
                elif any(abs(d_[3]) == 11 for d_ in lepm) or fr["e"] >= 0.5: cl, sub = "e_gamma", ""
                elif f_ref < 0.5 or fr["g_had"] < 0.5:
                    cl = "artefact"
                    sub = "no_refs" if not refs else ("charged_hadron" if fr["chh"] >= 0.5 else "neutral_hadron" if fr["neh"] >= 0.5 else "photon_underfill" if (f_ref < 0.5 and fr["g_had"] + fr["g_prompt"] >= 0.5) else "mixed")
                elif fr["g_had"] >= 0.5:
                    cl = "genuine"; ph_ref = [kk for kk in refs if abs(int(pid[kk])) == 22]
                    lg = max(ph_ref, key=lambda kk: pE[kk]); mom = abs(int(pid[int(m1[lg])])) if m1[lg] >= 0 else 0
                    sub = "pi0" if mom == 111 else "eta" if mom == 221 else "other_hadron"
                else: cl, sub = "other", "mu_brem" if fr["mu"] >= 0.5 else "other"
                rows.append(dict(file=name, ev=int(i), pt=q, eta=e, phi=p, E=E, iso=float(ph["Photon.IsolationVarRhoCorr"][i][k]), ehad=float(ph["Photon.EhadOverEem"][i][k]),
                                 nref=len(refs), f_ref=f_ref, comp=fr, lead=lead, dRjet=dRjet, R=R, prompt_match=bool(promptm), lep_match=bool(lepm), cls=cl, sub=sub,
                                 npr=int(G["n_prompt_photons"][i]) if G is not None else -1))
    json.dump(dict(file=name, n_events=int(N), n_candidate_events=int(len(evsel)), photons=rows), open(out, "w"))
    if thin and len(evsel):
        import ROOT
        keep = sorted(set(r["ev"] for r in rows if r["cls"] not in ("prompt", "e_gamma")))
        if not keep: return
        fi = ROOT.TFile.Open(full); t = fi.Get("Delphes"); el = ROOT.TEntryList("el", "el")
        for k in keep: el.Enter(k)
        t.SetEntryList(el); fo = ROOT.TFile(thin, "RECREATE"); t2 = t.CopyTree(""); t2.Write(); fo.Close(); fi.Close()
    print(name, "events", N, "candidate events", len(evsel), "photons", len(rows))

if __name__ == "__main__":
    main(sys.argv[1:])
