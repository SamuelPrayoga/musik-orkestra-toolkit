# BE 66 / BL 52 "Debata Baen Donganmi" v2 -- F major (from As, -3), 3/4, quarter = 78, 3 stanzas, newest Disney orchestra. Intro = bars 17-24, interludes = bars 21-24.
# Majestic Christmas orchestra with Disney-style colour (sleigh bells removed by Samuel): celesta/glockenspiel sparkle, tubular bells at climaxes,
# choir "aah", harp glissandi into each stanza and the second half, flute/piccolo runs and trills, French-horn tune,
# oboe/clarinet solos, a playful pizzicato stanza, timpani roll + cymbal into the climaxes.  Strong round bass.
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_db import build
NV=3; PFX='dn_'; BPM=78; q=60/BPM; LEAD=0.1
V,REG,SEC,TOT=build(NV); RG={n:(a,b) for n,a,b in REG}
TR=-3                                              # As -> F (lower key requested by Samuel)
V={k:[(s_,d_,m+TR) for s_,d_,m in v] for k,v in V.items()}
def G(s): return LEAD+s
FIN=G(TOT-3); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
def stretch(b0,b1,amt): global fac; fac+=amt*((grid>=G(b0))&(grid<G(b1)))
stretch(RG['intro'][1]-1,RG['intro'][1],0.12)
for n in range(2,NV+1): stretch(RG[f'i{n}'][1]-1,RG[f'i{n}'][1],0.12)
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
BOUNDS=[0,12,24,36,48,54,60,66]; SLEN=72
def DBF(so): return so>=0 and abs(so%3)<1e-6   # 3/4 downbeats
def soff(s):
    r=region_of(s); o=s-RG[r][0]
    return o+48 if r=='intro' else o+60 if r[0]=='i' else o
