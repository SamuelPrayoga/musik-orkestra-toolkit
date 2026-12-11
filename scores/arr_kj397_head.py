# KJ 397 "Terpuji Engkau, Allah Mahabesar" -- spirited, worshipful, Handel-"Hallelujah"-style symphony orchestra.
# F = do, 3/4, quarter = 92, 5 stanzas (verse + refrain).  Intro = refrain line 2 ("Haleluya ... Jiwa kami Kaujadikan segar abadi").
# Instruments as in the Great Hallelujah v9: flutes, oboes, clarinets, bassoons, horns, trumpets (clear, not dominant), trombones,
# tuba, strings (Vn I left, Vn II right, violas, celli, basses), organ (soft), timpani, cymbals -- plus the round sub bass.
# Strings: sustained lines + spiccato pulse on beats 2-3 (oom-pah-pah) for drive; trumpets + timpani on the "Ha-le-lu-ya" fanfares.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_kj397 import build
NV=5; PFX='kh_'; BPM=92; q=60/BPM; LEAD=3.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-2); END_B=FIN+2.0                         # last chord: 2 beats -> 5 beats
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac=np.where((grid>=G(ib)-0.0)&(grid<G(ib)+0.25),1.6,fac)
fac+=0.45*np.clip((grid-G(TOT-7))/5,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,2.5,fac)
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def where(s):
    for a,b,lab,r,p in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    num=int(''.join(ch for ch in lab if ch.isdigit()) or 0)
    ln=1 if (lab.startswith('P') and lab.endswith('1')) or (not lab.startswith('P') and num<=4) else 2
    return n,p,ln,lab,s-a
LV={0:.62,1:.55,2:.6,3:.57,4:.63,5:.7}
def base(B):
    if B<LEAD: return 0.4+0.22*B/LEAD
    s=B-LEAD; n,p,ln,lab,r=where(min(s,TOT-0.01))
    o=0.06 if p=='R' else 0.0
    if p=='V' and ln==2: o+=0.02
    if lab in('V4','V8','R4'): o-=0.02
    return LV[n]+o
gx=np.arange(0,END_B+10,0.25); gd=np.array([base(b) for b in gx]); gd=uniform_filter1d(gd,size=9,mode='nearest')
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
def put(name,v,tr=0,a=1.0,when=lambda n,p,l: True):
    for s,gs,ge,m in notes(v):
        n,p,ln,lab,r=where(s)
        if when(n,p,ln): addn(name,gs,ge,m+tr,a)
