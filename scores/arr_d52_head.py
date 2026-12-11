# BE 52 "Debata Baen Donganmi" -- year-end / farewell (pergantian tahun) orchestral instrumental, As = do, 3/4, quarter = 87,
# 7 stanzas.  Same instrument family as "Tarbege Surusuruan" (strings, woodwinds, horns, soft trumpets, trombone, pipe organ,
# piano, harp, pizzicato, timpani, string tremolo, Tutti) but NO jingling colours (no glockenspiel, celesta, bells, sleigh bells).
# Mood: warm, nostalgic, reflective -> hopeful at the end.  Bass line: only the round sub bass.
# Intro = bars 21-24.  Ending: last chord 5 beats, dying away.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_d52 import build
NV=7; PFX='dk_'; BPM=87; q=60/BPM; LEAD=3.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
LAST=TOT-1                                         # the final bar ends with a rest: the piece ends with the 2-beat chord
FIN=G(TOT-3); END_B=FIN+2.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac+=0.2*np.clip((grid-G(ib-3))/3,0,1)*(grid<G(ib))
fac=np.where((grid>=G(ib))&(grid<G(ib)+0.3),1.8,fac)
fac+=0.45*np.clip((grid-G(TOT-9))/6,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,2.5,fac)                    # last chord: 2 beats -> 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def where(s):
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    p='A' if k<=8 else 'B' if k<=16 else 'C'
    return n,p,k,s-a
LV={0:.58,1:.48,2:.53,3:.52,4:.6,5:.47,6:.64,7:.72}
POFF={'A':0.0,'B':0.02,'C':0.05}
def base(B):
    if B<LEAD: return 0.33+0.25*B/LEAD
    s=B-LEAD; n,p,k,r=where(min(s,TOT-0.01))
    o=POFF[p]+(-0.03 if k in(4,16,20,24) else 0)+(0.02 if k in(17,21,22) else 0)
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
        if s+d>=LAST-1e-6: ge=END_B
        yield s,gs,ge,m
def put(name,v,tr=0,a=1.0,when=lambda n,p: True):
    for s,gs,ge,m in notes(v):
        n,p,k,r=where(s)
        if when(n,p): addn(name,gs,ge,m+tr,a)
# ---- 7 stanzas:  1 clarinet, piano, soft strings (looking back)      2 oboe + horn counter-melody, light pizzicato
#  3 cello solo, tender                    4 full strings, horn takes the middle part      5 quiet woodwind choir (reflection)
#  6 build: string tremolo, horns, timpani rolls       7 hopeful finale: full orchestra, organ, trumpets, Tutti, rit + 5-beat end
VL={1:('cl','cl','vln'),2:('ob','ob','vln'),3:('vcs','vcs','vln'),4:('vln','hn','vln'),5:('fl','fl','ob'),6:('vln','hn','tp'),7:('vln','tp','tp')}
lead=lambda n,p: 'tp' if n==0 else VL[n]['ABC'.index(p)]
CHOIR=lambda n,p: n==5 and p in('A','B')
BIG=lambda n,p: (n==7) or (n==6 and p=='C') or (n==4 and p=='C') or n==0
put('vln1','S',a=0.85,when=lambda n,p: lead(n,p) in('vln','tp','hn') )
put('vln2','A',a=0.8,when=lambda n,p: not CHOIR(n,p)); put('vla','T',a=0.8,when=lambda n,p: not CHOIR(n,p))
put('vc','T',a=0.8,when=lambda n,p: not CHOIR(n,p) and not (n==3 and p in('A','B')))
put('vlo','S',12,a=0.6,when=lambda n,p: BIG(n,p) and n in(7,0))
for v_ in ('S','A','T'): put('pad',v_,a=0.75,when=lambda n,p: not (n==6 and p in('A','B')))
for v_ in ('S','A','T'): put('trem',v_,a=0.7,when=lambda n,p: n==6 and p in('A','B'))
for m in (56,60,63,68): addn('pad',0,LEAD,m,0.5)
put('cl','S',a=0.85,when=lambda n,p: lead(n,p)=='cl')
put('ob','S',a=0.85,when=lambda n,p: lead(n,p)=='ob')
put('fl','S',a=0.85,when=lambda n,p: lead(n,p)=='fl' or CHOIR(n,p))
put('fl','S',12,a=0.45,when=lambda n,p: n==7 and p in('B','C'))
put('obw','A',a=0.8,when=CHOIR); put('clw','T',a=0.8,when=CHOIR)
put('vcs','S',-12,a=1.0,when=lambda n,p: lead(n,p)=='vcs')
put('hn3','S',a=0.95,when=lambda n,p: lead(n,p)=='hn')
put('hn3','A',a=0.8,when=lambda n,p: n==2 and p=='B')                       # horn counter-melody
put('tp1','S',a=0.7,when=lambda n,p: lead(n,p)=='tp' or (n==7 and p=='A'))
put('tp2','A',a=0.58,when=lambda n,p: n==7 and p in('B','C'))
put('bsn','T',a=0.75,when=lambda n,p: n in(2,4,6,7) or CHOIR(n,p))
put('hn1','A',a=0.75,when=lambda n,p: n in(4,6,7) or (n==2 and p=='C') or n==0)
put('hn2','T',a=0.75,when=lambda n,p: n in(4,6,7) or (n==2 and p=='C') or n==0)
put('tb1','T',a=0.7,when=lambda n,p: BIG(n,p))
for v_ in ('S','A','T'): put('org',v_,a=0.62,when=lambda n,p: n==7 or n==0 or (n==6 and p=='C'))
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
def low_at(x):
    for s,d,m in V['L']:
        if s<=x+1e-6<s+d: return m
    return None
