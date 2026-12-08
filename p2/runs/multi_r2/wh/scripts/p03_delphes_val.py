#!/usr/bin/env python3
"""Phase-03 Delphes (slim_v1 CMS card) object validation + twin checks. Usage: p03_delphes_val.py <cachedir>
Reads <cache>/<sample>/<sample>_s<eseed>.root (+_gen.root GenTruth). Writes config/p03_delphes_val.json and figures/p03_*.{pdf,png}.
Object definitions here are VALIDATION-ONLY (loose); the analysis selection is Phase 05."""
import sys, os, json, glob, numpy as np, uproot, awkward as ak
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
cache=sys.argv[1]; WH=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
man={j["sample"]:j for j in json.load(open(f"{WH}/config/p03_condor_manifest.json"))["jobs"]}
clo=json.load(open(f"{WH}/config/p03_closure.json")) if os.path.exists(f"{WH}/config/p03_closure.json") else {}
FIG=f"{WH}/figures"; os.makedirs(FIG,exist_ok=True)
def save(fig,name): fig.tight_layout(); [fig.savefig(f"{FIG}/{name}.{e}",dpi=130) for e in("pdf","png")]; plt.close(fig)
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
def dR(e1,p1,e2,p2): return np.hypot(e1-e2,dphi(p1,p2))
def load(s):
    d=f"{cache}/{s}"; f=glob.glob(f"{d}/{s}_s{man[s]['eseed']}.root")
    if not f: return None
    br=["Electron.PT","Electron.Eta","Electron.Phi","Muon.PT","Muon.Eta","Muon.Phi","Photon.PT","Photon.Eta","Photon.Phi","Photon.E",
        "Jet.PT","Jet.Eta","Jet.Phi","Jet.Mass","GenJet.PT","GenJet.Eta","GenJet.Phi","GenJet.Mass","MissingET.MET","MissingET.Phi","GenMissingET.MET","GenMissingET.Phi"]
    R=uproot.open(f[0])["Delphes"].arrays(br,library="ak")
    g=glob.glob(f"{d}/{s}_s{man[s]['eseed']}_gen.root"); G=uproot.open(g[0])["GenTruth"].arrays(library="ak") if g else None
    return R,G
def seff(x,q=0.683):
    x=np.sort(x); n=len(x); k=int(np.ceil(q*n)); 
    if n<20: return np.nan,np.nan
    w=x[k-1:]-x[:n-k+1]; i=np.argmin(w); return w[i]/2, 0.5*(x[i]+x[i+k-1])
def gauss(x,a,m,s): return a*np.exp(-0.5*((x-m)/s)**2)
def minv(pt1,eta1,phi1,pt2,eta2,phi2): return np.sqrt(np.maximum(2*pt1*pt2*(np.cosh(eta1-eta2)-np.cos(phi1-phi2)),0))
def jet_clean_mask(R):
    """True for jets with dR>0.4 from every reco photon/electron/muon with pT>20 (Delphes keeps lepton/photon energy in FastJet inputs)"""
    oe=ak.concatenate([R["Photon.Eta"],R["Electron.Eta"],R["Muon.Eta"]],axis=1); op=ak.concatenate([R["Photon.Phi"],R["Electron.Phi"],R["Muon.Phi"]],axis=1); opt=ak.concatenate([R["Photon.PT"],R["Electron.PT"],R["Muon.PT"]],axis=1)
    sel=opt>20; oe,op=oe[sel],op[sel]
    pr=ak.cartesian([R["Jet.Eta"],R["Jet.Phi"]],axis=1,nested=True) if False else None
    je,jp=R["Jet.Eta"],R["Jet.Phi"]
    de=je[:,:,None]-oe[:,None,:]; dp=(jp[:,:,None]-op[:,None,:]+np.pi)%(2*np.pi)-np.pi
    d=np.sqrt(de**2+dp**2)
    return ak.fill_none(ak.min(d,axis=2,initial=99.0),99.0)>0.4
