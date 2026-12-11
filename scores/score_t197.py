# "O Tuhan Jesus, Ho Rajangku" -- As = do (Ab major), 4/4, one-beat pickup, 17 bars + final (the final "1" is cut off in
# the scan: do, 3 beats).  "x . y z" (overlined .y) = dotted quarter + 8th + quarter + quarter; "x . y ." = two halves.
# 4 with a slash (bars 10, 11: "3 4/ 5 1", alto "5 . 4/ .") = 4# = D natural.
# Rests ("0") stay silent in the soprano (the breath); alto/tenor/bass hold their chord through them (HOLD) so the
# accompaniment does not drop out.  Intro = from the "5" at the end of bar 12 to the end (bars 0i + 13-18).
S={0:"5v:1",1:"1:1.5 2:.5 3:1 1:1",2:"6v:2 2:2",3:"1:1 7:1 0:1 5v:1",4:"6:1 7:1 1:1 4:1",5:"3:2 2:2",6:"1:2 0:1 5v:1",
   7:"1:1.5 2:.5 3:1 1:1",8:"6v:2 2:2",9:"1:1 7:1 0:1 2:1",10:"3:1 4#:1 5:1 1v:1",11:"7:2 6:2",12:"5v:2 0:1 5^:1",
   13:"4:3 3:1",14:"2:1 2:1 3:1 4:1",15:"5:2 0:1 5v:1",16:"6:1 7:1 1:1 4:1",17:"3:2 2:2",18:"1:3",20:"5^:1"}
A={0:"3:1",1:"5:1.5 5:.5 5:1 5:1",2:"4:2 6:2",3:"5:1 5:1 0:1 5:1",4:"4:1 4:1 3:1 6:1",5:"5:3 4:1",6:"3:2 0:1 3:1",
   7:"3:1.5 5:.5 5:1 5:1",8:"4:2 6:2",9:"5:1 5:1 0:1 5:1",10:"5:1 6:1 5:1 6:1",11:"5:2 4#:2",12:"5:2 0:1 5:1",
   13:"5:3 5:1",14:"5:1 5:1 5:1 6:1",15:"5:2 0:1 5:1",16:"4:1 4:1 5:1 4:1",17:"5:3 4:1",18:"3:3",20:"5:1"}
T={0:"1:1",1:"3:1.5 2:.5 1:1 1:1",2:"1:2 4:2",3:"3:1 2:1 0:1 1:1",4:"1:1 2:1 1:1 1:1",5:"1:2 7:2",6:"1:2 0:1 1:1",
   7:"1:1.5 7:.5 1:1 1:1",8:"1:2 4:2",9:"3:1 2:1 0:1 7:1",10:"1:1 1:1 2:1 3:1",11:"2:3 1:1",12:"7:2 0:1 7:1",
   13:"2:3 1:1",14:"7:1 7:1 1:1 1:1",15:"1:2 0:1 1:1",16:"1:1 2:1 1:1 1:1",17:"1:2 7:2",18:"1:3",20:"7:1"}
B={0:"1:1",1:"1:1.5 7:.5 1:1 5v:1",2:"4^:2 2:2",3:"5:1 5:1 0:1 3:1",4:"4^:1 2:1 6:1 4^:1",5:"5:2 5v:2",6:"1:2 0:1 1:1",
   7:"6:1.5 5:.5 1:1 3:1",8:"4^:2 2:2",9:"5:1 5:1 0:1 5:1",10:"1:1 6:1 7:1 1:1",11:"2:2 2:2",12:"5:2 0:1 5:1",
   13:"7v:3 1:1",14:"5^:1 5:1 1:1 6:1",15:"3^:2 0:1 3:1",16:"4^:1 2:1 3:1 6v:1",17:"5^:2 5v:2",18:"1:3",20:"5^:1"}
LENS={k:(1 if k in(0,20) else 3 if k==18 else 4) for k in S}
TONIC=68
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,79,68),'A':(55,72,60),'T':(48,67,56),'B':(36,55,44)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[20,13,14,15,16,17,18]; STANZA=[0]+list(range(1,19))
def build(nv=5):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=3.0; prev={v:RANGE[v][2] for v in VO}
    def bar(k,region):
        nonlocal t
        for v in VO:
            lo,hi,_=RANGE[v]; x=t
            for tk in SRC[v][k].split():
                d,b=tk.split(':'); b=float(b)
                if d=='0':
                    if v!='S' and V[v] and abs(V[v][-1][0]+V[v][-1][1]-x)<1e-6:      # HOLD: lower voices sustain
                        s0,d0,m0=V[v][-1]; V[v][-1]=(s0,d0+b,m0)
                    x+=b; continue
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
    V,REG,SEC,TOT=build(5); print(REG[:2],TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split(); seen=set()
    for s,e,k,r in SEC:
        if r not in('v1','intro') or (r,k) in seen: continue
        seen.add((r,k)); row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(r[:2],k,' '.join(row))