# warm piano (broken chords in 8ths), light pizzicato in stanza 2
for xi in range(int(TOT)-3):
    x=float(xi); c=voices_at(x)
    if len(c)<2: continue
    n,p,k,r=where(x); gb=G(x); dv=D(gb); bt=xi%3
    up=sorted({c[v] for v in ('S','A','T') if v in c}); top=c.get('S',up[-1]); lo=up[0]
    if n!=5:
        arp=[lo,up[len(up)//2],top] if n in(1,3) else [lo,up[len(up)//2],up[-1],top]
        for j in range(2): addn('piano',gb+j*0.5,gb+j*0.5+0.9,arp[(xi*2+j)%len(arp)],vel=np.clip((46 if j==0 else 36)*dv/0.6,18,82))
    if n==2 and p=='A':
        if bt==0: addn('pizz',gb,gb+0.4,lo,vel=np.clip(64*dv/0.6,30,95))
        else: [addn('pizz',gb,gb+0.35,mm,vel=np.clip(50*dv/0.6,25,85)) for mm in up[1:3]]
# harp: only a few soft glissandi
def gliss(gb,root=56):
    tones=[m for m in range(56,92) if (m-root)%12 in(0,4,7)]; dv=D(gb)
    for j,m in enumerate(tones): addn('harp',gb-1+j/len(tones),gb+1.5,m,vel=np.clip((28+22*j/len(tones))*dv/0.6,18,70))
for n in (1,7): gliss(G(RG[f'v{n}'][0]))
for j,m in enumerate([56,60,63,68,72,75]): addn('piano',FIN+j*0.07,END_B,m,vel=56-2*j)
# PSR-style Tutti on the big parts
for s,gs,ge,m in notes('S'):
    n,p,k,r=where(s)
    if not ((n==7 and p in('B','C')) or (n==6 and p=='C') or n==0): continue
    c=voices_at(s); nts=sorted({c[v] for v in ('S','A','T') if v in c})
    for mm in nts: addn('tut_s',gs,ge,mm,0.8); addn('tut_h',gs,ge,mm,0.7)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.7)
# timpani (Ab2 = 44, Eb2 = 39) and soft cymbal swells into the big parts
TIMP=[(0,44,0.42,'roll',LEAD),(LEAD,44,0.6,'hit',0),(G(9),39,0.4,'roll',3),(G(9)+3,44,0.55,'hit',0)]
CYM=[LEAD]
for (a,b,k,r) in SEC:
    if r=='intro': continue
    n=int(r[1:])
    if k==17 and n in(4,6,7): TIMP+=[(G(a-2),39,0.35+0.03*n,'roll',2),(G(a),44,0.48+0.03*n,'hit',0)]; CYM.append(G(a)) if n>=6 else None
    if k==9 and n in(6,7): TIMP+=[(G(a-2),39,0.35,'roll',2),(G(a),44,0.5,'hit',0)]
    if n==6 and k in(13,15): TIMP+=[(G(a),39,0.3,'roll',3)]
    if k==1 and n in(4,6,7): TIMP+=[(G(a),44,0.4,'hit',0)]
TIMP+=[(FIN,44,0.55,'hit',0)]
# round sub bass from the bass part
bn=[]; x=0.0; step=0.5
while x<TOT-1-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>45: mb-=12
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-3+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
    x+=step
bn.insert(0,(T(0.2),T(LEAD),32,0.6))