def lead2(R,pref,ptmin,etamax,extra=None):
    """leading two objects (pT-ordered already in Delphes) passing cuts -> arrays pt,eta,phi (nan if missing)"""
    pt,eta,phi=R[pref+".PT"],R[pref+".Eta"],R[pref+".Phi"]; m=(pt>ptmin)&(abs(eta)<etamax)
    if pref=="Jet": m=m&jet_clean_mask(R)
    if pref=="Photon": m=m&~((abs(eta)>1.4442)&(abs(eta)<1.566))
    pt,eta,phi=pt[m],eta[m],phi[m]; n=ak.num(pt); out=[]
    for k in range(2):
        for a in(pt,eta,phi): out.append(ak.to_numpy(ak.fill_none(ak.pad_none(a,2,clip=True)[:,k],np.nan)))
    return out,ak.to_numpy(n)
res={}; fig_cache={}
def pdet(s):
    L=load(s)
    if L is None: return None
    R,G=L; r={"N":len(R)}
    # leptons
    (l1,l1e,l1p,_,_,_),ne=lead2(R,"Electron",25,2.5); (m1,m1e,m1p,_,_,_),nm=lead2(R,"Muon",25,2.4)
    r["f_ge1_e25"]=float(np.mean(ne>=1)); r["f_ge1_mu25"]=float(np.mean(nm>=1)); r["f_exactly1lep25"]=float(np.mean((ne+nm)==1))
    # photons
    (a1,a1e,a1p,a2,a2e,a2p),nph=lead2(R,"Photon",25,2.5); r["f_ge1_pho25"]=float(np.mean(nph>=1)); r["f_ge2_pho25"]=float(np.mean(nph>=2))
    mgg=minv(a1,a1e,a1p,a2,a2e,a2p); r["mgg"]=mgg
    # jets
    (j1,j1e,j1p,j2,j2e,j2p),nj=lead2(R,"Jet",30,4.7); r["f_ge2_jet30"]=float(np.mean(nj>=2))
    mjj=np.sqrt(np.maximum((np.cosh(0)*0),0)) 
    mjj=minv(j1,j1e,j1p,j2,j2e,j2p)
    # exact mjj with masses ignored (massless approx, adequate for validation)
    r["mjj"]=mjj; r["deta"]=abs(j1e-j2e)
    r["met"]=ak.to_numpy(ak.fill_none(ak.firsts(R["MissingET.MET"]),np.nan)); r["met_phi"]=ak.to_numpy(ak.fill_none(ak.firsts(R["MissingET.Phi"]),np.nan))
    r["gmet"]=ak.to_numpy(ak.fill_none(ak.firsts(R["GenMissingET.MET"]),np.nan)); r["gmet_phi"]=ak.to_numpy(ak.fill_none(ak.firsts(R["GenMissingET.Phi"]),np.nan))
    r["_R"]=R; r["_G"]=G; return r
D={}
for s in man:
    p=pdet(s)
    if p is not None: D[s]=p
