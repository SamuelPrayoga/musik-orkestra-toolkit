# BE 54 / BL 64 "Sonang ni borngin na i" (Silent Night, Gruber) -- C = do, 6/8, satu ketuk = seperempat bertitik = 67.
# Partitur ditulis ringkas (1 birama = 2 birama asli); di sini satuan = ketuk 6/8 asli.  Baris: 1 "Silent night", 2 "Holy night", 3-4 "All is calm/bright",
# 5 "Round yon virgin...", 6 "Holy infant..." (mf), 7 "Sleep in heavenly peace" (rf, puncak), 8 "Sleep in heavenly peace" (mengecil).  Intro = 7-8, interlude = 8.
S={1:"5@4:1 6@4:T 5@4:T2 3@4:2",
   2:"5@4:1 6@4:T 5@4:T2 3@4:2",
   3:"2@5:T4 2@5:T2 7@4:2",
   4:"1@5:T4 1@5:T2 5@4:2",
   5:"6@4:T4 6@4:T2 1@5:1 7@4:T 6@4:T2 5@4:1 6@4:T 5@4:T2 3@4:2",
   6:"6@4:T4 6@4:T2 1@5:1 7@4:T 6@4:T2 5@4:1 6@4:T 5@4:T2 3@4:2",
   7:"2@5:T4 2@5:T2 4@5:1 2@5:T 7@4:T2 1@5:2 3@5:2",
   8:"1@5:1 5@4:T 3@4:T2 5@4:1 4@4:T 2@4:T2 1@4:4"}
A={1:"3@4:1 4@4:T 3@4:T2 1@4:2",
   2:"3@4:1 4@4:T 3@4:T2 1@4:2",
   3:"4@4:T4 4@4:T2 4@4:2",
   4:"3@4:T4 3@4:T2 3@4:2",
   5:"4@4:T4 4@4:T2 6@4:1 5@4:T 4@4:T2 3@4:1 4@4:T 3@4:T2 1@4:2",
   6:"4@4:T4 4@4:T2 6@4:1 5@4:T 4@4:T2 3@4:1 4@4:T 3@4:T2 1@4:2",
   7:"4@4:T4 4@4:T2 6@4:1 4@4:T 4@4:T2 3@4:2 5@4:2",
   8:"3@4:1 3@4:T 1@4:T2 2@4:1 2@4:T 7@3:T2 1@4:4"}
T={1:"1@4:T4 1@4:T2 5@3:2",
   2:"1@4:T4 1@4:T2 5@3:2",
   3:"7@3:T4 7@3:T2 2@4:2",
   4:"1@4:T4 1@4:T2 1@4:2",
   5:"1@4:T4 1@4:T2 1@4:1 1@4:T 1@4:T2 1@4:1 1@4:T 1@4:T2 5@3:2",
   6:"1@4:T4 1@4:T2 1@4:1 1@4:T 1@4:T2 1@4:1 1@4:T 1@4:T2 5@3:2",
   7:"7@3:T4 7@3:T2 2@4:1 7@3:T 7@3:T2 5@3:2 1@4:2",
   8:"5@3:2 5@3:1 5@3:T 4@3:T2 3@3:4"}
B={1:"1@3:T4 1@3:T2 1@3:2",
   2:"1@3:T4 1@3:T2 1@3:2",
   3:"5@2:T4 5@2:T2 5@2:2",
   4:"1@3:T4 1@3:T2 1@3:2",
   5:"4@3:T4 4@3:T2 4@3:2 1@3:2 1@3:2",
   6:"4@3:T4 4@3:T2 4@3:2 1@3:2 1@3:2",
   7:"5@2:T4 5@2:T2 5@2:2 1@3:2 1@3:2",
   8:"1@3:2 5@2:2 1@3:4"}
LENS={1:4,2:4,3:4,4:4,5:8,6:8,7:8,8:8}
TONIC=60
STANZA=[1,2,3,4,5,6,7,8]; INTRO=[7,8]; INTER=[8]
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
                d,b=tk.split(':'); b={'T':1/3,'T2':2/3,'T4':4/3}.get(b) or float(b)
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
