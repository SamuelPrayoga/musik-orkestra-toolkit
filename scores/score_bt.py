# BL 51 "Di Betlehem do Tubu" -- F = do, 4/4, one-beat pickup, final "1" written as one beat (next pickup follows).
# Stanza ends on key 16 ("1" held 3 beats) before each interlude.  Intro = bars 9-12, then the final "1" held two extra beats, no rest (key 13).  Interlude = the "3 4" of bar 10
# (key 14) + bar 11 + "1" held (key 13), as Samuel asked.  Last stanza ends on key 15 (held, stretched to 5 beats).
S={0:"5v:1",1:"1:1 2:.5 4:.5 3:1 2:1",2:"1:.5 7v:.5 1:1 0:1 1:1",3:"2:1 3:.5 4:.5 3:1 2:1",4:"1:2 0:1 5^:1",
   5:"5:.5 4:.5 3:1 4:1 5:1",6:"6:.5 5:.5 4:1 0:1 4:1",7:"3:1 2:1 5:1 4:.5 3:.5",8:"2:3 0:1",
   9:"3:2 2:2",10:"3:2 2:1 3:.5 4:.5",11:"5:1 1v:.5 2:.5 3:1 2:1",12:"1:1",13:"1:3",14:"3:.5 4:.5",15:"1:3",16:"1:3"}
A={0:"3:1",1:"6:1 7:1 1:1 6v:1",2:"5:.5 4:.5 3:1 0:1 6:1",3:"7:1 1:.5 2:.5 1:1 7:1",4:"5:2 0:1 2^:1",
   5:"1:1 1:1 1:1 1:1",6:"1:1 2:1 0:1 5v:1",7:"5:1 5:1 5:1 6:1",8:"7:3 0:1",
   9:"1:2 7:2",10:"5v:1 1:1 7:1 1:1",11:"1:1 1:1 1:1 7:1",12:"5:1",13:"5:3",14:"1:1",15:"5:3",16:"5:3"}
T={0:"1:1",1:"3:1 5:1 5:1 4:1",2:"3:.5 2:.5 1:1 0:1 3:1",3:"5:1 5:.5 6:.5 5:1 4:1",4:"3:2 0:1 5:1",
   5:"3:.5 4:.5 5:1 5:1 5:1",6:"4:.5 5:.5 6:1 0:1 2:1",7:"1:1 7v:1 1:1 1:1",8:"5^:3 0:1",
   9:"5:2 5:2",10:"1v:.5 2:.5 3:.5 4:.5 5:1 5:1",11:"5:1 6:1 5:1 4:1",12:"3:1",13:"3:3",14:"5:1",15:"3:3",16:"3:3"}
B={0:"1:1",1:"6^:1 5:1 1:1 4v:1",2:"5:1 1:1 0:1 6v:1",3:"5:1 1:.5 4:.5 5:1 5:1",4:"1:2 0:1 7v:1",
   5:"1:1 1:1 2:1 3:1",6:"4:.5 3:.5 2:1 0:1 7^:1",7:"1:1 5v:.5 4:.5 3:1 4:1",8:"5:3 0:1",
   9:"1v:1 3:.5 4:.5 5:2",10:"1:2 5v:1 1:.5 2:.5",11:"3:1 4:1 5:1 5:1",12:"1:1",13:"1:3",14:"1:.5 2:.5",15:"1v:3",16:"1:3"}
LENS={0:1,12:1,14:1,13:3,15:3,16:3}
for k in S: LENS.setdefault(k,4)
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(58,79,69),'A':(55,72,65),'T':(48,65,60),'B':(36,57,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[9,10,11,13]; INTER=[14,11,13]; STANZA=list(range(0,13))
def build(nv=6,t0=6.0):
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
        for k in STANZA[:-1]+[15 if n==nv else 16]: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(6); print(REG[:4],TOT)
    PC='C Db D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('intro','v1','i2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(r,k,' '.join(row))
