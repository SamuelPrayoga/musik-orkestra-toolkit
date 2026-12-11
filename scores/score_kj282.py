# KJ 282 "Seluruh Umat Tuhan Olehnya Dikenal" -- G = do, 4/4.  S/A do = G4 (67), T/B do = G3 (55).
# Stanza = lines 1-2-3-4, then line 2 again as the close (bars 17-20).
# Token "deg[#|b][,|']:beats", 0 = rest.  Slashed digit in the book = sharp.
P1={'S':"5,:1",'A':"5,:1",'T':"5,:1",'B':"5,:1"}
L1={'S':["5:1.5 4:.5 3:1 2:1","2:2 1:1 1:1","2:1 2:1 2:1 1:.5 2:.5","3:3"],
    'A':["5,:1.5 6,:.5 5,:1 4,:1","4,:2 3,:1 3,:1","6,:1 6,:1 5,:1 5,:1","5,:3"],
    'T':["1:1.5 1:.5 1:1 7,:1","7,:2 1:1 1:1","1:1 1:1 7,:1 6,:.5 7,:.5","1:3"],
    'B':["3,:1.5 4,:.5 5,:1 5,:1","5#,:2 6,:1 6,:1","4,:1 4,:1 5,:1 5,:1","1,:3"]}
P2={'S':"3:1",'A':"5,:1",'T':"1:1",'B':"1,:1"}
L2={'S':["4:1.5 2:.5 1:1 7,:1","1:2 5,:1 3:1","4:1.5 2:.5 1:1 7,:1","1:3"],
    'A':["5,:1.5 5,:.5 5,:1 4,:1","5,:2 3,:1 5,:1","6,:1.5 6,:.5 5,:1 4,:1","3,:3"],
    'T':["7,:1.5 7,:.5 1:1 2:1","3:2 1:1 1:1","1:1.5 2:.5 3:1 2:1","1:3"],
    'B':["2,:1.5 4,:.5 3,:1 2,:1","1,:2 1,:1 1:1","4,:1.5 4,:.5 5,:1 5,:1","1,:3"]}
P3={'S':"3:1",'A':"5,:1",'T':"1:1",'B':"0:1"}
L3={'S':["2:1 1:1 7,:1 6,:1","5#,:1 7,:1 6,:1 3:1","2:1.5 1:.5 7,:1 6,:1","6,:2 5,:1"],
    'A':["6,:1 5,:1 4,:1 3,:1","3,:2 3,:1 6,:.5 5,:.5","4#,:1.5 4#,:.5 4#,:1 4#,:1","4#,:2 5,:1"],
    'T':["4:1 3:1 2:1 1:1","7,:1 2:1 1:1 1:1","6,:1.5 3:.5 2:1 1:1","1:2 7,:1"],
    'B':["0:4","0:3 1,:1","2,:1.5 2,:.5 2,:1 2,:1","5,:3"]}
P4={'S':"5,:1",'A':"5,:1",'T':"7,:1",'B':"4,:1"}
L4=L1
BASE={'S':67,'A':67,'T':55,'B':55}
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
VO=('S','A','T','B')
def tok(t,base):
    d,b=t.split(':'); b=float(b)
    if d[0]=='0': return None,b
    m=base+DEG[d[0]]
    for ch in d[1:]: m+={'#':1,'b':-1,',':-12,"'":12}[ch]
    return m,b
def build(nv=5):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=0.0
    def emit(lab,d,region,line):
        nonlocal t; lens=set()
        for v in VO:
            x=t
            for tk in d[v].split():
                m,b=tok(tk,BASE[v])
                if m is not None: V[v].append((x,b,m))
                x+=b
            lens.add(round(x-t,6))
        assert len(lens)==1,(lab,lens); L=lens.pop(); SEC.append((t,t+L,lab,region,line)); t+=L
    def line(P,Lx,pl,bar0,region,ln,with_p=True):
        if with_p: emit(pl,P,region,ln)
        for i in range(4): emit('b%d'%(bar0+i),{v:Lx[v][i] for v in VO},region,ln)
    a0=t; line(None,L4,'P4',13,'intro',4,with_p=False); REG.append(('intro',a0,t))
    for k in range(1,nv+1):
        a0=t; r=f'v{k}'
        line(P1,L1,'P1',1,r,1); line(P2,L2,'P2',5,r,2); line(P3,L3,'P3',9,r,3); line(P4,L4,'P4',13,r,4); line(P2,L2,'P5',17,r,5)
        REG.append((r,a0,t))
    # low line for the sub bass: bass, or tenor an octave down where the bass rests
    Lw=[]
    for s,d,m in V['T']:
        if not any(bs<=s+1e-6<bs+bd for bs,bd,_ in V['B']): Lw.append((s,d,m-12))
    V['L']=sorted(V['B']+Lw)
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(5); print(REG,TOT)
    PC='C C# D D# E F F# G G# A A# B'.split()
    for s,e,lab,r,ln in SEC:
        if r!='v1': continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join(PC[m%12] if m else '-' for m in ns)); x+=1
        print(lab,row)
