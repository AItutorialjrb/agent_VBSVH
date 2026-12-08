#!/usr/bin/env python3
"""Fetch Phase-03 condor outputs from EOS via xrootd (FUSE dir cache can be stale) into a local cache dir.
Usage: p03_fetch.py <cachedir>   (copies everything but the gridpack tarball)"""
import json, os, subprocess, sys
cache=sys.argv[1]; U="root://eosuser.cern.ch/"
man=json.load(open(os.path.join(os.path.dirname(__file__),"..","config","p03_condor_manifest.json")))["jobs"]
LHE={"S_EW_WHjj_Wlnu","S_EW_WHjj_Wtau","H_QCD_WHjj_Wlnu"}
for j in man:
    s=j["sample"]; d=os.path.join(cache,s); os.makedirs(d,exist_ok=True)
    ls=subprocess.run(["xrdfs",U,"ls",j["out"]],capture_output=True,text=True).stdout.split()
    for f in ls:
        b=os.path.basename(f)
        if b.endswith("gridpack_s%d.tar.gz"%j["gseed"]): continue
        if not os.path.exists(os.path.join(d,b)): subprocess.run(["xrdcp","-s",U+f,os.path.join(d,b)])
print("ok")
