import json, re, glob, math, os
P='/eos/home-r/rjiang/vbs_zh_codex_starter/p2/combination/paper'
d=json.load(open(os.path.join(P,'paper_numbers.json')))
vals=[]
def collect(x):
    if isinstance(x,bool): return
    if isinstance(x,(int,float)): vals.append(float(x)); return
    if isinstance(x,dict):
        if 'value' in x and not isinstance(x['value'],(dict,list)): collect(x['value']); return
        for v in x.values(): collect(v)
    if isinstance(x,list):
        for v in x: collect(v)
for k,v in d.items():
    if k=='_meta': continue
    collect(v)
# also add values from source json? (not here)
vals=sorted(set(vals))
def match(tok):
    s=tok.replace(',', '')
    m=re.fullmatch(r'([+-]?)(\d+)(?:\.(\d+))?(?:[eE]([+-]?\d+))?', s)
    if not m: return None
    dec=len(m.group(3) or '')
    t=float(s)
    for v in vals:
        for cand in (v, -v):
            if (m.group(1)=='-' and cand>=0) or (m.group(1)!='-' and cand<0 and t>=0 and False): pass
            if m.group(4) is not None:
                # scientific: compare mantissa rounding
                exp=int(m.group(4))
                if v==0: continue
                mant=v/10**exp if True else v
                e2=int(math.floor(math.log10(abs(v))))
                mant=v/10**e2
                if abs(mant-float(s.split('e')[0].split('E')[0])*1)<0.5*10**(-dec)+1e-12 and e2==exp: return v
            else:
                if abs(round(cand,dec)-t)<1e-12 or abs(cand-t)<0.5*10**(-dec)+1e-12 and round(cand,dec)==round(t,dec):
                    return v
    return None
files=sorted(glob.glob(P+'/tables/*.tex'))
untr={}
total=0
for f in files:
    txt=open(f,encoding='utf-8').read()
    # strip comments, caption-free? keep all
    txt=re.sub(r'%.*','',txt)
    txt=re.sub(r'\\(label|ref|cite|input)\{[^}]*\}','',txt)
    for mm in re.finditer(r'(?<![A-Za-z_\\{])([+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)(?![\w}])', txt):
        tok=mm.group(1)
        if re.fullmatch(r'(19|20)\d\d',tok): continue
        total+=1
        r=match(tok)
        if r is None:
            ln=txt[:mm.start()].count('\n')+1
            untr.setdefault(os.path.basename(f),[]).append((tok,ln))
print('numeric tokens scanned',total,'values',len(vals))
for f,l in untr.items():
    from collections import Counter
    c=Counter(t for t,_ in l)
    print(f, len(l), dict(c.most_common(40)))
