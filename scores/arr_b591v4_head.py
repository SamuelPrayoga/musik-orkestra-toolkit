# BE 591 "Boru Sion" -- Es = do, 4/4, quarter = 89, 5 stanzas (drums in 3-5), Advent.  Same instrumentation and stanza plan as BE 590 "Advent":
# big film-style strings (Sonatina + VSCO sections + soft pad, legato), woodwinds, horns, soft trumpets, trombone,
# steady pipe organ, Salamander grand piano (chords + arpeggios), soft celesta / glockenspiel / tubular bells,
# a few soft harp glissandi, pizzicato, timpani, string tremolo, Tutti; the bass line is only the round sub bass.
# No sleigh bells, no fast sparkle runs.  Mood: Advent -- quiet expectation, candle light, growing hope -> "He comes".
# Intro = last 4 bars of the refrain (bars 21-24), quiet: horn melody over strings + piano (different from BE 590's intro).  Ending: last chord (3 beats + rest) -> 5 beats, dying away.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_b591 import build
NV=5; PFX='bs_'; BPM=89; q=60/BPM; LEAD=3.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
LAST=TOT-1
FIN=G(TOT-4); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac+=0.25*np.clip((grid-G(ib-3))/3,0,1)*(grid<G(ib))
fac=np.where((grid>=G(ib))&(grid<G(ib)+0.3),1.8,fac)
fac+=0.4*np.clip((grid-G(TOT-10))/6,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,5/3,fac)                    # last chord: 3 beats -> 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def where(s):
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    p='A' if k<=8 else 'B' if k<=16 else 'C'
    return n,p,k,s-a
LV={0:.56,1:.47,2:.54,3:.6,4:.64,5:.72}
POFF={'A':0.0,'B':0.02,'C':0.05}
def base(B):
    if B<LEAD: return 0.33+0.23*B/LEAD
    s=B-LEAD; n,p,k,r=where(min(s,TOT-0.01))
    o=POFF[p]+(-0.03 if k in(4,8,12,16,20,24) else 0)+(0.02 if k in(13,14,15) else 0)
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
# ---- 5 stanzas
#  1 flute melody, piano arpeggios, soft strings, celesta glimmer              (no drums)
#  2 oboe -> clarinet, pizzicato under woodwind chords, horn counter-melody     (no drums; timpani into the refrain)
#  3 drums enter (cross-stick -> hi-hat -> ride); violins / horn / violins+trumpet
#  4 clarinet verse, strings in the quiet minor part, trumpet refrain with Tutti
#  5 finale: violins in octaves, trumpets, organ, Tutti, tubular bells; final hit + 5-beat chord
VL={0:('tp','tp','tp'),1:('fl','fl','vln'),2:('ob','cl','vln'),3:('vln','hn','vln'),4:('cl','vln','tp'),5:('vln','tp','tp')}
lead=lambda n,p: VL[n]['ABC'.index(p)]
BIG=lambda n,p: n==5 or (n==4 and p=='C') or (n==3 and p=='C') or n==0
WCH=lambda n,p: (n==2 and p in('A','B')) or (n==4 and p=='A')
put('vln1','S',a=0.85,when=lambda n,p: lead(n,p) in('vln','tp'))
put('vln2','A',a=0.8); put('vla','T',a=0.8); put('vc','T',a=0.8)
put('vlo','S',12,a=0.6,when=lambda n,p: (n==5 and p in('B','C')) or n==0)
for v_ in ('S','A','T'): put('pad',v_,a=0.75)
for v_ in ('S','A','T'): put('trem',v_,a=0.6,when=lambda n,p: n==4 and p=='B')
for m in (51,58,63,67): addn('pad',0,LEAD,m,0.45)
put('fl','S',a=0.9,when=lambda n,p: lead(n,p)=='fl')
put('fl','S',12,a=0.45,when=lambda n,p: (n==5 and p in('B','C')) or (n==4 and p=='C'))
put('ob','S',a=0.85,when=lambda n,p: lead(n,p)=='ob')
put('cl','S',a=0.85,when=lambda n,p: lead(n,p)=='cl')
put('hn3','S',a=0.9,when=lambda n,p: lead(n,p)=='hn')
put('hn3','A',a=0.8,when=lambda n,p: n==2 and p in('B','C'))               # horn counter-melody (alto line)
put('tp1','S',a=0.7,when=lambda n,p: lead(n,p)=='tp' or (n==3 and p=='C'))
put('tp2','A',a=0.58,when=lambda n,p: (n==5 and p in('B','C')) or (n==4 and p=='C') or n==0)
put('bsn','T',a=0.75,when=lambda n,p: n>=2)
put('clw','A',a=0.7,when=WCH); put('obw','S',a=0.5,when=lambda n,p: n==4 and p=='A')
put('hn1','A',a=0.75,when=lambda n,p: n>=3 or (n==2 and p=='C') or n==0)
put('hn2','T',a=0.75,when=lambda n,p: n>=3 or (n==2 and p=='C') or n==0)
put('tb1','T',a=0.7,when=BIG)
for v_ in ('S','A','T'): put('org',v_,a=0.6,when=lambda n,p: n==5 or n==0)
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
def low_at(x):
    for s,d,m in V['L']:
        if s<=x+1e-6<s+d: return m
    return None
