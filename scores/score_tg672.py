# BE 672 "Tung Godang Situtu" (handwritten SATB) -- C = do, 4/4, one-beat pickup (two 8ths).
# Durations in beats: overlined pairs = 8ths (.5 .5); "x.y" overlined = dotted 8th + 16th (.75 .25); "x . ." = 3 beats.
# Bars: 0 verse pickup (1), 1..7 verse (4), 8 verse end (3), 9 refrain pickup (1), 10..12 refrain (4),
# 13 refrain bar 4 without its last beat (3), 14 its last beat = pickup of the last phrase (1), 15..17 (4), 18 end (3).
# One stanza = 64 beats = 16 bars.  Octave: nearest to the previous note in range; "^" = above, "v" = below.
S=["3:.5 4:.5","5:1 5:.75 5:.25 5:1 3:.5 5:.5","6:1 6:.75 6:.25 6:1 6:.5 6:.5","5:1 1^:.75 1:.25 1:1 7:.5 1:.5","2:3 1:.5 2:.5",
   "3:1 3:.75 2:.25 1:1 1:.5 7:.5","6:1 6:.75 1:.25 5:1 5:.5 5:.5","6:.5 1:.5 1:.5 2:.5 3:1 2:.75 2:.25","1:3",
   "1:.5 2:.5","3:1 5:.75 5:.25 5:1 1:.5 7:.5","6:1 6:.5 1:.5 5:1 5:.5 5:.5","1^:1 1:.75 1:.25 1:1 7:.5 1:.5","2:3","1:.5 2:.5",
   "3:1 3:.75 2:.25 1:1 1:.5 7:.5","6:1 6:.75 1:.25 5:1 5:.5 5:.5","6:.5 7:.5 1:.5 2:.5 3:1 2:.75 2:.25","1:3"]
A=["1:.5 2:.5","3:1 3:.75 3:.25 3:1 1:.5 3:.5","4:1 4:.75 4:.25 4:1 4:.5 4:.5","3:1 4#:.75 4#:.25 5:1 4:.5 6:.5","5:3 3:.5 4:.5",
   "5:1 5:.75 4:.25 3:1 3:.5 5:.5","4:1 4:.75 4:.25 3:1 3:.5 3:.5","4:.5 4:.5 3:.5 6:.5 5:1 4:.75 4:.25","3:3",
   "3:.5 4:.5","5:1 3:.75 3:.25 3:1 3:.5 5:.5","4:1 4:.5 4:.5 3:1 2:.5 4:.5","3:1 3:.75 3:.25 3:1 4:.5 3:.5","5:3","3:.5 4:.5",
   "5:1 5:.75 4:.25 3:1 3:.5 5:.5","4:1 4:.75 4:.25 3:1 3:.5 3:.5","4:.5 2:.5 3:.5 4#:.5 5:1 4:.75 4:.25","3:3"]
T=["5:.5 5:.5","1:1 1:.75 1:.25 1:1 5:.5 1:.5","1:1 1:.75 1:.25 1:1 2:.5 2:.5","1:1 1:.75 2:.25 3:1 2:.5 1:.5","7:3 6:.5 7:.5",
   "1:1 1:.75 7:.25 5:1 5:.5 2^:.5","1:1 1:.75 1:.25 1:1 1:.5 1:.5","1:.5 6:.5 7:.5 1:.5 1:1 4:.75 4:.25","3:3",
   "3:.5 7:.5","1:1 1:.75 1:.25 1:1 5:.5 1:.5","1:1 1:.5 1:.5 1:1 7:.5 2:.5","3:1 3:.75 3:.25 3:1 2:.5 3:.5","7:3","3:.5 7:.5",
   "1:1 1:.75 7:.25 5:1 5:.5 5:.5","1:1 1:.75 1:.25 1:1 1:.5 1:.5","1:.5 2:.5 3:.5 7:.5 1:1 4:.75 4:.25","3:3"]
B=["1:.5 1:.5","1:1 1:.75 1:.25 1:1 1:.5 1:.5","4v:1 4:.75 4:.25 4:1 4:.5 4:.5","3:1 2:.75 2:.25 3:1 2:.5 4#:.5","5:3 3:.5 5:.5",
   "1:1 1:.75 2:.25 3:1 1:.5 3:.5","4v:1 4:.75 6:.25 1:1 1:.5 3:.5","4:.5 2:.5 1:.5 4v:.5 5:1 5:.75 5:.25","1:3",
   "5:.5 5:.5","1:1 1:.75 1:.25 1:1 1:.5 3:.5","4v:1 4:.5 4:.5 1^:1 5:.5 4:.5","3^:1 6v:.75 1:.25 3:1 2:.5 1:.5","5:3","3^:.5 5:.5",
   "1:1 1:.75 2:.25 3:1 1:.5 3:.5","4v:1 4:.75 6:.25 1:1 1:.5 3:.5","4:.5 2:.5 3:.5 4#:.5 5:1 5:.75 5:.25","1:3"]
LENS=[1]+[4]*7+[3,1]+[4]*3+[3,1]+[4]*3+[3]
PICK=(0,9,14)
TONIC=60                                   # C4
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,81,62),'A':(55,74,58),'T':(48,67,55),'B':(36,55,48)}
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
INTRO=[14,15,16,17,18]; STANZA=list(range(0,19))
def build(nv=4):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=0.0
    def bar(k,region):
        nonlocal t
        for v in VO:
            x=t
            for m,d in BARS[v][k]:
                if m is not None: V[v].append((x,d,m))
                x+=d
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
    V,REG,SEC,TOT=build(4); print(REG[:2],TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r!='v1': continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(k,' '.join(row))
