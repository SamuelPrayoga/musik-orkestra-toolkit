# BE 593 "Na Hinirim na Sailaon" (handwritten SATB) -- F = do (F major), 3/4, no pickup.  "x . y" = x 2 beats + y 1 beat,
# "x .y z" (overlined .y) = dotted quarter + 8th + quarter, "x . ." = 3 beats.  7b (slashed 7 in bar 21) = E flat,
# 4# (slashed 4) = B natural.  Octave: nearest to the previous note in range; ^ = above, v = below.
S=["1:2 2:1","1:1.5 2:.5 3:1","4:2 3:1","2:1 1:1 2:1","5:2 4:1","3:2 3:1","2:1 1:1 2:1","1:3",
   "5^:2 5:1","5:1 4:1 3:1","4:2 4:1","4:1 3:1 2:1","3:2 3:1","3:1 4:1 5:1","5:1 4:1 3:1","2:3",
   "5:1 3:1 5:1","4:1 2:1 4:1","3:1 1:1 3:1","2:.5 3:.5 4:.5 3:.5 2:1","5:2 5:1","6:1 5:1 4:1","3:2 2:1","1:3"]
A=["5v:2 7:1","1:2 1:1","2:2 1:1","7:1 6:1 7:1","1:1 5:1 6:.5 7:.5","1:2 1:.5 7:.5","6:2 7:1","1:3",
   "7:2 7:1","1:2 1:1","1:1 7:1 6:1","7:1 1:1 5:1","5:2 1:1","1:1 2:1 3:1","3:1 2:1 1:1","1:2 7:1",
   "1:2 3:1","2:2 2:1","1:1 5:1 1:1","2:.5 7:.5 1:1 5:1","5:1 1:1 7b:1","6:1 1:1 1:1","1:2 7:1","1:3"]
T=["3:2 2:1","3:1.5 4:.5 5:1","6:1 5:1 5:1","5:1 3:1 5:1","5:2 5:1","5:2 5:1","4:1 3:1 5:1","3:3",
   "5:2 5:1","1v:1 2:1 3:1","2:2 2:1","2:1 5:1 4:1","3:2 5:1","6:2 5:1","6:2 6:1","2v:3",
   "5:2 6:1","6:2 5:1","5:1 3:1 4#:1","5:1 4#:1 4:1","3:2 5:1","4:1 5:1 6:1","5:2 4:1","3:3"]
B=["1v:1 3:1 5:1","1:2 1^:1","1:1 7:1 1:1","5:1 6:1 5:1","3:2 2:1","1:2 3:1","4:1 6:1 5:1","1v:3",
   "2:2 2:1","6^:2 6:1","2v:2 2:1","5:1 6:1 7:1","1:2 7:1","6:2 3:1","2:2 4:1","5:3",
   "3:2 1:1","1^:1 7:.5 6:.5 7:1","1:1.5 7:.5 6:1","7:.5 5:.5 6:1 7:1","1:2 3v:1","4:1 3:1 4:1","5:2 5v:1","1:3"]
LENS=[3]*24
TONIC=65                                   # F4 = plain "1" of the soprano
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,79,65),'A':(57,72,62),'T':(48,67,57),'B':(34,55,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
def bars(v):
    lo,hi,prev=RANGE[v]; out=[]
    for i,bar in enumerate(SRC[v]):
        notes=[]
        for tk in bar.split():
            d,b=tk.split(':'); b=float(b)
            if d=='0': notes.append((None,b)); continue
            pc=(TONIC+DEG[d[0]]+(1 if '#' in d else 0)-(1 if 'b' in d else 0))%12
            cands=[m for m in range(lo,hi+1) if m%12==pc]
            if '^' in d: cands=[m for m in cands if m>prev] or cands
            if 'v' in d: cands=[m for m in cands if m<prev] or cands
            m=min(cands,key=lambda c: abs(c-prev)); prev=m; notes.append((m,b))
        assert abs(sum(b for _,b in notes)-LENS[i])<1e-9,(v,i,bar)
        out.append(notes)
    return out
BARS={v:bars(v) for v in VO}
INTRO=list(range(17,25)); INTER=list(range(21,25)); STANZA=list(range(1,9))*2+list(range(9,25))   # bars 1-8 are repeated (:|| after bar 8)
def build(nv=2):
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
        if n>1:
            a0=t
            for k in INTER: bar(k,'inter')
            REG.append(('inter',a0,t))
        a0=t
        for k in STANZA: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(2); print(REG,TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r!='v1': continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(k,' '.join(row))