def bib(x): return x%4
P_,MP,MF,F_,FF=.40,.48,.56,.66,.76
DYN={0:[MP]*8,1:[MP,MP,MF,MF,MF,MF,MP,MP],2:[MF,MF,F_,MF,F_,F_,MF,MF],3:[MF,F_,F_,F_,FF,FF,F_,F_],12:[MP]*8,13:[MF]*8}
HAIR={0:[0]*6+[+1,0],1:[0,+1,0,0,+1,0,0,-1],2:[0,+1,0,+1,0,0,0,-1],3:[+1,0,0,+1,0,0,0,0],12:[0]*8,13:[0]*6+[+1,0]}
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
LEADS={0:{5:'cl1',6:'cl1',7:'vn1',8:'vn1'},1:V8(['ob1','ob1','vn1','vn1','hn1','hn1','vn1','vn1']),2:V8(['hn1','hn1','vn1','vn1','cl1','cl1','vn1','vn1']),3:V8(['vn1']*8),12:{7:'ob1',8:'vn1'},13:{7:'hn1',8:'vn1'}}
def lead(st,L): return LEADS[st].get(L)
FULL=lambda st: st in(1,2,3,6,7)
HORNV=lambda st,L: False
HI8=lambda st,L: (L>=5 and lead(st,L)=='vn1' and st not in(4,5)) or st==7
TUT=lambda st,L: FULL(st) or L>=5 or st==0 or st>=12
CHO=lambda st,L: FULL(st) or st in(0,5,12,13,14,15,16,17,18) or L>=5
HPAD=lambda st,L: (FULL(st) and not HORNV(st,L)) or (st==0) or st in(17,18) or (st in(4,7) and L>=7)
ACC=0.9
P('vn1','S',a=0.88,when=lambda st,L: lead(st,L)=='vn1' and not HI8(st,L))
P('vn1','S',12,a=0.5,when=lambda st,L: HI8(st,L)); P('vn1','S',a=0.6,when=lambda st,L: HI8(st,L))
P('vn1','S',a=0.42,when=lambda st,L: lead(st,L)!='vn1' and not HI8(st,L) and not HORNV(st,L))
P('vn1','A',12,a=0.3,when=lambda st,L: HORNV(st,L),hi=86)        # high soft halo above the horn tune
P('vn2','S',a=0.66,when=lambda st,L: HI8(st,L)); P('vn2','A',a=0.6*ACC,when=lambda st,L: not HI8(st,L) and st!=4)
P('va','A',a=0.56*ACC,when=lambda st,L: HI8(st,L)); P('va','T',a=0.62*ACC,when=lambda st,L: not HI8(st,L) and st!=4)
P('vc','S',-12,a=0.9,when=lambda st,L: lead(st,L)=='vc')
P('vc','T',a=0.66,when=lambda st,L: st==7 and L>=5)
P('vc','B',a=0.68,when=lambda st,L: lead(st,L)!='vc' and not (st==7 and L>=5))
P('cb','B',-12,a=0.82,lo=28,when=lambda st,L: True)
P('cb','B',-12,a=0.45,lo=28,when=lambda st,L: False)
for nm in ('ob1','fl1','cl1'): P(nm,'S',a=0.95,when=lambda st,L,nm=nm: lead(st,L)==nm)
P('ob1','S',a=0.42,when=lambda st,L: lead(st,L) not in('ob1','cl1') and (FULL(st) or st>=12))      # oboe colours the tune
P('cl1','S',-12,a=0.36,when=lambda st,L: lead(st,L) not in('ob1','cl1') and FULL(st) and L<=4)       # clarinet an octave below
P('fl1','S',12,a=0.36,when=lambda st,L: lead(st,L)!='fl1' and FULL(st) and L>=5,hi=96)
P('picc','S',24,a=0.2,when=lambda st,L: (FULL(st) and L>=5) or st>=12,hi=103)
P('fl2','A',12,a=0.26,when=lambda st,L: FULL(st) and L>=5,hi=93)
P('ob2','A',a=0.46*ACC,when=lambda st,L: CHO(st,L) and lead(st,L)!='ob1')
P('cl1','A',a=0.44*ACC,when=lambda st,L: CHO(st,L) and lead(st,L)!='cl1')
P('cl2','T',a=0.44*ACC,when=lambda st,L: CHO(st,L))
P('bn1','T',a=0.48*ACC,when=lambda st,L: CHO(st,L))
P('bn2','B',a=0.48*ACC,when=lambda st,L: CHO(st,L))
P('cbn','B',-12,a=0.52,when=lambda st,L: True,lo=28)
P('hn1','S',a=0.95,when=lambda st,L: lead(st,L)=='hn1')
P('hn1','A',a=0.46*ACC,when=lambda st,L: lead(st,L)!='hn1' and HPAD(st,L))
P('hn2','A',a=0.46*ACC,when=lambda st,L: HPAD(st,L) or HORNV(st,L))
P('hn3','T',a=0.62,when=lambda st,L: True)                       # French horn carries the tenor throughout
P('hn4','B',a=0.44*ACC,when=lambda st,L: HPAD(st,L) or HORNV(st,L))
P('tp1','S',a=0.7,when=lambda st,L: lead(st,L)=='tp1')
P('tp1','S',a=0.5,when=lambda st,L: lead(st,L)!='tp1' and ((FULL(st) and L>=5) or st==7 or st>=12))
P('tp2','A',a=0.4,when=lambda st,L: FULL(st) or L>=5 or st==0 or st>=12)
P('tb1','T',a=0.44,when=lambda st,L: TUT(st,L))
P('tb2','B',a=0.5,when=lambda st,L: TUT(st,L))
P('tu','B',-12,a=0.52,when=lambda st,L: TUT(st,L),lo=28)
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
    if d0>=3-1e-6: continue
    if gap>=1-1e-6:                                     # melody rest: two 8ths climbing into the next melody note
        x=s0+d0
        for j,mm in enumerate(sc_below(m1,2)): addn(nm,G(x+0.5*j),G(x+0.5*j)+0.47,mm,26+46*dv)
    elif d0>=3-1e-6 or (d0>=2-1e-6 and r_off(s0) in HELD2):   # long note: a quiet answering line in 8ths
        c=voices_at(s0+1); tops=[m for m in range(m0+1,m0+13) if m%12 in {c[v]%12 for v in c}]
        if not tops: continue
        for j,mm in enumerate(scale_dn(tops[-1],4 if d0>=3-1e-6 else 2)): addn(nm,G(s0+1+0.5*j),G(s0+1+0.5*j)+0.47,mm,(26+46*dv)*(1 if j==0 else 0.9))