out={"samples_loaded":sorted(D)}
# ---------- signal objects ----------
sg="S_EW_WHjj_Wlnu"
if sg in D:
    r=D[sg]; R,G=r["_R"],r["_G"]; o={}
    # photon peak
    m=r["mgg"][~np.isnan(r["mgg"])]; o["N_events"]=r["N"]; o["f_ge2_pho25"]=r["f_ge2_pho25"]
    h,e=np.histogram(m,bins=np.arange(100,150.1,0.5)); c=0.5*(e[1:]+e[:-1])
    sel=(m>115)&(m<135); se,mode=seff(m[sel]); o["mgg_sigma_eff_GeV"]=float(se); o["mgg_n_in_100_150"]=int(len(m))
    try:
        p0=[h.max(),125,1.5]; po,pc=curve_fit(gauss,c[(c>118)&(c<132)],h[(c>118)&(c<132)],p0=p0,sigma=np.sqrt(np.maximum(h[(c>118)&(c<132)],1)))
        o["mgg_gauss_core_mean"]=float(po[1]); o["mgg_gauss_core_sigma"]=float(abs(po[2])); o["mgg_gauss_core_sigma_err"]=float(np.sqrt(pc[2,2]))
    except Exception as ex: po=None; o["fit_error"]=str(ex)
    fig,ax=plt.subplots(figsize=(5.5,4)); ax.errorbar(c,h,np.sqrt(h),fmt="k.",label=f"S_EW_WHjj_Wlnu (N={len(m)} with 2 photons)")
    if po is not None: xx=np.linspace(100,150,400); ax.plot(xx,gauss(xx,*po),"C3-",label=f"Gauss core: {po[1]:.2f} +- {abs(po[2]):.2f} GeV")
    ax.set_xlabel(r"$m_{\gamma\gamma}$ [GeV]"); ax.set_ylabel("events / 0.5 GeV"); ax.legend(fontsize=8); ax.set_title(f"sigma_eff = {se:.2f} GeV (68% interval)",fontsize=9); save(fig,"p03_mgg_signal")
    # lepton efficiency (gen prompt leptons) & photon efficiency (gen prompt photons)
    def eff(kind):
        if kind=="g": gpt,geta,gphi=G.gph_pt,G.gph_eta,G.gph_phi; gs=(G.gph_prompt==1)&(abs(geta)<2.5)&~((abs(geta)>1.4442)&(abs(geta)<1.566)); coll="Photon"; pts=[20,30,40,60,100,1e9]
        else:
            pid=11 if kind=="e" else 13; gpt,geta,gphi=G.glep_pt,G.glep_eta,G.glep_phi; gs=(abs(G.glep_pid)==pid)&(G.glep_prompt==1)&(abs(geta)<(2.5 if kind=="e" else 2.4)); coll="Electron" if kind=="e" else "Muon"; pts=[10,20,30,50,100,1e9]
        num=np.zeros(len(pts)-1); den=np.zeros(len(pts)-1)
        for i in range(len(R)):
            sel=gs[i]
            for pt,eta,phi in zip(ak.to_numpy(gpt[i][sel]),ak.to_numpy(geta[i][sel]),ak.to_numpy(gphi[i][sel])):
                ip=np.searchsorted(pts,pt)-1
                if ip<0: continue
                den[ip]+=1; rp=ak.to_numpy(R[coll+".Eta"][i]); rph=ak.to_numpy(R[coll+".Phi"][i])
                if len(rp) and dR(eta,phi,rp,rph).min()<0.1: num[ip]+=1
        return pts,num,den
    o["object_eff"]={}; fig,ax=plt.subplots(figsize=(5.5,4))
    for k,lab in(("e","electron"),("m","muon"),("g","photon")):
        pts,num,den=eff(k); ef=num/np.maximum(den,1); er=np.sqrt(ef*(1-ef)/np.maximum(den,1))
        o["object_eff"][lab]={"pt_edges":[float(x) for x in pts],"eff":ef.tolist(),"err":er.tolist(),"n_gen":den.tolist()}
        x=np.arange(len(ef)); ax.errorbar(x+{"e":-0.1,"m":0,"g":0.1}[k],ef,er,fmt="o",label=f"{lab} (n_gen={int(den.sum())})")
    ax.set_xticks(np.arange(5)); ax.set_xticklabels(["10-20 / 20-30","20-30 / 30-40","30-50 / 40-60","50-100 / 60-100",">100"],fontsize=7,rotation=15)
    ax.set_xlabel("gen pT bin [GeV] (lep / photon)"); ax.set_ylabel("reco x ID x iso efficiency (dR<0.1)"); ax.set_ylim(0,1.05); ax.legend(fontsize=8); save(fig,"p03_object_eff")
    # MET resolution
    ok=~np.isnan(r["met"])&~np.isnan(r["gmet"]); dx=r["met"]*np.cos(r["met_phi"])-r["gmet"]*np.cos(r["gmet_phi"]); dy=r["met"]*np.sin(r["met_phi"])-r["gmet"]*np.sin(r["gmet_phi"])
    ok&=~np.isnan(dx); bins=[0,25,50,100,1e9]; o["met_res"]=[]
    fig,axs=plt.subplots(1,2,figsize=(9,3.8)); axs[0].hist(r["met"][ok],bins=40,range=(0,300),histtype="step",label="reco MET"); axs[0].hist(r["gmet"][ok],bins=40,range=(0,300),histtype="step",label="GenMissingET"); axs[0].set_xlabel("MET [GeV]"); axs[0].legend(fontsize=8)
    for a,b in zip(bins[:-1],bins[1:]):
        s_=ok&(r["gmet"]>=a)&(r["gmet"]<b); sx,_=seff(dx[s_]); sy,_=seff(dy[s_]); o["met_res"].append({"gen_met_bin":[a,b if b<1e8 else None],"n":int(s_.sum()),"sigma_eff_x":float(sx),"sigma_eff_y":float(sy),"mean_dx":float(np.mean(dx[s_])) if s_.sum() else None})
    xs=[0.5*(a+min(b,200)) for a,b in zip(bins[:-1],bins[1:])]; axs[1].plot(xs,[m_["sigma_eff_x"] for m_ in o["met_res"]],"o-",label="x"); axs[1].plot(xs,[m_["sigma_eff_y"] for m_ in o["met_res"]],"s-",label="y")
    axs[1].set_xlabel("gen MET [GeV]"); axs[1].set_ylabel("sigma_eff of (MET_reco-MET_gen) component [GeV]"); axs[1].legend(fontsize=8); save(fig,"p03_met_resolution")
    ssum=ok; o["met_overall_sigma_eff_x"]=float(seff(dx[ssum])[0]); o["met_overall_sigma_eff_y"]=float(seff(dy[ssum])[0])
    # jets: leading two reco jets matched to GenJets
    resp=[]; mj_r=[]; mj_g=[]
    for i in range(len(R)):
        gj=np.c_[ak.to_numpy(R["GenJet.PT"][i]),ak.to_numpy(R["GenJet.Eta"][i]),ak.to_numpy(R["GenJet.Phi"][i])]
        rj=np.c_[ak.to_numpy(R["Jet.PT"][i]),ak.to_numpy(R["Jet.Eta"][i]),ak.to_numpy(R["Jet.Phi"][i])]
        rj=rj[(rj[:,0]>30)&(abs(rj[:,1])<4.7)][:2]; gj=gj[(gj[:,0]>20)]
        mm=[]
        for jr in rj:
            if len(gj):
                dd=dR(jr[1],jr[2],gj[:,1],gj[:,2]); k=np.argmin(dd)
                if dd[k]<0.3: resp.append((jr[0]/gj[k,0],jr[0],gj[k,0],abs(jr[1]))); mm.append(gj[k])
        if len(mm)==2:
            mj_g.append(minv(mm[0][0],mm[0][1],mm[0][2],mm[1][0],mm[1][1],mm[1][2])); mj_r.append(minv(rj[0][0],rj[0][1],rj[0][2],rj[1][0],rj[1][1],rj[1][2]))
    resp=np.array(resp); o["jet_response"]={}
    for lab,sel in(("central |eta|<2.5",resp[:,3]<2.5),("forward 2.5-4.7",resp[:,3]>=2.5)):
        v=resp[sel,0]; se_,md=seff(v); o["jet_response"][lab]={"n":int(sel.sum()),"median_or_mode":float(md),"mean":float(v.mean()),"sigma_eff":float(se_)}
    mj_r=np.array(mj_r); mj_g=np.array(mj_g); rr=mj_r/mj_g; se_,md=seff(rr); o["mjj_response"]={"n":len(rr),"mean":float(rr.mean()),"sigma_eff":float(se_)}
    fig,axs=plt.subplots(1,3,figsize=(12,3.6)); axs[0].hist(resp[resp[:,3]<2.5,0],bins=40,range=(0.4,1.6),histtype="step",label="|eta|<2.5"); axs[0].hist(resp[resp[:,3]>=2.5,0],bins=40,range=(0.4,1.6),histtype="step",label="2.5<|eta|<4.7"); axs[0].set_xlabel("pT reco / pT gen (leading-2 jets, dR<0.3)"); axs[0].legend(fontsize=8)
    axs[1].hist(rr,bins=40,range=(0.5,1.5),histtype="step"); axs[1].set_xlabel("mjj reco / mjj gen (VBS pair)"); 
    axs[2].hist(r["mjj"][~np.isnan(r["mjj"])],bins=40,range=(0,3000),histtype="step",label="S_EW WHjj"); 
    for b,cc in(("F_QCD_Wgjj_biased","C1"),("F_EW_Wgjj_biased","C2")):
        if b in D: axs[2].hist(D[b]["mjj"][~np.isnan(D[b]["mjj"])],bins=40,range=(0,3000),histtype="step",density=False,label=b,color=cc,weights=np.full(int((~np.isnan(D[b]["mjj"])).sum()),(~np.isnan(r["mjj"])).sum()/max((~np.isnan(D[b]["mjj"])).sum(),1)))
    axs[2].set_xlabel("reco mjj [GeV] (shapes normalised to signal N)"); axs[2].legend(fontsize=7); save(fig,"p03_vbs_jets")
    o["fractions"]={k:r[k] for k in("f_ge1_e25","f_ge1_mu25","f_exactly1lep25","f_ge1_pho25","f_ge2_pho25","f_ge2_jet30")}
    # truth consistency of H decay: all events have 2 prompt photons from H (n_prompt_photons) and mH
    o["gH_m_mean"]=float(np.mean(ak.to_numpy(G.gH_m)[ak.to_numpy(G.gH_m)>0])) if "gH_m" in G.fields else None
    o["f_n_prompt_photons_ge2"]=float(np.mean(ak.to_numpy(G.n_prompt_photons)>=2))
    out["signal"]=o
