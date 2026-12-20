# BE 559 / BL 559 "Debata Na Songkal" ("Holy, Holy, Holy", NICAEA, John B. Dykes 1861) -- D = do, 4/4, seperempat = 85.
# 16 birama = 8 baris x 2 birama (64 ketuk).  Dibaca dari partitur balok BE, dicocokkan dengan MusicXML Cyber Hymnal (hymnary.org).
# Kres/pugar: tenor b.6 G# (4#), tenor b.7 G#, tenor b.13 & alto b.14 C natural (7b).  Intro = birama 13-16, interlude = 15-16.
S={1:"1@4:1 1@4:1 3@4:1 3@4:1",
   2:"5@4:2 5@4:2",
   3:"6@4:1 6@4:1 6@4:1 6@4:1",
   4:"5@4:2 3@4:2",
   5:"5@4:1.5 5@4:.5 5@4:1 5@4:1",
   6:"1@5:2 7@5:1 5@4:1",
   7:"5@4:1 6@4:1 6@4:1.5 5@4:.5",
   8:"5@4:4",
   9:"1@4:1 1@4:1 3@4:1 3@4:1",
   10:"5@4:2 5@4:2",
   11:"6@4:1.5 6@4:.5 6@4:1 6@4:1",
   12:"5@4:2 5@4:2",
   13:"1@5:2 5@4:1 5@4:1",
   14:"6@4:2 3@4:2",
   15:"4@4:1 2@4:1 2@4:1.5 1@4:.5",
   16:"1@4:4"}
A={1:"5@3:1 5@3:1 1@4:1 1@4:1",
   2:"7@4:1 2@4:1 1@4:1 7@4:1",
   3:"6@3:1 7@4:1 1@4:1 2@4:1",
   4:"3@4:2 1@4:2",
   5:"2@4:1 2@4:1 3@4:1 2@4:1",
   6:"1@4:1 2@4:1 2@4:1 3@4:1",
   7:"7@4:1 1@4:1 1@4:1.5 7@4:.5",
   8:"7@4:4",
   9:"5@3:1 5@3:1 1@4:1 1@4:1",
   10:"7@4:1 2@4:1 1@4:1 7@4:1",
   11:"6@3:1 7@4:1 1@4:1 2@4:1",
   12:"3@4:2 1@4:2",
   13:"1@4:2 1@4:1 1@4:1",
   14:"1@4:2 1@4:1 7b@4:1",
   15:"6@3:1 6@3:1 7@4:1.5 5@3:.5",
   16:"1@4:4"}
T={1:"3@3:1 3@3:1 1@3:1 1@3:1",
   2:"2@3:1 4@3:1 3@3:1 5@3:1",
   3:"4@3:1 5@3:1 6@3:1 7@4:1",
   4:"1@4:1 5@3:1 5@3:2",
   5:"5@3:1 5@3:1 5@3:1 5@3:1",
   6:"3@3:1 4#@3:1 5@3:1 5@3:1",
   7:"7@4:1 5@3:1 4#@3:1.5 5@3:.5",
   8:"5@3:2 4@3:2",
   9:"3@3:1 3@3:1 1@3:1 1@3:1",
   10:"2@3:1 4@3:1 3@3:1 5@3:1",
   11:"4@3:1 5@3:1 6@3:1 7@4:1",
   12:"1@4:1 5@3:1 3@3:2",
   13:"3@3:1 4@3:1 5@3:1 7b@4:1",
   14:"6@3:2 5@3:2",
   15:"4@3:1 4@3:1 4@3:1.5 3@3:.5",
   16:"3@3:4"}
B={1:"1@3:1 1@3:1 6@2:1 6@2:1",
   2:"5@2:2 1@3:2",
   3:"4@2:2 4@3:1 4@3:1",
   4:"1@3:2 1@3:2",
   5:"7@3:1 7@3:1 1@3:1 7@3:1",
   6:"6@2:2 7@3:1 1@3:1",
   7:"2@3:1 2@3:1 2@3:1.5 5@2:.5",
   8:"5@2:4",
   9:"1@3:1 1@3:1 6@2:1 6@2:1",
   10:"5@2:2 1@3:2",
   11:"4@2:1.5 4@2:.5 4@3:1 4@3:1",
   12:"1@3:2 1@3:2",
   13:"6@2:2 3@2:1 3@2:1",
   14:"4@2:2 1@3:2",
   15:"4@2:1 4@2:1 5@2:1.5 1@3:.5",
   16:"1@3:4"}
LENS={k:4 for k in range(1,17)}
TONIC=62
STANZA=list(range(1,17)); INTRO=[13,14,15,16]; INTER=[15,16]
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(62,79,65),'A':(57,74,60),'T':(50,67,57),'B':(33,57,53)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}

def build(nv=5,t0=6.0):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=t0; prev={v:RANGE[v][2] for v in VO}
    def bar(k,region):
        nonlocal t
        for v in VO:
            lo,hi,_=RANGE[v]; x=t
            for tk in SRC[v][k].split():
                d,b=tk.split(':'); b=1/3 if b=='T' else float(b)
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
    V,REG,SEC,TOT=build(3); print(REG[:3],TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('v1','i2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=.5
        print(r,k,' '.join(row))
