import sys,os,json,time,traceback
from unittest.mock import MagicMock
import numpy as np, scipy.optimize
for n in ("pyhf","iminuit","matplotlib","matplotlib.pyplot"):
    try: __import__(n)
    except Exception: sys.modules[n]=MagicMock()
P2=os.getcwd()+"/p2"; WH=P2+"/runs/multi_r1/wh"; S=WH+"/scripts"
os.environ.update(STAT_V14="1",STAT_TABLE="table_v14",STAT_YIELDS="yields_v14",STAT_WH=WH,VH_WS=P2+"/combination/vh_ws_v4")
sys.path.insert(0,S)
A=open(S+"/e1/coup_run_v13.py").read().split("res = dict(no_br=")[0]
V=open(S+"/e1/vh_coup_v13.py").read(); V=V[V.index("exec(_src)")+len("exec(_src)"):V.index("KZ = -1.0 if KZNEG")]
K0='elif key == "efqcd_ll":'; assert A.count(K0)==1
FIX=A.replace(K0,'elif key == "ll": m &= t["ncls1"] == 0\n        elif key == "eg": m &= t["ncls1"] >= 1\n        '+K0)
def model(src,neg,L,ll):
    sys.argv=["x"]+(["--kz-neg"] if neg else [])+(["--lumi",str(L)] if L!=500 else [])+(["--ll-scale",str(ll)] if ll!=1 else [])
    ns=dict(__name__="chk",__file__=S+"/e1/coup_run_v13.py"); exec(src,ns); exec(V,ns); assert ns["KZNEG"]==neg and ns["LUM"]==L; return ns
out={}; T0=time.time()
def run(tag,neg,L,ll=1.0,full=True):
    for lab,src in (("frozen",A),("fixed",FIX)):
        ns=model(src,neg,L,ll); KZ=-1.0 if neg else 1.0
        b=sum(ns["chW"]["bkgc"].values()); r=dict(wh_bkg=float(b.sum()),wh_bkg_bins=b.tolist())
        for use in (("WH",),("WH","ZH")):
            f=ns["VHFit"]([ns["chW"],ns["chZ"]],use); d=f.mu(np.zeros(f.npar()),1.0,1.0); base=f.prof(d,1.0,1.0)
            z=lambda a,c: float(np.sqrt(max(f.prof(d,a,c)-base,0.0)))
            q=dict(m1=z(-1.0*KZ,KZ))
            if full: q["neg"]=min(z(l*KZ,KZ) for l in np.round(np.arange(-2,0.001,0.05),2))
            if full and neg:
                for nm,g in (("kW",lambda x:z(x,1.0)),("kZ",lambda x:z(1.0,x))):
                    xs=np.round(np.arange(-1,3.001,0.1),2); v=np.array([g(x)**2 for x in xs])
                    for cl,c in (("68",2.30),("95",5.99)):
                        o=xs[v<c]; q[nm+cl]=[float(o.min()),float(o.max())]
            r["VH" if len(use)==2 else "WH"]=q
        out[tag+" "+lab]=r; print("%-22s %-6s %s"%(tag,lab,json.dumps(r)),"%.0fs"%(time.time()-T0),flush=True)
try:
    for L in (500.0,1000.0,3000.0): run("kZ L%d"%L,True,L)
    for L in (500.0,1000.0,3000.0): run("kW L%d"%L,False,L)
    for ll in (0.675434/0.121227,0.003069/0.121227):
        for L in (500.0,1000.0,3000.0): run("kZ L%d ll%.3f"%(L,ll),True,L,ll,False)
    r=out["kZ L500 frozen"]; ok=abs(r["WH"]["m1"]-3.7668)<0.002 and abs(r["VH"]["m1"]-3.7772)<0.002 and abs(out["kZ L500 fixed"]["wh_bkg"]-1.73503)<1e-4
    print("REPRODUCED" if ok else "NOT REPRODUCED")
except Exception: traceback.print_exc()
json.dump(out,open("/tmp/e2_lamfix.json","w"),indent=1)
