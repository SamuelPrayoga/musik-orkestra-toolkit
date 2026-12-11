# "Hupillit Jesus Donganki" -- 7 stanzas with the "Debatangku do donganku" instrument set: orchestra, theatre orchestra, timpani
# (only where the drums rest), round subwoofer bass, drums from stanza 2, tagading from stanza 3.  F = do, 4/4, quarter = 83.
# Intro = bars 21-25 (the "Jesus di Ho au, mate mangolu" climax).  Stanza = pickup + bars 1-7 + 1st ending, repeat + 2nd ending,
# bars 9-16 (p - cresc - f), bars 17-24 (p - cresc - f), bar 25.  Ending: last chord 5 beats, dying away.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_hjd import build
NV=7; PFX='hk_'; BPM=83; q=60/BPM; LEAD=2.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-3); END_B=FIN+3.0                         # last bar (3 beats) -> 5 beats
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac+=0.25*np.clip((grid-G(ib-4))/3,0,1)*(grid<G(ib))           # small rit into stanza 1
fac=np.where((grid>=G(ib))&(grid<G(ib)+0.3),1.8,fac)
fac+=0.45*np.clip((grid-G(TOT-11))/8,0,1)*(grid<FIN)                               # final rit (bars 23-24)
fac=np.where(grid>=FIN,5/3,fac)
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
# ---- sections
ORCH={1:1,2:2,3:2,4:3,5:1,6:3,7:3}
def stanza(s):
    for a,b,lab,r in SEC:
        if a-1e-6<=s<b-1e-6: return 0 if r=='intro' else int(r[1:])
    return NV
def where(s):
    for a,b,lab,r in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else ORCH[int(r[1:])]
    if n==0: g='I'
    elif lab in('PU1','E1') or lab.startswith('A'): g='A'
    elif lab=='PU2' or lab=='E2' or lab.startswith('a'): g='a'
    elif lab.startswith('B'): g='Bp' if int(lab[1:])<13 else 'Bf'
    elif lab.startswith('C'): g='Cp' if int(lab[1:])<21 else 'Cf'
    else: g='F'
    return n,g,lab,s-a
LVS={0:.56,1:.5,2:.55,3:.59,4:.62,5:.52,6:.66,7:.7}
BAROFF={'A1':.02,'A2':.03,'A3':0,'A4':-.02,'A5':.02,'A6':.04,'A7':.0,'E1':-.02,
        'B9':-.08,'B10':-.06,'B11':-.03,'B12':.0,'B13':.07,'B14':.06,'B15':.05,'B16':.03,
        'C17':-.08,'C18':-.06,'C19':-.03,'C20':.0,'C21':.08,'C22':.07,'C23':.06,'C24':.05,'F25':0,'PU1':0,'PU2':0,'E2':-.02}
def base(B):
    if B<LEAD: return 0.35+0.25*B/LEAD
    s=B-LEAD; n,g,lab,r=where(min(s,TOT-0.01))
    o=BAROFF.get(lab,BAROFF.get('A'+lab[1:],0) if lab[:1]=='a' else 0)
    st=stanza(min(s,TOT-0.01))
    if st==NV and g=='Cf': o+=0.03
    return LVS[st]+o
