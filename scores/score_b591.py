# BE 591 "Boru Sion" (handwritten SATB) -- Es = do (Eb major), 4/4, no pickup.
# "x . y .z" = x 2 beats, y dotted quarter, z 8th; overlined pairs = 8ths; "4#" (slashed 4) = A natural, "5#" = B natural.
# Bars 1-8 = A, 9-16 = B, 17-24 = refrain (same music as 1-8).  One stanza = 24 bars = 96 beats.
# Octave: nearest to the previous note in range; "^" = above, "v" = below.
A_S=["5:2 3:1.5 4:.5","5:2 1v:2","2:.5 3:.5 4:.5 5:.5 4:1 3:1","2:3 0:1","3:.5 4:.5 5:.5 6:.5 5:1 5:1","1^:2 5:2","4:1 3:1 2:1.5 1:.5","1:3 0:1"]
A_A=["1:2 1:2","1:2 1:2","7:.5 1:.5 2:.5 3:.5 2:1 1:1","7:3 0:1","1:3 7:1","1:2 1:2","7:1 1:2 7:1","5:3 0:1"]
A_T=["3:2 5:1.5 4:.5","3:2 5:2","5:3 5:1","5:3 0:1","5:3 4:1","3:2 5:2","5:3 4:1","3:3 0:1"]
A_B=["1:2 3:1.5 2:.5","1^:2 3:2","5:2 7:1 1:1","5:3 0:1","1:.5 2:.5 3:.5 4:.5 3:1 2:1","1:2 3:2","2:1 1:1 5:1 5:1","1:3 0:1"]
S=A_S+["3:.5 2:.5 3:.5 4:.5 3:1 3:1","2:2 1:2","4:1 3:1 2:1.5 1:.5","7:3 0:1","1:.5 7:.5 1:.5 2:.5 1:1 1:1","6^:2 4#:2","5:1 6:.5 5:.5 4#:1.5 5:.5","5:3 0:1"]+A_S
A=A_A+["1:.5 7:.5 1:.5 2:.5 1:1 1:1","7:2 6:2","5#:1 6:1 7:1 6:1","7:3 0:1","6:3 6:1","1:2 6:2","2:1 1:.5 7:.5 6:1 6:1","7:3 0:1"]+A_A
T=A_T+["0:2 6:1 6:1","3:2 3:2","2:1 3:1 4:1 4#:1","5#:3 0:1","3:3 3:1","2:2 2:2","2:1 3:1 2:1 2:1","2:3 0:1"]+A_T
B=A_B+["0:3 6:1","5#:2 6:2","7:1 1:1 2:1 2:1","3:3 0:1","6:3 5:1","4#:2 1^:2","7:1 1:1 2:1 2:1","5:3 0:1"]+A_B
LENS=[4]*24
TONIC=63                                   # Eb4
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(58,80,70),'A':(55,72,63),'T':(46,67,55),'B':(36,57,46)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
def bars(v):
    lo,hi,prev=RANGE[v]; out=[]
    for i,bar in enumerate(SRC[v]):
        notes=[]
        for tk in bar.split():
            d,b=tk.split(':'); b=float(b)
            if d=='0': notes.append((None,b)); continue
            pc=(TONIC+DEG[d[0]]+(1 if '#' in d else 0))%12
            cands=[m for m in range(lo,hi+1) if m%12==pc]
            if '^' in d: cands=[m for m in cands if m>prev] or cands
            if 'v' in d: cands=[m for m in cands if m<prev] or cands
            m=min(cands,key=lambda c: abs(c-prev)); prev=m; notes.append((m,b))
        assert abs(sum(b for _,b in notes)-LENS[i])<1e-9,(v,i,bar)
        out.append(notes)
    return out
BARS={v:bars(v) for v in VO}
INTRO=[21,22,23,24]; STANZA=list(range(1,25))
def build(nv=4):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=0.0
    def bar(k,region):
        nonlocal t
        for v in VO:
            x=t
            for m,d in BARS[v][k-1]:
                if m is not None: V[v].append((x,d,m))
                x+=d
        SEC.append((t,t+LENS[k-1],k,region)); t+=LENS[k-1]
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
    V,REG,SEC,TOT=build(4); print(REG[:2],TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r!='v1' or k>16: continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(k,' '.join(row))
