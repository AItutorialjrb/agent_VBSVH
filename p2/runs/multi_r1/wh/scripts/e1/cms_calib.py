#!/usr/bin/env python3
"""E1-P2: aggregate cms_skim.py outputs into predicted misidentified-jet yields per CMS channel at 137 fb-1 and the calibration factor c (E1_plan sec. 3).
Usage: cms_calib.py <skim_root_dir> <jobjson_root_dir> <out.json>
 skim_root_dir/<sample>/*.npz|json (cms_skim.py), jobjson_root_dir/<sample>/*_s<seed>.json (job metadata: n_lhe).  Samples and k (external BR factors, applied once):
 Wa13 1, Zlla13 1, Wjj13 1, Zjj13 1, tta1l13 WF*WHAD=0.970555, tta2l13 WF^2.  yield(S) = L*1e3*k*sum(w_pb*f)/N_gen ; MC stat = L*1e3*k/N_gen * sqrt(sum (w f)^2).
Per channel: FF nominal (kinds 1+2, f[0]), rate-stat up/dn (f[1], f[2], fully correlated), artefact-included rate (f[3]), veto 0.3/0.7, DIRECT genuine (kind 3), DIRECT incl. artefacts (kind 4); raw row counts and N_eff = (sum w)^2/sum w^2.
CMS (arXiv:2105.12780 Table 2, printed p. 9, PDF p. 11; HEPData ins1865855 Fig. 2 'Misid. jets' sums): N, stat, syst per channel; c = N_CMS/Y (c uncertainty components kept separate).
E1-D1 check: MC stat (and rate-stat) of Y vs 1/3 of the CMS total (stat (+) syst)."""
import sys, os, json, glob, re, numpy as np
L137 = 137.0; WF = 0.960076; WHAD = 0.970555/WF
KF = {"Wa13": 1.0, "Zlla13": 1.0, "Wjj13": 1.0, "Zjj13": 1.0, "tta1l13": WF*WHAD, "tta2l13": WF*WF}
HEPDATA = {"enugg": "WHROOT/work/e1/hepdata/Figure_2_upper_left.json", "munugg": "WHROOT/work/e1/hepdata/Figure_2_upper_right.json", "eegg": "WHROOT/work/e1/hepdata/Figure_2_bottom_left.json", "mumugg": "WHROOT/work/e1/hepdata/Figure_2_bottom_right.json"}
HEPDATA = {k: v.replace("WHROOT", "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh") for k, v in HEPDATA.items()}
CH = ["enugg", "munugg", "eegg", "mumugg"]
CMS = {"enugg": (918.0, 23.0, 180.0), "munugg": (1441.0, 27.0, 280.0), "eegg": (42.0, 4.0, 9.0), "mumugg": (98.0, 5.0, 27.0)}
EDGES = [0, 40, 80, 180, 1e9]   # HEPData Figure 2 x values 20/60/130/240 are bin centres (checked on the paper figure, printed p. 7): edges 0,40,80,180,300(+overflow: HEPData sums reproduce Table 2)
FN = ["nom", "up", "dn", "all", "r03", "r07"]
def main():
    skim, meta, out = sys.argv[1:4]; R = {}; cut = {}
    RT = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None   # rate table used by the skim (needed for the bin-by-bin (uncorrelated) rate-stat propagation)
    PTE = np.array(RT['pt_edges']) if RT else None
    for sd in sorted(glob.glob(skim + "/*/")):
        s = os.path.basename(sd.rstrip("/"))
        if s not in KF: continue
        ngen = 0; files = 0; acc = {c: {k: dict(sy=0.0, sy2=0.0, n=0, sw=0.0, sw2=0.0, h=np.zeros(4), h2=np.zeros(4), yb=np.zeros((2, 6))) for k in ("ff_nom", "ff_up", "ff_dn", "ff_all", "ff_r03", "ff_r07", "dir_gen", "dir_all")} for c in range(4)}; cf = {}
        for jf in sorted(glob.glob(sd + "*.json")):
            j = json.load(open(jf)); m = re.search(r"_s(\d+)\.json", jf); seed = m.group(1)
            mj = json.load(glob.glob(f"{meta}/{s}/{s}_s{seed}.json")[0] and open(glob.glob(f"{meta}/{s}/{s}_s{seed}.json")[0])); ngen += mj["n_lhe"]; files += 1
            for k, v in j["cutflow"].items():
                if isinstance(v, list): cf.setdefault(k, [0, 0.0]); cf[k][0] += v[0]; cf[k][1] += v[1]
            z = np.load(jf[:-5] + ".npz")
            for c in range(4):
                for kind, keys in ((1, ("nom", "up", "dn", "all", "r03", "r07")), (2, ("nom", "up", "dn", "all", "r03", "r07")), (3, ("gen",)), (4, ("all",))):
                    m_ = (z["chan"] == c) & (z["kind"] == kind)
                    if not m_.any(): continue
                    w = z["w"][m_]
                    if kind == 1 and RT is not None:
                        kk = np.argmax(z["ph"][m_][:, :, 4], axis=1); jpt = z["ph"][m_][np.arange(m_.sum()), kk, 4]; jeta = z["ph"][m_][np.arange(m_.sum()), kk, 1]; ib = np.clip(np.digitize(jpt, PTE)-1, 0, 5); ie = (np.abs(jeta) >= 1.5).astype(int)
                        np.add.at(acc[c]["ff_nom"]["yb"], (ie, ib), w*z["f"][m_][:, 0])
                    if kind in (1, 2):
                        for ik, key in enumerate(("nom", "up", "dn", "all", "r03", "r07")):
                            a = acc[c]["ff_" + key]; wf = w*z["f"][m_][:, ik]; a["h"] += np.histogram(z["ptgg"][m_], bins=EDGES, weights=wf)[0]; a["h2"] += np.histogram(z["ptgg"][m_], bins=EDGES, weights=wf**2)[0]; a["sy"] += wf.sum(); a["sy2"] += (wf**2).sum(); a["n"] += int(m_.sum()); a["sw"] += w.sum(); a["sw2"] += (w**2).sum()
                    else:
                        a = acc[c]["dir_gen" if kind == 3 else "dir_all"]; a["h"] += np.histogram(z["ptgg"][m_], bins=EDGES, weights=w)[0]; a["h2"] += np.histogram(z["ptgg"][m_], bins=EDGES, weights=w**2)[0]; a["sy"] += w.sum(); a["sy2"] += (w**2).sum(); a["n"] += int(m_.sum()); a["sw"] += w.sum(); a["sw2"] += (w**2).sum()
        sc = L137*1e3*KF[s]/max(ngen, 1); R[s] = dict(n_files=files, n_gen=ngen, k=KF[s], channels={CH[c]: {k: dict(y=a["sy"]*sc, mc=np.sqrt(a["sy2"])*sc, n_rows=a["n"], n_eff_w=(a["sw"]**2/a["sw2"] if a["sw2"] > 0 else 0.0), yb=(a["yb"]*sc).tolist(), h=(a["h"]*sc).tolist(), h2=(a["h2"]*sc*sc).tolist()) for k, a in acc[c].items()} for c in range(4)}); cut[s] = cf
    res = {"lumi_fb": L137, "samples": R, "cutflow": cut, "channels": {}}
    for ci, ch in enumerate(CH):
        D = {}
        for key in ("ff_nom", "ff_up", "ff_dn", "ff_all", "ff_r03", "ff_r07", "dir_gen", "dir_all"):
            y = sum(R[s]["channels"][ch][key]["y"] for s in R); mc = np.sqrt(sum(R[s]["channels"][ch][key]["mc"]**2 for s in R)); D[key] = dict(y=float(y), mc=float(mc), raw_rows=int(sum(R[s]["channels"][ch][key]["n_rows"] for s in R)))
        n, st, sy = CMS[ch]; tot = np.hypot(st, sy); D["cms"] = dict(N=n, stat=st, syst=sy, total=float(tot))
        yn = D["ff_nom"]["y"]; rstat = 0.5*(D["ff_up"]["y"]-D["ff_dn"]["y"])   # fully correlated up/dn (conservative)
        if RT is not None:   # bin-by-bin independent rate statistics (kind-1 rows only; two-fake rows are < 1 % of the yield and keep the correlated treatment)
            yb = np.sum([np.array(R[s_]["channels"][ch]["ff_nom"]["yb"]) for s_ in R], axis=0); nomr = np.array(RT["nom_W"]); er = 0.5*(np.array(RT["up_W"])-np.array(RT["dn_W"]))
            rq = float(np.sqrt(np.sum((yb*np.where(nomr > 0, er/np.maximum(nomr, 1e-12), 0.0))**2))); D["rate_stat_quad"] = rq; rstat = rq
        D["e1d1"] = dict(mc_stat_rel=D["ff_nom"]["mc"]/yn if yn > 0 else None, rate_stat_rel=rstat/yn if yn > 0 else None, limit_rel=tot/n/3.0,
                         ok=bool(yn > 0 and np.hypot(D["ff_nom"]["mc"], 0.0)/yn <= tot/n/3.0), ok_with_rate_stat=bool(yn > 0 and np.hypot(D["ff_nom"]["mc"], rstat)/yn <= tot/n/3.0))
        for key in ("ff_nom", "dir_gen", "dir_all"):
            y = D[key]["y"]; mc = D[key]["mc"]
            if y > 0:
                c = n/y; D[key]["c"] = dict(c=c, rel_mc=mc/y, rel_cms_stat=st/n, rel_cms_syst=sy/n, rel_rate_stat=(rstat/yn if key == "ff_nom" else 0.0), rel_total=float(np.sqrt((mc/y)**2+(st/n)**2+(sy/n)**2+((rstat/yn)**2 if key == "ff_nom" else 0.0))))
        # pT(gamma gamma) shape vs HEPData Fig. 2 'Misid. jets' (4 bins): c_b = CMS_b / pred_b  (pred_b = sum over samples)
        HD = json.load(open(HEPDATA[ch])); hb = [float(v["y"][-1]["value"]) for v in HD["values"]]; hs = [float(v["y"][-1]["errors"][0]["symerror"]) for v in HD["values"]]
        pb = np.sum([R[s_]["channels"][ch]["ff_nom"]["h"] for s_ in R], axis=0); pe = np.sqrt(np.sum([R[s_]["channels"][ch]["ff_nom"]["h2"] for s_ in R], axis=0))
        D["shape"] = dict(edges=EDGES[:-1]+[300.0], cms=hb, cms_stat=hs, pred=pb.tolist(), pred_mc=pe.tolist(), c_bin=[(hb[b]/pb[b] if pb[b] > 0 else None) for b in range(4)], pred_frac=(pb/pb.sum()).tolist() if pb.sum() > 0 else None, cms_frac=[x/sum(hb) for x in hb])
        res["channels"][ch] = D
    # combination: weighted mean of c over channels, scale factor if chi2/ndof > 1
    for key in ("ff_nom", "dir_gen", "dir_all"):
        cs = [(ch, res["channels"][ch][key]["c"]) for ch in CH if "c" in res["channels"][ch][key]]
        if len(cs) < 2: continue
        cv = np.array([c["c"] for _, c in cs]); ce = np.array([c["c"]*c["rel_total"] for _, c in cs]); wgt = 1/ce**2; cm = float((cv*wgt).sum()/wgt.sum()); em = float(1/np.sqrt(wgt.sum())); chi2 = float((((cv-cm)/ce)**2).sum()); nd = len(cs)-1
        res.setdefault("combined", {})[key] = dict(c=cm, err_naive=em, chi2=chi2, ndof=nd, scale=float(np.sqrt(max(chi2/nd, 1.0))), err_scaled=em*float(np.sqrt(max(chi2/nd, 1.0))), channels=[ch for ch, _ in cs], spread_max_rel=float(np.max(np.abs(cv/cm-1))))
        for grp, chs in (("W", ["enugg", "munugg"]), ("Z", ["eegg", "mumugg"])):
            sel = [(ch, c) for ch, c in cs if ch in chs]
            if len(sel) == 2:
                cv2 = np.array([c["c"] for _, c in sel]); ce2 = np.array([c["c"]*c["rel_total"] for _, c in sel]); w2 = 1/ce2**2; cm2 = float((cv2*w2).sum()/w2.sum()); chi = float((((cv2-cm2)/ce2)**2).sum())
                res["combined"][key]["c_" + grp] = dict(c=cm2, err_naive=float(1/np.sqrt(w2.sum())), chi2=chi, ndof=1)
    json.dump(res, open(out, "w"), indent=1)
    for ch in CH:
        d = res["channels"][ch]; print(ch, "FF nom %.1f +- %.1f (rate stat %.1f) | direct gen %.1f +- %.1f (rows %d) | all %.1f | CMS %.0f | c_FF %s | E1-D1 ok %s" % (d["ff_nom"]["y"], d["ff_nom"]["mc"], 0.5*(d["ff_up"]["y"]-d["ff_dn"]["y"]), d["dir_gen"]["y"], d["dir_gen"]["mc"], d["dir_gen"]["raw_rows"], d["dir_all"]["y"], d["cms"]["N"], ("%.3f" % d["ff_nom"]["c"]["c"]) if "c" in d["ff_nom"] else "-", d["e1d1"]["ok_with_rate_stat"]))
    print(res.get("combined", {}).get("ff_nom"))
if __name__ == "__main__": main()
