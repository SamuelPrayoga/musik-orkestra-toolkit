# BE 52 / BL 55 "Hatuaon do" -- Es = do (Eb major), 4/4, no pickup, 16 bars; bars 9-16 repeated (||: :||).
# Stanza = bars 1-16 + 9-16.  Intro and every interlude = bars 13-16 once.  Rests on beat 4 of bars 8 and 16.
# Soprano plain numbers sit Eb4..D5 (1@5 = Eb5).  Crossed 4 = A natural (4#).  'n@o' = absolute octave.
S={1:"5:2 6:2",2:"5:1.5 4:.5 3:1 4:1",3:"5:2 6:2",4:"5:1.5 4:.5 3:1 4:1",5:"5:2 5:2",6:"6:2 7:1 1@5:1",7:"7:2 6:2",8:"5:3 0:1",
   9:"2:1.5 3:.5 2:1 3:1",10:"4:1.5 5:.5 4:2",11:"3:1.5 4:.5 3:1 4:1",12:"5:1.5 6:.5 5:2",13:"1@5:1 7:1 6:1 5:1",14:"1@5:1 6:1 5:1 4:1",15:"3:2 2:2",16:"1@4:3 0:1"}
A={1:"1:2 1:2",2:"1:1.5 7v:.5 1:2",3:"1:2 1:2",4:"1:1.5 7v:.5 1:2",5:"1:2 2:2",6:"2:2 2:1 3:1",7:"2:2 1:2",8:"7@4:3 0:1",
   9:"7@4:1.5 1:.5 7v:1 1:1",10:"2:1.5 3:.5 2:2",11:"1:1.5 2:.5 1:1 2:1",12:"3:1.5 4:.5 3:2",13:"1:2 1:1 1:1",14:"1:2 1:1 2:1",15:"1:2 7v:2",16:"5@3:3 0:1"}
T={1:"3:2 4:2",2:"3:1.5 2:.5 1:1 2:1",3:"3:2 4:2",4:"3:1.5 2:.5 1:1 2:1",5:"3:2 5:2",6:"4#:2 5:1 5:1",7:"5:3 4#:1",8:"5@3:3 0:1",
   9:"5@3:2 5:1 5:1",10:"5:2 5:2",11:"5:2 5:1 5:1",12:"1@4:2 1@4:2",13:"6@4:1 5:1 4:1 3:1",14:"6@4:1 4:1 5:1 6:1",15:"5@3:3 4:1",16:"3@3:3 0:1"}
B={1:"1@3:2 4@2:2",2:"1@3:1.5 7@3:.5 1@3:2",3:"1@3:2 4@2:2",4:"1@3:1.5 7@3:.5 1@3:2",5:"1@3:2 7@3:2",6:"6@3:2 5@2:1 1@3:1",7:"2@3:2 2@2:2",8:"5@2:3 0:1",
   9:"5@2:2 5@2:1 5@2:1",10:"5@2:2 5@2:2",11:"1@3:2 1@3:1 1@3:1",12:"1@3:2 1@3:2",13:"1@3:2 1@2:2",14:"4@2:1 4@2:1 3@2:1 4@2:1",15:"5@2:2 5@1:2",16:"1@2:3 0:1"}
LENS={k:4 for k in S}
TONIC=63
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(62,77,70),'A':(55,72,63),'T':(50,67,55),'B':(31,55,51)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
STANZA=list(range(1,17))+list(range(9,17)); INTRO=[13,14,15,16]; INTER=[13,14,15,16]
def build(nv=4,t0=6.0):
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
    a0=t
    for k in INTER: bar(k,f'i{nv+1}')               # one more interlude before the ending; its last chord is the final chord
    REG.append((f'i{nv+1}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(4); print(REG[:3],TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('v1','i2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(r,k,' '.join(row))
