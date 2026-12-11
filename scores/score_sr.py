# BE "Sai Ro ma tu Bara" (No. 47 on the handwritten score; tune: "Ihr Kinderlein, kommet" / O Come, Little Children)
# Es = do, 2/4, eighth-note pickups.  Part A (pickup + bars 1-4) repeated, then part B (pickup + bars 5-12).
# Typed score BE-49 / BL-47 (bass of part B as printed: Bb3 F3 D3 ...).  Intro (green) = part B.  Interlude (red) = the "6" pickup of bar 8 + bars 9-12.  Crossed 7 (tenor bar 7) = Db (7b).
S={0:"5:.5",1:"5:1 3:.5 5:.5",2:"5:1 3:.5 5:.5",3:"4:1 2:.5 2:.5",4:"3:1 0:.5",20:"3:.5",5:"2:1 2:.5 2:.5",6:"4:1 4:.5 4:.5",
   7:"3:1 3:.5 3:.5",8:"6^:1 0:.5 6:.5",9:"5:1 5:.5 5:.5",10:"1^:1 5:.5 3:.5",11:"4:1 2:.5 2:.5",12:"1:1 0:.5",21:"6^:.5",30:"1:3"}
A={0:"3:.5",1:"3:1 1:.5 3:.5",2:"3:1 1:.5 1:.5",3:"2:1 7:.5 7:.5",4:"1:1 0:.5",20:"1:.5",5:"7:1 7:.5 7:.5",6:"2:1 2:.5 2:.5",
   7:"1:1 1:.5 1:.5",8:"1:1 0:.5 1:.5",9:"1:1 7:.5 7:.5",10:"1:1 2:.5 1:.5",11:"1:1 7:.5 7:.5",12:"1:1 0:.5",21:"1:.5",30:"1:3"}
T={0:"1^:.5",1:"1:1 5:.5 1:.5",2:"1:1 5:.5 5:.5",3:"6:1 5:.5 5:.5",4:"5:1 0:.5",20:"5:.5",5:"5:1 5:.5 5:.5",6:"6:1 6:.5 5:.5",
   7:"5:1 6:.5 7b:.5",8:"6:1 0:.5 4:.5",9:"5:1 4:.5 4:.5",10:"3:1 2:.5 5:.5",11:"6:1 5:.5 4:.5",12:"3:1 0:.5",21:"4:.5",30:"3:3"}
B={0:"1:.5",1:"1:1 1:.5 1:.5",2:"1:1 1:.5 3v:.5",3:"4v:1 5:.5 5:.5",4:"1:1 0:.5",20:"1:.5",5:"5^:1 5:.5 5:.5",6:"2:1 2:.5 7v:.5",
   7:"1:1 1:.5 1:.5",8:"4^:1 0:.5 4:.5",9:"3:1 2:.5 5v:.5",10:"6:1 7:.5 1:.5",11:"4v:1 5:.5 5:.5",12:"1:1 0:.5",21:"4^:.5",30:"1v:3"}
LENS={0:.5,4:1.5,20:.5,21:.5,12:1.5,30:3}
for k in S: LENS.setdefault(k,2)
TONIC=63
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(62,81,72),'A':(55,74,64),'T':(48,67,55),'B':(36,60,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
INTRO=[20,5,6,7,8,9,10,11,12]; INTER=[21,9,10,11,12]; STANZA=[0,1,2,3,4,0,1,2,3,4,20,5,6,7,8,9,10,11,12]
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
        for k in STANZA[:-1]+([12] if n<nv else [30]): bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(8); print(REG[:4],TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('intro','v1','i2') or (r=='v1' and k in(0,1,2,3,4) and s>REG[1][1]+7): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(r,k,' '.join(row))
