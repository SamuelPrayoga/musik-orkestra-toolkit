# BE "Aut na Saribu Hali Ganda" (No. 103 on the handwritten score) -- F = do, 4/4.
# Bars 1-5 repeated (key 101 = bar 1 the second time).  Stanzas keep the written rest of bar 1.
# Bars 2-10 = keys 2-10.  Bar 10 "3 2 1 ." ends a stanza (1 held 2, straight into the interlude);
# key 11 = bar 10 with the 1 held 6 (intro end: +4, plus the stanza's rest = 3 more beats than before); key 30 = last stanza (1 held 3 -> 5 by the stretch).
# Intro (green) = bars 6-10.  Interlude (black) = bar 8 beat 4 ("5" pickup, key 20) + bars 9-10.  Crossed 4 = B natural (4#).
S={1:"0:1 5^:1 3:1 5:1",2:"6:1 5:1 4:1 3:1",3:"2:2 1:1 3:1",4:"2:1 1:1 2:1 3:1",5:"4:1 3:1 2:2",
   6:"0:1 2:1 2:1 2:1",7:"3:1 5:1 5:1 4#:1",8:"5:2 0:1 5:1",9:"3:1 1:1 6^:1 4:1",10:"3:1 2:1 1:2",20:"5:1"}
A={1:"0:1 7:1 1:1 1:1",2:"6:1 7:1 6:1 5:1",3:"5:2 3:1 5:1",4:"5:1 6:1 7:1 1:1",5:"1:1 1:1 7:2",
   6:"0:1 7:1 6:1 7:1",7:"1:1 7:1 3:1 2:1",8:"7:2 0:1 5:1",9:"5:1 5:1 6:1 1:1",10:"1:1.5 7:.5 1:2",20:"5:1"}
T={1:"0:1 2:1 1:1 5^:1",2:"4:1 2:1 1:1 1:1",3:"1:1 7:1 1:1 1:1",4:"2:1 3:1 5:1 5:1",5:"6:1 5:1 5:2",
   6:"0:1 2:1 4#:1 5:1",7:"5:1 5:1 6:1 6:1",8:"5:2 0:1 2:1",9:"1:1 1:1 1:1.5 2:.5",10:"3:.5 4:.5 5:1 3:2",20:"2:1"}
B={1:"0:1 5^:1 6:1 3:1",2:"4:1 5:1 6:1 1v:1",3:"5^:2 1v:1 1^:1",4:"7:1 6:1 5:1 1^:1",5:"4v:1 1:1 5^:2",
   6:"0:1 5:1 2:1 5:1",7:"1^:1 3^:1 1:1 2:1",8:"5v:2 0:1 7:1",9:"1:1 3v:1 4:1 6:1",10:"5:1 5:1 1v:2",20:"7^:1"}
def _hold(tk,b): t=tk.split(); t[-1]=t[-1].split(':')[0]+':'+str(b); return ' '.join(t)
for X in (S,A,T,B): X[11]=_hold(X[10],6); X[30]=_hold(X[10],3); X[101]=X[1] if X is T else X[1].replace('^','')   # 101 = bar 1 on the repeat
LENS={10:4,11:8,20:1,30:5}
for k in S: LENS.setdefault(k,4)
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(62,81,72),'A':(55,74,64),'T':(48,67,55),'B':(36,57,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[6,7,8,9,11]; INTER=[20,9,10]; STANZA=[1,2,3,4,5,101,2,3,4,5,6,7,8,9,10]
def build(nv=5,t0=6.0):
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
        for k in STANZA[:-1]+([10] if n<nv else [30]): bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(5); print(REG[:4],TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('intro','v1','i2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(r,k,' '.join(row))