# piccolo trills at the yellow marks: rest of bar 4 (both passes, into the pickup) and the held "5 . ." of bar 9 (on sol)
PG={1:0.95,2:0.95,3:1.05,4:0.8,5:0.7,6:1.05,7:1.15}
for r,a0,b0 in REG:
    if r[0]!='v': continue
    st=stz(r)
    for off,ln,mode in ():
        x=a0+off
        top=(67 if mode=='sol' else voices_at(x+ln)['S'])+24
        while top>96: top-=12
        up=top+(2 if (top+2)%12 in SCALE else 1)
        n=int(ln*8)
        for j in range(n):
            m=top if j%2==0 else up
            addn('picc',G(x+0.125*j),G(x+0.125*j)+0.12,m,(34+40*j/n)*PG[st])
        addn('picc',G(x+ln),G(x+ln)+0.9,top,62*PG[st])
# pizzicato pulse in stanza 2 lines 1-2 (gentle movement)
a2=RG['v1'][0]
for xi in []:            # (no pizzicato stanza in 3 stanzas)
    x=a2+xi; c=voices_at(x); dv=D(G(x))
    for v in ('A','T'):
        if v in c: addn('pz',G(x),G(x)+0.5,c[v],30+36*dv)
# harp: rolled chord at every line start in stanzas 1, 3 and the intro, and the last stanza's last line
for r,a0,b0 in REG:
    st=stz(r)
    for x in [a0+bb for bb in BOUNDS if a0+bb<b0-1] if r[0]=='v' else [a0]:
        L=line_of(x)
        if not (st in(0,1,2,3,4,6,7) or (st==8 and L==8)): continue
        c=voices_at(x) or voices_at(x+1); ch=sorted({c[v] for v in c}); dv=D(G(x))
        for j,m in enumerate(ch): addn('hp',G(x)+j*0.12,G(x)+3.5,m,32+38*dv)
# celesta: broken-chord quarters (stanzas 1 and 3, lines 1-4; stanza 6 lines 1-2) and the tune an octave up in stanza 2 lines 3-4
for xi in range(int(RG['v1'][0]),int(TOT)):
    x=float(xi); c=voices_at(x); st=stz(region_of(x)); L=line_of(x)
    if len(c)<3: continue
    if (st in(1,2,3) and L<=2) or st==4 or (st==5 and L<=4):
        up=sorted({c[v]+12 for v in ('A','T','S') if v in c and c[v]+12<=91}); addn('cel',G(x),G(x)+0.9,up[xi%len(up)],24+32*D(G(x)))
for s0,d0,m0 in V['S']:
    st=stz(region_of(s0)); L=line_of(s0)
    if st==2 and L in(3,4): addn('cel',G(s0),G(s0)+min(d0,1.5),m0+12,28+30*D(G(s0)))
    if (FULL(st) and L>=5) and r_off(s0)>=0 and DBF(r_off(s0)) and s0<TOT-3: addn('glk',G(s0),G(s0)+1.0,m0+12,30+28*D(G(s0)))
# ===== Disney colours =====
SCF=[m for m in range(41,100) if m%12 in SCALE]
def scale_run(target,n):            # n scale notes climbing to just below the target
    below=[m for m in SCF if m<target]; return below[-n:]
