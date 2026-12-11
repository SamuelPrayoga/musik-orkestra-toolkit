# ================= DRUMS (from stanza 2) + TAGADING (from stanza 3) -- the "Debatangku do donganku" drum setup =================
# bars: A = bars 1-8 and their repeat, P = the quiet "Di hongolunghu" bars (9-12, 17-20), F = the forte bars (13-16, 21-24), X = bar 25
# fills only at phrase ends and kept moderate: small 1-beat fills, the user's fill (drag-snare-tom-snare+tom-floor) only into the forte bars
hits=[]; tgbeats=[]
def H(B,p,v): hits.append((B,p,int(np.clip(v,1,127))))
def KK(B,v): H(B,'K',min(118*v*0.88,100))
DST={2:('L','L','G'),3:('G','P','B'),4:('G','P','B'),5:(None,'L','G'),6:('B','P','B'),7:('B','P','B')}
def u2(B,v):
    v*=0.85; H(B-0.11,'S',v*0.3); H(B-0.06,'S',v*0.35); H(B,'S',v*0.85); H(B+0.5,'T1',v*0.88)
    H(B+1,'S',v*0.8); H(B+1.25,'T2',v*0.92); H(B+1.5,'T3',v)
def f_small(B,v): v*=0.85; H(B,'S',v*0.75); H(B+0.25,'T2',v*0.85); H(B+0.5,'T3',v*0.9)
bars=[]
for (a,b,lab,r) in SEC:
    if r=='intro' or lab in('PU1','PU2'): continue
    n=int(r[1:])
    if lab.startswith('A') or lab.startswith('a') or lab in('E1','E2'): part='A'
    elif lab.startswith('B'): part='P' if int(lab[1:])<13 else 'F'
    elif lab.startswith('C'): part='P' if int(lab[1:])<21 else 'F'
    else: part='X'
    bars.append((n,lab,part,a))
