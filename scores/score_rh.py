# BE "Ria ma Hita Sasude" (No. 16 on the handwritten score) -- F = do, 4/4, one-beat pickup, march, Christmas.
# Keys 1-9 = bars 1-9 (bar 9 has 3 beats: "2 2 1").  Key 19 = bar 9 with the 1 held 3 (+2 beats; intro/interlude
# ends, and the last stanza where the stretch makes it 5).  Intro (red) = bar 6 beats 2-4 (key 26) + bars 7-9.
# Interlude (green) = bar 8 beats 2-4 (key 28) + bar 9.  Stanza end -> interlude: straight on.
S={0:"1v:1",1:"5^:1 5:1 5:1 5:1",2:"6:1 5:.5 4:.5 3:1 2:1",3:"3:1 5:1 6:1 4#:1",4:"5:1 3:1 5:1 5:1",5:"5:1 3:.5 4:.5 5:1 3:1",
   6:"2:1 5:1 4:1 3:1",7:"2:1 2:1 1:.5 2:.5 3:.5 4:.5",8:"5:1 3:1 4:1 3:1",9:"2:1 2:1 1:1",26:"5:1 4:1 3:1",28:"3:1 4:1 3:1"}
A={0:"1:1",1:"2:1 1:1 7:1 1:1",2:"1:1 7:1 1:1 7:1",3:"1:1 2:1 1:1 1:1",4:"7:1 1:1 2:1 1:1",5:"7:1 1:1 7:1 1:1",
   6:"7:1 1:1 1:.5 7:.5 1:1",7:"1:1 7:1 1:.5 7:.5 1:1",8:"7:1 1:1 1:1 1:1",9:"1:1 7:1 1:1",26:"1:1 1:.5 7:.5 1:1",28:"1:1 1:1 1:1"}
T={0:"3:1",1:"4:1 3:1 4:1 3:1",2:"4:.5 3:.5 2:1 1:1 5^:1",3:"5:1 5:1 3:1 6:1",4:"5:1 5:1 5:.5 4:.5 3:1",5:"2:1 1:1 2:1 3:.5 4:.5",
   6:"5^:1 3:1 4:1 5:1",7:"6:1 5:.5 4:.5 3:.5 5:.5 6:1",8:"2v:1 5:1 4:1 5:1",9:"6:1 5:.5 4:.5 3:1",26:"3:1 4:1 5:1",28:"5:1 4:1 5:1"}
B={0:"1^:1",1:"7:1 1:1 2:1 1:1",2:"4v:1 5:1 1:1 5v:1",3:"1:1 7:1 1:1 2:1",4:"5v:1 1:1 7:1 1:1",5:"5v:1 6:1 5:1 1:1",
   6:"5v:1 1v:1 2:1 3:1",7:"4:1 5:1 6:.5 5:.5 1:.5 6:.5",8:"5:1 1:1 6:1 5:1",9:"4:1 5:1 1v:1",26:"1v:1 2:1 3:1",28:"1^:1 6:1 5:1"}
def _hold(tk,b): t=tk.split(); t[-1]=t[-1].split(':')[0]+':'+str(b); return ' '.join(t)
for X in (S,A,T,B): X[19]=_hold(X[9],3)
LENS={0:1,9:3,19:5,26:3,28:3}
for k in S: LENS.setdefault(k,4)
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(62,81,72),'A':(55,74,64),'T':(48,67,55),'B':(36,57,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[26,7,8,19]; INTER=[28,19]; STANZA=[0,1,2,3,4,5,6,7,8,9]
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
        for k in STANZA[:-1]+([9] if n<nv else [19]): bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(7); print(REG[:4],TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('intro','v1','i2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(r,k,' '.join(row[::2]))
