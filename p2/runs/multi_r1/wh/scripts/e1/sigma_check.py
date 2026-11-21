#!/usr/bin/env python3
"""E1 normalisation check (F3/F4): sigma_eff = sum(Event.Weight[pb]) / N_LHE_generated over all delivered files of a P2 sample (the only normalisation used), vs the LHE-init sigma (information only) and the fraction of events delivered (matching acceptance).
Usage: sigma_check.py <skimdir_with_sample_subdirs> <out.json>"""
import sys, json, glob, os, re
P = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2/production/e1"; out = {}
for sd in sorted(glob.glob(sys.argv[1] + "/*/")):
    s = os.path.basename(sd.rstrip("/")); sw = nl = nd = 0.0; nf = 0; xs = []
    for jf in sorted(glob.glob(sd + "*.json")):
        j = json.load(open(jf)); seed = re.search(r"_s(\d+)\.json", jf).group(1); m = json.load(open(f"{P}/{s}/{s}_s{seed}.json"))
        sw += j["cutflow"]["all"][1]; nd += j["cutflow"]["all"][0]; nl += m["n_lhe"]; nf += 1; xs.append(float(m["lhe_init_xsec_pb_err_pb_max_lprup"].split()[0]))
    out[s] = dict(n_files=nf, n_lhe=nl, n_delphes=nd, sum_w_pb=sw, sigma_eff_pb=sw/nl, lhe_init_sigma_mean_pb_info_only=sum(xs)/len(xs), accepted_fraction=nd/nl)
    print(s, "files", nf, "N_LHE", int(nl), "N_Delphes", int(nd), "sum(w)/N = %.4g pb" % (sw/nl), "(LHE-init mean %.4g pb, info only), accepted %.3f" % (sum(xs)/len(xs), nd/nl))
json.dump(out, open(sys.argv[2], "w"), indent=1)