# ---------- sample overview (all samples) ----------
ov={}
for s,r in D.items():
    G=r["_G"]; R=r["_R"]; d={"N":r["N"]}
    d.update({k:round(r[k],4) for k in("f_ge1_e25","f_ge1_mu25","f_exactly1lep25","f_ge1_pho25","f_ge2_pho25","f_ge2_jet30")})
    d["f_mgg_100_160"]=round(float(np.mean((r["mgg"]>100)&(r["mgg"]<160))),4)
    d["f_mjj_gt500"]=round(float(np.mean(r["mjj"]>500)),4)
    if G is not None:
        # reco photons (pT>25,|eta|<2.5) matched to gen prompt photon within dR<0.1 vs unmatched (fake / non-prompt / FSR-hadronic)
        nm=0; nu=0
        for i in range(len(R)):
            pt=ak.to_numpy(R["Photon.PT"][i]); eta=ak.to_numpy(R["Photon.Eta"][i]); phi=ak.to_numpy(R["Photon.Phi"][i])
            gsel=ak.to_numpy(G.gph_prompt[i]==1); ge=ak.to_numpy(G.gph_eta[i])[gsel]; gp=ak.to_numpy(G.gph_phi[i])[gsel]
            for a,b,c_ in zip(pt,eta,phi):
                if a<25 or abs(b)>2.5: continue
                if len(ge) and dR(b,c_,ge,gp).min()<0.1: nm+=1
                else: nu+=1
        d["n_reco_pho25_matched_prompt"]=nm; d["n_reco_pho25_unmatched"]=nu
    ov[s]=d