gx=np.arange(0,END_B+10,0.25); gd=np.array([base(b) for b in gx]); gd=uniform_filter1d(gd,size=9,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tsec=np.array([T(b) for b in gx])
def expr_fn(lo=0.45):
    return lambda t: lo+(1-lo)*min(1.0,float(np.interp(t,tsec,gd))/0.8)
# ---- note collection
tracks={}
def addn(name,gs,ge,m,a=1.0,vel=None):
    dv=D(gs); v=vel if vel is not None else (34+78*dv)*a
    tracks.setdefault(name,[]).append((T(gs),T(ge)+0.03,int(m),int(np.clip(v,12,120))))
def notes(v):
    for s,d,m in V[v]:
        gs=G(s); ge=G(s+d)
        if s+d>=TOT-1e-6: ge=END_B
        yield s,gs,ge,m
def put(name,v,tr=0,a=1.0,when=lambda n,g: True):
    for s,gs,ge,m in notes(v):
        n,g,lab,r=where(s)
        if when(n,g): addn(name,gs,ge,m+tr,a)
F_=lambda n,g: g in('Bf','Cf')
# strings (Vn I = T1 melody, Vn II = T2, Va = B1, Vc = B2, Cb = B2 8vb), soft string pad on all four voices
SOLO=lambda n,g: (n==1 and g in('A','Bp','Cp')) or (n==2 and g=='Bp') or (n==3 and g in('a','Bp'))
put('vln1','T1',a=0.85,when=lambda n,g: not SOLO(n,g))
put('vln2','T2',a=0.8,when=lambda n,g: not (n==3 and g=='Bp')); put('vla','B1',a=0.8,when=lambda n,g: not (n==3 and g=='Bp'))
put('vc','B1',a=0.85,when=lambda n,g: not (n==3 and g=='Bp'));   # cello on the baritone line: the bass line belongs to the bass guitar + sub only
 # (no contrabass: its slow bow attack against the sub bass made the bass feel dragged)
# continuo bass on the lowest voice (organ pedal 16' + contrabass) -- replaces the synth sub bass that glided between notes

put('vlo','T1',12,a=0.6,when=lambda n,g: (n==3 and g in('A','Bf','Cf')) or (n==2 and g=='Cf'))
for v_ in ('T1','T2','B1'): put('pad',v_,a=0.75)       # no bass line in the string pad (bass = bass guitar + sub only)
# extend the pad over the rest in the 2nd ending so the sound never drops out
for (a,b,lab,r) in SEC:
    if lab=='E2':
        for m in (48,52,55,60,64): addn('pad',G(b-1),G(b),m,0.6)
# melody colours rotating by stanza
put('ob','T1',a=0.9,when=lambda n,g: (n==1 and g in('A','Cp')) or (n==3 and g=='Bp') or n==0)
put('fl','T1',a=0.9,when=lambda n,g: (n==1 and g=='a') or (n==2 and g=='Cp'))
put('fl','T1',12,a=0.55,when=lambda n,g: (n==3 and g in('A','Cf')) or (n==3 and g=='Bp'))
put('cl','T1',a=0.85,when=lambda n,g: (n==1 and g=='Bp') or (n==2 and g=='A'))
put('cl','B1',12,a=0.7,when=lambda n,g: n==3 and g=='Bp')
put('hn3','T1',a=0.95,when=lambda n,g: (n==1 and F_(n,g)) or (n==2 and g=='a') or n==0)
put('tp1','T1',a=0.72,when=lambda n,g: (n==2 and F_(n,g)) or (n==3 and g in('a','Bf','Cf')))
put('tp2','T2',a=0.6,when=lambda n,g: (n==3 and g in('a','Cf')))
put('vcs','T1',-12,a=1.0,when=lambda n,g: n==2 and g=='Bp')
put('obw','T2',a=0.8,when=lambda n,g: n==3 and g=='Bp')
put('bsn','B1',a=0.7,when=lambda n,g: (n>=2 and not (n==3 and g=='a')) or (n==1 and g in('Bf','Cf')))
# harmony brass: horns on T2/B1, trombones/tuba in the big parts and in the stanza-3 brass chorale
CHO=lambda n,g: n==3 and g=='a'
put('hn1','T2',a=0.75,when=lambda n,g: F_(n,g) or (n>=2 and g in('A','a')) or n==0)
put('hn2','B1',a=0.75,when=lambda n,g: F_(n,g) or (n==3 and g in('A','a')) or n==0)
put('tb1','B1',a=0.7,when=lambda n,g: (n>=2 and F_(n,g)) or CHO(n,g) or n==0)
put('tb2','B1',a=0.6,when=lambda n,g: (n>=2 and F_(n,g)) or CHO(n,g) or n==0)
# (no tuba: only the bass guitar + sub bass play the bass line)
for v_ in ('T1','T2','B1'): put('org',v_,a=0.7,when=lambda n,g: (n==2 and g=='Cf') or (n==3 and F_(n,g)) or n==0)
for m in (48,53,57,60,65): addn('pad',0,LEAD,m,0.5)

# piano arpeggios (8ths), harp, celesta, pizzicato, glockenspiel
def voices_at(x): return {v:m for v in ('T1','T2','B1','B2') for s,d,m in V[v] if s<=x+1e-6<s+d}
for xi in range(int(TOT)-3):
    x=float(xi); c=voices_at(x)
    if len(c)<3: continue
    n,g,lab,r=where(x); gb=G(x); dv=D(gb); bt=int(round(r))%4
    lo=min(c.get('B1',99),c.get('B2',99)); up=sorted({c[v] for v in ('T1','T2') if v in c}|({c['B1']} if 'B1' in c and c['B1']!=lo else set()))
    top=c.get('T1',up[-1]); soft=g in('A','a','Bp','Cp')
    arp=[lo+12 if lo<48 else lo,up[0],up[-1],top] if soft else [lo+12 if lo<48 else lo,up[0],up[-1],top,min(top+12,89)]
    for j in range(2): addn('piano',gb+j*0.5,gb+j*0.5+0.9,arp[(xi*2+j)%len(arp)],vel=np.clip((50 if j==0 else 40)*dv/0.6,20,90))
    if ((n==1 and soft) or g=='Cp' or (n==2 and g=='A')) and bt in(0,2):
        for j,m in enumerate(sorted({lo+12 if lo<48 else lo}|set(up))): addn('harp',gb+j*0.08,gb+2.5,m,vel=np.clip(62*dv/0.6,30,95))
    if (n==1 and g=='A') or (n==2 and g=='Bp'):
        if bt%2==0: addn('pizz',gb,gb+0.4,lo+12 if lo<48 else lo,vel=np.clip(70*dv/0.6,30,100))
        else: [addn('pizz',gb,gb+0.35,m,vel=np.clip(55*dv/0.6,25,90)) for m in up[:2]]
    if (n==1 and g=='a') or (n==3 and g=='Cp') or (n==2 and g=='A'):
        ar2=sorted({m+12 for m in up})
        for j in range(2): addn('celesta',gb+j*0.5,gb+j*0.5+0.5,ar2[(xi*2+j)%len(ar2)],vel=np.clip(55*dv/0.6,25,90))
    if n==3 and F_(n,g) and bt in(0,2): addn('glock',gb,gb+0.9,top+12,vel=np.clip(40*dv/0.6,20,70))
def gliss(gb,root=53):
    tones=[m for m in range(50,86) if (m-root)%12 in(0,4,7)]; dv=D(gb)
    for j,m in enumerate(tones): addn('harp',gb-1+j/len(tones),gb+1.5,m,vel=np.clip((40+35*j/len(tones))*dv/0.6,25,100))
for n in range(1,NV+1): gliss(G(RG[f'v{n}'][0]+1))
for (a,b,lab,r) in SEC:
    if lab=='C21' and r!='intro': gliss(G(a))
    if lab=='B13' and r in('v4','v6','v7'): gliss(G(a))
for j,m in enumerate([53,57,60,65,69,72]): addn('piano',FIN+j*0.06,END_B,m,vel=60-2*j)
for j,m in enumerate([53,57,60,65,69,72,77]): addn('harp',FIN+j*0.07,END_B+0.5,m,vel=60)
# PSR-style tutti: intro, stanza-2 bars 21-24, stanza-3 bars 13-16 and 21-24
TUTW=lambda n,g: n==0 or (n==2 and g=='Cf') or (n==3 and F_(n,g))
for s,gs,ge,m in notes('T1'):
    n,g,lab,r=where(s)
    if not TUTW(n,g): continue
    c=voices_at(s); nts=sorted(set(c.values()))
    for mm in nts[1:]: addn('tut_s',gs,ge,mm,0.8); addn('tut_h',gs,ge,mm,0.7)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.7)
