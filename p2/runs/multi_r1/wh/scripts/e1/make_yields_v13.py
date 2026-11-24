#!/usr/bin/env python3
"""work/bgmodel/yields_v12.json -> yields_v13.json: VBS-region class nominal/low/high of fake_photon_1, fake_photon_2, nonprompt_lepton replaced by the table_v13 sums (E1-D14/15/16); everything else unchanged (rtau, sample envelopes, PEAK UL sums)."""
import json, numpy as np
W = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/runs/multi_r1/wh"; Y = json.load(open(f"{W}/work/bgmodel/yields_v12.json")); t = np.load(f"{W}/work/sel/table_v13.npz"); meta = json.load(open(f"{W}/work/sel/table_v13_meta.json")); CID = meta["classes"]
for c in ("fake_photon_1", "fake_photon_2", "nonprompt_lepton"):
    m = t["cls"] == CID[c]; d = Y["regions"]["VBS"]["classes"][c]; old = dict(nom=d["nom"], low=d["low"], high=d["high"])
    d.update(nom=float(t["w"][m].sum()), low=float(t["wlo"][m].sum()), high=float(t["whi"][m].sum()), stat=float(np.sqrt((t["w"][m]**2).sum())), v12=old, note="E1 v13: table_v13 sums (VBS block region)")
Y["e1_v13"] = dict(note="classes fake_photon_1, fake_photon_2, nonprompt_lepton from table_v13 (E1-D14/15/16)", K=meta["e1"])
json.dump(Y, open(f"{W}/work/bgmodel/yields_v13.json", "w"), indent=1); print({c: (round(Y['regions']['VBS']['classes'][c]['nom'], 4), round(Y['regions']['VBS']['classes'][c]['low'], 4), round(Y['regions']['VBS']['classes'][c]['high'], 4)) for c in ("fake_photon_1", "fake_photon_2", "nonprompt_lepton")})
