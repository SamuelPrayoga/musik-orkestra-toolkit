# BE 189 "Paruak ma Harbangan i" -- F = do (F major), 3/4, 32 bars per stanza.  "x . y" = x 2 beats + y 1 beat, "x . ." = 3 beats.
# 4 with a cross (bars 11, 12, 14, 15, 16) = 4# = B natural.  Written dynamics: mf (bar 1), f with crescendi (bars 17-20),
# ff (bars 21-24), mf (bars 25-32).  Bars 1 and 29 begin with two beats' rest: here the chord before is held over them
# ("~" = tie) so the orchestra does not fall silent.  Intro = from the "5" on beat 3 of bar 25 to the end (bar 0 + 26-32).
S={0:"5:1",1:"1~:2 3:1",2:"5:2 4:1",3:"3:2 2:1",4:"1:1 2:1 3:1",5:"2:2 5:1",6:"4:2 4:1",7:"3:2 3:1",8:"2:1 1:1 2:1",
   9:"1:2 3:1",10:"2:2 2:1",11:"3:1 4#:1 5:1",12:"5:1 6:1 4#:1",13:"5:2 2:1",14:"3:2 2:1",15:"3:1 4#:1 5:1",16:"5:1 6:1 4#:1",
   17:"5:2 5:1",18:"6:2 5:1",19:"6:2 5:1",20:"6:1 5:1 4:1",21:"3:2 5:1",22:"6:2 5:1",23:"6:2 5:1",24:"6:1 5:1 4:1",
   25:"3:2 5:1",26:"1v:2 1:1",27:"4:2 3:1",28:"2:3",29:"2~:2 5:1",30:"4:2 3:1",31:"2:1 1:1 2:1",32:"1:3"}
A={0:"5:1",1:"1~:2 1:1",2:"3:2 1:1",3:"1:2 7:1",4:"6:1 7:1 1:1",5:"7:2 1:1",6:"1:2 2:1",7:"1:2 1:1",8:"6:1 5:1 7:1",
   9:"1:2 1:1",10:"7:2 2:1",11:"1:2 7:1",12:"1:2 6:1",13:"7:2 7:1",14:"5:1 1:1 2:1",15:"1:2 7:1",16:"3:2 2:1",
   17:"7:2 1:1",18:"1:2 1:1",19:"1:2 7:1",20:"6:2 2:1",21:"1:2 1:1",22:"1:2 1:1",23:"1:1 4:1 3:1",24:"4:1 3:1 2:1",
   25:"1:2 5:1",26:"6:2 5:1",27:"6:1 7:1 1:1",28:"7:3",29:"7~:2 1:1",30:"1:2 1:1",31:"7:1 5:1 7:1",32:"1:3"}
T={0:"1:1",1:"3~:2 5:1",2:"1:2 6:1",3:"5:2 5:1",4:"3:1 4:1 5:1",5:"5:2 5:1",6:"6:2 6:1",7:"6:2 5:1",8:"4:1 3:1 2:1",
   9:"3:2 5:1",10:"5:2 5:1",11:"5:2 5:1",12:"3:2 2:1",13:"2:2 5:1",14:"3:1 4#:1 5:1",15:"1:1 6:1 5:1",16:"1:2 6:1",
   17:"5:2 3:1",18:"4:2 5:1",19:"4:2 2:1",20:"4:1 3:1 2:1",21:"3:2 1:1",22:"4:2 3:1",23:"4:1 6:1 1:1",24:"1:2 6:1",
   25:"6:2 1v:1",26:"1:2 3:1",27:"4:2 5:1",28:"5:3",29:"5~:2 5:1",30:"6:2 5:1",31:"5:1 3:1 2:1",32:"3:3"}
B={0:"3:1",1:"1~:2 1:1",2:"1^:2 4:1",3:"1:2 5^:1",4:"6:1 2v:1 1:1",5:"5^:2 3:1",6:"4:2 2:1",7:"6^:2 3:1",8:"4:1 5:2",
   9:"1v:2 1:1",10:"5^:2 7:1",11:"1:1 2:1 3:1",12:"1:1 6^:1 2v:1",13:"5:2 5:1",14:"1:2 7:1",15:"6:2 3:1",16:"1:1 6^:1 2v:1",
   17:"5:2 1:1",18:"4:2 3:1",19:"4:2 5:1",20:"2:2 4:1",21:"6:2 3:1",22:"4:2 1:1",23:"4:2 1:1",24:"4:1 1:1 2:1",
   25:"6^:2 3:1",26:"4:2 3:1",27:"2:2 1:1",28:"5^:3",29:"5~:2 3:1",30:"4:2 1:1",31:"5^:2 5:1",32:"1v:3"}
LENS={k:(1 if k==0 else 3) for k in S}
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,79,69),'A':(55,72,60),'T':(48,67,57),'B':(36,55,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[0,26,27,28,29,30,31,32]; STANZA=list(range(1,33))
def build(nv=4):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=2.0; prev={v:RANGE[v][2] for v in VO}   # intro pickup on beat 3 of bar 0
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
                m=min(cands,key=lambda c: abs(c-prev[v]))
                if '~' in d:
                    if V[v] and V[v][-1][2]==m and abs(V[v][-1][0]+V[v][-1][1]-x)<1e-6:
                        s0,d0,_m=V[v][-1]; V[v][-1]=(s0,d0+b,m)
                    else: V[v].append((x,b,m))
                    x+=b; prev[v]=m; continue
                V[v].append((x,b,m)); prev[v]=m; x+=b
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
        if r not in('v1','intro') or (r,k) in seen: continue
        seen.add((r,k)); row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(r[:2],k,' '.join(row))
