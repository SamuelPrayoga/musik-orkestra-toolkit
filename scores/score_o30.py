# BE 30 / BL 36 "O Jesus Sipangolu Au" -- F = do (F major), 3/4, as printed in the book: every line = pickup of three 8ths
# + 3 bars + final dotted quarter (final + next pickup = one bar).  Line A once, refrain B twice (|: :|).
# Intro = refrain + 3 extra beats (final chord held), then stanza 1.  Interlude = "5 5 5 | 4. 2 5 4 | 3." straight into the next stanza.
# Tokens: degree[#|b][^|v][~]:beats; 0 = rest; "x .y" (overlined) = dotted quarter + 8th.  7b = E flat.
S={1:"5v:.5 1:.5 2:.5", 2:"3:1.5 4:.5 2:.5 3:.5", 3:"1:1.5 2:.5 3:.5 4:.5", 4:"5:1.5 6:.5 4:.5 5:.5", 5:"3:1.5",
   6:"1:.5 1:.5 1:.5", 7:"6^:1.5 6:.5 1^:.5 6:.5", 8:"5:1 3:.5 5:.5 5:.5 5:.5", 9:"4:1.5 2:.5 5:.5 4:.5", 10:"3:1.5",
   11:"3~:3", 12:"5:.5 5:.5 5:.5"}
A={1:"5v:.5 5:.5 7:.5", 2:"1:1.5 1:.5 7:.5 1:.5", 3:"1:1.5 7:.5 1:.5 1:.5", 4:"1:1.5 7:.5 1:.5 7:.5", 5:"1:1.5",
   6:"1:.5 5v:.5 7b:.5", 7:"6:1.5 1:.5 1:.5 6:.5", 8:"1:1.5 3:.5 3:.5 3:.5", 9:"2:1.5 6:.5 5:.5 7:.5", 10:"1:1.5",
   11:"1~:3", 12:"3:.5 3:.5 3:.5"}
T={1:"5:.5 5:.5 5:.5", 2:"5:1.5 6:.5 4:.5 5:.5", 3:"3:1.5 4:.5 5:.5 4:.5", 4:"3:1.5 4:.5 6:.5 5:.5", 5:"5:1.5",
   6:"3:.5 3:.5 3:.5", 7:"4:1.5 4:.5 4:.5 4:.5", 8:"3:1 5:.5 5:.5 1:.5 7:.5", 9:"6:1.5 4:.5 2:.5 5:.5", 10:"5:1.5",
   11:"5~:3", 12:"5:.5 1:.5 7:.5"}
B={1:"5^:.5 3:.5 5:.5", 2:"1:1.5 1:.5 6:.5 5:.5", 3:"1:1.5 1:.5 1:.5 6:.5", 4:"5:1.5 4:.5 2:.5 5:.5", 5:"1v:1.5",
   6:"1^:.5 1:.5 1:.5", 7:"4:1.5 4:.5 4:.5 6:.5", 8:"1:1.5 1:.5 1:.5 1:.5", 9:"2^:1 1:1 7:.5 5:.5", 10:"1v:1.5",
   11:"1~:3", 12:"1^:.5 1:.5 1:.5"}
LENS={k:(1.5 if k in(1,5,6,10,12) else 3) for k in S}   # pickups and final notes 1.5 beats (as in the book)
TONIC=65                                   # F4 = plain "1" of the soprano
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,79,69),'A':(57,72,65),'T':(48,67,60),'B':(36,55,41)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[6,7,8,9,10,11]; INTER=[12,9,10]; STANZA=[1,2,3,4,5,6,7,8,9,10,6,7,8,9,10]
def build(nv=6):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=1.5;   # start on beat 2.5 of bar 0 (pickup), so downbeats fall on multiples of 3
    prev={v:RANGE[v][2] for v in VO}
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
                m=min(cands,key=lambda c: abs(c-prev[v]))
                if '~' in d:                                   # tie: extend the previous note when it ends here
                    if V[v] and V[v][-1][2]==m and abs(V[v][-1][0]+V[v][-1][1]-x)<1e-6:
                        s0,d0,_m=V[v][-1]; V[v][-1]=(s0,d0+b,m)
                    x+=b; prev[v]=m; continue
                V[v].append((x,b,m)); prev[v]=m; x+=b
            assert abs(x-t-LENS[k])<1e-9,(v,k,x-t)
        SEC.append((t,t+LENS[k],k,region)); t+=LENS[k]
    a0=t
    for k in INTRO: bar(k,'intro')
    REG.append(('intro',a0,t))
    for n in range(1,nv+1):
        if n>1:
            a0=t
            for k in INTER: bar(k,'inter%d'%n)
            REG.append(('inter%d'%n,a0,t))
        a0=t
        for k in STANZA: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(6); print([(r,a,b) for r,a,b in REG][:4],TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('v1','inter2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(r,k,' '.join(row))
