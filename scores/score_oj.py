# BE 59 / BL 34 "O Jesuski Hupuji Ho" -- As = do, 4/4, seperempat = 80.  Dibaca dari partitur balok (4 mol).
# Satuan: 1 = ketukan gantung (2 ketuk), 2..13 = birama 1..12 (4 ketuk).  Bait = 1..13 (50 ketuk).
# Intro = birama 9-12 (frasa terakhir), interlude = birama 11-12.  Alto b.3 = E natural (5#).
S={1:"1@4:2",
   2:"1@4:1 7@4:1 6@4:1 5@4:1",
   3:"1@4:2 2@4:2",
   4:"3@5:2 3@5:2",
   5:"3@5:1 3@5:1 2@4:1 1@4:1",
   6:"4@5:2 3@5:2",
   7:"2@4:2 1@4:2",
   8:"2@4:1 3@5:1 2@4:1 1@4:1",
   9:"6@4:2 7@4:2",
  10:"1@4:2 5@5:2",
  11:"3@5:2 1@4:2",
  12:"3@5:1 4@5:1 3@5:2",
  13:"2@4:2 1@4:4"}
A={1:"5@4:2",
   2:"6@4:1 5@4:1 4@4:1 3@4:1",
   3:"3@4:2 6@4:2",
   4:"5#@4:2 5@4:2",
   5:"5@4:1 1@4:1 7@4:1 6@4:1",
   6:"6@4:1 7@4:1 1@4:2",
   7:"7@4:2 6@4:2",
   8:"7@4:1 1@4:1 6@4:1 5@4:1",
   9:"4@4:2 4@4:2",
  10:"3@4:2 7@4:2",
  11:"5@4:2 6@4:2",
  12:"1@4:1 2@4:2 1@4:1",
  13:"1@4:1 7@4:1 1@4:4"}
T={1:"3@4:2",
   2:"3@4:1 3@4:1 1@3:1 1@3:1",
   3:"1@3:2 6@3:2",
   4:"7@3:2 1@3:2",
   5:"1@3:1 5@4:1 5@4:1 3@4:1",
   6:"6@4:2 5@4:2",
   7:"5@4:2 3@4:2",
   8:"5@4:1 5@4:1 4@4:1 3@4:1",
   9:"1@3:2 2@3:2",
  10:"1@3:2 2@3:2",
  11:"3@4:2 3@4:2",
  12:"5@4:1 6@4:1 5@4:2",
  13:"5@4:2 3@4:4"}
B={1:"1@2:2",
   2:"6@3:1 3@3:1 4@3:1 1@2:1",
   3:"6@3:2 4@3:2",
   4:"3@3:2 1@2:2",
   5:"3@3:1 1@2:1 5@3:1 6@3:1",
   6:"4@3:2 1@2:2",
   7:"5@3:2 6@3:2",
   8:"5@3:1 1@2:1 2@2:1 3@3:1",
   9:"4@3:2 2@2:2",
  10:"6@3:2 5@3:2",
  11:"1@3:2 6@3:2",
  12:"5@3:1 2@2:1 3@3:1.5 4@3:.5",
  13:"5@3:2 1@2:4"}
LENS={1:2,**{k:4 for k in range(2,13)},13:6}            # ujung lagu/intro/interlude ditahan 2 ketuk lagi
TONIC=68
STANZA=list(range(1,14)); INTRO=[10,11,12,13]; INTER=[12,13]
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
