# BE "Sai Ro ma tu Bara" (tune: "Ihr Kinderlein, kommet") -- Es major, 2/4, quarter = 73, 8 stanzas with interludes.
# Standard orchestra (horn on the tenor); from stanza 3 a band drum kit joins (orchestra + band), no tagading.
# Drums: AVL kit + SM Drums cymbals on the "band" bus tuned to the approved "Kau Yang Lama Dinantikan" drums; Samuel's fill.
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_sr import build
NV=8; PFX='sr_'; BPM=69; q=60/BPM; LEAD=0.1
V,REG,SEC,TOT=build(NV); RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-3); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
def stretch(b0,b1,amt): global fac; fac+=amt*((grid>=G(b0))&(grid<G(b1)))
fac+=0.35*np.clip((grid-G(TOT-6))/4,0,1)*(grid<FIN); fac=np.where(grid>=FIN,5/3,fac)   # final chord = 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def sect(s):
    if s<SEC[0][0]: return SEC[0]
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: return a,b,k,r
    return SEC[-1]
def stz(r): return 0 if r=='intro' else int(r[1:]) if r[0]=='v' else 10+int(r[1:])
def region_of(s): return sect(min(s,TOT-0.01))[3]
def line_of(s):
    r=region_of(s)
    return sum(1 for b in BOUNDS if b<=soff(s)+1e-6)
BOUNDS=[0,4.5,8,12.5,16,20.5,24,28.5]; SLEN=32
def soff(s):
    r=region_of(s); o=s-RG[r][0]
    return o+16 if r=='intro' else o+24 if r[0]=='i' else o
def bib(x): return x%4
P_,MP,MF,F_,FF=.40,.48,.56,.66,.76
DYN={0:[F_]*8,1:[MF,MF,MF,MF,F_,F_,F_,FF],2:[MF,MF,F_,F_,F_,F_,FF,FF],3:[MF,MF,F_,F_,F_,FF,F_,FF],4:[F_,F_,F_,F_,FF,FF,FF,FF],5:[MP,MP,MF,MF,MF,F_,F_,F_],6:[F_,F_,F_,F_,FF,FF,FF,FF],7:[MP,MP,MF,MF,F_,F_,F_,FF],8:[F_,F_,FF,FF,FF,FF,FF,FF],**{k:[F_]*8 for k in range(12,19)}}
HAIR={0:[0]*8,1:[0,0,0,+1,0,0,+1,0],2:[0,+1,0,0,0,+1,0,0],3:[0,+1,0,0,0,0,+1,0],4:[0]*8,5:[0,+1,0,+1,0,0,+1,0],6:[0]*8,7:[0,+1,0,+1,0,0,+1,0],8:[0]*8,**{k:[0]*8 for k in range(12,19)}}
def dyn_at(s):
    r=region_of(s); st=stz(r); L=line_of(s); v=DYN[st][L-1]; h=HAIR[st][L-1]
    b0_=BOUNDS[L-1]; b1_=BOUNDS[L] if L<8 else SLEN; x=np.clip((soff(s)-b0_)/(b1_-b0_),0,1)
    if h<0: v=v-0.08*x
    if h>0 and L<8: v=v+(DYN[st][L]-v)*x
    return v