out["overview"]=ov
# ---------- twins ----------
twins=[("F_QCD_Wgjj_biased","F_QCD_Wgjj_nomjj"),("F_EW_Wgjj_biased","F_EW_Wgjj_nomjj"),("F_QCD_Zgjj_ll_biased","F_QCD_Zgjj_ll_nomjj")]
tw={}
for b,n in twins:
    if b in D and n in D and b in clo and n in clo and "sig_lhe_fb" in clo[b] and "sig_lhe_fb" in clo[n]:
        t={"sigma_biased_fb":clo[b]["sig_lhe_fb"],"sigma_nomjj_fb":clo[n]["sig_lhe_fb"],"ratio_sigma":clo[b]["sig_lhe_fb"]/clo[n]["sig_lhe_fb"],"cuts":[]}
        for X in (500,600,700,800,1000):
            for name,fn in(("jets: mjj>X & deta>3.0",lambda r:(r["mjj"]>X)&(r["deta"]>3.0)),("jets+objects: + 1 lep25 + >=1 pho25",lambda r:(r["mjj"]>X)&(r["deta"]>3.0)&(r["f_ge1_pho25"]>=0))):
                pass
            def sel(r,X,obj):
                R=r["_R"]; m=(r["mjj"]>X)&(r["deta"]>3.0)
                if obj:
                    (l1,*_),ne=lead2(R,"Electron",25,2.5); (m1,*_),nm=lead2(R,"Muon",25,2.4); (_,),npho=((None,),lead2(R,"Photon",25,2.5)[1])
                    m=m&((ne+nm)>=1)&(npho>=1)
                return m
            for obj in(False,True):
                mb=sel(D[b],X,obj); mn=sel(D[n],X,obj); Nb,Nn=int(mb.sum()),int(mn.sum()); fb_,fn_=Nb/len(mb),Nn/len(mn)
                sb,sn=t["sigma_biased_fb"]*fb_,t["sigma_nomjj_fb"]*fn_; eb=t["sigma_biased_fb"]*np.sqrt(max(Nb,1))/len(mb); en=t["sigma_nomjj_fb"]*np.sqrt(max(Nn,1))/len(mn)
                t["cuts"].append({"X":X,"objects":obj,"N_b":Nb,"N_n":Nn,"sigma_b_fb":sb,"sigma_n_fb":sn,"err_b":eb,"err_n":en,"pull":(sb-sn)/np.hypot(eb,en) if np.hypot(eb,en)>0 else None})
        # diagnosis: parton-level (LHE) mjj of the two final-state jets for events passing reco (mjj>700, deta>3) in the nomjj twin
        import gzip
        def lhe_mjj(path):
            out=[]; inev=False; ps=[]
            for line in gzip.open(path,"rt"):
                if line.startswith("<event>"): inev=True; ps=[]; hdr=True; continue
                if line.startswith("</event>"):
                    inev=False
                    if len(ps)>=2:
                        a=np.array(ps[:2]); s=a[0]+a[1]; out.append(np.sqrt(max(s[3]**2-s[0]**2-s[1]**2-s[2]**2,0)))
                    else: out.append(np.nan)
                    continue
                if inev:
                    if hdr: hdr=False; continue
                    f=line.split()
                    if len(f)>=11 and int(f[1])==1 and (abs(int(f[0]))<=5 or int(f[0])==21): ps.append([float(f[6]),float(f[7]),float(f[8]),float(f[9])] if False else [float(f[6]),float(f[7]),float(f[8]),float(f[9])])
            return np.array(out)
        lh=glob.glob(f"{cache}/{n}/*.lhe.gz")
        if lh:
            mp=lhe_mjj(lh[0]); sel7=(D[n]["mjj"]>700)&(D[n]["deta"]>3.0)
            if len(mp)==len(sel7): t["diag_nomjj_parton_mjj_lt400_frac_given_reco_mjj700_deta3"]=float(np.mean(mp[sel7]<400)); t["diag_nomjj_parton_mjj_lt400_frac_all"]=float(np.mean(mp<400)); t["diag_n_sel"]=int(sel7.sum())
        tw[f"{b}|{n}"]=t