SLEIGH=[]                            # (no sleigh bells)
for r,a0,b0 in ():
    st=stz(r)
    if st==5: continue
    for j in range(int((b0-a0)*2)):
        x=a0+0.5*j
        if x>=TOT-3: break
        so=soff(x); acc=1.0 if abs(so%3)<1e-6 else 0.7 if abs(so-round(so))<1e-6 else 0.45
        SLEIGH.append((G(x),acc*(0.45+0.55*D(G(x)))*(0.8 if st==4 else 1.0)))
for r,a0,b0 in REG:                  # harp glissando (F major, 3 octaves) on the beat before each stanza and before the second half
    st=stz(r); xs=[]
    if r[0]=='v': xs.append(a0-1)
    if r[0]=='v': xs+=[a0+11,a0+47]        # harp glissandi in the rests of bars 4 and 16
    for x in xs:
        run=[m for m in SCF if 53<=m<=89]; n=len(run)
        for j,m in enumerate(run): addn('hp',G(x+j/n),G(x+j/n)+0.8,m,30+50*j/n)
for r,a0,b0 in REG:                  # flute (+ piccolo) runs into the phrase starts; piccolo trill on the held C of bar 8
    if r[0]!='v': continue
    st=stz(r)
    if st==5: continue
    for off in ():                          # (no flute runs: Samuel prefers the harp)
        tgt=voices_at(a0+off+1)['S']; run=scale_run(tgt+12,6); dv=D(G(a0+off))
        nm='fl1' if lead(st,line_of(a0+off+1))!='fl1' else 'fl2'
        for j,m in enumerate(run):
            addn(nm,G(a0+off+j/6),G(a0+off+j/6)+0.16,m,38+40*j/6+20*dv)
            if FULL(st): addn('picc',G(a0+off+j/6),G(a0+off+j/6)+0.16,m+12,26+30*j/6)
    if FULL(st):
        continue
        top=84; up=86
        for j in range(8): addn('picc',G(a0+22+0.125*j),G(a0+22+0.125*j)+0.12,top if j%2==0 else up,(34+30*j/8)*PG.get(st,1))
CHOIR=lambda st,L: (FULL(st) and L>=5) or st==7 or st==0 or st>=12 or (st==5 and L>=7)
for v in ('S','A','T'):              # choir "aah": the hymn's own S/A/T, sustained
    for s0,d0,m0 in V[v]:
        st=stz(region_of(s0)); L=line_of(s0)
        if not CHOIR(st,L): continue
        addn('ch',G(s0),G(s0+d0)+0.05,m0,(40+50*D(G(s0)))*(0.9 if v=='S' else 0.8))
# bells: the first downbeat of every stanza (soft), the climaxes and the final chord
BELLX=[]
for r,a0,b0 in REG:
    st=stz(r)
    if r[0]=='v': BELLX.append((a0,0.7))
    if r[0]=='v' and FULL(st): BELLX.append((a0+21,1.0)); BELLX.append((a0+36,1.0))
for x,g in BELLX:
    c=voices_at(x); addn('bel',G(x)-0.057/q,G(x)+3,c['S'],(50*D(G(x))+18)*g)
for m_ in (53,65): addn('bel',FIN-0.057/q,END_B,m_,70)
# piano: gentle pop 8ths in stanza 4 lines 5-6 and stanza 5 lines 5-6
for i8 in range(int(TOT*2)):
    x=i8*0.5
    if x<RG['v1'][0] or x>=TOT-3: continue
    st=stz(region_of(x)); L=line_of(x)
    if not (FULL(st) and L>=5): continue
    c=voices_at(x); dv=D(G(x))
    if len(c)<4: continue
    if abs(x-round(x))<1e-6:
        for m in sorted({c['S'],c['A'],c['T']}): addn('pno',G(x),G(x)+0.9,m,28+36*dv)
        if DBF(r_off(x)): addn('pno',G(x),G(x)+1.9,c['B']-12 if c['B']-12>=28 else c['B'],32+36*dv)
    else: addn('pno',G(x),G(x)+0.45,c['A'],20+26*dv)