# timpani (F2 = 41, C3 = 48) and cymbal swells
TIMP=[(0,41,0.45,'roll',LEAD),(LEAD,41,0.7,'hit',0),(G(4),41,0.5,'hit',0),(G(8),48,0.5,'hit',0),(G(12),48,0.45,'roll',2),(G(14),41,0.6,'hit',0)]
CYM=[LEAD]
for (a,b,lab,r) in SEC:
    if r=='intro': continue
    n=int(r[1:])
    if n==1:
        if lab=='B13': TIMP+=[(G(a-2),48,0.4,'roll',2),(G(a),41,0.56,'hit',0),(G(a+8),41,0.45,'hit',0)]
        if lab=='C21': TIMP+=[(G(a-2),48,0.45,'roll',2),(G(a),41,0.62,'hit',0),(G(a+4),48,0.45,'hit',0),(G(a+8),41,0.5,'hit',0)]; CYM.append(G(a))
    if n==5 and lab in('A1','a1','A5','a5'): TIMP+=[(G(a),41,0.45,'hit',0)]
    if n==2 and lab=='PU1': TIMP+=[(G(a),41,0.4,'hit',0)]
# round subwoofer bass from the lowest voice (clean: no glide, no hold-over)
def low_at(x):
    c=voices_at(x); return c.get('B2',c.get('B1'))       # follow the bass part itself (B2), like the cello and tuba
bn=[]; x=0.0; step=0.5
while x<TOT-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>45: mb-=12
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-3+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
    x+=step
