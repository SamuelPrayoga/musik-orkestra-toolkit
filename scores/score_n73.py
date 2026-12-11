# BL 73 "Ndang Tadingkononku Ho (1)" -- Bes = do (B flat major), 2/4, every number = one beat, no pickup.
# Form of one stanza: A (bars 1-9) twice (repeat sign), then B (bars 10-17).  Second pass of A = keys 101-109.
# Intro = B (bars 10-17).  Interlude between stanzas = bars 14-17 (last line).  Overlined pairs = two 8ths.
S={1:"5:1 5:1",2:"5:1 1^:1",3:"7:1 1:1",4:"3:1 2:1",5:"3:1 3:1",6:"4:1 2:1",7:"1:1 3:1",8:"2:2",9:"1:2",
   10:"3:1 2:1",11:"1:1 5v:1",12:"4^:1 3:1",13:"2:2",14:"5:1 4:1",15:"3:1 4:.5 2:.5",16:"1:1 7v:1",17:"1:2"}
A={1:"3:1 4:1",2:"3:1 5:1",3:"5:1 5:1",4:"5:2",5:"5:1 5:1",6:"4:1 5:.5 4:.5",7:"3:1 5:1",8:"6:1 5:.5 4:.5",9:"3:2",
   10:"5:1 4:1",11:"3:1 5:1",12:"5:1 5:1",13:"5:2",14:"5:1 6:.5 5:.5",15:"5:1 6:1",16:"5:1 5:1",17:"5:2"}
T={1:"1:1 2:1",2:"1:1 3:1",3:"4:1 3:1",4:"1:1 7:1",5:"1:1 7:1",6:"6:1 7:1",7:"1:1 1:1",8:"1:1 7:1",9:"5v:2",
   10:"1:1 5v:1",11:"5:1 1^:1",12:"2:1 1:1",13:"7:2",14:"1:1 1:.5 7:.5",15:"1:1 1:.5 4:.5",16:"3:1 2:.5 4:.5",17:"3:2"}
B={1:"1:1 7v:1",2:"1:1 1:1",3:"2:1 1:1",4:"5v:2",5:"1:1 1:1",6:"2:1 5v:1",7:"6:1 3^:1",8:"4:1 5:1",9:"1:2",
   10:"1:1 7v:1",11:"1:1 3:1",12:"7v:1 1:1",13:"5v:2",14:"3^:1 2:1",15:"1:1 4:1",16:"5v:1 5:1",17:"1:2"}
for X in (S,A,T,B):
    for k in range(1,10): X[100+k]=X[k]
LENS={k:2 for k in S}
TONIC=70
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(62,79,67),'A':(57,72,62),'T':(50,67,58),'B':(38,55,46)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=list(range(10,18)); INTER=[14,15,16,17]; STANZA=list(range(1,10))+list(range(101,110))+list(range(10,18))
def build(nv=7):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=0.0; prev={v:RANGE[v][2] for v in VO}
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
        if n>1:
            a0=t
            for k in INTER: bar(k,f'i{n}')
            REG.append((f'i{n}',a0,t))
        a0=t
        for k in STANZA: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(7); print(REG[:3],TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split(); seen=set()
    for s,e,k,r in SEC:
        if r not in('v1',) or k>100: continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(k,' '.join(row))
