# "Na Sian Ginjang Do" (melody: Vom Himmel hoch) -- C = do, 4/4, eighth-note pickups ("0 1").
# Key 0 = opening pickup (1/2 beat).  Bars 2, 4, 6 end with "0 x" (8th rest + 8th pickup).
# Bar 8 "4 2 1 - . ." = final 1 held 4 beats (Samuel: +2 beats).  Key 30 = last stanza's bar 8 (1 held 3 -> stretched to 5).
# Intro (green) = 8th pickup of bar 4 + bars 5-8.  Interlude (blue) = 8th pickup of bar 6 + bars 7-8.  Crossed 4 = F#, crossed 5 = G#.
S={0:"1^:.5",1:"7v:1 6:1 7:1 5:1",2:"6:1 7:1 1^:1 0:.5 1:.5",3:"1:1 5v:1 5:1 3:1",4:"5:1 4:1 3:1 0:.5 3:.5",
   5:"6:1 6:1 5:1 7:1",6:"1^:1 6:1 5:1 0:.5 1^:.5",7:"7:1 6:1 5:1 3:1",8:"4:1 2:1 1:4",20:"3v:.5",21:"1^:.5"}
A={0:"5^:.5",1:"5:1 4#:1 5:1 3:1",2:"4:1 4:1 5:1 0:.5 3:.5",3:"3:1 2:1 3:1 1:1",4:"2:1 2:.5 1:.5 7v:1 0:.5 1:.5",
   5:"3:1 4:1 3:1 5:1",6:"5:1 4#:1 5:1 0:.5 3:.5",7:"3:1 1:.5 2:.5 3:1 1:1",8:"1:1 7v:1 1:4",20:"1v:.5",21:"3:.5"}
T={0:"3^:.5",1:"2:1 2:1 2:1 1:1",2:"1:1 2:1 3:1 0:.5 5v:.5",3:"6:1 2^:1 1:1 5v:1",4:"7:1 6:1 5#:1 0:.5 6:.5",
   5:"1:1 1:1 1:1 2:1",6:"1:1 2:.5 1:.5 7v:1 0:.5 1:.5",7:"5v:1 6:.5 7:.5 1:1 5v:1",8:"4:1 5:.5 4:.5 3:4",20:"6:.5",21:"1^:.5"}
B={0:"1:.5",1:"5v:1 2^:1 5v:1 1^:1",2:"4:1 2v:1 1:1 0:.5 1:.5",3:"6v:1 7:1 1:1 1:1",4:"7v:1 2v:1 3:1 0:.5 6:.5",
   5:"6:1 4v:1 1:1 5v:1",6:"6:1 2:1 5v:1 0:.5 6:.5",7:"3:1 4:1 1:1 1:1",8:"2:1 5v:1 1:4",20:"6v:.5",21:"6v:.5"}
LENS={0:.5,8:6,9:4,20:.5,21:.5,30:5}
for X in (S,A,T,B): X[9]=X[8].replace(':4',':2')   # interlude end: '1 -' only, straight into the stanza
for X in (S,A,T,B): X[30]=X[8].replace(':4',':3')
for k in S: LENS.setdefault(k,4)
TONIC=60
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,81,72),'A':(55,72,67),'T':(48,67,64),'B':(38,57,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[20,5,6,7,8]; INTER=[21,7,8]; STANZA=[0,1,2,3,4,5,6,7,8]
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
        for k in STANZA[:-1]+([9] if n<nv else [30]): bar(k,f'v{n}')   # stanza end '1 -' only, straight into the interlude
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(8); print(REG[:4],TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('intro','v1','i2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(r,k,' '.join(row))