out["twins"]=tw
if tw:
    fig,axs=plt.subplots(1,len(tw),figsize=(4.2*len(tw),3.8),squeeze=False)
    for ax,(k,t) in zip(axs[0],tw.items()):
        for obj,mk in((False,"o"),(True,"s")):
            cs=[c for c in t["cuts"] if c["objects"]==obj]; x=np.array([c["X"] for c in cs])
            ax.errorbar(x-8*obj,[c["sigma_b_fb"] for c in cs],[c["err_b"] for c in cs],fmt=mk+"C0",label=f"biased{' +obj' if obj else ''}",mfc="none" if obj else "C0")
            ax.errorbar(x+8*obj,[c["sigma_n_fb"] for c in cs],[c["err_n"] for c in cs],fmt=mk+"C3",label=f"nomjj{' +obj' if obj else ''}",mfc="none" if obj else "C3")
        ax.set_yscale("log"); ax.set_xlabel("reco mjj > X [GeV] (& deta>3.0)"); ax.set_ylabel("sigma x acc [fb]"); ax.set_title(k.split("|")[0].replace("_biased",""),fontsize=9); ax.legend(fontsize=7)
    save(fig,"p03_twins")
# ---------- sigma closure figure ----------
cl=[(s,r) for s,r in clo.items() if "ratio_gp_over_direct" in r]
if cl:
    fig,ax=plt.subplots(figsize=(7,4.2)); x=np.arange(len(cl)); ax.plot(x,[r["ratio_gp_over_direct"] for _,r in cl],"o",label="gridpack integration / direct LO run")
    ax.plot(x,[r.get("ratio_lhe_over_int",np.nan) for _,r in cl],"s",mfc="none",label="LHE init / gridpack integ.")
    ax.axhline(1,color="k",lw=0.6); ax.axhspan(0.95,1.05,color="0.9"); ax.set_xticks(x); ax.set_xticklabels([s for s,_ in cl],rotation=80,fontsize=6); ax.set_ylim(0.8,1.2); ax.legend(fontsize=8); ax.set_ylabel("ratio"); save(fig,"p03_sigma_closure")
def clean(o):
    if isinstance(o,dict): return {k:clean(v) for k,v in o.items() if not k.startswith("_")}
    if isinstance(o,(list,tuple)): return [clean(v) for v in o]
    if isinstance(o,(np.floating,)): return float(o)
    if isinstance(o,(np.integer,)): return int(o)
    return o
json.dump(clean(out),open(f"{WH}/config/p03_delphes_val.json","w"),indent=1); print("done",len(D),"samples")
