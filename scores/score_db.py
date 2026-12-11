# BL 52 "Debata Baen Donganmi" -- As = do (A flat major), 3/4, no pickup.  "-" / "." = hold one beat, 0 = rest.
# Stanza = 24 bars = 72 beats (six 12-beat phrases).  Intro = bars 17-24.  Interlude = bars 21-24.
# Crossed 4 = D natural (4#), crossed 5 = E natural (5#), crossed 2 = B natural (2#), crossed 7 in bar 21 = G flat (7b).
S={1:"3:3",2:"5:1 4:1 2:1",3:"1:2 3:.5 2:.5",4:"1:2 0:1",5:"3:2 2:1",6:"1:2 1:1",7:"1:1 2:1 3:1",8:"5:1 4:1 2:1",
   9:"2:2 1:1",10:"7v:2 1:1",11:"2:1 5:1 4:1",12:"4:2 3:1",13:"3:2 3:1",14:"2:1 1:1 7v:1",15:"1:1 7v:1 6v:1",16:"5v:2 0:1",
   17:"2^:2 2:1",18:"5:1 3:1 1:1",19:"1:2 2:1",20:"3:2 0:1",21:"3:2 3:1",22:"6:2 4:.5 2:.5",23:"1:2 7v:1",24:"1:2 0:1",25:"1:3"}
A={1:"1^:2 7v:1",2:"6:2 6:1",3:"5:2 7:1",4:"5:2 0:1",5:"5:2 4:1",6:"3:2 4:1",7:"5:2 5:1",8:"5:2 5:1",
   9:"5:2 4#:1",10:"5:2 5:1",11:"5:2 5:1",12:"5:2 5:1",13:"5#v:2 6:1",14:"4#:2 5:1",15:"6:1 5:1 4#:1",16:"5:2 0:1",
   17:"5:2 5:1",18:"5:2 5:1",19:"6:1 5:1 5:1",20:"5:2 0:1",21:"5:2 7b:1",22:"6:2 6:1",23:"5:2 4:1",24:"3:2 0:1",25:"3:3"}
T={1:"5^:3",2:"4:1 2:1 4:1",3:"3:2 4:1",4:"3:2 0:1",5:"1:2 7v:1",6:"5:2 6:1",7:"1^:1 7:1 1:1",8:"7:2 7:1",
   9:"7:2 6:1",10:"5:3",11:"7:2 2^:1",12:"2:2 1:1",13:"2:2 1:1",14:"6v:2 5:1",15:"3^:1 2:1 1:1",16:"7v:2 0:1",
   17:"7:2 7:1",18:"1^:2 1:1",19:"1:2 7v:1",20:"1^:2 0:1",21:"1:2 1:1",22:"1:2 2:.5 4:.5",23:"3:2 2:1",24:"1:2 0:1",25:"1:3"}
B={1:"1v:3",2:"4:2 4:1",3:"5:2 5:1",4:"1v:2 0:1",5:"1:2 1:1",6:"1:2 4:1",7:"3:1 2:1 1:1",8:"5^:2 5:1",
   9:"5:1 7v:1 2:1",10:"5:1 4:1 3:1",11:"2:2 7v:1",12:"1:2 1:1",13:"7:2 6v:1",14:"2:1 2#:1 3:1",15:"1:1 2:1 2:1",16:"5:2 0:1",
   17:"5:2 4:1",18:"3v:2 3:1",19:"4:1 3:1 2:1",20:"1:2 0:1",21:"1:2 1:1",22:"4:2 4:1",23:"5:2 5:1",24:"1v:2 0:1",25:"1v:3"}
LENS={k:3 for k in S}
TONIC=68
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,80,72),'A':(56,72,63),'T':(48,65,58),'B':(36,57,46)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=list(range(17,25)); INTER=[21,22,23,24]; STANZA=list(range(1,25))
def build(nv=3,t0=6.0):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=t0; prev={v:RANGE[v][2] for v in VO}
    def bar(k,region):
        nonlocal t
        for v in VO:
            lo,hi,_=RANGE[v]; x=t
            for tk in SRC[v][k].split():
                d,b=tk.split(':'); b=float(b)
                if d=='0': x+=b; continue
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
        for k in (STANZA[:-1]+[25] if n==nv else STANZA): bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(3); print(REG,TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('v1',): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(k,' '.join(row))