bn.insert(0,(T(0.2),T(LEAD),29,0.6))
# ================= DRUMS (from stanza 2) + TAGADING (from stanza 3) -- the "Debatangku do donganku" drum setup =================
# bars: A = bars 1-8 and their repeat, P = the quiet "Di hongolunghu" bars (9-12, 17-20), F = the forte bars (13-16, 21-24), X = bar 25
# fills only at phrase ends and kept moderate: small 1-beat fills, the user's fill (drag-snare-tom-snare+tom-floor) only into the forte bars
hits=[]; tgbeats=[]
def H(B,p,v): hits.append((B,p,int(np.clip(v,1,127))))
def KK(B,v): H(B,'K',min(118*v*0.88,100))
DST={2:('L','L','G'),3:('G','L','B'),4:('G','L','B'),5:(None,'L','G'),6:('B','L','B'),7:('B','L','B')}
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
CRASH={'A1':'C1','a1':'C2','B13':'BIG','C21':'BIG'}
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
    if st=='L' and lab not in('B12','C20','F25'): ft=None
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
        if c=='BIG': H(b0,'C1',112*gf(0)); H(b0,'C2',98*gf(0))          # the groove already has the kick on 1 (no double kick)
        elif c=='soft': H(b0,'C2',64*gf(0)); KK(b0,0.6)
        else: H(b0,c,{'L':72,'G':94,'P':90,'B':104}[st]*gf(0)*(0.8 if c=='C2' else 1.0))
    if ft:
        v=({'L':70,'G':90,'P':94,'B':102}[st])*gf(4-fl)
        (u2 if ft=='u2' else f_small)(b0+4-fl,v)
        # landing crash + kick on the next stanza comes from its own A1 bar (no double crash)
    if n>=3 and not (n==5 and part=='A'):
        tl={'L':.42,'G':.58,'P':.48,'B':.72}[st]
        for x in range(int(upto)): tgbeats.append((T(b0+x),T(b0+x+1),tl*D(b0+x)/0.8,x))