# ---------------- timpani: soft roll before the intro, then a few single strokes (no cymbals) ----------------
def tpitch(m):
    m=m%12+36
    while m<41: m+=12
    return m
TIMP=[]; PERC=[]; ROLLS=[]; SWELL=[]
_ib=tpitch(voices_at(RG['intro'][0])['B']); ROLLS.append((0.5,6.0,_ib,0.02,0.32))                                    # soft roll (G) ...
TIMP.append((G(6.0),_ib,0.42)); SWELL.append((G(6.0),0.26)); PERC.append((G(6.0),'cym',0.2))   # ... peaking on the intro's first downbeat (c9, red)
RED_UP=[31,63]; GREEN=[9,36,45]      # Samuel's marks: high note of bar 11 and the red '6' of bar 22; single strokes at cadences                  # climaxes: the high E of bar 8, the last line (bar 13) after a roll through bar 12
RED_DN=[]
SG={0:1.0,1:0.95,2:0.95,3:1.05,4:0.8,5:0.7,6:1.05,7:1.15}
def hit(x,g,cym=True):
    TIMP.append((G(x),tpitch(voices_at(x)['B']),0.44*g))
    if cym: PERC.append((G(x),'cym',0.26*g))
for r,a0,b0 in REG:
    if r=='intro': continue
    if r[0]=='i': continue                 # no timpani peaks in the interludes
    st=stz(r); g=SG[st]
    ROLLS.append((a0+58,a0+63,tpitch(voices_at(a0+57)['B']),0.04,0.32*g)); SWELL.append((G(a0+63),0.3*g))   # green mark: roll from bar 20 into the peak of bar 22
    for o in GREEN: TIMP.append((G(a0+o),tpitch(voices_at(a0+o)['B']),0.32*g))
    for o in RED_UP: hit(a0+o,g)
    for o in RED_DN: hit(a0+o,g*0.85,False)
ROLLS.append((TOT-4,TOT-3,48,0.04,0.30)); SWELL.append((FIN,0.32)); PERC+=[(FIN,'cym',0.26)]
TIMP+=[(FIN,41,0.46)]
# low strings swell under the roll (pp, C pedal)
addn('cb',G(2.5),G(6.0),_ib-12 if _ib-12>=28 else _ib,30); addn('vc',G(3.5),G(6.0),_ib+12 if _ib<43 else _ib,26)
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
REMIX=os.environ.get('REMIX')
if REMIX:
    import glob
    for f in glob.glob(PFX+'*.wav'):
        k=f[len(PFX):-4]
        if k in ('full',): continue
        ST[k]=sf.read(f,dtype='float32',always_2d=True)[0][:n_tot]
else:
    ST['bass']=sub_bass_round(sorted(bn),n_tot,bright=False)
    _b=ST['bass']/(np.abs(ST['bass']).max()+1e-9); _b=np.tanh(1.6*_b)/np.tanh(1.6)          # light saturation: round and present
    ST['bass']=bp(_b.astype(np.float32),lo=28,hi=600,order=2)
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
    ST['trombone']=vrend('tb1','tb',0.25,release=0.3,even=True,legato=True)+vrend('tb2','tb',0.3,release=0.3,even=True,legato=True)+vrend('tu','tu',0.3,release=0.3,even=True,legato=True)
    ST['harp']=vrend('hp','harp',-0.2,release=1.5)
    ST['pizz']=vrend('pz','pizz',0.15,release=0.4)
    ST['piano']=piano_sal.render(tracks.get('pno',[]),n_tot); ST['piano']=biquad(biquad(ST['piano'],'peak',220,-2.5,0.8),'high',7000,2.5)
    print('orchestra',flush=True)
    for nm,prog,key in (('glk',9,'glock'),('bel',14,'bells'),('cel',8,'celesta'),('ch',52,'choir')):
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
    _sb=[ld('Sleighbells_Hit_v1_rr1_Mid.wav'),ld('Sleighbells_Hit_v1_rr2_Mid.wav')]; _sb=[x/np.abs(x).max() for x in _sb]
    sl=np.zeros((n_tot,2),np.float32)
    for i,(b,g) in enumerate(SLEIGH): add(sl,_sb[i%2]*g,T(b)-0.003)
    ST['sleigh']=bp(sl,lo=1500)*np.array([0.8,1.1],np.float32)
    for k,x in ST.items(): sf.write(PFX+k+'.wav',x.astype(np.float32),SR,subtype='FLOAT')
