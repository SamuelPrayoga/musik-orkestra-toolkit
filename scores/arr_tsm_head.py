# BE 615 "Tarbege Surusuruan Marende" (Gloria) -- Christmas, grand orchestral instrumental, G = do, 4/4, quarter = 85, 5 stanzas.
# Theatre orchestra (harp, celesta, glockenspiel, GM pizzicato, piano, tubular bells) + symphony (strings, woodwinds, horns,
# soft trumpets, trombone, steady pipe organ, timpani, cymbal swells, PSR-style Tutti).  No drums / tagading.
# Bass line: ONLY the round sub bass (with a little upper harmonic definition so it is heard on loudspeakers and headsets).
# Intro = bars 15-21 (the last "Gloria").  Ending: last chord 5 beats, dying away.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_tsm import build
NV=5; PFX='ts_'; BPM=85; q=60/BPM; LEAD=2.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-4); END_B=FIN+4.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac+=0.2*np.clip((grid-G(ib-4))/3,0,1)*(grid<G(ib))
fac=np.where((grid>=G(ib))&(grid<G(ib)+0.3),1.8,fac)
fac+=0.4*np.clip((grid-G(TOT-12))/8,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,1.25,fac)                              # last chord: 4 beats -> 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def where(s):
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    p='V1' if k<=4 else 'V2' if k<=8 else 'G1' if k<=14 else 'G2'
    return n,p,k,s-a
LV={0:.6,1:.5,2:.56,3:.62,4:.54,5:.7}
POFF={'V1':0.0,'V2':0.02,'G1':0.05,'G2':0.07}
def base(B):
    if B<LEAD: return 0.35+0.25*B/LEAD
    s=B-LEAD; n,p,k,r=where(min(s,TOT-0.01))
    o=POFF[p]+(-0.03 if k in(4,8,14) else 0)+(0.02 if k in(9,15) else 0)
    return LV[n]+o
