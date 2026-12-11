# BE 52 "Debata Baen Donganmi" (handwritten SATB) -- As = do (Ab major), 3/4.  "-"/"." in the score = hold, 0 = rest.
# Slashed digits are raised: 4# = D natural, 5# = E natural, 2# = B natural.  The handwriting marks octave dots only
# sometimes, so each note's octave is chosen inside the voice's range, nearest to the previous note.
S=["3:2 3:1","5:1 4:1 2:1","1:2 3:.5 2:.5","1:2 0:1","3:2 2:1","1:2 1:1","1:1 2:1 3:1","5:1 4:1 2:1","2:2 1:1","7:2 1:1",
   "2:1 5:1 4:1","4:2 3:1","3:2 3:1","2:1 1:1 7:1","1:1 7:1 6:1","5:2 0:1","2:2 2:1","5:1 3:1 1:1","1:2 2:1","3:2 0:1",
   "3:2 3:1","6:2 4:.5 2:.5","1:2 7:1","1:2 0:1"]
A=["1:2 7:1","6:2 6:1","5:2 7:1","5:2 0:1","5:2 4:1","3:2 4:1","5:2 5:1","5:2 5:1","5:2 4#:1","5:2 5:1","5:2 5:1","5:2 5:1",
   "5#:2 6:1","4#:2 5:1","6:1 5:1 4#:1","5:2 0:1","5:2 5:1","5:2 5:1","6:1 5:1 5:1","5:2 0:1","5:2 7:1","6:2 6:1","5:2 4:1","3:2 0:1"]
T=["5:2 5:1","4:1 2:1 4:1","3:2 4:1","3:2 0:1","1:2 7:1","5:2 6:1","1:1 7:1 1:1","7:2 7:1","7:2 6:1","5:2 5:1","7:2 2:1","2:2 1:1",
   "2:2 1:1","6:2 5:1","3:1 2:1 1:1","7:2 0:1","7:2 7:1","1:2 1:1","1:2 7:1","1:2 0:1","1:2 1:1","1:2 2:.5 4:.5","3:2 2:1","1:2 0:1"]
B=["1:2 1:1","4:2 4:1","5:2 5:1","1:2 0:1","1:2 1:1","1:2 4:1","3:1 2:1 1:1","5:2 5:1","5:1 7:1 2:1","5:1 4:1 3:1","2:2 7:1","1:2 1:1",
   "7:2 6:1","2:1 2#:1 3:1","1:1 2:1 2:1","5:2 0:1","5:2 4:1","3:2 3:1","4:1 3:1 2:1","1:2 0:1","1:2 1:1","4:2 4:1","5:2 5:1","1:2 0:1"]
TONIC=68                                   # Ab4
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(63,79,72),'A':(58,74,68),'T':(51,67,63),'B':(36,55,44)}   # (low, high, starting reference)
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
def bars(v):
    lo,hi,prev=RANGE[v]; out=[]
    for bar in SRC[v]:
        notes=[]
        for tk in bar.split():
            d,b=tk.split(':'); b=float(b)
            if d=='0': notes.append((None,b)); continue
            pc=(TONIC+DEG[d[0]]+(1 if '#' in d else 0))%12
            cands=[m for m in range(lo,hi+1) if m%12==pc]
            m=min(cands,key=lambda c: abs(c-prev)); prev=m; notes.append((m,b))
        assert abs(sum(b for _,b in notes)-3)<1e-9,(v,bar)
        out.append(notes)
    return out
BARS={v:bars(v) for v in VO}
INTRO=[21,22,23,24]; STANZA=list(range(1,25))
def build(nv=7):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=0.0
    def bar(k,region):
        nonlocal t
        for v in VO:
            x=t
            for m,d in BARS[v][k-1]:
                if m is not None: V[v].append((x,d,m))
                x+=d
        SEC.append((t,t+3,k,region)); t+=3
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
    V,REG,SEC,TOT=build(7); print(REG[:2],TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r!='v1': continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(k,row)
