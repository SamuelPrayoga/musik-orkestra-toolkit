# BL 154 "Padiri Rohamuna" -- F = do, but the tune is in G minor (Dorian colour), 4/4, one-beat pickup, 16 bars, final on
# a G MAJOR chord (B natural: "4" crossed in the tenor).  Crossed figures: 1/ = F# (leading note to G), 4/ = B natural,
# 5/ = C# (leading note to D).  "x - y z" = half + quarters; overlined pairs = 8ths.
# Intro = from the pickup "6" at the end of bar 8 to the end of the song (bars 9-16).  No interlude.
# 7 with a stroke = 7# (marked by Samuel): alto 5, 9, 11, 15; bass 5, 9, 15; soprano 14.  Plain 7 = si natural.
S={0:"2:1",1:"2:1 3:1 4:1 2:1",2:"3:2 1:1 1:1",3:"2:1 2:1 3:1 3:1",4:"6v:3 2:1",5:"2:1 3:1 4:1 2:1",6:"3:2 1:1 1:1",
   7:"2:1 2:1 3:1 3:1",8:"6v:3 6^:1",9:"5:1 4:1 4:1 3:1",10:"4:3 3:1",11:"4:1 5:1 6:1 4:1",12:"5:2 3:1 3:1",
   13:"4:1 3:1 2:1 2:1",14:"3:2 1:1 7#:1",15:"6:1 2:1 2:1 1#:1",16:"2:3"}
A={0:"4v:1",1:"6:1 6:1 6:1 2:1",2:"7:2 1:1 6:1",3:"7:1 6:1 5:1 5:1",4:"4:3 6:1",5:"7#:1 7#:1 2:1 7:1",6:"1:2 5:1 6:1",
   7:"7:1 6:1 6:1 5:1",8:"6:3 1:1",9:"7#:1 1:1 2:1 1:1",10:"1:3 1:1",11:"1:1 7#:1 6:1 1:1",12:"1:1 7:1 1:1 1:1",
   13:"1:.5 7:.5 1:1 1:1 7:1",14:"7:2 6:1 5:1",15:"5:1 4:1 7#:1 6:1",16:"6:3"}
T={0:"2:1",1:"4:1 3:1 2:1 6^:1",2:"6:1 5#:1 6:1 3:1",3:"5:1 2:1 2:1 1#:1",4:"2:3 4:1",5:"4:1 5:1 6:1 5:1",6:"5:1.5 4:.5 3:1 3:1",
   7:"5:1 2:1 7:1 7:1",8:"4:3 4:1",9:"2:1 6^:1 5:1 5:1",10:"6:3 5:1",11:"1v:1 2:.5 3:.5 4:1 1:1",12:"2:1 5:1 5:1 5:1",
   13:"4:1 5:1 6:1 7:.5 6:.5",14:"6:1 5#:1 3:1 4:.5 1:.5",15:"1:1 2:1 3:.5 4:.5 5:1",16:"4#:3"}
B={0:"2:1",1:"2:1 1#:1 2:1 4:1",2:"3:2 6:1 6:1",3:"5:1 4:1 3:1 3:1",4:"2:3 2:1",5:"7#:1 5^:1 2:1 5:1",6:"1:2 1:1 6:1",
   7:"5:1 4:1 3:1 3:1",8:"6:3 4:1",9:"5:1 6:1 7#:1 1:1",10:"4:3 1:1",11:"6^:1 5:1 4:1 6:1",12:"5:2 1:1 1:1",
   13:"2v:1 3:1 4:1 5:.5 4:.5",14:"3:2 6:1 2v:.5 3:.5",15:"4:1 7#^:.5 6:.5 5:1 6:1",16:"2v:3"}
S[21]='6^:1'; A[21]='1:1'; T[21]='4:1'; B[21]='4:1'
LENS={k:(1 if k in(0,21) else 3 if k==16 else 4) for k in S}
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,79,67),'A':(55,72,58),'T':(48,67,55),'B':(36,55,43)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[21,9,10,11,12,13,14,15,16]; STANZA=list(range(0,17))
def build(nv=4):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=3.0; prev={v:RANGE[v][2] for v in VO}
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
    PC='C Db D Eb E F F# G Ab A Bb B'.split(); seen=set()
    for s,e,k,r in SEC:
        if r not in('v1','intro') or (r,k) in seen: continue
        seen.add((r,k)); row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(r[:2],k,' '.join(row))