gx=np.arange(0,END_B+10,0.25); gd=np.array([base(b) for b in gx]); gd=uniform_filter1d(gd,size=11,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tsec=np.array([T(b) for b in gx])
def expr_fn(lo=0.45): return lambda t: lo+(1-lo)*min(1.0,float(np.interp(t,tsec,gd))/0.8)
tracks={}
def addn(name,gs,ge,m,a=1.0,vel=None):
    dv=D(gs); v=vel if vel is not None else (34+78*dv)*a
    tracks.setdefault(name,[]).append((T(gs),T(ge)+0.03,int(m),int(np.clip(v,12,120))))
def notes(v):
    for s,d,m in V[v]:
        gs=G(s); ge=G(s+d)
        if s+d>=TOT-1e-6: ge=END_B
        yield s,gs,ge,m
def put(name,v,tr=0,a=1.0,when=lambda n,p: True):
    for s,gs,ge,m in notes(v):
        n,p,k,r=where(s)
        if when(n,p): addn(name,gs,ge,m+tr,a)
GL=lambda p: p in('G1','G2')
CHOIR=lambda n,p: n==4 and p in('V1','V2')                 # stanza 4 verse: woodwind choir
LEADWW=lambda n,p: (n==1 and p in('V1','V2')) or CHOIR(n,p)
# ---- strings (no instrument on the bass line: celli double the tenor)
put('vln1','S',a=0.85,when=lambda n,p: not LEADWW(n,p))
put('vln2','A',a=0.8,when=lambda n,p: not CHOIR(n,p)); put('vla','T',a=0.8,when=lambda n,p: not CHOIR(n,p))
put('vc','T',a=0.8,when=lambda n,p: not CHOIR(n,p))
put('vlo','S',12,a=0.6,when=lambda n,p: (n in(3,5) and GL(p)) or n==0)
for v_ in ('S','A','T'): put('pad',v_,a=0.75)
for m in (55,59,62,67): addn('pad',0,LEAD,m,0.5)
# ---- melody colours
put('fl','S',a=0.9,when=lambda n,p: (n==1 and p in('V1','V2')) or CHOIR(n,p))
put('fl','S',12,a=0.55,when=lambda n,p: (n==3 and p in('V1','V2')) or (n==5 and GL(p)) or n==0)
put('ob','S',a=0.85,when=lambda n,p: n==2 and p=='V1'); put('obw','A',a=0.8,when=CHOIR)
put('cl','S',a=0.85,when=lambda n,p: n==2 and p=='V2'); put('clw','T',a=0.8,when=CHOIR)
put('hn3','S',a=0.95,when=lambda n,p: (n==1 and GL(p)) or (n==2 and p=='G1'))
put('tp1','S',a=0.72,when=lambda n,p: (n==2 and p=='G2') or (n in(3,5) and GL(p)) or n==0)
put('tp2','A',a=0.6,when=lambda n,p: n in(3,5) and GL(p))
put('bsn','T',a=0.75,when=lambda n,p: n>=2)
put('hn1','A',a=0.75,when=lambda n,p: GL(p) or n in(3,5) or n==0); put('hn2','T',a=0.75,when=lambda n,p: GL(p) or n in(3,5) or n==0)
put('tb1','T',a=0.7,when=lambda n,p: (n in(3,5) and GL(p)) or n==0)
for v_ in ('S','A','T'): put('org',v_,a=0.65,when=lambda n,p: (n in(3,5) and GL(p)) or n==0)
# ---- theatre orchestra: piano arpeggios, harp, celesta, glockenspiel, pizzicato, tubular bells
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
def low_at(x):
    for s,d,m in V['L']:
        if s<=x+1e-6<s+d: return m
    return None
for xi in range(int(TOT)-4):
    x=float(xi); c=voices_at(x)
    if len(c)<2: continue
    n,p,k,r=where(x); gb=G(x); dv=D(gb); bt=xi%4
    up=sorted({c[v] for v in ('S','A','T') if v in c}); top=c.get('S',up[-1]); lo=up[0]
    soft=not (GL(p) and n in(3,5))
    arp=[lo,up[-1] if len(up)>1 else lo+7,top,top+12] if soft else [lo,up[len(up)//2],up[-1],top,min(top+12,91)]
    for j in range(2): addn('piano',gb+j*0.5,gb+j*0.5+0.9,arp[(xi*2+j)%len(arp)],vel=np.clip((48 if j==0 else 38)*dv/0.6,20,88))
    if (n==1 or (n in(2,4) and p in('V1','V2'))) and bt in(0,2):
        for j,m in enumerate(sorted(set(up)|{top+12})): addn('harp',gb+j*0.08,gb+2.5,m,vel=np.clip(62*dv/0.6,30,95))
    if (n==1 and p=='V1') or (n==4 and p=='V1'):
        if bt%2==0: addn('pizz',gb,gb+0.4,lo,vel=np.clip(68*dv/0.6,30,100))
        else: [addn('pizz',gb,gb+0.35,m,vel=np.clip(55*dv/0.6,25,90)) for m in up[1:3]]
    if (n==1 and p=='V2') or (n==2 and p=='V1') or (n==4 and p=='V2'):
        ar2=sorted({m+12 for m in up})
        for j in range(2): addn('celesta',gb+j*0.5,gb+j*0.5+0.5,ar2[(xi*2+j)%len(ar2)],vel=np.clip(55*dv/0.6,25,90))
    if ((n==1 and GL(p)) or (n==5 and GL(p)) or n==0) and bt in(0,2): addn('glock',gb,gb+0.9,top+12,vel=np.clip(38*dv/0.6,20,70))
def gliss(gb,root=55):
    tones=[m for m in range(55,91) if (m-root)%12 in(0,4,7)]; dv=D(gb)
    for j,m in enumerate(tones): addn('harp',gb-1+j/len(tones),gb+1.5,m,vel=np.clip((40+35*j/len(tones))*dv/0.6,25,100))
for n in range(1,NV+1): gliss(G(RG[f'v{n}'][0]))
for (a,b,k,r) in SEC:
    if k==9 and r in('v3','v5'): gliss(G(a))
for j,m in enumerate([55,59,62,67,71,74,79]): addn('piano',FIN+j*0.06,END_B,m,vel=60-2*j)
for j,m in enumerate([55,59,62,67,71,74,79,83]): addn('harp',FIN+j*0.07,END_B+0.5,m,vel=60)
# tubular bells (Christmas): on the "Gloria" downbeats of the bigger stanzas, the intro and the final chord
for (a,b,k,r) in SEC:
    n=0 if r=='intro' else int(r[1:])
    if k in(9,15) and n in(0,2,3,5):
        c=voices_at(a); addn('bells',G(a),G(a)+3,c['S'],vel=np.clip(70*D(G(a))/0.6,40,100)); addn('bells',G(a),G(a)+3,c['S']-12,vel=50)
for m_ in (67,79): addn('bells',FIN,END_B,m_,vel=80)
# PSR-style Tutti on the big Gloria phrases
for s,gs,ge,m in notes('S'):
    n,p,k,r=where(s)
    if not ((n==3 and p=='G2') or (n==5 and GL(p)) or n==0): continue
    c=voices_at(s); nts=sorted({c[v] for v in ('S','A','T') if v in c})
    for mm in nts: addn('tut_s',gs,ge,mm,0.8); addn('tut_h',gs,ge,mm,0.7)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.7)
# timpani (G2 / D3) and cymbal swells
TIMP=[(0,43,0.45,'roll',LEAD),(LEAD,43,0.62,'hit',0),(G(4),43,0.45,'hit',0),(G(12),50,0.45,'hit',0),(G(18),50,0.4,'roll',2),(G(20),50,0.5,'hit',0),(G(24),43,0.6,'hit',0)]
CYM=[LEAD]
for (a,b,k,r) in SEC:
    if r=='intro': continue
    n=int(r[1:])
    if k in(9,15) and n in(2,3,5): TIMP+=[(G(a-2),50,0.35+0.05*n,'roll',2),(G(a),43,0.5+0.05*n,'hit',0)]
    if k in(9,15) and n in(3,5): CYM.append(G(a))
    if k==13 and n in(3,5): TIMP+=[(G(a),43,0.45,'hit',0),(G(a+3),50,0.4,'hit',0)]
    if k==1 and n>=2: TIMP+=[(G(a),43,0.4,'hit',0)]
TIMP+=[(FIN,43,0.6,'hit',0)]
# round sub bass from the bass part (tenor an octave down where the bass rests)
bn=[]; x=0.0; step=0.5
while x<TOT-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>45: mb-=12
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-4+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
    x+=step
bn.insert(0,(T(0.2),T(LEAD),31,0.6))
