# BE 153 "Las Situtu Rohangku" -- F = do (F major), 4/4, one-beat pickup.  Form: line A twice (:||), then line B (8 bars).
# Bars: 1 = pickup A, 2-4, 5 = final A (3 beats) | 6 = pickup B, 7-13, 14 = final (3 beats).
# Intro = the end of line B: pickup "3" + bars 11-14 ("5 4 3 1 | 1 3 2 3 | 5 4 3 2 | 1 . .").  No interlude.
# Tokens: degree[#|b][^|v]:beats ("-" / "." in the book = hold).  Octave: nearest to the previous note, ^ above, v below.
S={1:"1:1",2:"1:1 5^:1 3:1 1:1",3:"1:1 3:1 2:1 3:1",4:"5:1 4:1 3:1 2:1",5:"1:3",
   6:"3:1",7:"3:1 5:1 5:1 3:1",8:"2:3 1:1",9:"3:1 4:1 5:1 2:1",10:"3:2 1:1 3:1",11:"5:1 4:1 3:1 1:1",12:"1:1 3:1 2:1 3:1",13:"5:1 4:1 3:1 2:1",14:"1:3"}
A={1:"5:1",2:"6:1 5:1 5:1 6:1",3:"1:2 7:1 1:1",4:"2:1 1:1 1:1 7:1",5:"1:3",
   6:"1:1",7:"1:1 1:1 1:1 1:1",8:"7:3 1:1",9:"1:1 1:1 1:1 7:1",10:"1:1 7:1 6:1 1:1",11:"2:1 1:1 1:1 6:1",12:"1:2 7:1 1:1",13:"1:1 1:1 1:1 7:1",14:"1:3"}
T={1:"3:1",2:"3:1 2:1 3:1 4:1",3:"5:2 5:1 5:1",4:"7:1 6:1 5:1 4:1",5:"3:3",
   6:"5:1",7:"6:1 5:1 6:1 5:1",8:"5:3 3:1",9:"5:1 6:1 5:1 5:1",10:"5:2 4:1 5:1",11:"5:1 6:1 5:1 4:1",12:"5:2 5:1 5:1",13:"5:1 6:1 5:1 4:1",14:"3:3"}
B={1:"1^:1",2:"6:1 7:1 1:1 4v:1",3:"3v:1 1:1 5^:1 1:1",4:"5:1 6:.5 7:.5 1:1 5:1",5:"1v:3",
   6:"1^:1",7:"6:1 3v:1 4:1 1:1",8:"5^:3 1:1",9:"1:1 6:1 3v:.5 4:.5 5:1",10:"1v:2 4:1 1:1",11:"4:1 6:.5 7:.5 1:1 4:1",12:"3v:1 1:1 5^:1 1:1",13:"3v:1 4:1 5:1 5:1",14:"1v:3"}
LENS={k:(1 if k in(1,6) else 3 if k in(5,14) else 4) for k in S}
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,79,65),'A':(55,72,60),'T':(48,67,57),'B':(36,55,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[6,11,12,13,14]; STANZA=[1,2,3,4,5,1,2,3,4,5,6,7,8,9,10,11,12,13,14]
def build(nv=4):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=3.0; prev={v:RANGE[v][2] for v in VO}   # pickup on beat 4 of bar 0
    def bar(k,region):
        nonlocal t
        for v in VO:
            lo,hi,_=RANGE[v]; x=t
            for tk in SRC[v][k].split():
                d,b=tk.split(':'); b=float(b)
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
    V,REG,SEC,TOT=build(4); print(REG[:2],TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split(); seen=set()
    for s,e,k,r in SEC:
        if r!='v1' or k in seen: continue
        seen.add(k); row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(k,' '.join(row))