FILL={'E1':'small','E2':'small','B12':'u2','B16':'small','C20':'u2','F25':'small'}
CRASH={'A1':'C1','a1':'C2','B13':'BIG','C21':'BIG','B9':'soft','C17':'soft'}
def dbar(n,lab,part,a):
    t=DST.get(n)
    if t is None: return
    st=t[{'A':0,'P':1,'F':2,'X':2}[part]]
    if st is None: return
    b0=G(a); gf=lambda x: D(b0+x)/0.8
    last=(n==NV and lab=='F25')
    if last:                                               # final chord: one big hit, then let it ring
        H(b0,'C1',104*gf(0)); H(b0,'C2',92*gf(0)); KK(b0,0.9); return
    ft=FILL.get(lab)
    if st=='L' and lab not in('E2','B12','C20','F25'): ft=None
    fl={'small':1,'u2':2}.get(ft,0); upto=4-fl
    rng=np.random.default_rng(hash((n,lab))%2**32); pi=(int(''.join(c for c in lab if c.isdigit()) or 0)+n)%4
    if st=='B':
        rp=(n+pi//2)%3
        for j in range(int(upto*2)):
            x=j*0.5; av=[1.0,0.6,0.85,0.6][j%4]*rng.uniform(0.93,1.05)
            if rp==0: H(b0+x,'RB' if j==0 else 'R',(80 if j==0 else 80*av)*gf(x))
            elif rp==1: H(b0+x,'R',82*av*gf(x)); (H(b0+x,'RB',60*gf(x)) if j in(0,4) else None)
            else:
                if j%2==0: H(b0+x,'RB',(72 if j==0 else 60)*gf(x))
                else: H(b0+x,'R',46*gf(x))
        if upto>=4: H(b0+1,'HP',40*gf(1)); H(b0+3,'HP',36*gf(3))
    elif st in('G','P'):
        for j in range(int(upto*2)):
            x=j*0.5; av=[1.0,0.6,0.8,0.6][j%4]*rng.uniform(0.92,1.06)
            if pi==3 and j==7: H(b0+x,'HO',56*gf(x))
            else: H(b0+x,'H',(62 if st=='P' else 70)*av*gf(x))
    else:
        for j in range(int(upto*2)):
            x=j*0.5
            if j%2==0: H(b0+x,'H',46*rng.uniform(0.92,1.06)*gf(x))
            elif pi in(1,3): H(b0+x,'H',26*gf(x))
    kv={'L':0.72,'G':0.86,'P':0.82,'B':0.95}[st]
    KP=[((0,1),(2,.9)),((0,1),(2,.9),(2.5,.55)),((0,1),(1.5,.5),(2,.9)),((0,1),(2,.9),(3.5,.5))]
    if st=='L':
        for x,k_ in ((0,1.0),(2,0.8))+(((3.5,0.45),) if pi==1 else ()):
            if x<upto: KK(b0+x,kv*k_*gf(x))
        for x in (1,3):
            if x<upto: H(b0+x,'XS',74*gf(x)*rng.uniform(0.94,1.05))
    elif st=='P':
        for x,k_ in ((0,1.0),(1.5,0.5),(2.5,0.55)):
            if x<upto: KK(b0+x,kv*k_*gf(x))
        if 2<upto: H(b0+2,'S',100*gf(2)*rng.uniform(0.95,1.04)); H(b0+1.75,'S',20*gf(1.75))
        for x in (1,3):
            if x<upto: H(b0+x,'T3',58*gf(x))
    else:
        for x,k_ in KP[pi]:
            if x<upto: KK(b0+x,kv*k_*gf(x)*rng.uniform(0.95,1.03))
        for x in (1,3):
            if x<upto:
                H(b0+x,'S',{'G':100,'B':108}[st]*gf(x)*rng.uniform(0.95,1.04)); H(b0+x-0.25,'S',20*gf(x))
                if pi==0 and st=='B' and x==3: H(b0+x,'SE',56*gf(x))
    c=CRASH.get(lab)
    if c and not (n==2 and lab=='A1') and not (DST[n][0] is None and lab=='B9'):
        if c=='BIG': H(b0,'C1',112*gf(0)); H(b0,'C2',98*gf(0)); KK(b0,1.0)
        elif c=='soft': H(b0,'C2',64*gf(0)); KK(b0,0.6)
        else: H(b0,c,{'L':72,'G':94,'P':90,'B':104}[st]*gf(0)*(0.8 if c=='C2' else 1.0))
    if ft:
        v=({'L':70,'G':90,'P':94,'B':102}[st])*gf(4-fl)
        (u2 if ft=='u2' else f_small)(b0+4-fl,v)
        if lab=='F25' and n<NV: H(b0+4,'C1',100*gf(4)); KK(b0+4,0.9)        # land on the next stanza
    if n>=3 and not (n==5 and part=='A'):
        tl={'L':.42,'G':.58,'P':.48,'B':.72}[st]
        for x in range(int(upto)): tgbeats.append((T(b0+x),T(b0+x+1),tl*D(b0+x)/0.8,x))
for n,lab,part,a in bars: dbar(n,lab,part,a)
v2=[a for n,lab,part,a in bars if n==2 and lab=='A1'][0]
for j,(p,v) in enumerate([('T3',30),('T3',36),('T2',42),('T1',48)]): H(G(v2)-1.0+j*0.25,p,v)
H(G(v2),'C2',70); KK(G(v2),0.7)
b9=[a for n,lab,part,a in bars if n==5 and lab=='B9'][0]                       # drums come back after the stanza-5 breakdown
for j,(p,v) in enumerate([('T1',46),('T2',52),('T3',58),('T3',62)]): H(G(b9)-1.0+j*0.25,p,v)
H(G(b9),'C2',80); KK(G(b9),0.8)
_hr=np.random.default_rng(7)
hits=[(T(B)+float(np.clip(_hr.normal(0,0.0025),-0.005,0.005)),p,int(np.clip(v*_hr.uniform(0.94,1.06),1,127))) for B,p,v in hits]
