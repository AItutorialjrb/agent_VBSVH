#!/usr/bin/env python3
"""E1-D13(b): jet-threshold / photon-pT-check coverage of the fake-factor model. Variants (env knobs of cms_skim_var.py): V0 nominal (jets>25, photon q=x*pT_jet>20 required), V1 no redundant q>20 check, V2 jets>20 (rate of the 25-35 bin extrapolated),
V3 both. Same files, table B; reports the ratio V/V0 of the kind-1 FF yield per channel (sum over the first NF files of Wa13 and Zlla13).  Usage: b_coverage.py <out.json> [NF]"""
import sys, os, json, subprocess, glob, numpy as np
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; P = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/e1"; NF = int(sys.argv[2]) if len(sys.argv) > 2 else 20
VAR = {"V0": {}, "V1": {"E1_NOCHKQ": "1"}, "V2": {"E1_JETPT": "20"}, "V3": {"E1_JETPT": "20", "E1_NOCHKQ": "1"}}
res = {}
for s in ("Wa13", "Zlla13"):
    files = sorted(glob.glob(f"{P}/{s}/{s}_s*[0-9].root"))[:NF]
    for v, env in VAR.items():
        acc = np.zeros(4); n = 0
        for f in files:
            o = f"{W}/work/e1/p2diag/var/{v}/{s}/{os.path.basename(f)[:-5]}.npz"; os.makedirs(os.path.dirname(o), exist_ok=True)
            if not os.path.exists(o): subprocess.run(["bash", f"{W}/scripts/envrun.sh", "python3", "-P", f"{W}/scripts/e1/cms_skim_var.py", s, f, o, "--rates", f"{W}/work/e1/p2/rates/rate_B.json"], env={**os.environ, **env}, check=True, capture_output=True)
            z = np.load(o); m = z["kind"] == 1
            for c in range(4): acc[c] += float((z["w"][m & (z["chan"] == c)]*z["f"][m & (z["chan"] == c)][:, 0]).sum())
        res.setdefault(s, {})[v] = acc.tolist()
    print(s, {v: np.round(np.array(res[s][v])/np.array(res[s]["V0"]), 3).tolist() for v in VAR}, flush=True)
json.dump(res, open(sys.argv[1], "w"), indent=1)
