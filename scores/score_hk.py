# BL ? "Hark! the herald angels sing" (Batak Toba version) -- F = do, 4/4, two-beat pickup ("5 1").
# One stanza = 80 beats (pickup + 19 bars + final half note).  Intro = from the "6 6" pickup of bar 12 to the end (32 beats).
# Crossed digits: image 1 crossed 4 = B natural (4#); images 2-3 crossed 1 = F sharp (1#).  Key 21 = intro pickup "6 6".
S={0:"5v:1 1:1",1:"1:1.5 7:.5 1:1 3:1",2:"3:1 2:1 5:1 5:1",3:"5:1.5 4:.5 3:1 2:1",4:"3:2 5v:1 1:1",
   5:"1:1.5 7:.5 1:1 3:1",6:"3:1 2:1 5:1 2:1",7:"2:1.5 7:.5 7:1 6:1",8:"5v:2 5^:1 5:1",9:"5:1 1v:1 4:1 3:1",
   10:"3:1 2:1 5:1 5:1",11:"5:1 1v:1 4:1 3:1",12:"3:1 2:1 6^:1 6:1",13:"6:1 5:1 4:1 3:1",14:"4:2 2:1 3:.5 4:.5",
   15:"5:1.5 1v:.5 1:1 2:1",16:"3:2 6^:1.5 6:.5",17:"6:1 5:1 4:1 3:1",18:"4:2 2:1 3:.5 4:.5",19:"5:1.5 1v:.5 1:1 2:1",20:"1:2",21:"6:1 6:1"}
A={0:"5:1 5:1",1:"5:1.5 5:.5 5:1 1:1",2:"1:1 7:1 1:1 7:1",3:"6:1 2:1 1:1 7:1",4:"1:2 5:1 5:1",
   5:"5:1.5 5:.5 3:1 1:1",6:"1:2 7:1 6:1",7:"7:1.5 5:.5 5:1 4#:1",8:"5:2 5:1 5:1",9:"5:1 1:1 2:1 1:1",
   10:"1:1 7:1 5:1 5:1",11:"5:1 1:1 2:1 1:1",12:"1:1 7:1 4^:1 4:1",13:"4:1 3:1 2:1 1#:1",14:"2:2 7:1 7:1",
   15:"1:1.5 5:.5 5:1 7:1",16:"1:2 4^:1 4:1",17:"4:1 3:1 2:1 1#:1",18:"2:2 5v:1 7:1",19:"1:1.5 1:.5 5:1 5:1",20:"5:2",21:"4:1 4:1"}
T={0:"3:1 3:1",1:"3:1.5 2:.5 1:1 5^:1",2:"5:2 5:1 5:1",3:"6:1 6:1 5:1 5:1",4:"5:2 3:1 3:1",
   5:"3:1.5 2:.5 1:1 5^:1",6:"6:2 5:1 6:1",7:"5:1.5 2:.5 3:1 1:1",8:"7v:2 5^:1 5:1",9:"5:1 5:1 5:1 5:1",
   10:"5:2 5:1 5:1",11:"5:1 5:1 5:1 5:1",12:"5:2 6:1 6:1",13:"6:1 6:1 6:1 6:1",14:"6:2 5:1 5:1",
   15:"5:1.5 3:.5 3:1 5:1",16:"5:2 6:1 6:1",17:"6:1 5:1 4:1 3:1",18:"4:2 5:1 5:1",19:"5:1.5 3:.5 3:1 4:1",20:"3:2",21:"6:1 6:1"}
B={0:"1:1 1:1",1:"1:1 5^:1 3:1 1:1",2:"5^:2 3v:1 3:1",3:"4:1 4:1 5:1 5:1",4:"1:2 1:1 1:1",
   5:"1:1.5 5:.5 6:1 5:1",6:"4#v:1.5 2:.5 3:1 4#:1",7:"5^:1 7:1 1:1 2v:1",8:"5:2 5:1 5:1",9:"5:1 3v:1 7v:1 1:1",
   10:"5^:2 5:1 5:1",11:"5:1 3v:1 7v:1 1:1",12:"5^:2 4:1 4:1",13:"4:1 4:1 4:1 6:1",14:"2v:2 4:1 4:1",
   15:"3v:1 1^:1 5:1 5:1",16:"1:2 4v:1 4:1",17:"4:1 3:1 2:1 1#:1",18:"2:1 1#:1 7:1 4:1",19:"3:1 1^:1 5:1 5:1",20:"1v:2",21:"4:1 4:1"}
LENS={k:(2 if k in(0,20,21) else 4) for k in S}
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,79,74),'A':(55,72,70),'T':(48,67,62),'B':(36,57,46)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[21]+list(range(13,21)); STANZA=list(range(0,21))
def build(nv=3):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=2.0; prev={v:RANGE[v][2] for v in VO}
    def bar(k,region):
        nonlocal t
        for v in VO:
            lo,hi,_=RANGE[v]; x=t
            for tk in SRC[v][k].split():
                d,b=tk.split(':'); b=float(b)
                pc=(TONIC+DEG[d[0]]+(1 if '#' in d else 0)-(1 if 'b' in d else 0))%12
                cands=[m for m in range(lo,hi+1) if m%12==pc]
                if '^' in d: cands=[m for m in cands if m>prev[v]] or cands
                if 'v' in d: cands=[m for m in cands if m<prev[v]] or cands
                m=min(cands,key=lambda c: abs(c-prev[v])); V[v].append((x,b,m)); prev[v]=m; x+=b
            assert abs(x-t-LENS[k])<1e-9,(v,k,x-t)
        SEC.append((t,t+LENS[k],k,region)); t+=LENS[k]
    a0=t
    for k in INTRO: bar(k,'intro')
    REG.append(('intro',a0,t))
    for n in range(1,nv+1):
        a0=t
        for k in STANZA: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(3); print(REG,TOT)
    PC='C Db D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r!='v1': continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(k,' '.join(row))
