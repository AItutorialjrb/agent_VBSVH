#!/usr/bin/env python3
"""PY8 (LCG_110, 8.317) SM Higgs decay table at mH=125: BR(H->gamma gamma), total width, with the sample cmnd settings (HiggsSM:NLOWidths on) and default.
Output config/p03_py8_hbr.json. Run on the login node (ProcessLevel off, instantaneous)."""
import json, pythia8, os
out={}
for tag,extra in(("NLOWidths_on",["HiggsSM:NLOWidths = on"]),("default",[])):
    p=pythia8.Pythia("",False)
    for s in ["ProcessLevel:all = off","Beams:eCM = 13600","Next:numberCount = 0"]+extra: p.readString(s)
    p.init(); e=p.particleData.particleDataEntryPtr(25)
    ch=[(e.channel(i).product(0),e.channel(i).product(1),e.channel(i).bRatio(),e.channel(i).onMode()) for i in range(e.sizeChannels())]
    d={"mH":e.m0(),"width_GeV":e.mWidth(),"BR_gamgam":sum(c[2] for c in ch if c[0]==22 and c[1]==22),"BR_gg":sum(c[2] for c in ch if c[0]==21 and c[1]==21),"BR_bb":sum(c[2] for c in ch if abs(c[0])==5),"BR_sum":sum(c[2] for c in ch)}
    out[tag]=d; print(tag,d)
out["reference"]={"BR_gamgam_YR4":0.002270,"used_in_ledger":0.002270}
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","config","p03_py8_hbr.json"),"w"),indent=1)
