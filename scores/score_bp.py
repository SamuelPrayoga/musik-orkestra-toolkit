# BL 156 "Beha ma Panjalongku" -- C = do, 4/4, one-beat pickup.  Part A (bars 1-4) repeated, then refrain B (bars 6-13).
# Stanza = 64 beats.  Intro = "5" of bar 9 (beat 4) + bars 10-13.  Interlude = "5" of bar 11 (beat 4) + bars 12-13.
# Crossed 4 = F sharp (4#).  Keys 100-104 = second pass of A.
S={0:"1v:1",1:"5:1 5:1 6:1 7:1",2:"1:2 1:1 3:1",3:"2:1 1:1 6v:1 7:1",4:"1:2 0:1",
   5:"1^:1",6:"3:1 3:1 2:1 1:1",7:"2:2 7v:1 5v:1",8:"1^:1 7v:1 6v:1 6:1",9:"5v:3 5:1",10:"3:1 5:1 6:1 5:1",11:"5:2 3:1 5:1",
   12:"6:1 1^:1 1:1 7v:1",13:"1:3",20:"5:1",21:"5:1"}
A={0:"1:1",1:"2:1 1:1 1:1 4:1",2:"3:1 4:1 3:1 5:1",3:"5:.5 4:.5 3:1 6:1 5:.5 4:.5",4:"3:2 0:1",
   5:"3:1",6:"5:1 5:1 5:.5 4:.5 3:1",7:"2:1 4#:1 5:1 5:1",8:"5:.5 4:.5 5:1 5:1 4#:1",9:"5:3 2v:1",10:"1:1 1:1 1:1 1:1",11:"1:1 7v:1 1:1 3:1",
   12:"4:1 5:1 4:1 2:1",13:"3:3",20:"2:1",21:"3:1"}
T={0:"3:1",1:"5:.5 4:.5 3:1 4:1 4:1",2:"5:1 6:1 5:1 1^:1",3:"7v:1 1:1 2:1 2:1",4:"1:2 0:1",
   5:"1:1",6:"1:1 1:1 7v:1 1:1",7:"6v:1 2:1 2:1 7v:1",8:"1:1 2:1 3:1 2:.5 1:.5",9:"7v:3 5v:1",10:"5:1 5:1 4:1 3:1",11:"2:1 5:1 5:1 1^:1",
   12:"1:1 1:1 6v:1 5:1",13:"5:3",20:"5:1",21:"1:1"}
B={0:"1:1",1:"7v:1 1:1 4:1 2:1",2:"1:1 5v:1 1:1 1:1",3:"5v:1 6:1 4:1 5:1",4:"1:2 0:1",
   5:"1:1",6:"1:1 3:1 5:1 6:1",7:"4#:1 2:1 5:1 3:1",8:"6v:1 7:1 1:1 2:1",9:"5v:3 7v:1",10:"1:1 3:1 4:1 1:1",11:"5v:2 1:1 1:1",
   12:"4:1 3:1 4:1 5:1",13:"1v:3",20:"7:1",21:"1:1"}
for X in (S,A,T,B):
    for k in range(0,5): X[100+k]=X[k]
LENS={0:1,100:1,4:3,104:3,5:1,13:3,20:1,21:1,30:3}
for X in (S,A,T,B): X[30]=X[13]
for k in S: LENS.setdefault(k,4)
TONIC=60
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,81,72),'A':(55,72,64),'T':(48,65,55),'B':(36,57,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
# key 20 = beat 4 of bar 9 (G, intro pickup); key 21 = beat 4 of bar 11 (interlude pickup)
INTRO=[20,10,11,12,13]; INTER=[21,12,13]; STANZA=[0,1,2,3,4,100,101,102,103,104,5,6,7,8,9,10,11,12,13]
def build(nv=8,t0=6.0):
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
        for k in STANZA: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(8); print(REG[:4],TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('intro','v1','i2') or k>=100: continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(r,k,' '.join(row))
