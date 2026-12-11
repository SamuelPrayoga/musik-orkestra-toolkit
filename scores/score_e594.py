# BE 594 "Sai Roma Ho Imanuel" (Veni Emmanuel) -- G = do, E minor, 4/4, one-beat pickup, 19 bars (final 3 beats).
# "x . . y" = x 3 beats + y.  Crossed 5 = D# (5#), crossed 4 = C# (4#) -- the chromatic alto line E-D#-D-C# in bars 7-8.
# Lines: 1 (0-3), 2 (3-6), 3 (6-9), 4 (9-12), refrain "Las ma roham..." (12-19).  Intro = the refrain (pickup + bars 13-19).
S={0:"6v:1",1:"1:1 3:1 3:1 3:1",2:"2:1 4:1 3:1 2:1",3:"1:3 2:1",4:"3:1 1:1 6v:1 1:1",5:"2:1 7v:1 6v:1 5v:1",6:"6:3 2:1",
   7:"2:1 6v:1 6:1 7:1",8:"1:2 7v:1 5v:1",9:"5:3 1:1",10:"2:1 3:1 3:1 3:1",11:"2:1 4:1 3:1 2:1",12:"1:3 5^:1",
   13:"5:3 3:1",14:"3:3 3:1",15:"2:1 4:1 3:1 2:1",16:"1:3 2:1",17:"3:1 1:1 6v:1 1:1",18:"2:1 7v:1 6v:1 5v:1",19:"6:3",20:"5^:1"}
A={0:"6:1",1:"6:1 3:1 5:1 1^:1",2:"1:3 7:1",3:"5:3 5:1",4:"5:1 5:1 4:1 5:1",5:"6:1 4:1 3:2",6:"3:3 6:.5 5:.5",
   7:"4:1 6:1 6:1 5#:1",8:"6:1 5#:1 5:1 4#:1",9:"5:3 3:1",10:"5:1 5:1 5:1 1^:1",11:"1:3 7:1",12:"1:3 1:1",
   13:"7:3 1:1",14:"7:3 1:1",15:"1:3 7:1",16:"1:3 7:1",17:"1:1 5:1 4:1 5:1",18:"6:1 4:1 3:1 3:1",19:"3:3",20:"1:1"}
T={0:"1:1",1:"3:1 7:1 1:1 5^:1",2:"6^:2 5:1 4:1",3:"3:3 7:1",4:"1:1 1:1 1:1 3:1",5:"2:2 1:1 7:1",6:"1:3 2:1",
   7:"2:1 4:1 3:1 2:1",8:"3:2 2:1 1:1",9:"7:3 1:1",10:"7:1 7:1 1:1 5^:1",11:"6^:2 5:1 4:1",12:"3:3 3:1",
   13:"2:3 6v:1",14:"5^:3 5:1",15:"6^:2 5:1 4:1",16:"3:3 5:1",17:"5:1 1v:1 1:1 3:1",18:"2:2 1:1 7:1",19:"1:3",20:"3:1"}
B={0:"6:1",1:"6:1 5:1 3:1 1:1",2:"4^:1 2:1 3:1 5:1",3:"1:3 5:1",4:"1:1 3:1 4:1 3:1",5:"4:1 2:1 3:2",6:"6:3 4:.5 3:.5",
   7:"2:1 2^:1 1:1 7:1",8:"6:1 1:1 2:1 2:1",9:"5:3 6:1",10:"5:1 3:1 1:1 3:1",11:"4^:1 2:1 3:1 5:1",12:"1:3 1^:1",
   13:"5^:3 6:1",14:"3:3 1:1",15:"4^:1 2:1 3:1 5:1",16:"6:3 5:1",17:"1:1 3:1 4:1 3:1",18:"4:1 2:1 3:1 3:1",19:"6:3",20:"1^:1"}
LENS={k:(1 if k in(0,20) else 3 if k==19 else 4) for k in S}
TONIC=67
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,79,64),'A':(55,72,64),'T':(48,67,55),'B':(36,55,40)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[20,13,14,15,16,17,18,19]; STANZA=list(range(0,20))
def build(nv=5):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=3.0; prev={v:RANGE[v][2] for v in VO}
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
    V,REG,SEC,TOT=build(5); print(REG[:2],TOT)
    PC='C C# D D# E F F# G G# A Bb B'.split(); seen=set()
    for s,e,k,r in SEC:
        if r not in('v1','intro') or (r,k) in seen: continue
        seen.add((r,k)); row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(r[:2],k,' '.join(row))