def ch(x):
    c=voices_at(x); up=sorted({c[v] for v in ('S','A','T') if v in c}) or [63]; top=c.get('S',up[-1])
    return up,top,up[0],up[len(up)//2]
def beat_in_bar(x):
    for a,b,k,r in SEC:
        if a-1e-6<=x<b-1e-6: return int(round(x-a))
    return 0
# grand piano, pizzicato, celesta, glockenspiel -- every note on the beat grid and taken from the sounding chord
for xi in range(int(TOT)-4):
    x=float(xi); c=voices_at(x)
    if len(c)<2: continue
    n,p,k,r=where(x); gb=G(x); dv=D(gb); bt=beat_in_bar(x)
    up=sorted({c[v] for v in ('S','A','T') if v in c}); top=c.get('S',up[-1]); lo=up[0]; mid=up[len(up)//2]
    pv=lambda b_: float(np.clip(b_*dv/0.55,18,82))
    if n==1 or (n==2 and p=='A'):                            # flowing 8th-note arpeggio
        for j in range(2):
            u2_,t2_,l2_,m2_=ch(x+j*0.5); arp=[l2_,m2_,t2_,m2_]
            addn('piano',gb+j*0.5,gb+j*0.5+1.2,arp[(xi*2+j)%4],vel=pv(40 if j==0 else 31))
    elif BIG(n,p):                                           # chords on every beat, top doubled an octave up
        for mm in up+([top+12] if top+12<=84 else []): addn('piano',gb,gb+0.95,mm,vel=pv(42 if bt in(0,2) else 32))
    else:                                                    # chord on beats 1 and 3, arpeggio on beats 2 and 4
        if bt in(0,2): [addn('piano',gb,gb+1.0,mm,vel=pv(38)) for mm in up]
        else:
            for j in range(2):
                u2_,t2_,l2_,m2_=ch(x+j*0.5); ar=[m2_,t2_] if t2_+12>84 else [m2_,t2_+12]
                addn('piano',gb+j*0.5,gb+j*0.5+0.8,ar[j],vel=pv(30))
    if n==2 and p in('A','B'):                               # pizzicato
        if bt in(0,2): addn('pizz',gb,gb+0.4,lo,vel=np.clip(66*dv/0.6,30,100))
        else: [addn('pizz',gb,gb+0.35,mm,vel=np.clip(52*dv/0.6,25,90)) for mm in up[1:3]]
    if (n==1 and p in('B','C')) or (n==4 and p=='B'):         # celesta: chord tones in 8ths, exactly on the grid
        for j in range(2):
            ar2=sorted({mm+12 for mm in ch(x+j*0.5)[0] if mm+12<=88})
            addn('celesta',gb+j*0.5,gb+j*0.5+0.45,ar2[(xi*2+j)%len(ar2)],vel=np.clip(44*dv/0.6,25,70))
    if ((n==2 and p=='C') or (n>=3 and p=='C') or n==5 or n==0) and bt==0: addn('glock',gb,gb+0.9,top+12,vel=np.clip(34*dv/0.6,18,58))
# tubular bells: on the refrain downbeats of the big stanzas (melody note) and on the final chord
for (a,b,k,r) in SEC:
    n=0 if r=='intro' else int(r[1:])
    if (k==21 and n==0) or (k in(17,21) and n==2):          # no bells once the drums are in (stanzas 3-5)
        c=voices_at(a)
        if 'S' in c: addn('bells',G(a)-0.03/q,G(a)+3,c['S'],vel=np.clip(62*D(G(a))/0.6,40,90))     # bell attack is slow: start 30 ms early
# harp glissandi: Eb-major chord tones, the top note lands exactly on the downbeat of the new stanza (Eb chord)
def gliss(gb,root=51):
    tones=[m for m in range(51,80) if (m-root)%12 in(0,4,7)]; dv=D(gb); L=len(tones)
    for j,m in enumerate(tones): addn('harp',gb-1+(j+1)/L,gb+1.5,m,vel=np.clip((28+22*j/L)*dv/0.6,18,70))
for n in (1,3,5): gliss(G(RG[f'v{n}'][0]))
for j,m in enumerate([51,55,58,63,67,70]): addn('harp',FIN+j*0.09,END_B+0.5,m,vel=42)
for j,m in enumerate([51,55,58,63,67,70]): addn('piano',FIN+j*0.07,END_B,m,vel=56-2*j)
# PSR-style Tutti on the big parts
for s,gs,ge,m in notes('S'):
    n,p,k,r=where(s)
    if not ((n==5 and p in('B','C')) or (n==4 and p=='C') or n==0): continue
    c=voices_at(s); nts=sorted({c[v] for v in ('S','A','T') if v in c})
    for mm in nts: addn('tut_s',gs,ge,mm,0.8); addn('tut_h',gs,ge,mm,0.7)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.7)
# timpani only where the drums do not play (stanza 2 into its refrain); no cymbal swells
TIMP=[(0,39,0.42,'roll',LEAD),(LEAD,39,0.6,'hit',0)]; CYM=[]
for (a,b,k,r) in SEC:
    if r=='intro' and k==23: TIMP+=[(G(a-2),46,0.35,'roll',2),(G(a),39,0.5,'hit',0)]
    if r=='v2' and k==17: TIMP+=[(G(a-2),46,0.38,'roll',2),(G(a),39,0.52,'hit',0)]
# round sub bass from the bass part
bn=[]; x=0.0; step=0.5
while x<TOT-1-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>40: mb-=12                                # one octave deeper, like the reference bass
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-4+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
    x+=step
bn.insert(0,(T(0.2),T(LEAD),39,0.6))
# ================= DRUMS (stanzas 3-5): varied band grooves, every 4 bars a different colour =================
# grooves:  L  = hi-hat (light) + cross-stick      G  = hi-hat 8ths + snare      G16 = soft 16th hi-hat + snare
#           HO = semi-open hi-hat + snare (bigger)  T  = floor-tom groove + snare  B   = ride + snare (3 ride figures)
# cross-stick only with the hi-hat, never with the ride.  Fills only at phrase ends, five different fills.
hits=[]; tgbeats=[]
def H(B,p,v): hits.append((B,p,int(np.clip(v,1,127))))
def KK(B,v): H(B,'K',min(118*v*0.88,100))
# groove per 4-bar group (bars 1-4, 5-8, 9-12, 13-16, 17-20, 21-24)
GRV={3:('L','L','G','G','B','B'),4:('G','HO','L','G','B','B'),5:('B','G','G','HO','B','B')}   # calm, for worship: no 16th hats, no tom grooves
# fills at the end of a group (bar -> fill name); None = no fill
FL={3:{16:'u2',24:'small'},4:{8:'snare8',16:'u2',24:'small'},5:{8:'small',16:'u2'}}     # few, simple fills
def f_u2(B,v):      # the user's fill: drag - snare 8th - hi tom 8th - snare + mid tom 16ths - floor tom   (2 beats)
    v*=0.85; H(B-0.11,'S',v*0.3); H(B-0.06,'S',v*0.35); H(B,'S',v*0.85); H(B+0.5,'T1',v*0.88)
    H(B+1,'S',v*0.8); H(B+1.25,'T2',v*0.92); H(B+1.5,'T3',v)
def f_small(B,v): v*=0.75; H(B,'S',v*0.75); H(B+0.5,'T3',v*0.85)                                  # 1 beat, two strokes                     # 1 beat
def f_toms(B,v):  v*=0.85; [H(B+j*0.25,p,v*(0.7+0.08*j)) for j,p in enumerate(('T1','T1','T2','T3'))]          # 1 beat
def f_toms2(B,v):                                                                                            # 2 beats, 8ths down the kit
    v*=0.85; [H(B+j*0.5,p,v*(0.72+0.07*j)) for j,p in enumerate(('S','T1','T2','T3'))]; KK(B+1.5,0.6)
def f_snare8(B,v): v*=0.85; [H(B+j*0.5,'S',v*(0.55+0.2*j)) for j in range(2)]                                # 1 beat, building
FLEN={'u2':2,'toms2':2,'small':1,'toms':1,'snare8':1}
FFN={'u2':f_u2,'toms2':f_toms2,'small':f_small,'toms':f_toms,'snare8':f_snare8}
KP=[((0,1),(2,.9)),((0,1),(2,.9),(2.5,.55)),((0,1),(1.5,.5),(2,.9)),((0,1),(2,.9),(3.5,.5))]
def dbar(n,k,a):
    if n not in GRV: return
    st=GRV[n][(k-1)//4]; b0=G(a); gf=lambda x: D(b0+x)/0.8
    if n==NV and k==24:                                  # final chord: one hit (soft crash + ride bell + kick), then let it ring
        H(b0,'C2',80*gf(0)); H(b0,'RB',70*gf(0)); KK(b0,0.9); return
    ft=FL[n].get(k); fl=FLEN.get(ft,0); upto=4-fl
    rng=np.random.default_rng(1000*n+k); pi=(k+n)%4
    # ---- cymbal / time-keeping layer
    if st=='B':
        rp=(n+k//2)%3
        for j in range(int(upto*2)):
            x=j*0.5; av=[1.0,0.6,0.85,0.6][j%4]*rng.uniform(0.93,1.05)
            if rp==0: H(b0+x,'RB' if j==0 else 'R',(86 if j==0 else 90*av)*gf(x))
            elif rp==1: H(b0+x,'R',92*av*gf(x)); (H(b0+x,'RB',60*gf(x)) if j in(0,4) else None)
            else:
                if j%2==0: H(b0+x,'RB',(72 if j==0 else 60)*gf(x))
                else: H(b0+x,'R',46*gf(x))
        if upto>=4: H(b0+1,'HP',40*gf(1)); H(b0+3,'HP',36*gf(3))
    elif st=='G16':
        for j in range(int(upto*4)):
            x=j*0.25; H(b0+x,'H',[64,30,46,30][j%4]*rng.uniform(0.92,1.06)*gf(x))
    elif st=='HO':
        for j in range(int(upto*2)):
            x=j*0.5
            if j in(3,7): H(b0+x,'HO',46*gf(x)*rng.uniform(0.94,1.05))
            else: H(b0+x,'H',[60,40,52,40][j%4]*gf(x)*rng.uniform(0.94,1.05))
    elif st=='T':
        for j in range(int(upto*2)):
            x=j*0.5; H(b0+x,'T3',[70,40,58,40][j%4]*rng.uniform(0.92,1.06)*gf(x))
        if upto>=4: H(b0+1,'HP',42*gf(1)); H(b0+3,'HP',38*gf(3))
    elif st=='G':
        for j in range(int(upto*2)):
            x=j*0.5; av=[1.0,0.6,0.8,0.6][j%4]*rng.uniform(0.92,1.06)
            if pi==3 and j==7: H(b0+x,'HO',56*gf(x))
            else: H(b0+x,'H',58*av*gf(x))
    else:                                                # L
        for j in range(int(upto*2)):
            x=j*0.5
            if j%2==0: H(b0+x,'H',42*rng.uniform(0.92,1.06)*gf(x))
            elif pi in(1,3): H(b0+x,'H',22*gf(x))
    # ---- kick + backbeat
    kv={'L':0.72,'G':0.86,'G16':0.84,'HO':0.9,'T':0.88,'B':0.95}[st]
    if st=='L':
        for x,k_ in ((0,1.0),(2,0.8))+(((3.5,0.45),) if pi==1 else ()):
            if x<upto: KK(b0+x,kv*k_*gf(x))
        for x in (1,3):
            if x<upto: H(b0+x,'XS',74*gf(x)*rng.uniform(0.94,1.05))
    else:
        for x,k_ in KP[pi]:
            if x<upto: KK(b0+x,kv*k_*gf(x)*rng.uniform(0.95,1.03))
        for x in (1,3):
            if x<upto:
                H(b0+x,'S',{'G':100,'G16':96,'HO':104,'T':102,'B':108}[st]*gf(x)*rng.uniform(0.95,1.04)); H(b0+x-0.25,'S',20*gf(x))
                if pi==0 and st=='B' and x==3: H(b0+x,'SE',56*gf(x))
        if st in('G16','T') and pi==2 and 2.75<upto: H(b0+2.75,'S',30*gf(2.75))           # ghost note
    if k==17: H(b0,'C2',78*gf(0))                        # one soft crash into the refrain
    if ft: FFN[ft](b0+4-fl,({'L':72,'G':90,'G16':90,'HO':96,'T':96,'B':100}[st])*gf(4-fl))
for (a,b,k,r) in SEC:
    if r!='intro': dbar(int(r[1:]),k,a)
v3=RG['v3'][0]                                           # drums enter at stanza 3: short tom pickup + soft crash
for j,(p,v) in enumerate([('T3',30),('T3',36),('T2',42),('T1',48)]): H(G(v3)-1.0+j*0.25,p,v)
H(G(v3),'C2',50)
_hr=np.random.default_rng(7)
hits=[(T(B)+float(np.clip(_hr.normal(0,0.0025),-0.005,0.005)),p,int(np.clip(v*_hr.uniform(0.94,1.06),1,127))) for B,p,v in hits]
