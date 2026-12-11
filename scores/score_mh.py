# BE 50 "Marende ma Hamu" (BL 119) -- F = do, 3/4, Christmas.  Two parts, each with a one-beat pickup:
# part 1 = key 0 + bars 1-16 (keys 1-16; bar 16 = "3 ' 3", its last beat leads into part 2), part 2 = bars c1-c15 (keys 51-65).
# Soprano checked against the printed melody (BL 119): c9-c11 sit low (D4 D4 / E4 E4 / F4), then C5.
# Intro (green) = c9-c15.  Interlude (blue) = c13-c15.  Crossed 4 = B natural (4#).
S={0:"1v:1",1:"1:2 1:1",2:"3:2 4:1",3:"5:2 6:1",4:"5:2 5:1",5:"1v:2 1:1",6:"3:2 4:1",7:"5:2 6:1",8:"5:3",
   9:"5:2 6:1",10:"5:2 4:1",11:"3:3",12:"1:2 1:1",13:"2:2 2:1",14:"3:2 2:1",15:"1:2 2:1",16:"3:2 3:1",
   51:"5:2 6:1",52:"5:2 4:1",53:"3:3",54:"1:2 1:1",55:"2:2 2:1",56:"3:2 2:1",57:"1:2 2:1",58:"3:3",
   59:"6@4:2 6@4:1",60:"7@4:2 7@4:1",61:"1@4:3",62:"5@5:3",63:"3:2 3:1",64:"2:2 2:1",65:"1:3"}
A={0:"5:1",1:"5:2 5:1",2:"5:1 1:1 1:1",3:"2^:3",4:"7:2 7:1",5:"3v:2 3:1",6:"5:2 2^:1",7:"7:2 2:1",8:"7:3",
   9:"1:2 1:1",10:"1:2 6:1",11:"6:3",12:"6:2 6:1",13:"7:2 7:1",14:"1:2 7:1",15:"6:3",16:"5:2 6:1",
   51:"7:2 6:1",52:"1:2 6:1",53:"6:3",54:"6:2 6:1",55:"6:2 7:1",56:"1:2 7:1",57:"6:1 5:2",58:"5:3",
   59:"4@3:2 4@3:1",60:"5@4:2 5@4:1",61:"6@4:3",62:"7@4:3",63:"1:1 5:2",64:"5:1 6:1 5:1",65:"5:3"}
T={0:"3:1",1:"3:2 3:1",2:"3:.5 4:.5 5:1 6:1",3:"7:1 6:.5 5:.5 4#:1",4:"5:2 2:1",5:"6^:1 5:1 3:1",6:"3:2 6:1",7:"5:2 4#:1",8:"5:3",
   9:"3:2 4:1",10:"3:2 2:1",11:"1:3",12:"3:2 3:1",13:"5:2 5:1",14:"5:2 5:1",15:"3:2 2:1",16:"7v:2 1:1",
   51:"3:2 1:1",52:"3:2 2:1",53:"1:3",54:"3:2 3:1",55:"4#:2 5:1",56:"5:2 5:1",57:"3:2 7v:1",58:"1:3",
   59:"1@3:2 2@3:1",60:"2@3:2 3@3:1",61:"3@3:1 2@3:1 1@3:1",62:"2@3:3",63:"1:1 2:1 3:1",64:"7v:1 6:1 7:1",65:"1:3"}
B={0:"1@3:1",1:"1@3:2 1@3:1",2:"1@3:2 6@3:1",3:"5@3:2 2@2:1",4:"5@3:2 5@3:1",5:"6@3:.5 7@3:.5 1@3:1 1@3:1",6:"1@3:2 2@3:1",7:"3@2:2 2@2:1",8:"5@3:3",
   9:"1@3:2 4@2:1",10:"1@2:2 2@2:1",11:"6@3:3",12:"6@3:2 6@3:1",13:"5@3:2 5@3:1",14:"1@3:2 5@3:1",15:"6@3:2 5@3:.5 4@2:.5",16:"3@2:2 6@3:1",
   51:"3@2:2 4@2:1",52:"1@2:2 2@2:1",53:"6@3:3",54:"6@3:2 6@3:1",55:"2@2:2 5@3:1",56:"1@2:2 5@3:1",57:"6@3:.5 7@3:.5 1@3:1 5@3:1",58:"1@2:3",
   59:"4@2:2 2@2:1",60:"5@3:2 3@2:1",61:"6@3:3",62:"5@3:3",63:"6@3:1 7@3:1 1@3:1",64:"5@3:1 4@2:1 5@3:1",65:"1@2:3"}
LENS={0:1}
for k in S: LENS.setdefault(k,3)
TONIC=65
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(62,81,72),'A':(55,74,64),'T':(48,69,55),'B':(36,57,48)}
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}
STANZA=[0]+list(range(1,17))+list(range(51,66)); INTRO=list(range(59,66)); INTER=[63,64,65]
def build(nv=4,t0=6.0):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=t0; prev={v:RANGE[v][2] for v in VO}
    def bar(k,region):
        nonlocal t
        for v in VO:
            lo,hi,_=RANGE[v]; x=t
            for tk in SRC[v][k].split():
                d,b=tk.split(':'); b=float(b)
                if d=='0': x+=b; continue
                pc=(TONIC+DEG[d[0]]+(1 if '#' in d else 0)-(1 if 'b' in d else 0))%12
                if '@' in d: m=12*(int(d.split('@')[1])+1)+pc; V[v].append((x,b,m)); prev[v]=m; x+=b; continue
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
        for k in STANZA: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(4); print(REG[:4],TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r not in('v1','i2'): continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(r,k,' '.join(row))