R_=lambda n,p,l: p=='R'
CHO=lambda n,p,l: n==4 and p=='V'                       # stanza 4 verse: brass chorale
LIGHT=lambda n,p,l: n==3 and p=='V'                     # stanza 3 verse: lighter, woodwinds lead
# strings
put('vln1','S',a=0.85,when=lambda n,p,l: not LIGHT(n,p,l) and not CHO(n,p,l))
put('vln2','A',a=0.8); put('vla','T',a=0.8); put('vc','B',a=0.85); put('cb','B',-12,a=0.8,when=lambda n,p,l: not LIGHT(n,p,l))
put('vlo','S',12,a=0.6,when=lambda n,p,l: (n>=2 and p=='R') or n==0 or (n==5))
for v_ in ('S','A','T','B'): put('pad',v_,a=0.6)
for m in (41,48,53,57,60,65): addn('pad',0,LEAD,m,0.5)
addn('cb',0,LEAD,29,0.6)
# woodwinds
put('ob','S',a=0.85,when=lambda n,p,l: (n==1 and p=='V') or p=='R' or n==0)
put('fl','S',a=0.8,when=lambda n,p,l: (n==2 and p=='V') or (n==3 and p=='V' and l==2) or (n<=2 and p=='R'))
put('fl','S',12,a=0.55,when=lambda n,p,l: (n>=3 and p=='R') or n==0 or (n==5 and p=='V'))
put('cl','S',a=0.85,when=lambda n,p,l: LIGHT(n,p,l))
put('clw','A',a=0.75,when=lambda n,p,l: p=='R' or (n>=2 and p=='V' and not LIGHT(n,p,l)))
put('bsn','B',a=0.8,when=lambda n,p,l: n>=1)
put('bsn2','T',a=0.7,when=LIGHT)
# brass: horns inner voices, trumpets on the melody (clear, not dominant), trombones + tuba in the big parts
put('hn1','A',a=0.75,when=lambda n,p,l: p=='R' or n>=2 or n==0); put('hn2','T',a=0.75,when=lambda n,p,l: p=='R' or n>=2 or n==0)
put('tp1','S',a=0.72,when=lambda n,p,l: p=='R' or CHO(n,p,l) or n==0)
put('tp2','A',a=0.6,when=lambda n,p,l: (n>=2 and p=='R') or CHO(n,p,l) or n==0)
put('tb1','T',a=0.7,when=lambda n,p,l: (n>=2 and p=='R') or CHO(n,p,l) or n==0 or n==5)
put('tb2','B',a=0.75,when=lambda n,p,l: (n>=2 and p=='R') or CHO(n,p,l) or n==0 or n==5)
put('tu','B',-12,a=0.75,when=lambda n,p,l: (n>=3 and p=='R') or CHO(n,p,l) or n==0 or n==5)
for v_ in ('S','A','T','B'): put('org',v_,a=0.65,when=lambda n,p,l: p=='R' or n>=4 or n==0)
# spiccato pulse (oom-pah-pah): celli/basses on beat 1, Vn II + violas chord tones on beats 2 and 3 (eighth-length)
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
spv=[]; spa=[]; spc=[]
for (a,b,lab,r,p) in SEC:
    n=0 if r=='intro' else int(r[1:])
    if lab.startswith('P'): continue
    if not (p=='R' or n==0 or (n in(2,4,5) and p=='V')): continue
    x=a
    while x<b-1e-6:
        c=voices_at(x); bt=int(round(x-a))
        if len(c)>=3:
            dv=D(G(x)); vel=np.clip((60+50*dv)*(1.0 if bt==0 else 0.8),40,118)
            if bt==0: spc.append((T(G(x)),T(G(x+0.4)),c['B'],vel))
            else:
                spv.append((T(G(x)),T(G(x+0.35)),c['A'],vel)); spa.append((T(G(x)),T(G(x+0.35)),c['T'],vel))
        x+=1
# timpani (F2 = 41, C3 = 48): beat 1 of every refrain bar on the chord root, the "Ha-le" fanfare pickups, verses of stanzas 2-5 lighter
ROOT={5:41,0:48,10:41,2:48,9:41,7:48,4:48}
def troot(x):
    c=voices_at(x); bn=c.get('B',41)%12; return 41 if bn in(5,10,9,2) else 48
TIMP=[(0,41,0.45,'roll',LEAD),(LEAD,41,0.7,'hit',0)]; CYM=[(LEAD,0.8)]
for (a,b,lab,r,p) in SEC:
    n=0 if r=='intro' else int(r[1:])
    if lab.startswith('PR'):
        TIMP+=[(G(a),41,0.42+0.03*n,'hit',0),(G(a+0.75),41,0.38+0.03*n,'hit',0)]
    elif p=='R' and not lab.startswith('P'):
        TIMP+=[(G(a),troot(a),0.48+0.04*n,'hit',0)]
        if lab in('R4','R8') and n>=1: TIMP+=[(G(a+1),48,0.4,'roll',1.0)]
        if lab=='R1' and n>=2: CYM.append((G(a),0.55+0.08*n))
        if lab=='R5' and n>=3: CYM.append((G(a),0.45+0.06*n))
    elif p=='V' and n>=2 and lab in('V1','V3','V5','V7'):
        TIMP+=[(G(a),troot(a),0.32+0.03*n,'hit',0)]
TIMP=[t for t in TIMP if t[0]<FIN-1e-6]+[(FIN,41,0.65,'hit',0),(FIN+0.5,41,0.35,'roll',1.2)]
CYM.append((FIN,0.9))
# round sub bass
bn=[]; x=0.0; step=0.5
def low_at(x):
    for s,d,m in V['L']:
        if s<=x+1e-6<s+d: return m
    return None
while x<TOT-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>45: mb-=12
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-2+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
    x+=step
bn.insert(0,(T(0.2),T(LEAD),29,0.6))
