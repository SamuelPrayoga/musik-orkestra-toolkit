# BE 31 "Tole, Puji ma Tuhanta" -- F = do, 3/4, no pickup, 16 bars (4 phrases of 4 bars).
# Intro and every interlude = bars 13-16.  Bar 16 "1 . ." = 3 beats.  Crossed 4 = B natural (4#).
# Octaves: plain numbers sit F4..E5 for the soprano (bar 7 "1 - 6" = F4 D5).  'n@o' = absolute octave.
S={1:"1:2 3:1",2:"5:2 3:1",3:"4:1 5:1 6:1",4:"5:1 2:2",5:"3:1 4:1 5:1",6:"4:1 3:1 2:1",7:"1:2 6^:1",8:"7:1 5:2",
   9:"3:2 4:1",10:"5:2 6:1",11:"5:2 2:1",12:"3:1 1:2",13:"4:2 4:1",14:"3:1 2:1 1:1",15:"1:1 6@5:1 7@5:.5 5@5:.5",16:"1@4:3"}
A={1:"5:2 5:1",2:"7:2 5:1",3:"6:1 1:1 1:1",4:"7:1 7:2",5:"1:2 2:1",6:"1:2 5:1",7:"5:2 4#:1",8:"5:1 5:2",
   9:"5:2 1:1",10:"7:2 2:1",11:"7:1 1:1 7:1",12:"1:1 5:2",13:"2^:1 1:1 2:1",14:"1:1 5:1 5:1",15:"6:2 5:1",16:"5:3"}
T={1:"3:2 3:1",2:"2:2 1:1",3:"1:2 4:1",4:"2:1 5:2",5:"5:1 6:1 7:1",6:"6:2 2v:1",7:"3:2 2:1",8:"2:1 7v:2",
   9:"3:2 6:1",10:"2v:2 4#:1",11:"3:1 5:1 5:1",12:"5:1 3:2",13:"6:2 6:1",14:"3:1 5:1 3:1",15:"3:1 4:1 2:1",16:"3:3"}
B={1:"1@3:2 1@3:1",2:"5@3:2 1@3:1",3:"4@2:1 3@2:1 4@2:1",4:"5@3:1 5@3:2",5:"1@3:2 5@3:1",6:"6@3:2 7@3:1",7:"1@3:2 2@2:1",8:"5@3:1 5@3:2",
   9:"1@3:2 6@3:1",10:"5@3:2 2@2:1",11:"3@2:2 5@3:1",12:"1@2:1 1@2:2",13:"2@2:.5 3@2:.5 4@2:1 2@2:1",14:"6@3:1 7@3:1 1@3:1",15:"6@3:1 4@2:1 5@3:1",16:"1@2:3"}
LENS={k:3 for k in S}
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(62,81,65),'A':(55,74,64),'T':(48,69,57),'B':(36,57,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
STANZA=list(range(1,17)); INTRO=[13,14,15,16]; INTER=[13,14,15,16]
def build(nv=7,t0=6.0):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=t0; prev={v:RANGE[v][2] for v in VO}
    def bar(k,region):
        nonlocal t
        for v in VO:
            lo,hi,_=RANGE[v]; x=t
            for tk in SRC[v][k].split():
                d,b=tk.split(':'); b=float(b)
                if d=='0': x+=b; continue
                pc=(TONIC+DEG[d[0]]+(1 if '#' in d else 0)-(1 if 'b' in d else 0))%12
                if '@' in d: m=12*(int(d.split('@')[1])+1)+pc; V[v].append((x,b,m)); prev[v]=m; x+=b; continue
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
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('v1','i2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(r,k,' '.join(row))
