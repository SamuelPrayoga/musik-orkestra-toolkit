# BE-011 "Aha ma Endehononku" (Christoph Anton, 1643) -- As = do, 4/4.  S/A do = Ab4 (68), T/B do = Ab3 (56).
# Slashed digits are raised: 4# = D natural, 6# = Gb (enharmonic, the 7th of Ab7 -> Db).
L1={'S':["1:1.5 1:.5 7,:1 5,:1","6,:1 7,:1 1:1 1:1","3:1 5:1 4:1 3:1","2:1 1:1 2:2"],
    'A':["5,:1.5 6,:.5 5,:1 3,:1","3,:1 5,:1 5,:1 5,:1","1:1 1:1 1:1 1:1","6,:1 6,:1 7,:2"],
    'T':["3:1.5 4:.5 2:1 1:1","1:1 2:1 1:.5 4:.5 3:1","5:1 5:1 6:1 5:1","4:1.5 3:.5 5:2"],
    'B':["1,:1.5 4,:.5 5,:1 1:.5 7,:.5","6,:1 5,:.5 4,:.5 3,:.5 2,:.5 1,:1","1:1 3,:1 4,:1 1,:1","2,:1 6,:1 5,:2"]}
L2={'S':["1:1.5 1:.5 7,:1 5,:1","6,:1 7,:1 1:1 1:1","3:1 5:1 4:1 3:1","2:1 1:1 2:2"],
    'A':["5,:1.5 4#,:.5 5,:1 3,:1","4,:1 4,:1 5,:1 5,:1","1:1 2:1 1:1 1:1","6,:1 1:1 7,:2"],
    'T':["3:.5 2:.5 1:1 2:1 1:1","1:1 4:1 4:1 3:1","5:1 5:1 6:1 5:1","4:1 3:1 5:2"],
    'B':["1:.5 7,:.5 6,:1 5,:1 1,:1","4,:.5 3,:.5 2,:1 1,:1 1,:1","1:1 7,:1 6,:1 1:1","4,:1 6,:1 5,:2"]}
L3={'S':["3:1.5 4:.5 5:1 1:1","7,:1 6,:1 7,:1 5,:1","3:1.5 3:.5 2:1 2:1","1:1 6,:1 7,:1 7,:1"],
    'A':["1:1.5 1:.5 7,:1 5,:1","5,:1 4#,:1 5,:1 5,:1","5,:1 1:1 1:1 7,:1","6,:1 6,:1 6,:.5 4#,:.5 5,:1"],
    'T':["5:1 1:1 2:1 3:1","2:1 2:1 2:1 7,:1","1:1 3:1 6:1 5:1","3:1 3:1 3:1 3:1"],
    'B':["1:1 6,:1 5,:1 3,:1","5,:1 2,:1 5,:1 5,:1","1:1 6,:1 4#,:1 5,:1","6,:.5 7,:.5 1:1 3:1 3,:1"]}
L4={'S':["1:1 1:1 2:1 2:1","3:1.5 3:.5 4:2","3:1 2:1 1:.5 2:.5 3:1","2:1 2:1 1:2"],
    'A':["6,:1 6,:1 6,:1 5,:1","5,:1 6,:.5 6#,:.5 6,:2","5,:1 5,:1 3,:.5 4,:.5 5,:1","6,:.5 1:.5 7,:1 5,:2"],
    'T':["3:1 3:1 2:.5 1:.5 7,:1","1:1 1:1 1:2","1:1 7,:1 1:1 1:1","1:.5 6:.5 5:.5 4:.5 3:2"],
    'B':["6,:1 5,:1 4,:1 5,:1","1:1 1,:1 4,:2","1,:1 5,:1 6,:1 3,:1","4,:1 5,:1 1,:2"]}
BASE={'S':68,'A':68,'T':56,'B':56}
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
VO=('S','A','T','B')
def tok(t,base):
    d,b=t.split(':'); b=float(b)
    if d[0]=='0': return None,b
    m=base+DEG[d[0]]
    for ch in d[1:]: m+={'#':1,'b':-1,',':-12,"'":12}[ch]
    return m,b
def build(nv=6):
    """same interface as score_kj397: lines 1-2 are part 'V' (bars V1-V8), lines 3-4 part 'R' (bars R1-R8)"""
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
        assert len(lens)==1,(lab,lens); assert abs(lens.pop()-4)<1e-6,(lab,'bar is not 4 beats'); SEC.append((t,t+4,lab,region,part)); t+=4
    def line(Lx,bar0,region,part):
        for i in range(4): emit('%s%d'%(part,bar0+i),{v:Lx[v][i] for v in VO},region,part)
    a0=t; line(L4,5,'intro','R'); REG.append(('intro',a0,t))
    for k in range(1,nv+1):
        a0=t; r=f'v{k}'
        line(L1,1,r,'V'); line(L2,5,r,'V'); line(L3,1,r,'R'); line(L4,5,r,'R'); REG.append((r,a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(6); print(REG,TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split()
    for s,e,lab,r,p in SEC:
        if r!='v1': continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join(PC[m%12]+str(m//12-1) if m else '-' for m in ns)); x+=1
        print(lab,row)
    def at(v,x): return next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None)
    xs=[x/4 for x in range(int(REG[1][1]*4),int(REG[1][2]*4))]; n=0
    for a,b in zip(xs,xs[1:]):
        for i,u in enumerate(VO):
            for w in VO[i+1:]:
                p,q,p2,q2=at(u,a),at(w,a),at(u,b),at(w,b)
                if None in(p,q,p2,q2) or (p==p2 and q==q2): continue
                if (q-p)%12==(q2-p2)%12 and (q-p)%12 in(0,7) and (p2-p)*(q2-q)>0: n+=1; print('parallel (as printed)',u,w,a,'->',b)