# ---- mix: loudness relative to the piano, church reverb, sub bass -0.5 dB vs the rest (RMS), gentle master
TGT={'strings':0,'horn':-1.5,'woodwind':-2.5,'trumpet':-3.0,'trombone':-3.5,'glock':-13.0,'bells':-9.0,'timp':-2.0,'celesta':-10.0,'harp':-9.0,'piano':-8.0,'perc':-8.0,'choir':-7.0,'pizz':-9.0}
WETS={'sleigh':0.4,'harp':0.5,'perc':0.5,'pizz':0.5,'celesta':0.55,'choir':0.6,'glock':0.5,'bells':0.55,'timp':0.45,'strings':0.72,'organ':0.5,'gorg':0.5,'pedal':0.4,'piano':0.3,'horn':0.5,'woodwind':0.45,'trumpet':0.5,'trombone':0.5,'bass':0.08}
CATH={'organ','gorg','pedal'}                       # cathedral acoustic for the organ (long, St. Peter's-like tail)
_rng=np.random.default_rng(3); _n=int(5.0*SR); _t=np.arange(_n)/SR
IRC=(_rng.standard_normal((_n,2))*np.exp(-6.9*_t/4.6)[:,None]).astype(np.float32); IRC=bp(IRC,lo=120,hi=6000); IRC[:int(0.03*SR)]*=np.linspace(0,1,int(0.03*SR))[:,None]; IRC/=np.sqrt((IRC**2).sum()/2)
from scipy.signal import fftconvolve
def cath(x): return np.stack([fftconvolve(x[:,c],IRC[:,c])[:len(x)] for c in range(2)],1).astype(np.float32)
Lp=loud(ST['strings']); out=np.zeros((n_tot,2),np.float32); rest=np.zeros((n_tot,2),np.float32)
for k,t in TGT.items():
    x=ST[k]; L=loud(x)
    if L<-69: continue
    x=x*10**((Lp+t-L)/20); y=0.85*x+WETS[k]*wet(x)+(0.28*cath(x) if k in CATH else 0); out+=y; rest+=x
bb=ST['bass']; act=np.abs(rest).max(1)>1e-3
bb=bb*(rms(rest[act])*10**(float(os.environ.get('BASS_REL','4.0'))/20)/rms(bb[act])); out+=0.85*bb+0.08*wet(bb)
out=biquad(out,'low',90,0.5); out=biquad(out,'peak',250,-3,0.8); out=biquad(out,'peak',3000,2.5,0.8); out=biquad(out,'high',6000,3.0)   # clear, not muffled
e=np.maximum(uniform_filter1d((out**2).mean(1),int(1.5*SR)),1e-12); refl=np.percentile(e[e>1e-9],70)
out*=uniform_filter1d(np.clip((e/refl)**(-0.05),0.88,1.2),int(2*SR)).astype(np.float32)[:,None]
t=np.arange(n_tot)/SR; f0,f1=T(FIN),T(END_B); w=t>=f0
gf=np.ones(n_tot,np.float32); gf[w]=10**(-20*np.clip((t[w]-f0)/(f1-f0+0.6),0,1)**1.3/20); out*=gf[:,None]
out=out[:int(end_last*SR)]; fo=int(2.5*SR); out[-fo:]*=(np.linspace(1,0,fo)**2)[:,None]
out*=10**((-20.0-loud(out))/20); sf.write(PFX+'full.wav',out,SR,subtype='FLOAT'); export_mp3(out,sys.argv[1] if len(sys.argv)>1 else PFX+'out.mp3')
