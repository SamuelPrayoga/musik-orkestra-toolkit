# "Naung Moru do Muse Sataon" -- F = do, 4/4, one-beat pickup.  Stanza = 60 beats (six 10-beat phrases).
# Part A (bars 0-5) is repeated (double bar), keys 100-105.  Stanza = 80 beats, eight 10-beat phrases.
# Intro = last phrase pair (key 21 = pickup "5" of bar 11, then bars 12-16).  Crossed 4 = B natural (4#).  0 = rest.
S={0:"5v:1",1:"1:1 2:1 3:1 1:1",2:"5^:1 5:1 3:1 1:1",3:"0:1 3:1 2:1 5:1",4:"3:1 6:1 5:1 4#:1",5:"5:3",6:"2v:1",
   7:"2:1 2:1 7v:1 5v:1",8:"1:1 2:1 3:1 1:1",9:"0:1 3:1 2:1 3:1",10:"1:1 7v:1 6v:1 6:1",11:"5v:3 5:1",
   12:"1:1 2:1 3:1 1:1",13:"5^:1 5:1 3:1 1:1",14:"0:1 5^:1 1v:1 4^:1",15:"7v:1 1:.5 2:.5 3:1 2:1",16:"1:3",21:"5:1"}
A={0:"3:1",1:"5:1 5:1 5:1 1^:1",2:"1:1 7:1 5v:1 6:1",3:"0:1 1:1 7:1 2^:1",4:"1:1 3:1 2:1 2:1",5:"7:3",6:"7:1",
   7:"6v:1 7:1 5v:1 5:1",8:"6:1 7:1 1:.5 7:.5 6:1",9:"0:1 1:1 7:1 5v:1",10:"6:1 5:1 5:1 4#:1",11:"5:3 5:1",
   12:"5:1 5:1 5:1 6:1",13:"1:1 7:1 5v:1 6:1",14:"0:1 7:1 6:1 6:1",15:"4v:1 5:.5 7:.5 1:1 7:1",16:"5:3",21:"5:1"}
T={0:"1:1",1:"3:1 2:1 1:1 3:1",2:"3:1 2:1 3:1 4:1",3:"0:1 5:1 5:1 5:1",4:"5:1 1^:1 7v:1 6:1",5:"5:3",6:"5:1",
   7:"2v:1 2:1 2:1 3:1",8:"4:1 5:1 5:1 4:1",9:"0:1 5:1 5:1 3:1",10:"3:1 3:1 3:1 2:.5 1:.5",11:"7v:3 7:1",
   12:"1:1 7v:1 1:1 1:1",13:"1:1 2:1 3:1 4:1",14:"0:1 5:1 3:1 4:1",15:"2:1 3:.5 4:.5 5:1 5:.5 4:.5",16:"3:3",21:"7:1"}
B={0:"1v:1",1:"1^:1 7:1 1:1 6:1",2:"3v:1 5:1 1:1 4v:1",3:"0:1 1^:1 5v:1 7:1",4:"1:1 6v:1 7:.5 1:.5 2:1",5:"5v:3",6:"5:1",
   7:"7:1 2v:1 5:1 1:1",8:"6v:1 5:1 1:1 4v:1",9:"0:1 1:1 5^:1 1^:.5 7:.5",10:"6v:1 3v:1 1:1 2:1",11:"5^:3 5:.5 4:.5",
   12:"3v:1 5:1 1:1 4v:1",13:"3v:1 5:1 1:1 4v:1",14:"0:1 3:1 6:1 2v:1",15:"5:.5 4:.5 3:.5 2:.5 1:1 5^:1",16:"1v:3",21:"5:.5 4:.5"}
for X in (S,A,T,B):
    for k in range(0,6): X[100+k]=X[k]
LENS={k:(1 if k in(0,6,21,100) else 3 if k in(5,16,105) else 4) for k in S}
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(58,79,65),'A':(55,72,62),'T':(48,65,55),'B':(36,57,50)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[21,12,13,14,15,16]; STANZA=list(range(0,6))+list(range(100,106))+list(range(6,17))
def build(nv=6,t0=7.0):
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
        a0=t
        for k in STANZA: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(6); print(REG[:3],TOT)
    PC='C C# D Eb E F F# G G# A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('intro','v1'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(r,k,' '.join(row))
