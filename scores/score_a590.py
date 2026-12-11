# BE 590 "Advent" (handwritten SATB) -- Es = do (Eb major), 3/4, one-beat pickup.  "-"/"." = hold, 0 = rest.
# Bars: 0 = pickup (1 beat), 1..15 (3 beats), 16 = end of line 1 (2 beats), 17 = pickup of line 2 (1 beat),
# 18..27 (3 beats), 28 = final (2 beats).  One stanza = 81 beats = 27 full bars.
# Octave: nearest to the previous note inside the voice range; "^" forces the next pitch above, "v" below.
S=["5:1","1:2 2:1","3:2 5:1","6:2 5:1","5:2 5:1","1:2 5:1","6:1 5:1 6:1","5:2 4:1","3:2 3:1","2:2 2:1","4:2 6:1","5:2 6:1",
   "5:2 5:1","2:2 2:1","4:1 5:1 4:1","3:2 2:1","1:2",
   "5:1","1:3","2:1 1:1 2:1","3:3","0:2 5:1","6:2 4:1","1^:1 6:1 1:1","5:2 0:1","0:2 5:1","3:3","2:2 3:1","1:2"]
A=["5:1","5:2 7:1","1:2 3:1","4:2 3:1","3:1 2:1 3:1","5:2 3:1","4:1 3:1 4:1","2:1 1:1 2:1","1:2 1:1","7:2 7:1","2:2 2:1","2:1 1:1 2:1",
   "3:2 3:1","7:1 6:1 7:1","2:1 3:1 2:1","1:1 6:1 7:1","5:2",
   "5:1","5:3","7:1 6:1 7:1","1:2 1:1","1:2 1:1","1:2 1:1","6^:1 4:1 6:1","3:2 2:1","1:1 0:1 3:1","1:2 1:1","6:1 7:1 1:1","5:2"]
T=["5:1","1v:2 5^:1","5:2 1:1","1:2 1:1","1:1 7:1 5:1","1:2 1:1","6:2 1:1","7:1 6:1 7:1","5:2 5:1","5:2 5:1","6:2 4:1","4:1 3:1 4:1",
   "5:2 5:1","5:2 5:1","6:2 6:1","5:1 4:1 5:1","3:2",
   "2:1","1:3","4:1 3:1 5:1","5:2 7:1","5:2 5:1","4:2 6:1","1:2 1:1","5:2 4:1","3:2 5:1","5:2 3:1","2:1 4:1 5:1","3:2"]
B=["5:1","3:2 5:1","1:2 3:1","4:2 5:1","1:1 5:1 3:1","3:2 1:1","4:2 4:1","3:2 5:1","1:2 1:1","5:2 5:1","2:2 2:1","5:2 5:1",
   "1:2 1:1","5:1 4:1 3:1","2:1 1:1 4:1","5:2 5:1","1:2",
   "5:1","3:3","5:3","1:2 5:1","1:2 1:1","4v:2 4:1","4:2 4:1","1:2 5:1","6:2 3:1","5:2 6:1","4:1 2:1 5:1","1:2"]
LENS=[1]+[3]*15+[2,1]+[3]*10+[2]
TONIC=63                                   # Eb4
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(58,79,60),'A':(55,72,60),'T':(46,67,55),'B':(36,55,46)}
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
INTRO=list(range(17,29)); STANZA=list(range(0,29))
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
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(k,row)
