#!/usr/bin/env python3
"""Phase-03 sigma / BR / normalisation closure. Usage: p03_closure.py <cachedir>  -> config/p03_closure.json, work/p03/closure_table.md"""
import json, os, sys, gzip, re, glob
cache=sys.argv[1]; WH=os.path.join(os.path.dirname(__file__),"..")
led=json.load(open(f"{WH}/config/phase02_ledger.json")); br=json.load(open(f"{WH}/config/br_ledger.json"))
# P01 direct LO values [fb] (work/p01/phase01_numbers.md): (value, err)
P01={"S_EW_WHjj_Wlnu":(28.099,0.103),"H_QCD_WHjj_Wlnu":((165.17+101.30)*0.222274,0.9*0.222274)}
man=json.load(open(f"{WH}/config/p03_condor_manifest.json"))["jobs"]
out={}; rows=[]
for j in man:
    s=j["sample"]; d=f"{cache}/{s}"; r={"sample":s,"gseed":j["gseed"],"eseed":j["eseed"]}
    st=glob.glob(f"{d}/*_status.txt")
    if st:
        t=open(st[0]).read(); m=re.search(r"rc=(\d+) wall_s=(\d+)",t); r["gridpack_rc"]=int(m[1]); r["gridpack_wall_s"]=int(m[2])
        m=re.search(r"Cross-section :\s+(\S+) \+- (\S+) pb",t)
        if m: r["sig_int_fb"]=float(m[1])*1e3; r["sig_int_err_fb"]=float(m[2])*1e3
    js=glob.glob(f"{d}/*_s{j['eseed']}.json")
    if js:
        q=json.load(open(js[0])); r.update(n_lhe=q["n_lhe"],n_delphes=q["n_delphes"],t_gp_s=q["t_gridpack_s"],t_py8_s=q["t_py8_delphes_s"],gridpack_sha=q["gridpack_sha256"][:12])
        x=q["lhe_init_xsec_pb_err_pb_max_lprup"].split(); r["sig_lhe_firstproc_fb"]=float(x[0])*1e3
        lh=glob.glob(f"{d}/*.lhe.gz")
        if lh:   # sum over all <init> process lines (add process -> several lines)
            procs=[]; inn=False
            for line in gzip.open(lh[0],"rt"):
                if line.startswith("<init>"): inn=True; k=-1; continue
                if line.startswith("</init>"): break
                if inn:
                    k+=1
                    if k>=1 and not line.lstrip().startswith(("<","#")): procs.append([float(v) for v in line.split()[:2]])
            r["n_proc_lines"]=len(procs); r["sig_lhe_fb"]=sum(p[0] for p in procs)*1e3; r["sig_lhe_err_fb"]=sum(p[1]**2 for p in procs)**0.5*1e3
        m=re.search(r"\|\s+([0-9.e+-]+)\s+([0-9.e+-]+)\s+\|\s*$",q["pythia_sum_line"])
        if m: r["sig_py8_fb"]=float(m[1])*1e12; r["sig_py8_err_fb"]=float(m[2])*1e12   # mb -> fb
    # direct (interactive Phase-01/02 LO run)
    if s in led and led[s].get("sigma_fb") and "short LO" in led[s].get("sigma_source",""): r["sig_direct_fb"]=led[s]["sigma_fb"]
    elif s in P01: r["sig_direct_fb"]=P01[s][0]
    if "sig_direct_fb" in r and "sig_int_fb" in r:
        r["ratio_gp_over_direct"]=r["sig_int_fb"]/r["sig_direct_fb"]
    if "sig_lhe_fb" in r and "sig_py8_fb" in r: r["ratio_py8_over_lhe"]=r["sig_py8_fb"]/r["sig_lhe_fb"]
    if "sig_lhe_fb" in r and "sig_int_fb" in r: r["ratio_lhe_over_int"]=r["sig_lhe_fb"]/r["sig_int_fb"]
    out[s]=r
# charge fraction + flavour from LHE
def lhe_counts(path):
    c={"wp":0,"wm":0,"e":0,"mu":0,"tau":0,"n":0}; inev=False; pids=[]
    for line in gzip.open(path,"rt"):
        if line.startswith("<event>"): inev=True; pids=[]; hdr=True; continue
        if line.startswith("</event>"):
            inev=False; c["n"]+=1
            for p in pids:
                a=abs(p)
                if a in(11,13,15): c[{11:"e",13:"mu",15:"tau"}[a]]+=1; c["wp" if p<0 else "wm"]+=1
            continue
        if inev:
            if hdr: hdr=False; continue
            f=line.split()
            if len(f)>=11 and int(f[1])==1: pids.append(int(f[0]))
    return c
for s in ("S_EW_WHjj_Wlnu","S_EW_WHjj_Wtau","H_QCD_WHjj_Wlnu"):
    p=glob.glob(f"{cache}/{s}/*.lhe.gz")
    if p: out[s]["lhe_charge_flavour"]=lhe_counts(p[0])
json.dump(out,open(f"{WH}/config/p03_closure.json","w"),indent=1)
f=lambda r,k,fmt="%.4g": (fmt%r[k]) if k in r else "n/a"
L=["| sample | sigma gridpack-integ [fb] | sigma LHE init [fb] | sigma PY8 [fb] | direct P01/P02 [fb] | gp/direct | PY8/LHE | N_lhe/N_delphes | gp wall s |","|---|---|---|---|---|---|---|---|---|"]
for s,r in out.items():
    L.append(f"| {s} | {f(r,'sig_int_fb')} +- {f(r,'sig_int_err_fb','%.2g')} | {f(r,'sig_lhe_fb')} +- {f(r,'sig_lhe_err_fb','%.2g')} | {f(r,'sig_py8_fb')} | {f(r,'sig_direct_fb')} | {f(r,'ratio_gp_over_direct','%.3f')} | {f(r,'ratio_py8_over_lhe','%.4f')} | {r.get('n_lhe','n/a')}/{r.get('n_delphes','n/a')} | {r.get('gridpack_wall_s','n/a')} |")
open(f"{WH}/work/p03/closure_table.md","w").write("\n".join(L)+"\n"); print("\n".join(L))