for n,lab,part,a in bars: dbar(n,lab,part,a)
v2=[a for n,lab,part,a in bars if n==2 and lab=='A1'][0]
for j,(p,v) in enumerate([('T3',30),('T3',36),('T2',42),('T1',48)]): H(G(v2)-1.0+j*0.25,p,v)
H(G(v2),'C2',70)
b9=[a for n,lab,part,a in bars if n==5 and lab=='B9'][0]                       # drums come back after the stanza-5 breakdown
for j,(p,v) in enumerate([('T1',46),('T2',52),('T3',58),('T3',62)]): H(G(b9)-1.0+j*0.25,p,v)
H(G(b9),'C2',80)
_hr=np.random.default_rng(7)
hits=[(T(B)+float(np.clip(_hr.normal(0,0.0025),-0.005,0.005)),p,int(np.clip(v*_hr.uniform(0.94,1.06),1,127))) for B,p,v in hits]
# ---- render
end_last=T(END_B)+2.2; total=end_last+4; n_tot=int(total*SR)
marks=[('lead',T(0)),('intro',T(LEAD))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
EX=expr_fn()
import vengine
def vs(nm): return [(t0,t1,p,v/127,(v/127)**1.3) for t0,t1,p,v in tracks.get(nm,[])]
VCFG={'vln1':('vln',-0.45,0.9),'vln2':('vln',0.4,0.8),'vla':('vla',0.2,0.8),'vc':('vc',0.12,0.95),'cb':('cb',0.05,0.75),
      'vlo':('vln',-0.5,0.6),'vcs':('vc',-0.1,1.0),'fl':('fl',-0.15,0.6),'ob':('ob',-0.1,0.55),'obw':('ob',0.05,0.55),'cl':('cl',0.05,0.65),
      'bsn':('bsn',0.15,0.7),'hn1':('hn',-0.35,0.6),'hn2':('hn',-0.25,0.6),'hn3':('hn',-0.3,0.65),'tp1':('tp',0.12,0.5),'tp2':('tp',0.2,0.42),
      'tb1':('tb',0.25,0.55),'tb2':('tb',0.32,0.6),'tu':('tu',0.35,0.6)}
def vstem(name,insts):
    acc=np.zeros((n_tot,2),np.float32)
    for nm in insts:
        if nm not in tracks: continue
        smp,pan,g=VCFG[nm]; low=smp in('vc','cb','tu','bsn')
        acc+=vengine.render(smp,[(a,b-(0.04 if low else 0),p,v,am) for a,b,p,v,am in vs(nm)],n_tot,pan=pan,release=0.18 if low else 0.35)*g
    if np.abs(acc).max()>0: sf.write(PFX+name+'.wav',acc,SR); print('stem',name,flush=True)
for name,insts in {'flute':['fl'],'oboe':['ob','obw'],'clarinet':['cl'],'bassoon':['bsn'],'horn':['hn1','hn2','hn3'],
                   'trumpet':['tp1','tp2'],'trombone':['tb1','tb2'],'tuba':['tu']}.items(): vstem(name,insts)
# strings = VSCO section lines layered with the soft-string pad (as before), softened 2-5 kHz
vv=np.zeros((n_tot,2),np.float32)
for nm in ('vln1','vln2','vla','vc','cb','vlo','vcs'):
    if nm in tracks:
        smp,pan,g=VCFG[nm]; low=smp in('vc','cb')
        vv+=vengine.render(smp,[(a,b-(0.04 if low else 0),p,min(v,0.55),am) for a,b,p,v,am in vs(nm)],n_tot,pan=pan,release=0.18 if low else 0.35)*g
ss=render_stem(PFX+'pad.wav',[dict(prog=49,pan=0,notes=tracks['pad'],expr=EX)],n_tot); os.remove(PFX+'pad.wav')
st=ss/rms(ss)*0.75+vv/rms(vv)*0.55; st=bp(st,lo=35,hi=9000); st=biquad(st,'peak',3400,-2.5,1.0); st=biquad(st,'peak',350,1.5,0.8)
st*=0.04/rms(st); sf.write(PFX+'strings.wav',st,SR); del st,ss,vv; print('stem strings',flush=True)
# harp and pizzicato from VSCO samples (left to ring)
hp=vengine.render('harp',[(a,b,p,v/127,(v/127)*0.9) for a,b,p,v in tracks.get('harp',[])],n_tot,pan=-0.3,short=True,maxlen=3.5); sf.write(PFX+'harp.wav',hp,SR)
pz=render_stem(PFX+'pizz.wav',[dict(prog=45,pan=0.1,notes=tracks.get('pizz',[]),expr=None)],n_tot)   # GM pizzicato strings (as in the earlier songs)
if pz is not None: sf.write(PFX+'pizz.wav',pz,SR)
del hp
for nm_,stem_ in (('org','organ'),('ped','pedal')):          # steady pipe organ from real samples (no tremulant)
    if nm_ in tracks: sf.write(PFX+stem_+'.wav',vengine.render_organ([(a,b,p,0.5,(v/127)) for a,b,p,v in tracks[nm_]],n_tot,release=0.3),SR); print('stem',stem_,flush=True)
STEMS={'piano':[('piano',0,0.0)],'celesta':[('celesta',8,0.25)],'glock':[('glock',9,0.2)],
 'tutti':[('tut_s',48,0.0),('tut_h',60,-0.1),('tut_b',61,0.1)]}
for st_,lst in STEMS.items():
    trs=[dict(prog=p,pan=pan,notes=tracks.get(nm,[]),expr=EX if nm not in('piano','celesta','glock') else None) for nm,p,pan in lst]
    if not any(t['notes'] for t in trs): continue
    render_stem(PFX+st_+'.wav',trs,n_tot); print('stem',st_,flush=True)
pb=np.zeros((n_tot,2),np.float32); rng=np.random.default_rng(5); k_=0
for b,m,g,kind,dur in TIMP:
    t0=T(b)
    if kind=='hit': k_+=1; add(pb,timp_sample(m,'v4' if g>=0.55 else 'v3',1+k_%2),t0-0.004,g*(0.6+0.5*D(b)))
    else:
        t1=T(b+dur); t=t0; j=0
        while t<t1:
            fr=(t-t0)/max(1e-3,t1-t0); add(pb,timp_sample(m,'v3',1+j%2),t,g*(0.25+0.6*fr)*rng.uniform(0.88,1.04)); t+=1/14*rng.uniform(0.94,1.06); j+=1
for i,b_ in enumerate(CYM): cym_swell(pb,T(b_)-0.03,length=T(b_)-T(b_-2),g=0.18,seed=i)
sf.write(PFX+'timp.wav',bp(pb,lo=35),SR); print('stem timp',flush=True)
import drumkit, tagading
dd=drumkit.render_drums(hits,total)[:n_tot]; o_=np.zeros((n_tot,2),np.float32); o_[:len(dd)]=dd; sf.write(PFX+'drums.wav',o_,SR); print('stem drums',flush=True)
sf.write(PFX+'taganing.wav',tagading.render(tgbeats,total)[:n_tot],SR); print('stem taganing',flush=True)
# round subwoofer bass (sub only, no glide, no other bass instrument)
b_=sub_bass_clean(sorted(bn),n_tot); sf.write(PFX+'bass.wav',(b_*0.05/rms(b_)).astype(np.float32),SR); print('stem bass',flush=True)
print('done',flush=True)
