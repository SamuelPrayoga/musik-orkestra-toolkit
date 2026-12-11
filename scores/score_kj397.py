# KJ 397 "Terpuji Engkau, Allah Mahabesar" -- F = do, 3/4.  S/A do = F4 (65), T/B do = F3 (53).
# Verse line 2 and refrain line 2 are printed for S/A only: tenor and bass harmonized by Claude in the style of the printed lines.
PV={'S':"5,:1",'A':"5,:1",'T':"3:1",'B':"1:1"}
V1={'S':["1:1 1:1 1:1","1:2 1:.5 2:.5","3:1 3:1 3:1","3:2"],
    'A':["5,:1 5,:1 5,:1","5,:2 5,:.5 7,:.5","1:1 1:1 1:1","1:2"],
    'T':["3:1 3:1 3:1","3:2 5:.5 5:.5","5:1 5:1 5:1","5:2"],
    'B':["1:1 5,:1 3,:1","1,:2 3:.5 2:.5","1:1 5,:1 3,:1","1,:2"]}
PV2={'S':"1:.5 3:.5",'A':"1:.5 1:.5",'T':"5:1",'B':"1:1"}
V2={'S':["5:1 5:1 5:1","6:1 5:1 3:1","3:1 2:1 2:1","2:2"],
    'A':["1:1 1:1 1:1","1:1 1:1 1:1","1:1 7,:1 7,:1","7,:2"],
    'T':["3:1 3:1 3:1","6:1 3:1 5:1","6:1 2:1 4:1","4:2"],              # harmonized
    'B':["1:1 5,:1 3,:1","4,:1 5,:1 1:1","6,:1 5,:1 5,:1","5,:2"]}        # harmonized
PR={'S':"5:.75 5:.25",'A':"1:.75 1:.25",'T':"3:.75 3:.25",'B':"1:.75 1:.25"}
R1={'S':["6:1 5:1 3:.75 2:.25","1:1 1:1 5:.75 5:.25","6:1 5:1 3:1","2:2"],
    'A':["1:1 1:1 1:.75 5,:.25","5,:1 5,:1 1:.75 1:.25","1:1 1:1 1:1","7,:2"],
    'T':["4:1 3:1 5:.75 4:.25","3:1 3:1 3:.75 3:.25","4:1 3:1 5:1","5:2"],
    'B':["4,:1 1:1 1:.75 1:.25","1:1 1:1 1:.75 1:.25","1:1 1:1 1:1","5,:2"]}
R2={'S':["6:1 5:1 3:.75 2:.25","1:1 1:1 3:1","4:1 3:1 2:1","1:2"],
    'A':["1:1 1:1 1:.75 5,:.25","5,:1 5,:1 1:1","6,:1 5,:1 7,:1","5,:2"],
    'T':["4:1 3:1 5:.75 4:.25","3:1 3:1 5:1","1:1 1:1 2:1","3:2"],         # bars 2-4 harmonized
    'B':["4,:1 1:1 1:.75 1:.25","1:1 5,:1 1,:1","4,:1 5,:1 5,:1","1,:2"]}  # bars 2-4 harmonized
BASE={'S':65,'A':65,'T':53,'B':53}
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
    def emit(lab,d,region,part):
        nonlocal t; lens=set()
        for v in VO:
            x=t
            for tk in d[v].split():
                m,b=tok(tk,BASE[v])
                if m is not None: V[v].append((x,b,m))
                x+=b
            lens.add(round(x-t,6))
        assert len(lens)==1,(lab,lens); L=lens.pop(); SEC.append((t,t+L,lab,region,part)); t+=L
    def line(P,Lx,pl,bar0,region,part):
        if P: emit(pl,P,region,part)
        for i in range(4): emit('%s%d'%(part,bar0+i),{v:Lx[v][i] for v in VO},region,part)
    a0=t; line(PR,R2,'PR2',5,'intro','R'); REG.append(('intro',a0,t))
    for k in range(1,nv+1):
        a0=t; r=f'v{k}'
        line(PV,V1,'PV1',1,r,'V'); line(PV2,V2,'PV2',5,r,'V'); line(PR,R1,'PR1',1,r,'R'); line(PR,R2,'PR2',5,r,'R')
        REG.append((r,a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(5); print(REG,TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,lab,r,p in SEC:
        if r!='v1': continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join(PC[m%12]+str(m//12-1) if m else '-' for m in ns)); x+=0.5 if lab in('V2','V6','R1','R2','R5','R6') else 1
        print(lab,row)
    # parallel 5ths / 8ves check on beats
    def at(v,x): return next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None)
    xs=[x/4 for x in range(int(REG[1][1]*4),int(REG[1][2]*4))]
    for a,b in zip(xs,xs[1:]):
        for i,u in enumerate(VO):
            for w in VO[i+1:]:
                p,q,p2,q2=at(u,a),at(w,a),at(u,b),at(w,b)
                if None in(p,q,p2,q2) or (p==p2 and q==q2): continue
                if (q-p)%12==(q2-p2)%12 and (q-p)%12 in(0,7) and (p2-p)*(q2-q)>0: print('parallel',u,w,a,'->',b)
