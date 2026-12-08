#!/usr/bin/env python3
"""Coverage test for reuse of FROZEN ZH samples as WH backgrounds (ZHjj / Zgg jj with one lost lepton, Z->tautau).
Read-only on production/{v1,final}. Selection = WH-like pre-selection (exactly 1 lepton pT>25, MET>MET_CUT, >=2 photons pT>20 in acceptance,
>=2 jets pT>25 with mjj>500 & |deta|>2.5; b-veto not applied). Reports weighted fractions and sigma*BR*L yields (events at 500/fb) for
a subset of ROOT files.  usage: zh_lostlepton.py <sample_dir> <glob_prefix> <sigma_fb> <k_BR> <nfiles> <out.json> [MET_CUT=30]"""
import sys, glob, json, numpy as np, awkward as ak, uproot
d, pre, sigma, k, nf, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
MET = float(sys.argv[7]) if len(sys.argv) > 7 else 30.0
files = sorted(f for f in glob.glob(f"{d}/{pre}_s*.root") if not f.endswith("_gen.root"))[:nf]
tot = 0; c = dict(one_lep=0, met=0, gg=0, jj=0, vbs=0, nlep_eq1_noMET=0); n_lost_gen = 0
acc = lambda e: (abs(e) < 2.5) & ~((abs(e) > 1.4442) & (abs(e) < 1.566))
for f in files:
    t = uproot.open(f)["Delphes"]; N = t.num_entries; tot += N
    g = lambda k_: t[k_].array(library="ak")
    ne = ak.sum((g("Electron/Electron.PT") > 25) & (abs(g("Electron/Electron.Eta")) < 2.5), axis=1)
    nm = ak.sum((g("Muon/Muon.PT") > 25) & (abs(g("Muon/Muon.Eta")) < 2.4), axis=1)
    one = (ne + nm) == 1
    met = g("MissingET/MissingET.MET")[:, 0]
    pp, pe = g("Photon/Photon.PT"), g("Photon/Photon.Eta")
    gg = ak.sum((pp > 20) & acc(pe), axis=1) >= 2
    jp, je, jf = g("Jet/Jet.PT"), g("Jet/Jet.Eta"), g("Jet/Jet.Phi")
    ok = (jp > 25) & (abs(je) < 4.7)
    jp, je, jf = jp[ok], je[ok], jf[ok]
    o = ak.argsort(jp, ascending=False); jp, je, jf = jp[o], je[o], jf[o]
    two = ak.num(jp) >= 2
    jp2, je2, jf2 = (ak.fill_none(ak.pad_none(x, 2)[:, :2], 0.0) for x in (jp, je, jf))
    jp2, je2, jf2 = (ak.to_numpy(x) for x in (jp2, je2, jf2))
    px = jp2*np.cos(jf2); py = jp2*np.sin(jf2); pz = jp2*np.sinh(je2); E = jp2*np.cosh(je2)
    mjj = np.sqrt(np.maximum(E.sum(1)**2 - px.sum(1)**2 - py.sum(1)**2 - pz.sum(1)**2, 0))
    vbs = ak.to_numpy(two) & (mjj > 500) & (abs(je2[:, 0]-je2[:, 1]) > 2.5)
    one, met, gg = ak.to_numpy(one), ak.to_numpy(met), ak.to_numpy(gg)
    c["nlep_eq1_noMET"] += int(one.sum())
    c["one_lep"] += int((one & gg).sum()); c["met"] += int((one & gg & (met > MET)).sum())
    c["gg"] += int(gg.sum()); c["jj"] += int((one & gg & (met > MET) & ak.to_numpy(two)).sum()); c["vbs"] += int((one & gg & (met > MET) & vbs).sum())
L = 500.0
res = {"sample_dir": d, "prefix": pre, "nfiles": len(files), "N_events_used": tot, "MET_cut": MET, "counts": c, "sigma_fb": sigma, "k_BR": k,
       "events_per_gen_event_at_500": sigma*k*L/tot if tot else None,
       "yield_500_vbs": c["vbs"]*sigma*k*L/tot if tot else None,
       "yield_500_vbs_err": float(np.sqrt(max(c["vbs"], 0)))*sigma*k*L/tot if tot else None,
       "yield_500_1lep_gg_met_jj": c["jj"]*sigma*k*L/tot if tot else None}
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))
