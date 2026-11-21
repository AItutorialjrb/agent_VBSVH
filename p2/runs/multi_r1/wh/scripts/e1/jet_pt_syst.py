#!/usr/bin/env python3
"""F10: effect of the GenJet -> reco-jet pT mismatch on the fake-factor yield. The rate is measured vs GenJet pT and applied to reco jets (the photon-converted jet is removed from the Jet collection, so a rate vs reco jet pT cannot be measured).
Variants (cms_skim_v2.py env knobs, rate table B/rates_v2): S0 nominal; S1 lookup pT = pT_reco / r, r ~ N(1, 0.15) (rms 0.12-0.17 from FORMAT sec. 6a); S2 lookup scale 1.05; S3 lookup scale 0.95 (mean reco/Gen 0.98-1.05).
Same first NF files of Wa13 and Zlla13; ratio S/S0 of the kind-1 yield per channel.  Usage: jet_pt_syst.py <out.json> [NF]"""
import sys, os, json, subprocess, glob, numpy as np
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; P = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/e1"; NF = int(sys.argv[2]) if len(sys.argv) > 2 else 20
VAR = {"S0": {}, "S1": {"E1_JSMEAR": "0.15"}, "S2": {"E1_JSCALE": "1.05"}, "S3": {"E1_JSCALE": "0.95"}}; res = {}
for s in ("Wa13", "Zlla13"):
    files = sorted(glob.glob(f"{P}/{s}/{s}_s*[0-9].root"))[:NF]
    for v, env in VAR.items():
        acc = np.zeros(4)
        for f in files:
            o = f"{W}/work/e1/p2diag/jvar/{v}/{s}/{os.path.basename(f)[:-5]}.npz"; os.makedirs(os.path.dirname(o), exist_ok=True)
            if not os.path.exists(o): subprocess.run(["bash", f"{W}/scripts/envrun.sh", "python3", "-P", f"{W}/scripts/e1/cms_skim_v2.py", s, f, o, "--rates", f"{W}/work/e1/p2/rates_v2/rate_B.json"], env={**os.environ, **env}, check=True, capture_output=True)
            z = np.load(o); m = z["kind"] == 1
            for c in range(4): acc[c] += float((z["w"][m & (z["chan"] == c)]*z["f"][m & (z["chan"] == c)][:, 0]).sum())
        res.setdefault(s, {})[v] = acc.tolist()
    print(s, {v: np.round(np.array(res[s][v])/np.array(res[s]["S0"]), 3).tolist() for v in VAR}, flush=True)
tot = {v: float(sum(res[s][v][c] for s in res for c in (0, 1))/sum(res[s]["S0"][c] for s in res for c in (0, 1))) for v in VAR}
res["ratio_W_channels"] = tot; res["rel_syst"] = float(max(abs(tot[v]-1) for v in ("S1", "S2", "S3"))); json.dump(res, open(sys.argv[1], "w"), indent=1); print(tot, res["rel_syst"])