gx=np.arange(0,END_B+10,0.25); gd=uniform_filter1d(np.array([dyn_at(min(max(b-LEAD,2.0),TOT-0.01)) for b in gx]),size=7,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tracks={}; SCORE={}
STRG={'vn1','vn2','va','vc','cb'}
def addn(name,gs,ge,m,vel,score=True):
    if name in STRG: vel=vel*0.78                      # reflective: gentler bowing (softer sample layers)
    tracks.setdefault(name,[]).append((T(gs),T(ge)+0.02,int(m),int(np.clip(vel,10,120))))
    if score: SCORE.setdefault(name,[]).append((gs-LEAD,ge-LEAD,int(m)))
def where(s): a,b,k,r=sect(s); return stz(r),k
def notes(v):
    for s,d,m in V[v]:
        ge=G(s+d) if s+d<TOT-1e-6 else END_B
        yield s,G(s),ge,m
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
def P(name,v,tr=0,a=1.0,when=lambda st,L: True,lo=None,hi=None):
    for s0,gs,ge,m in notes(v):
        st=stz(region_of(s0)); L=line_of(s0); mm=m+tr
        if lo is not None and mm<lo: mm+=12
        if hi is not None and mm>hi: mm-=12
        if when(st,L): addn(name,gs,ge,mm,(30+80*D(gs))*a)
# ---------------- melody plan ----------------
V8=lambda x: dict(zip(range(1,9),x))
LEADS={0:{5:'tp1',6:'tp1',7:'vn1',8:'vn1'},1:V8(['vn1']*8),2:V8(['hn1']*4+['vn1']*4),3:V8(['vn1']*8),4:V8(['vn1','vn1','tp1','tp1']+['vn1']*4),5:V8(['ob1','ob1','fl1','fl1','cl1','cl1','vn1','vn1']),6:V8(['hn1']*4+['vn1']*4),7:V8(['vc']*4+['vn1']*4),8:V8(['vn1']*8),12:{7:'ob1',8:'ob1'},13:{7:'fl1',8:'fl1'},14:{7:'tp1',8:'tp1'},15:{7:'hn1',8:'hn1'},16:{7:'cl1',8:'cl1'},17:{7:'ob1',8:'ob1'},18:{7:'tp1',8:'tp1'}}
def lead(st,L): return LEADS[st].get(L)
FULL=lambda st: st in(1,2,3,4,6,8)
HORNV=lambda st,L: False
HI8=lambda st,L: (st in(1,4,6,8) and L>=5) or (st==8)
TUT=lambda st,L: FULL(st) or L>=5 or st==0 or st>=12
CHO=lambda st,L: FULL(st) or st in(0,5,12,13,14,15,16,17,18) or L>=5
HPAD=lambda st,L: (FULL(st) and not HORNV(st,L)) or (st==0) or st in(17,18) or (st in(4,7) and L>=7)
ACC=0.9
P('vn1','S',a=0.88,when=lambda st,L: lead(st,L)=='vn1' and not HI8(st,L))
P('vn1','S',12,a=0.5,when=lambda st,L: HI8(st,L)); P('vn1','S',a=0.6,when=lambda st,L: HI8(st,L))
P('vn1','S',a=0.42,when=lambda st,L: lead(st,L)!='vn1' and not HI8(st,L) and not HORNV(st,L))
P('vn1','A',12,a=0.3,when=lambda st,L: HORNV(st,L),hi=86)        # high soft halo above the horn tune
P('vn2','S',a=0.66,when=lambda st,L: HI8(st,L)); P('vn2','A',a=0.6*ACC,when=lambda st,L: not HI8(st,L))
P('va','A',a=0.56*ACC,when=lambda st,L: HI8(st,L)); P('va','T',a=0.62*ACC,when=lambda st,L: not HI8(st,L))
P('vc','S',-12,a=0.9,when=lambda st,L: lead(st,L)=='vc')
P('vc','T',a=0.66,when=lambda st,L: st==8 and L>=5)
P('vc','B',a=0.68,when=lambda st,L: lead(st,L)!='vc' and not (st==8 and L>=5))
P('cb','B',-12,a=0.64,lo=28,when=lambda st,L: st!=5)
P('cb','B',-12,a=0.45,lo=28,when=lambda st,L: st==5)
for nm in ('ob1','fl1','cl1'): P(nm,'S',a=0.92,when=lambda st,L,nm=nm: lead(st,L)==nm)
P('fl1','S',12,a=0.36,when=lambda st,L: lead(st,L)!='fl1' and FULL(st) and L>=5,hi=96)
P('picc','S',24,a=0.2,when=lambda st,L: (FULL(st) and L>=5) or st>=12,hi=103)
P('fl2','A',12,a=0.26,when=lambda st,L: FULL(st) and L>=5,hi=93)
P('ob2','A',a=0.46*ACC,when=lambda st,L: CHO(st,L) and lead(st,L)!='ob1')
P('cl1','A',a=0.44*ACC,when=lambda st,L: CHO(st,L) and lead(st,L)!='cl1')
P('cl2','T',a=0.44*ACC,when=lambda st,L: CHO(st,L))
P('bn1','T',a=0.48*ACC,when=lambda st,L: CHO(st,L))
P('bn2','B',a=0.48*ACC,when=lambda st,L: CHO(st,L))
P('cbn','B',-12,a=0.4,when=lambda st,L: TUT(st,L),lo=28)
P('hn1','S',a=0.95,when=lambda st,L: lead(st,L)=='hn1')
P('hn1','A',a=0.46*ACC,when=lambda st,L: lead(st,L)!='hn1' and HPAD(st,L))
P('hn2','A',a=0.46*ACC,when=lambda st,L: HPAD(st,L) or HORNV(st,L))
P('hn3','T',a=0.62,when=lambda st,L: True)                       # French horn carries the tenor throughout
P('hn4','B',a=0.44*ACC,when=lambda st,L: HPAD(st,L) or HORNV(st,L))
P('tp1','S',a=0.7,when=lambda st,L: lead(st,L)=='tp1')
P('tp1','S',a=0.5,when=lambda st,L: lead(st,L)!='tp1' and ((FULL(st) and L>=5) or st==8 or st>=12 or (st in(5,7) and L>=7)))
P('tp2','A',a=0.4,when=lambda st,L: FULL(st) or L>=5 or st==0 or st>=12)
P('tb1','T',a=0.44,when=lambda st,L: TUT(st,L))
P('tb2','B',a=0.42,when=lambda st,L: TUT(st,L))
P('tu','B',-12,a=0.42,when=lambda st,L: TUT(st,L) and L>=5,lo=28)
# ---------------- ornaments in the empty spaces (F-major scale, chord tones) ----------------
SCALE={0,2,4,5,7,9,10}
def sc_below(m,n):
    out=[]; x=m-1
    while len(out)<n:
        if x%12 in SCALE: out.append(x)
        x-=1
    return out[::-1]
def scale_dn(top,n):
    out=[]; x=top
    while len(out)<n:
        if x%12 in SCALE: out.append(x)
        x-=1
    return out
ORN={0:'cl1',1:'fl1',2:'cl1',3:'fl1',4:'fl2',5:'cl1',6:'fl1',7:'fl2',8:'fl1',**{k:'fl1' for k in range(12,19)}}
HELD2=set()
def r_off(x): r=region_of(x); return round(x-RG[r][0],3) if r[0]=='v' else -1
SN=V['S']
for i in range(len(SN)-1):
    s0,d0,m0=SN[i]; s1,d1,m1=SN[i+1]; st=stz(region_of(s0)); dv=D(G(s0))
    nm=ORN[st]
    if lead(st,line_of(s0))==nm or lead(st,line_of(s1))==nm: nm='fl2' if nm!='fl2' else 'cl2'
    gap=s1-(s0+d0)
    if d0>=3-1e-6 or r_off(s0+d0) in(40,50) or r_off(s0) in(38,48): continue   # fanfare / trill spots   # trill spots; no falling run before a stanza
    if gap>=1-1e-6:                                     # melody rest: two 8ths climbing into the next melody note
        x=s0+d0
        for j,mm in enumerate(sc_below(m1,2)): addn(nm,G(x+0.5*j),G(x+0.5*j)+0.47,mm,26+46*dv)
    elif d0>=3-1e-6 or (d0>=2-1e-6 and r_off(s0) in HELD2):   # long note: a quiet answering line in 8ths
        c=voices_at(s0+1); tops=[m for m in range(m0+1,m0+13) if m%12 in {c[v]%12 for v in c}]
        if not tops: continue
        for j,mm in enumerate(scale_dn(tops[-1],4 if d0>=3-1e-6 else 2)): addn(nm,G(s0+1+0.5*j),G(s0+1+0.5*j)+0.47,mm,(26+46*dv)*(1 if j==0 else 0.9))
# piccolo trills at the yellow marks: rest of bar 4 (both passes, into the pickup) and the held "5 . ." of bar 9 (on sol)
PG={1:1.0,2:1.0,3:1.05,4:1.05,5:0.8,6:1.05,7:0.85,8:1.15}
for r,a0,b0 in REG:
    if r[0]!='v': continue
    st=stz(r)
    for off,ln,mode in ():
        x=a0+off
        top=(72 if mode=='sol' else voices_at(x+ln)['S'])+24
        while top>96: top-=12
        up=top+(2 if (top+2)%12 in SCALE else 1)
        n=int(ln*8)
        for j in range(n):
            m=top if j%2==0 else up
            addn('picc',G(x+0.125*j),G(x+0.125*j)+0.12,m,(34+40*j/n)*PG[st])
        addn('picc',G(x+ln),G(x+ln)+0.9,top,62*PG[st])
# pizzicato pulse in stanza 2 lines 1-2 (gentle movement)
a2=RG['v5'][0]
for xi in range(16):
    x=a2+0.5+xi; c=voices_at(x); dv=D(G(x))
    for v in ('A','T'):
        if v in c: addn('pz',G(x),G(x)+0.5,c[v],30+36*dv)
# harp: rolled chord at every line start in stanzas 1, 3 and the intro, and the last stanza's last line
for r,a0,b0 in REG:
    st=stz(r)
    for x in [a0+bb for bb in BOUNDS if a0+bb<b0-1] if r[0]=='v' else [a0]:
        L=line_of(x)
        if not (st in(0,1,2,5,7) or (st==8 and L==8)): continue
        c=voices_at(x) or voices_at(x+1); ch=sorted({c[v] for v in c}); dv=D(G(x))
        for j,m in enumerate(ch): addn('hp',G(x)+j*0.12,G(x)+3.5,m,32+38*dv)
# celesta: broken-chord quarters (stanzas 1 and 3, lines 1-4; stanza 6 lines 1-2) and the tune an octave up in stanza 2 lines 3-4
for xi in range(int(RG['v1'][0]),int(TOT)):
    x=float(xi)+0.5; c=voices_at(x); st=stz(region_of(x)); L=line_of(x)
    if len(c)<3: continue
    if (st in(1,2,3) and L<=2) or (st in(5,7) and L<=4):
        up=sorted({c[v]+12 for v in ('A','T','S') if v in c and c[v]+12<=91}); addn('cel',G(x),G(x)+0.9,up[xi%len(up)],24+32*D(G(x)))
for s0,d0,m0 in V['S']:
    st=stz(region_of(s0)); L=line_of(s0)
    if st==5 and L in(3,4): addn('cel',G(s0),G(s0)+min(d0,1.5),m0+12,28+30*D(G(s0)))
    if (FULL(st) and L>=5) and r_off(s0)>=0 and abs((r_off(s0)-0.5)%2)<1e-6 and s0<TOT-3: addn('glk',G(s0),G(s0)+1.0,m0+12,30+28*D(G(s0)))
# bells: the first downbeat of every stanza (soft), the climaxes and the final chord
BELLX=[]
for r,a0,b0 in REG:
    st=stz(r)
    if r[0]=='v' and st<=2: BELLX.append((a0+0.5,0.7))       # no bells once the drums are in
    if r[0]=='v' and FULL(st): BELLX.append((a0+26.5,1.0)) if st<=2 else None
for x,g in BELLX:
    c=voices_at(x); addn('bel',G(x)-0.057/q,G(x)+3,c['S'],(50*D(G(x))+18)*g)
for m_ in (51,63): addn('bel',FIN-0.057/q,END_B,m_,70)
# piano: gentle pop 8ths in stanza 4 lines 5-6 and stanza 5 lines 5-6
for i8 in range(int(TOT*2)):
    x=i8*0.5
    if x<RG['v1'][0] or x>=TOT-3: continue
    st=stz(region_of(x)); L=line_of(x)
    if not (FULL(st) and L>=5): continue
    c=voices_at(x); dv=D(G(x))
    if len(c)<4: continue
    if abs((x-0.5)-round(x-0.5))<1e-6:
        for m in sorted({c['S'],c['A'],c['T']}): addn('pno',G(x),G(x)+0.9,m,28+36*dv)
        if r_off(x)>=0 and ((r_off(x)-0.5)%2)<1e-6: addn('pno',G(x),G(x)+1.9,c['B']-12 if c['B']-12>=28 else c['B'],32+36*dv)
    else: addn('pno',G(x),G(x)+0.45,c['A'],20+26*dv)
# ---------------- timpani: soft roll before the intro, then a few single strokes (no cymbals) ----------------
def tpitch(m):
    m=m%12+36
    while m<41: m+=12
    return m
TIMP=[]; PERC=[]; ROLLS=[]; SWELL=[]
ROLLS.append((0.5,6.5,46,0.02,0.34))                                    # soft roll (Bb) ...
TIMP.append((G(6.5),46,0.42)); SWELL.append((G(6.5),0.26)); PERC.append((G(6.5),'cym',0.2))   # ... peaking on the intro's first downbeat
RED_UP=[26.5]                   # no marks given: one peak on the high "1" of bar 10 (stanzas 1-2 only; drums take over from 3)
BLUE=[]   # blue: six 8ths over "2 ." of bar 5 (second time only) and the rest of bar 6
RED_DN=[]
SG={1:0.95,2:1.0,3:1.05,4:1.05,5:0.8,6:1.05,7:0.85,8:1.15}
# brass fanfare figures (offset, length, trumpet 1, trumpet 2, horns, low brass on/off) -- this song only
SEQ=[(0,.5),(.5,.5),(1,.5),(1.5,.5),(2,.25),(2.25,.25)]          # 1/8 1/8 1/8 1/8 1/16 1/16 (Samuel)
FAN_BLUE=[(o,d,72,60,(60,72),1) for o,d in SEQ]                     # everything on sol (C)
FAN_FILL=[(0,.25,72,60,(60,72),0),(.25,.25,72,60,(60,72),0),(.5,.5,72,60,(60,72),1)]
FAN_FILL_F=FAN_FILL
FAN_TET=[(0,.5,72,60,(60,72),1),(.5,.5,72,60,(60,72),1)]
def fanfare(x0,pat,g):
    for o,d,t1,t2,hns,low in pat:
        x=x0+o; e=G(x)+d*0.8; v=(98 if d>=.5 else 90)*g
        addn('tpf',G(x),e,t1,v+8); addn('tpf',G(x),e,t2,v)
        for h in hns: addn('hnf',G(x),e,h,v)
        if low: addn('tbf',G(x),e,48,v); addn('tbf',G(x),e,36,v*0.9); addn('tuf',G(x),e,36,v*0.85)
def hit(x,g,cym=True):
    TIMP.append((G(x),tpitch(voices_at(x)['B']),0.44*g))
    if cym: PERC.append((G(x),'cym',0.26*g))
for r,a0,b0 in REG:
    if r=='intro':
        for o in RED_UP: hit(a0+o-16,0.9)
        continue
    if r[0]=='i': continue                 # no timpani peaks in the interludes
    st=stz(r); g=SG[st]
    if st>=3: continue                     # no timpani where the drums play
    for o in RED_UP: hit(a0+o,g)
    for o in RED_DN: hit(a0+o,g*0.85,False)
# ================= DRUMS (stanza 3 on + interludes before 4-8): band kit in 4-beat groups (two 2/4 bars) =================
# Verse (part A) on the hi-hat family, refrain (part B) on the ride.  Fills by stanza character; Samuel's fill into every refrain.
hits=[]
def H(B,p,v): hits.append((B,p,int(np.clip(v,1,127))))
def KK(B,v): H(B,'K',min(118*v*0.88,100))
RLV={'R':1.0,'L':0.86}
def seq(B,v,items):                       # items: (offset, piece, hand/'K', accent, flam)
    for o,p,h,a,fl in items:
        if p=='K': KK(B+o,0.8*a*v/100); continue
        vv=v*a*RLV.get(h,1.0)
        if fl: H(B+o-0.045,p,vv*0.38)
        H(B+o,p,vv)
F={}
F['u2']=(2,lambda B,v: seq(B,v,[(-0.11,'S','L',.3,0),(-0.06,'S','L',.35,0),(0,'S','R',.85,0),(.5,'T1','L',.88,0),(1,'S','R',.8,0),(1.25,'T2','L',.92,0),(1.5,'T3','R',1.0,0)]))
F['small']=(1,lambda B,v: seq(B,v,[(0,'S','R',.75,0),(.5,'T3','L',.85,0)]))
# soft stanzas
F['tomphrase']=(2,lambda B,v: seq(B,v*0.8,[(0,'T2','R',.9,0),(.75,'T3','L',.8,0),(1.5,'T3','R',.7,0)]))
F['ghost']=(2,lambda B,v: (seq(B,v,[(j*0.25,'S','R' if j%2==0 else 'L',0.18+0.05*j,0) for j in range(6)]+[(1.5,'S','R',.8,1)]),H(B+1.0,'HO',40*v/100)))
F['tom8']=(2,lambda B,v: seq(B,v*0.8,[(0,'T1','R',.85,0),(.5,'T3','L',.8,0),(1,'T2','R',.85,0),(1.5,'T3','L',.95,0)]))
# groove stanzas
F['linear16']=(2,lambda B,v: seq(B,v,[(0,'S','R',1,0),(.25,'T1','L',.8,0),(.5,'K','K',1,0),(.75,'T2','R',.9,0),(1,'S','L',.85,0),(1.25,'K','K',.9,0),(1.5,'T3','R',1,0),(1.75,'S','L',.7,0)]))
F['dragsext']=(2,lambda B,v: seq(B,v,[(-0.08,'S','L',.3,0),(-0.04,'S','L',.32,0),(0,'S','R',.95,0),(.5,'S','L',.7,0)]+[(1+j/6,p,'R' if j%2==0 else 'L',.75+.04*j,0) for j,p in enumerate(('T1','T1','T2','T2','T3','T3'))]))
F['hotrip']=(2,lambda B,v: (H(B,'HO',70*v/100),KK(B+0.5,0.6*v/100),seq(B,v,[(1+j/3,p,'R' if j%2==0 else 'L',.8+.07*j,0) for j,p in enumerate(('S','T1','T2'))])))
F['build16']=(2,lambda B,v: seq(B,v,[(j*0.25,'S','R' if j%2==0 else 'L',0.32+0.09*j,1 if j==7 else 0) for j in range(8)]))
# climax
F['tom16flam']=(2,lambda B,v: seq(B,v,[(j*0.25,p,'R' if j%2==0 else 'L',1.0 if j%4==0 else 0.75,1 if j%4==0 else 0) for j,p in enumerate(('T1','T1','T1','T1','T2','T2','T3','T3'))]))
F['ruff_trip']=(2,lambda B,v: seq(B,v,[(j*0.125,'S','R' if j%2==0 else 'L',0.35+0.08*j,0) for j in range(4)]+[(.5,'S','R',1,0)]+[(1+j/3,p,'R' if j%2==0 else 'L',.9+.05*j,0) for j,p in enumerate(('T2','T3','T3'))]))
F['triplin']=(2,lambda B,v: seq(B,v,[(j/3,p,h,.85+0.03*j,0) for j,(p,h) in enumerate((('S','R'),('T1','L'),('K','K'),('T2','R'),('T3','L'),('K','K')))]))
F['tour']=(2,lambda B,v: seq(B,v,[(0,'S','R',1,1),(.25,'K','K',.9,0),(.5,'T1','L',.95,1),(.75,'K','K',.9,0),(1,'T2','R',1,1),(1.25,'K','K',.9,0),(1.5,'T3','L',1,1),(1.75,'S','R',.8,0)]))
F['ridemallet']=(2,lambda B,v: ([H(B+j*0.125,'R',(18+70*(j/15)**1.5)*v/100) for j in range(16)],H(B,'T3',30*v/100),H(B+1,'T3',38*v/100)))
SOFT={5,7}; CLIMAX={8}
def fills_for(st):
    if st in SOFT: return {1:'tomphrase',3:'u2',5:'ghost',7:'tom8'}
    if st in CLIMAX: return {1:'tom16flam',3:'u2',5:'ruff_trip'}
    return {1:'linear16',3:'u2',5:'dragsext',7:'hotrip'}
GRV={3:('H','H','H','H','R','R','R','R'),4:('H','H','HO','HO','R','R','R','R'),5:('XS','XS','H','H','Rs','Rs','Rs','Rs'),
     6:('H','H','HO','HO','R','R','R','R'),7:('H','H','H','H','Rs','Rs','R','R'),8:('HO','HO','HO','HO','R','R','R','R')}
KP=[((0,1),(2,.9)),((0,1),(2,.9),(2.5,.55)),((0,1),(1.5,.5),(2,.9)),((0,1),(2,.9),(3.5,.5))]
def groove(b0,stl,upto,seed,xs=False):
    gf=lambda x: D(b0+x)/0.8; rng=np.random.default_rng(seed); pi=seed%4
    n8=int(round(upto*2))
    if stl in('R','Rs'):
        for j in range(n8):
            x=j*0.5; av=[1.0,0.62,0.85,0.62][j%4]*rng.uniform(0.93,1.05)*(0.75 if stl=='Rs' else 1)
            H(b0+x,'RB' if (j==0 and stl=='R') else 'R',(84 if j==0 else 88*av)*gf(x))
        for x in (1,3):
            if x<upto: H(b0+x,'HP',38*gf(x))
    else:
        for j in range(n8):
            x=j*0.5; av=[1.0,0.6,0.82,0.6][j%4]*rng.uniform(0.92,1.06)
            if stl=='XS': H(b0+x,'H',(44 if j%2==0 else 24)*gf(x)*rng.uniform(0.92,1.06))
            elif stl=='HO' and j%4==3: H(b0+x,'HO',50*gf(x))
            else: H(b0+x,'H',(60 if stl=='HO' else 56)*av*gf(x))
    kv={'XS':0.72,'H':0.86,'HO':0.9,'R':0.95,'Rs':0.8}[stl]
    for x,k_ in (((0,1.0),(2,0.8)) if stl in('XS','Rs') else KP[pi]):
        if x<upto: KK(b0+x,kv*k_*gf(x)*rng.uniform(0.95,1.03))
    for x in (1,3):
        if x<upto:
            if stl=='XS' or xs: H(b0+x,'XS',(72 if stl=='XS' else 84)*gf(x)*rng.uniform(0.94,1.05))
            else:
                vv={'H':98,'HO':104,'R':106,'Rs':84}[stl]*gf(x)*rng.uniform(0.95,1.04); H(b0+x,'S',vv); H(b0+x-0.25,'S',18*gf(x))
                if stl!='Rs': H(b0+x,'RS',vv*0.9)          # rimshot layer on the backbeat (production crack)
CR=[0]
def crash(B,v,both=False):
    if both: H(B,'C1',v); H(B,'C2',v*0.92)
    else: H(B,'C1' if CR[0]%2==0 else 'C2',v); CR[0]+=1
for r,a0,b0 in REG:
    st=stz(r)
    if r[0]=='v' and st>=3:
        fl=fills_for(st)
        for j in range(8):
            g0=G(a0+0.5+4*j); stl=GRV[st][j]; vf={'XS':74,'H':92,'HO':98,'R':100,'Rs':80}[stl]*D(g0)/0.8
            if st==NV and j==7:                               # last two bars: groove + flam, then the final hit
                groove(g0,stl,2,100*st+j,xs=(j<4 and stl not in('R','Rs'))); H(FIN-0.045,'S',40); H(FIN,'S',100); crash(FIN,92,True); H(FIN,'RB',72); KK(FIN,0.95); continue
            f=fl.get(j); ln=F[f][0] if f else 0
            groove(g0,stl,4-ln,100*st+j,xs=(j<4 and stl not in('R','Rs')))
            if f: F[f][1](g0+4-ln,vf)
            if j==4: crash(g0,(80 if st in CLIMAX else 70)*D(g0)/0.8,both=st in CLIMAX)      # into the refrain
            if j==0 and st>=4: crash(g0,74*D(g0)/0.8,both=st in CLIMAX)
    elif r[0]=='i' and r!='intro':
        n=int(r[1:])
        if n==3:                                              # drums come in: mallet-like ride swell + soft floor tom, crash on stanza 3
            crash(G(b0+0.5),60); continue      # no ride swell into stanza 3 (Samuel)
        if n<4: continue
        nxt=n; f='tour' if nxt in CLIMAX else 'tom8' if nxt in SOFT else 'build16'
        for j in range(2):
            g0=G(a0+0.5+4*j); vf=100*D(g0)/0.8
            if j==1: groove(g0,'R',4-F[f][0],900+10*n+j); F[f][1](g0+4-F[f][0],vf)
            else: groove(g0,'R',4,900+10*n+j)
# kick never together with the floor tom
_t3=[B for B,p,v in hits if p in('T3','T4')]
hits=[h for h in hits if not (h[1]=='K' and any(abs(h[0]-b)<0.06 for b in _t3))]
_hr=np.random.default_rng(7)
hits=[(T(B)+float(np.clip(_hr.normal(0,0.0025),-0.005,0.005)),p,int(np.clip(v*_hr.uniform(0.94,1.06),1,127))) for B,p,v in hits]
SWELL.append((FIN,0.3))           # final chord: drums take the hit (no timpani with the drums)
# low strings swell under the roll (pp, C pedal)
addn('cb',G(2.5),G(6.5),34,30); addn('vc',G(3.5),G(6.5),46,26)
bn=[]
for s,d,m in V['B']:
    mb=m-12
    while mb>40: mb-=12
    gs=G(s); ge=G(s+d) if s+d<TOT-1e-6 else END_B
    if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
    else: bn.append((T(gs),T(ge),mb,0.25+0.75*D(gs)))
_vt={}
for r,a0,b0 in REG:
    if r[0]=='v': _vt[r[1:]]=[round(float(T(G(a0+bb))),2) for bb in BOUNDS]
json.dump({'v':_vt},open(PFX+'times.json','w'))
_sn={}
for r,a0,b0 in REG:
    if r[0]=='v': _sn[r[1:]]=[(s_-a0,round(float(T(G(s_))),3)) for s_,d_,m_ in V['S'] if a0-1e-6<=s_<b0-1e-6]
json.dump(_sn,open(PFX+'snotes.json','w'))
print({k:len(v) for k,v in SCORE.items()})
if os.environ.get('SCORE_ONLY'): sys.exit(0)
# ---- render
end_last=T(END_B)+2.2; n_tot=int((end_last+4)*SR)
marks=[(n,T(G(a))) for n,a,b in REG]
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
import piano_sal, vengine
ST={}
ST['bass']=sub_bass_round(sorted(bn),n_tot,bright=False)
_b=ST['bass']/(np.abs(ST['bass']).max()+1e-9); _b=np.tanh(1.2*_b)/np.tanh(1.2)          # gentle saturation: rounder, more push
ST['bass']=biquad(bp(_b.astype(np.float32),lo=28,hi=600,order=2),'peak',60,2.5,0.9)
import gc, functools
def _clr():
    for mod in (vengine,piano_sal):
        for v in list(vars(mod).values()):
            if hasattr(v,'cache_clear'): v.cache_clear()
    gc.collect()
def vrend(nm,smp,pan,g=1.0,**kw):
    _clr(); return _vr(nm,smp,pan,g,**kw)
def _vr(nm,smp,pan,g=1.0,**kw): return vengine.render(smp,[(a,b,p,v/127,(v/127)**1.3) for a,b,p,v in tracks.get(nm,[])],n_tot,pan=pan,**kw)*g
so=np.zeros((n_tot,2),np.float32); vv=np.zeros((n_tot,2),np.float32)
for nm,s1,s2,pan in (('vn1','svn1','vln',-0.45),('vn2','svn2','vln',0.4),('va','sva','vla',0.2),('vc','svc','vc',0.1)):
    so+=vrend(nm,s1,-pan*0.8,release=1.1,even=0.7,legato=True); vv+=vrend(nm,s2,pan,release=0.8,even=0.7,legato=True)
cbx=vrend('cb','cb',0.2,release=0.5,even=0.7,legato=True)
st_=so/rms(so)*0.9+vv/rms(vv)*0.32+cbx/(rms(cbx)+1e-9)*0.25
st_=bp(st_,lo=30,hi=16000); st_=biquad(st_,'peak',300,-2.0,0.8); st_=biquad(st_,'peak',3200,-2.5,0.8); st_=biquad(st_,'peak',1800,-1.0,1.0); ST['strings']=biquad(st_,'high',8000,1.0); ST['strings']*=0.04/rms(ST['strings'])
ww=lambda nm,smp,pan,g=1.0: vrend(nm,smp,pan,g,release=0.3,even=True,legato=True)
ST['woodwind']=ww('picc','fl',-0.2,0.7)+ww('fl1','fl',-0.15)+ww('fl2','fl',-0.1,0.8)+ww('ob1','ob',-0.05)+ww('ob2','ob',0.0,0.8)+ww('cl1','cl',0.1)+ww('cl2','cl',0.15,0.8)+ww('bn1','bsn',0.15)+ww('bn2','bsn',0.2,0.9)+ww('cbn','bsn',0.2,0.6)
ST['horn']=sum(vrend(n,'hn',p,release=0.35,even=True,legato=True) for n,p in (('hn1',-0.35),('hn2',-0.3),('hn3',-0.25),('hn4',-0.2)))
ST['trumpet']=vrend('tp1','tp',0.12,release=0.35,even=True,legato=True)+vrend('tp2','tp',0.16,0.8,release=0.35,even=True,legato=True)
ST['fanfare']=vrend('tpf','tp',0.1,release=0.35,even=True)+vrend('hnf','hn',-0.3,release=0.4,even=True)+vrend('tbf','tb',0.25,release=0.35,even=True)+vrend('tuf','tu',0.3,release=0.35,even=True)
ST['trombone']=vrend('tb1','tb',0.25,release=0.3,even=True,legato=True)+vrend('tb2','tb',0.3,release=0.3,even=True,legato=True)+vrend('tu','tu',0.3,release=0.3,even=True,legato=True)
ST['harp']=vrend('hp','harp',-0.2,release=1.5)
ST['pizz']=vrend('pz','pizz',0.15,release=0.4)
ST['piano']=piano_sal.render(tracks.get('pno',[]),n_tot); ST['piano']=biquad(biquad(ST['piano'],'peak',220,-2.5,0.8),'high',7000,2.5)
print('orchestra',flush=True)
for nm,prog,key in (('glk',9,'glock'),('bel',14,'bells'),('cel',8,'celesta')):
    o=render_stem(PFX+nm+'.wav',[dict(prog=prog,pan=0.15,notes=tracks.get(nm,[]))],n_tot); os.remove(PFX+nm+'.wav'); ST[key]=o if o is not None else np.zeros((n_tot,2),np.float32)
pb=np.zeros((n_tot,2),np.float32)
for i,(b,m,g) in enumerate(TIMP): add(pb,timp_sample(m,'v4' if g>=0.45 else 'v3',1+i%2),T(b)-0.004,g*(0.6+0.5*D(b)))
def timp_roll(m,dur):
    d=min(TBASE,key=lambda k: abs(TBASE[k]-m)); x,sr=sf.read(f'vsco/Percussion/Timpani/Rolls/Timpani{d}_Roll_v3_rr1_Sum.wav',always_2d=True,dtype='float32')
    x=x[int(1.5*sr):int((1.5+dur+1.0)*sr)]; ratio=2**((TBASE[d]-m)/12)*SR/sr
    x=resample(x,int(len(x)*ratio),axis=0).astype(np.float32); return x/(np.abs(x).max()+1e-9)
for b0,b1,m,g0,g1 in ROLLS:
    t0,t1=T(G(b0)),T(G(b1)); x=timp_roll(m,t1-t0); n=int((t1-t0)*SR); x=x[:n+int(0.6*SR)].copy()
    env=np.concatenate([g0+(g1-g0)*np.linspace(0,1,n)**1.6,g1*np.linspace(1,0,len(x)-n)**2])[:len(x)]
    k=int(0.15*SR); env[:k]*=np.linspace(0,1,k); add(pb,x*env[:,None],t0)
ST['timp']=bp(pb,lo=35)
def ld(f):
    x,sr=sf.read('vsco/Percussion/'+f,always_2d=True,dtype='float32')
    if sr!=SR: x=resample(x,int(len(x)*SR/sr),axis=0).astype(np.float32)
    return np.repeat(x,2,1) if x.shape[1]==1 else x
BD=ld('BDrumNewhit_v3_rr1_Sum.wav'); CY=bp(ld('cymbal-crash1_mf_rr1.wav'),hi=9000)
pp=np.zeros((n_tot,2),np.float32)
for b,kind,g in PERC: x=BD if kind=='bd' else CY; add(pp,x*(g/(np.abs(x).max()+1e-9)),T(b)-0.004)
SW=bp(ld('susCymb1-cresc-Short_v1.wav'),hi=10000); SW=SW[:int(4.5*SR)].copy(); SW[int(3.0*SR):]*=np.linspace(1,0,len(SW)-int(3.0*SR))[:,None]**2; SW/=np.abs(SW).max()
for b,g in SWELL: add(pp,SW*g,T(b)-1.5)
ST['perc']=pp
import drumkit, smdkit, drumbus
from scipy.signal import butter as _bt, sosfilt as _sf
from scipy.ndimage import maximum_filter1d
total=n_tot/SR; CYS=('C1','C2','R','RB')
SN=('S','SE')
def _fit(x): o=np.zeros((n_tot,2),np.float32); o[:min(len(x),n_tot)]=x[:n_tot]; return o
import vdkit
avl=_fit(drumkit.render_drums([h for h in hits if h[1] not in CYS+SN+('K','RS','XS')],total))
_vd_s,_=vdkit.render([h for h in hits if h[1] in('S','SE')],total); _vd_x,_=vdkit.render([h for h in hits if h[1]=='XS'],total); _,_vd_k=vdkit.render([h for h in hits if h[1]=='K'],total)
old=_fit(drumkit.render_drums([h for h in hits if h[1] in CYS],total))
cr=_fit(smdkit.render([h for h in hits if h[1] in('C1','C2')],total))*0.45
rd=_fit(smdkit.render([h for h in hits if h[1] in('R','RB')],total))
cy=cr+rd
cy=_sf(_bt(2,280,'hp',fs=SR,output='sos'),cy,axis=0); cy=biquad(cy,'high',7500,-3.0); cy=biquad(cy,'peak',3500,-1.5,1.0)
cy*=np.sqrt(np.mean(old**2)/(np.mean(cy**2)+1e-12))*0.8
_rr=lambda x: np.sqrt(np.mean(x**2))+1e-12
_s=_fit(_vd_s); _s=biquad(_s,'peak',200,1.5,1.0); _s=biquad(_s,'high',9000,1.0); _s*=_rr(_fit(drumkit.render_drums([h for h in hits if h[1] in('S','SE')],total)))*10**(6/20)/_rr(_s)   # full snare +6 dB
_x=_fit(_vd_x); _x*=_rr(_fit(drumkit.render_drums([h for h in hits if h[1]=='XS'],total)))*10**(1.5/20)/_rr(_x)
snr=_s+_x       # natural close-mic snare and cross-stick, levelled separately, no plate
kk=_fit(_vd_k)
_ref_k=np.sqrt(np.mean(_fit(drumkit.render_drums([h for h in hits if h[1]=='K'],total))**2)); kk*=_ref_k*10**(2/20)/(np.sqrt(np.mean(kk**2))+1e-12)
dk=avl+kk+snr.astype(np.float32)+cy.astype(np.float32)
ref=sf.read('ref_kau_drums.wav',dtype='float32')[0] if os.path.exists('ref_kau_drums.wav') else dk   # no reference here -> flat EQ
dk,_eq=drumbus.process(dk,ref,wet=0.14,side=1.1,ratio=3.0,par=0.5,limit=6.0); ST['drums']=_fit(dk)
# tagading from stanza 4: Samuel's recording exactly as recorded, stretched as one stream and pinned beat-for-beat to the
# same tempo map as the drums (tagading3); soft at 4, full at 8, tremolo ending
import tagading3
TGL={4:0.55,5:0.6,6:0.82,7:0.72,8:1.0}; tg_groups=[]
for r,a0,b0 in REG:
    st=stz(r); n_=int(r[1:]) if (r[0] in 'vi' and r!='intro') else 0
    if r[0]=='v' and st>=4:
        for j in range(8 if st<NV else 7): tg_groups.append((a0+0.5+4*j, TGL[st]))
    elif r[0]=='i' and r!='intro' and n_>=5:
        for j in range(2): tg_groups.append((a0+0.5+4*j, TGL[n_]))
tg_groups.sort()
for (g0,_),(g1,_) in zip(tg_groups,tg_groups[1:]): assert abs(g1-g0-4)<1e-6, ('tagading groups not contiguous',g0,g1)
_a8=RG[f'v{NV}'][0]; TB0=tg_groups[0][0]; NBT=4*len(tg_groups)
_gt=[(T(G(g)),T(G(g+4)),lv) for g,lv in tg_groups]
def _tlev(t):
    for a,b,lv in _gt:
        if a<=t<b: return lv
    return _gt[-1][2]
ST['tagading']=_fit(tagading3.render(lambda j: T(G(TB0+j)),NBT,total,level=_tlev,src_start=1,   # low drum on the kick beats, high drum on the snare beats
    tremolo=(lambda B: T(G(B)),_a8+28.5,TOT-3,1.0),final=(lambda B: T(G(B)),TOT-3,1.1),tag=PFX+'tg'))
kick=_fit(drumkit.render_drums([h for h in hits if h[1]=='K'],total)).mean(1)
env=uniform_filter1d(maximum_filter1d(np.abs(kick),int(0.02*SR)),int(0.03*SR)); env/=env.max()+1e-9
ST['bass']=ST['bass']*(1-0.15*np.clip(env*1.6,0,1)).astype(np.float32)[:,None]       # light duck only (keeps the bass punchy)
print('drums',flush=True)
for k,x in ST.items(): sf.write(PFX+k+'.wav',x.astype(np.float32),SR,subtype='FLOAT')
if os.environ.get('STEMS_ONLY'): sys.exit(0)
# ---- mix: loudness relative to the piano, church reverb, sub bass -0.5 dB vs the rest (RMS), gentle master
TGT={'strings':0,'horn':-3.0,'woodwind':-4.0,'trumpet':-4.5,'trombone':-5.5,'fanfare':0.5,'glock':-13.0,'bells':-9.0,'timp':-3.0,'celesta':-10.0,'harp':-9.0,'piano':-8.0,'perc':-8.0,'drums':-1.5,'tagading':-1.0,'pizz':-9.0}
WETS={'harp':0.5,'perc':0.5,'pizz':0.5,'celesta':0.55,'choir':0.6,'glock':0.5,'bells':0.55,'timp':0.45,'strings':0.72,'organ':0.5,'gorg':0.5,'pedal':0.4,'piano':0.3,'horn':0.5,'woodwind':0.45,'trumpet':0.5,'trombone':0.5,'drums':0.15,'tagading':0.2,'fanfare':0.5,'bass':0.08}
CATH={'organ','gorg','pedal'}                       # cathedral acoustic for the organ (long, St. Peter's-like tail)
_rng=np.random.default_rng(3); _n=int(5.0*SR); _t=np.arange(_n)/SR
IRC=(_rng.standard_normal((_n,2))*np.exp(-6.9*_t/4.6)[:,None]).astype(np.float32); IRC=bp(IRC,lo=120,hi=6000); IRC[:int(0.03*SR)]*=np.linspace(0,1,int(0.03*SR))[:,None]; IRC/=np.sqrt((IRC**2).sum()/2)
from scipy.signal import fftconvolve
def cath(x): return np.stack([fftconvolve(x[:,c],IRC[:,c])[:len(x)] for c in range(2)],1).astype(np.float32)
Lp=loud(ST['strings']); out=np.zeros((n_tot,2),np.float32); rest=np.zeros((n_tot,2),np.float32)
for k,t in TGT.items():
    x=ST[k]; L=loud(x)
    if L<-69: continue
    x=x*10**((Lp+t-L)/20)
    if k=='tagading': TGX=0.85*x; rest+=x; continue          # dry, added after the master EQ (sound exactly as recorded)
    y=0.85*x+WETS[k]*wet(x)+(0.28*cath(x) if k in CATH else 0); out+=y; rest+=x
bb=ST['bass']; act=np.abs(rest).max(1)>1e-3
bb=bb*(rms(rest[act])*10**(float(os.environ.get('BASS_REL','2.5'))/20)/rms(bb[act])); out+=0.85*bb+0.08*wet(bb)
out=biquad(out,'low',90,1.5); out=biquad(out,'peak',250,-3,0.8); out=biquad(out,'peak',3000,2.5,0.8); out=biquad(out,'high',6000,3.0)   # clear, not muffled
out+=TGX
e=np.maximum(uniform_filter1d((out**2).mean(1),int(1.5*SR)),1e-12); refl=np.percentile(e[e>1e-9],70)
out*=uniform_filter1d(np.clip((e/refl)**(-0.05),0.88,1.2),int(2*SR)).astype(np.float32)[:,None]
t=np.arange(n_tot)/SR; f0,f1=T(FIN),T(END_B); w=t>=f0
gf=np.ones(n_tot,np.float32); gf[w]=10**(-20*np.clip((t[w]-f0)/(f1-f0+0.6),0,1)**1.3/20); out*=gf[:,None]
out=out[:int(end_last*SR)]; fo=int(2.5*SR); out[-fo:]*=(np.linspace(1,0,fo)**2)[:,None]
out*=10**((-20.0-loud(out))/20); sf.write(PFX+'full.wav',out,SR,subtype='FLOAT'); export_mp3(out,sys.argv[1] if len(sys.argv)>1 else PFX+'out.mp3')
