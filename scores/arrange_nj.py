# BE 57 / BL 202 "Nunga jumpang muse" -- C mayor, 4/4, seperempat = 90, 3 bait, suasana mars dengan mars drum (snare orkestra + bass drum konser).  Natal, megah, semangat membara.
# Artikulasi tegas (GATE) untuk irama titik, langkah mars dari tuba/fagot (1, 3) dan horn (2, 4), timpani hanya di puncak, refrein selalu penuh, bait 2 awalnya lebih ringan, bait 3 finale.
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_nj import build
NV=3; PFX='nj_'; BPM=float(os.environ.get('BPM','90')); q=60/BPM; LEAD=0.1; T00=7.0
V,REG,SEC,TOT=build(NV,T00); RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FLEN=3; FIN=G(TOT-FLEN); END_B=FIN+FLEN
grid=np.arange(0,END_B+20.01,0.01); fac=np.ones_like(grid)
def stretch(b0,b1,amt): global fac; fac+=amt*((grid>=G(b0))&(grid<G(b1)))
for n in range(1,NV+1): a=RG[f'v{n}'][0]; stretch(a-1,a,0.08)
fac+=0.36*np.clip((grid-G(TOT-8))/5,0,1)*(grid<FIN); fac=np.where(grid>=FIN,1.7,fac)        # akor akhir 3 ketuk dilebarkan jadi 5
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def sect(s):
    if s<SEC[0][0]: return SEC[0]
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: return a,b,k,r
    return SEC[-1]
def stz(r): return 0 if r=='intro' else int(r[1:]) if r[0]=='v' else 10+int(r[1:])
def region_of(s): return sect(min(s,TOT-0.01))[3]
BOUNDS=[0,8,16,23,32,40,48,55]; NL=8; SLEN=63          # 1-4 bait, 5-8 refrein
def soff(s):
    r=region_of(s); o=s-RG[r][0]
    return o+48 if r=='intro' else o+55 if r[0]=='i' else o
def line_of(s): return sum(1 for b in BOUNDS if b<=soff(s)+1e-6)
MP,MF,F_,FF=.49,.57,.67,.78
DYN={0:[MF]*6+[FF-.02,F_+.02],1:[MF+.02,MF+.04,MF+.06,F_,F_+.02,F_+.02,F_+.06,F_+.02],2:[MF-.02,MF,MF+.04,F_-.02,F_+.04,F_+.04,FF-.02,F_+.04],
     3:[F_+.05,F_+.05,FF-.04,FF-.02,FF,FF,FF+.03,FF+.02],12:[F_-.02]*8,13:[F_+.03]*8}
HAIR={k:[0,0,0,1,0,0,0,0] for k in(1,2,3)}; HAIR.update({k:[0]*8 for k in(0,12,13)})
def dyn_at(s):
    r=region_of(s); st=stz(r); L=line_of(s); v=DYN[st][L-1]
    b0_=BOUNDS[L-1]; b1_=BOUNDS[L] if L<NL else SLEN; x=np.clip((soff(s)-b0_)/(b1_-b0_),0,1)
    if HAIR[st][L-1]>0 and L<NL: v=v+(DYN[st][L]-v)*x
    if r[0]=='i' and r!='i3':                                    # intro/interlude mereda ke dinamika bait berikutnya
        nx=DYN[1 if r=='intro' else int(r[1:])][0]; o=s-(RG[r][1]-5); v=v+(nx-v)*np.clip(o/4,0,1)
    return v
gx=np.arange(0,END_B+20,0.25); gd=uniform_filter1d(np.array([dyn_at(min(max(b-LEAD,T00),TOT-0.01)) for b in gx]),size=7,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tracks={}; SCORE={}
STRG={'vn1','vn2','va','vc','cb'}
def addn(name,gs,ge,m,vel,score=True):
    if name in STRG: vel=vel*0.78
    tracks.setdefault(name,[]).append((T(gs),T(ge)+0.02,int(m),int(np.clip(vel,10,120))))
    if score: SCORE.setdefault(name,[]).append((gs-LEAD,ge-LEAD,int(m)))
def notes(v):
    for s,d,m in V[v]: yield s,G(s),(G(s+d) if s+d<TOT-1e-6 else END_B),m
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
GATE={**{k:.62 for k in('tp1','tp2','tp3','tb1','tb2','bn1','bn2','cbn','bcl')},**{k:.70 for k in('hn4','hn5','hn6','cb','vc')},**{k:.80 for k in('vn2','va','cl2','ob2')},**{k:.90 for k in('vn1','hn1','ob1','cl1')}}
def P(name,v,tr=0,a=1.0,when=lambda st,L: True,lo=None,hi=None):
    for s0,gs,ge,m in notes(v):
        st=stz(region_of(s0)); L=line_of(s0); mm=m+tr
        if lo is not None and mm<lo: mm+=12
        if hi is not None and mm>hi: mm-=12
        if when(st,L): addn(name,gs,(gs+(ge-gs)*GATE.get(name,1.0) if ge-gs<=1.01 and gs<FIN-.01 else ge),mm,(30+80*D(gs))*a)
# ---------------- pembawa melodi: strings selalu dicampur tiup ----------------
V8=lambda x: dict(zip(range(1,9),x))
LEADS={0:{7:'vn1',8:'vn1'},1:V8(['hn1','hn1','vn1','vn1','vn1','vn1','vn1','vn1']),2:V8(['cl1','cl1','ob1','hn1','hn1','hn1','vn1','vn1']),3:V8(['vn1']*8),12:{8:'hn1'},13:{8:'vn1'}}
def lead(st,L): return LEADS[st].get(L)
HIGH={0:{7},1:{7},2:{7,8},3:{2,3,4,5,7,8}}                      # Violin I satu oktaf di atas hanya di frasa ini
HI8=lambda st,L: L in HIGH.get(st,())
FULL=lambda st: True
BIG=lambda st,L: st in(0,3) or L>=5
TUT=lambda st,L: st!=2 or L>=4
CHO=lambda st,L: True
HPAD=lambda st,L: True
ACC=0.9; ww_lead=('ob1','cl1')
P('vn1','S',a=0.88,when=lambda st,L: lead(st,L)=='vn1' and not HI8(st,L)); P('vn1','S',12,a=0.50,when=HI8)
P('vn1','S',a=0.55,when=lambda st,L: lead(st,L)!='vn1' and not HI8(st,L))
P('vn2','S',a=0.70,when=HI8); P('vn2','A',a=0.58*ACC,when=lambda st,L: not HI8(st,L))
P('va','A',a=0.56*ACC,when=HI8); P('va','T',a=0.62*ACC,when=lambda st,L: not HI8(st,L))
P('vc','S',-12,a=0.9,when=lambda st,L: lead(st,L)=='vc')
KONTRA=lambda st,L: st in(2,3) and L>=5                           # cello memainkan suara kedua, bass tetap dipegang kontrabas, tuba, trombon, subbas
P('vc','T',a=0.66,when=lambda st,L: HI8(st,L) and not KONTRA(st,L)); P('vc','B',a=0.68,when=lambda st,L: lead(st,L)!='vc' and not HI8(st,L) and not KONTRA(st,L))
for _v in('v2','v3'):
    _x=RG[_v][0]+32
    for _m,_d in((55,2),(60,2),(64,2),(60,1),(55,1),(57,2),(60,1),(65,1),(64,2),(60,1),(55,1),(60,2),(55,2),(60,2),(55,1),(60,1),(57,2),(55,1),(53,1),(52,3)):
        _g=30+80*D(G(_x)); _e=END_B if _x>=TOT-FLEN-1e-6 else G(_x+_d); addn('vc',G(_x),_e,_m,_g*.90); _x+=_d
P('cb','B',-12,a=0.82,lo=28)
for nm in ww_lead: P(nm,'S',a=0.98,when=lambda st,L,nm=nm: lead(st,L)==nm)
P('ob1','S',a=0.62,when=lambda st,L: lead(st,L) in('vn1','vc','hn1'))
P('cl1','S',-12,a=0.4,when=lambda st,L: lead(st,L)!='cl1' and BIG(st,L))
P('cl1','A',a=0.44*ACC,when=lambda st,L: CHO(st,L) and lead(st,L)!='cl1' and not BIG(st,L))
P('cl2','T',a=0.44*ACC,when=CHO); P('ob2','A',a=0.46*ACC,when=CHO); P('bcl','B',a=0.6)
# flute dan piccolo TIDAK menggandakan melodi/alto: hanya mengisi ruang kosong (lihat blok FLUTE)
P('bn1','T',a=0.48*ACC,when=CHO); P('bn2','B',a=0.48*ACC,when=CHO); P('cbn','B',-12,a=0.5,when=CHO,lo=28)
P('hn1','S',a=0.95,when=lambda st,L: lead(st,L)=='hn1')
P('hn1','A',a=0.46*ACC,when=lambda st,L: lead(st,L)!='hn1' and HPAD(st,L)); pass
P('hn4','B',a=0.44*ACC,when=HPAD)
P('hn5','S',-12,a=0.5,when=BIG); P('hn6','T',a=0.5,when=BIG)
P('tp1','S',a=0.5,when=BIG); P('tp2','A',a=0.4,when=TUT); P('tp3','T',a=0.38,when=lambda st,L: st in(0,3))
P('tb1','T',a=0.44,when=TUT); P('tb2','B',a=0.5,when=TUT); pass
for _r,_a,_b in REG:                                                # "um-pah" dari nada partitur: tuba+fagot ketuk 1 dan 3, horn 2-3 (alto, tenor) ketuk 2 dan 4, pendek
    _o=1 if _r[0]=='i' and _r!='intro' else 0; _x=_a
    while _x<_b-1e-6 and _x<TOT-FLEN-1e-6:
        _c=voices_at(_x); _st=stz(_r); _L=line_of(_x); _g=(30+80*D(G(_x)))*(1.0 if BIG(_st,_L) else .85)
        if len(_c)==4:
            if (_x-_a-_o)%2==0:
                _m=_c['B']-12; _m=_m if _m>=28 else _m+12; addn('tu',G(_x),G(_x+.55),_m,_g*.62); addn('bn2x',G(_x),G(_x+.5),_c['B'],_g*.5)
            else: addn('hn2',G(_x),G(_x+.45),_c['A'],_g*.56); addn('hn3',G(_x),G(_x+.45),_c['T'],_g*.58)
        _x+=1
_c=voices_at(TOT-FLEN); _g=30+80*D(G(TOT-FLEN))
for _nm,_v,_t,_k in(('tu','B',-12,.6),('hn2','A',0,.5),('hn3','T',0,.6)): addn(_nm,FIN,END_B,_c[_v]+_t,_g*_k)
v1,v2,v3=[RG[f'v{n}'][0] for n in range(1,4)]
# ---------------- HARPA: setelan standar toolkit (arrange_ot / arrange_dn), tidak diubah ----------------
def chord(x,vs=('S','A','T')): c=voices_at(x); return sorted({c[v] for v in vs if v in c})
SCALE={0,2,4,5,7,9,11}                                              # C mayor
SCF=[m for m in range(41,100) if m%12 in SCALE]
for r,a0,b0 in REG:                                                 # akor guling di awal tiap baris (intro dan bait 1-4)
    st=stz(r)
    for x in [a0+bb for bb in BOUNDS if a0+bb<b0-1] if r[0]=='v' else [a0]:
        if x>=TOT-FLEN: continue
        if not voices_at(x): x+=1                                   # baris yang diawali istirahat
        c=voices_at(x); ch=sorted({c[v] for v in c}); dv=D(G(x))
        for j,m in enumerate(ch): addn('hp',G(x)+j*0.12,G(x)+3.5,m,32+38*dv)
for r,a0,b0 in REG:                                                 # glissando: tangga nada 3 oktaf NAIK dalam 1 ketuk
    if r[0]!='v': continue
    for x in (a0-1,a0+31):                                          # istirahat sebelum bait dan sebelum refrein
        run=[m for m in SCF if 53<=m<=89]; n=len(run)
        for j,m in enumerate(run): addn('hp',G(x+j/n),G(x+j/n)+0.8,m,30+50*j/n)
# ---------------- FLUTE + PICCOLO: hanya pengisi di nada tahan/istirahat; nada selalu dari akor yang sedang berbunyi ----------------
# Istirahat di ujung "3 - 1 0" dan "5 - 3 0" refrein = aba-aba 3 nada naik;  nada tahan birama 2 dan 4 = arpeggio;  akor penutup = nada tinggi ditahan.
def FL(x,d,m,g,pic=0.):
    v=(34+70*D(G(x)))*g; e=END_B if x>=TOT-FLEN-1e-6 else G(x+d)
    addn('ff1',G(x),e,m,v)
    if pic: addn('ffp',G(x),e,m+12,v*pic)
def aba(b,g,pic=0.): [FL(b+o,d,m,g*w,pic) for o,d,m,w in((.25,.25,79,.80),(.5,.25,81,.88),(.75,.25,83,.95),(1,.9,84,.98))]      # G A B -> C
def naik(b,g,pic=0.): [FL(b+o,d,m,g*w,pic) for o,d,m,w in((.5,.5,76,.82),(1,.5,79,.90),(1.5,.5,84,.96),(2,.9,81,.82))]        # E G C -> A (masuk akor F)
def turun(b,g,pic=0.): [FL(b+o,d,m,g*w,pic) for o,d,m,w in((.5,.5,84,.95),(1,.5,79,.88),(1.5,.5,76,.80))]                    # C G E
def tahan(x,d,g): v=(34+70*D(G(x)))*g; e=END_B if x>=TOT-FLEN-1e-6 else G(x+d); addn('ff1',G(x),e,84,v); addn('ff2',G(x),e,79,v*.85); addn('ffp',G(x),e,88,v*.55)
# (isian flute/piccolo dihapus atas permintaan Samuel: terdengar tidak rapi)
# ---------------- celesta, glockenspiel, piano ----------------
for n in range(1,NV+1):
    a0=RG[f'v{n}'][0]
    for i in range(0,63):
        x=a0+i; L=line_of(x); c=voices_at(x); dv=D(G(x))
        if len(c)<4 or x>=TOT-FLEN: continue
        if n==3 or L>=5:
            if i%2==1:
                for m in sorted({c['S'],c['A'],c['T']}): addn('pno',G(x),G(x)+.5,m,27+35*dv)
            if i%2==0: addn('pno',G(x),G(x)+.9,c['B']-12 if c['B']>=43 else c['B'],31+36*dv)
# ---------------- paduan suara "aah", organ pipa, lonceng ----------------
CHOIR=lambda st,L: BIG(st,L)
for v in('S','A','T'):
    for s0,gs,ge,m0 in notes(v):
        if CHOIR(stz(region_of(s0)),line_of(s0)): addn('ch',gs,ge,m0,(40+50*D(gs))*(0.9 if v=='S' else 0.8))
ORG=lambda st,L: BIG(st,L)
for v,tr,a in(('S',0,.8),('A',0,.7),('T',0,.7),('B',0,.7),('B',-12,.75)):
    for s0,gs,ge,m0 in notes(v):
        if ORG(stz(region_of(s0)),line_of(s0)): addn('org',gs,ge,m0+tr,(30+80*D(gs))*a)
# glockenspiel: hanya beberapa not aksen di klimaks; lonceng: satu dentang per klimaks dan di akor akhir (lebih dari ini terasa berisik)
def glk(s0,g): m=voices_at(s0)['S']; addn('glk',G(s0),G(s0)+1.4,m+12,(28+28*D(G(s0)))*g)
def bell(s0,g): addn('bel',G(s0)-0.057/q,G(s0)+2.6,voices_at(s0)['S'],(50*D(G(s0))+20)*g)
for s0,g in((T00,.8),(v1+32,.8),(v1+48,.85),(v2+32,.85),(v2+48,.9),(v3+32,.95),(v3+40,.8),(v3+48,1)): glk(s0,g)
for s0,g in((T00,.85),(v1+48,.75),(v2+48,.85),(v3,.95),(v3+32,.95),(v3+48,1.0)): bell(s0,g)
for m_ in(60,72): addn('bel',FIN-0.057/q/1.7,END_B,m_,60)
# ---------------- timpani, simbal, bass drum, gong, triangle ----------------
def tpitch(m):
    m=m%12+36
    while m<38: m+=12
    return m
TIMP=[]; PERC=[]; ROLLS=[]; SWELL=[]; SLEIGH=[]
ROLLS.append((1.2,G(T00),43,0.05,0.32)); SWELL.append((G(T00),0.30)); TIMP.append((G(T00),48,0.42)); PERC+=[(G(T00),'cym',0.24),(G(T00),'bd',0.28)]      # pembuka memuncak di ketuk 1 intro
def hit(x,g,cym=True,bd=False,gong=False):
    TIMP.append((G(x),tpitch(voices_at(x).get('B',55)),0.44*g))
    if cym: PERC.append((G(x),'cym',0.26*g))
    if bd: PERC.append((G(x),'bd',0.30*g))
    if gong: PERC.append((G(x),'gong',0.16*g))
def roll(x0,x1,g,sw=0.3): ROLLS.append((G(x0),G(x1),tpitch(voices_at(x0).get('B',50)),0.04,0.32*g)); SWELL.append((G(x1),sw*g))
for a0,g in((v1,.85),(v2,1.0),(v3,1.2)):                                # masuk refrein, lalu puncak "5 . 4 3 5 1 2 | 3"
    roll(a0+29,a0+32,g,.28); hit(a0+32,g,bd=True,gong=a0==v3); roll(a0+46,a0+48,g,.26); hit(a0+48,g,bd=True); hit(a0+56,g*.75,False,bd=True)
roll(v2-2,v2,.6,.16); hit(v2,.6,False,bd=True)
roll(v3-3,v3,1.1); hit(v3,1.15,bd=True,gong=True)
for x,g in((v3+16,.6),(v3+40,.7),(v1+40,.4),(v2+40,.5)): PERC.append((G(x),'cym',.22*g))
ROLLS.append((G(TOT-FLEN-2),FIN,43,0.05,0.36)); SWELL.append((FIN,0.36)); TIMP.append((FIN,48,0.52)); ROLLS.append((FIN+0.2,FIN+2.3,48,0.20,0.12)); PERC+=[(FIN,'cym',0.30),(FIN,'bd',0.36),(FIN,'gong',0.22)]
# MARS DRUM: bass drum konser di ketuk 1 dan 3, snare orkestra pola mars (standar BE 763)
peak={a+o for a in(v1,v2,v3) for o in(32,48,56)}|{v2,v3}
def bdstep(a,b,g):
    x=a
    while x<b-1e-6:
        if x not in peak and 'B' in voices_at(x): PERC.append((G(x),'bd',g*1.8))                  # kick mars dipertegas
        x+=2
bdstep(T00+2,T00+15,.13); bdstep(v1,v1+31,.08); bdstep(v1+34,v1+62,.13); bdstep(RG['i2'][0]+1,RG['i2'][1]-1,.13)
bdstep(v2+2,v2+31,.11); bdstep(v2+34,v2+62,.14); bdstep(RG['i3'][0]+1,RG['i3'][1]-1,.14); bdstep(v3+2,v3+31,.15); bdstep(v3+34,TOT-FLEN-1,.17)
SNARE=[]; MARCH=[(0,.85),(.75,.36),(1,.62),(1.75,.34),(2,.85),(3,.60),(3.5,.34),(3.75,.40)]
def snare(a,b,g):
    x=a
    while x<b-1e-6:
        for o,w in MARCH:
            if x+o<b-1e-6: SNARE.append((G(x+o),w*g*(.8+.3*D(G(x)))))
        x+=4
snare(T00,T00+15,.75); snare(v1,v1+31,.55); snare(v1+32,v1+63,.80); snare(RG['i2'][0]+1,RG['i2'][1],.80)
snare(v2,v2+31,.70); snare(v2+32,v2+63,.88); snare(RG['i3'][0]+1,RG['i3'][1],.88); snare(v3,v3+31,.92); snare(v3+32,TOT-FLEN,1.0)
for x0 in(v1+31,v2+31,v3+31,v2-1,v3-1): SNARE+=[(G(x0+k/8),(.30+.06*k)) for k in range(8)]   # gulungan 1 ketuk masuk refrein dan bait
# ketuk terakhir sebelum bait 1 dan 2: logam & organ lepas lebih dulu supaya glissando harpa terdengar
for a0 in(v1,v2,v3):
    lo=float(T(G(a0-3)))-.03; hi=float(T(G(a0)))-.05; cut=float(T(G(a0-1)))+.10
    for nm in('tp1','tp2','tp3','tb1','tb2','tu','org','hn5','hn6','fl1','fl2'):
        if nm in tracks: tracks[nm]=[(a,(min(b,cut) if lo<=a<hi else b),m,v) for a,b,m,v in tracks[nm]]
json.dump([],open(PFX+'hits.json','w'))                              # tanpa drum
addn('cb',G(2.5),G(T00),31,30); addn('vc',G(4),G(T00),43,26)          # dominan G
# ketuk istirahat di partitur ("1 . 0", "3 2 0", "5 . 0"): akor sebelumnya ditahan lembut supaya tidak terdengar putus
def gaps(v): X=sorted(V[v]); return [(a+d,b,m) for (a,d,m),(b,_,_) in zip(X,X[1:]) if b-(a+d)>.2]
GAPS=gaps('B')
for v,rows in(('B',(('cb',-12,.88),('vc',0,.80),('hn4',0,.55))),('T',(('va',0,.82),('hn3',0,.62))),('A',(('vn2',0,.80),('cl2x',0,.50)))):
    for x0,x1,m in gaps(v):
        for nm,tr,g in rows: addn(nm,G(x0)-.05,G(x1)-.03,m+tr,(30+80*D(G(x0)))*g)
bn=[]
for s,d,m in V['B']:
    mb=m-12
    while mb>40: mb-=12
    gs=G(s); ge=G(s+d) if s+d<TOT-1e-6 else END_B
    if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
    else: bn.append((T(gs),T(ge),mb,0.25+0.75*D(gs)))
bn+=[(T(G(x0))-.02,T(G(x1))-.02,next(k for k in range(m-12,0,-12) if k<=40),(0.25+0.75*D(G(x0)))*.60) for x0,x1,m in GAPS]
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
end_last=T(END_B)+3.0; n_tot=int((end_last+4)*SR)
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
    ST['bass']=sub_bass_round(sorted(bn),n_tot,hold=0.3,bright=False)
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
        so+=vrend(nm,s1,-pan*0.8,release=1.1,even=0.7,legato=True); vv+=vrend(nm,s2,pan,release=0.8,even=0.7,legato=True) if nm in('va','vc') else 0
    cbx=vrend('cb','cb',0.2,release=0.5,even=0.7,legato=True)
    st_=so/rms(so)*0.9+vv/rms(vv)*0.32+cbx/(rms(cbx)+1e-9)*0.25
    st_=bp(st_,lo=30,hi=16000); st_=biquad(st_,'peak',300,-2.0,0.8); st_=biquad(st_,'peak',3200,-2.5,0.8); st_=biquad(st_,'peak',1800,-1.0,1.0); ST['strings']=biquad(st_,'high',8000,1.0); ST['strings']*=0.04/rms(ST['strings'])
    ww=lambda nm,smp,pan,g=1.0: vrend(nm,smp,pan,g,release=0.3,even=True,legato=True)
    ST['flute']=ww('ff1','fl',-0.18)+ww('ff2','fl',-0.08,0.8)+ww('ffp','pic',-0.28,0.8)
    ST['woodwind']=ww('ob1','ob',-0.05)+ww('ob2','ob',0.0,0.8)+ww('cl1','cl',0.1)+ww('cl2','cl',0.15,0.8)+ww('bn1','bsn',0.15)+ww('bn2','bsn',0.2,0.9)+ww('bn2x','bsn',0.18,0.9)+ww('cbn','bsn',0.2,0.6)+ww('bcl','cl',0.22,0.8)+ww('cl2x','cl',0.12)+ww('ob2x','ob',-0.05)
    ST['horn']=sum(vrend(n,'hn',p,release=0.35,even=True,legato=True) for n,p in (('hn1',-0.35),('hn2',-0.3),('hn3',-0.25),('hn4',-0.2),('hn5',-0.4),('hn6',-0.15),('hn3x',-0.3)))
    ST['trumpet']=vrend('tp1','tp',0.12,release=0.35,even=True,legato=True)+vrend('tp2','tp',0.16,0.8,release=0.35,even=True,legato=True)+vrend('tp3','tp',0.2,0.7,release=0.35,even=True,legato=True)
    ST['trombone']=vrend('tb1','tb',0.25,release=0.3,even=True,legato=True)+vrend('tb2','tb',0.3,release=0.3,even=True,legato=True)+vrend('tu','tu',0.3,release=0.3,even=True,legato=True)
    ST['harp']=vrend('hp','harp',-0.2,release=1.5)
    _clr(); ST['organ']=vengine.render_organ([(a,b,p,0.5,v/127) for a,b,p,v in tracks['org']],n_tot,release=0.4)
    ST['piano']=piano_sal.render(tracks.get('pno',[]),n_tot); ST['piano']=biquad(biquad(ST['piano'],'peak',220,-2.5,0.8),'high',7000,2.5)
    print('orchestra',flush=True)
    for nm,prog,key in (('glk',9,'glock'),('bel',14,'bells'),('cel',8,'celesta'),('ch',52,'choir')):
        o=render_stem(PFX+nm+'.wav',[dict(prog=prog,pan=0.15,notes=tracks.get(nm,[]))],n_tot); os.path.exists(PFX+nm+'.wav') and os.remove(PFX+nm+'.wav'); ST[key]=o if o is not None else np.zeros((n_tot,2),np.float32)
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
    GO=bp(ld('gongHit_mf.wav')[:int(7*SR)],lo=40,hi=5000).copy(); GO*=(np.linspace(1,0,len(GO))**1.5)[:,None]; TR=ld('Triangle3-Hit_v2_rr1_Sum.wav')[:int(3*SR)].copy(); TR*=np.linspace(1,0,len(TR))[:,None]
    for b,kind,g in PERC: x={'bd':BD,'gong':GO,'tri':TR}.get(kind,CY); add(pp,x*(g/(np.abs(x).max()+1e-9)),T(b)-0.004)
    SW=bp(ld('susCymb1-cresc-Short_v1.wav'),hi=10000); SW=SW[:int(4.5*SR)].copy(); SW[int(3.0*SR):]*=np.linspace(1,0,len(SW)-int(3.0*SR))[:,None]**2; SW/=np.abs(SW).max()
    for b,g in SWELL: add(pp,SW*g,T(b)-1.5)
    ST['perc']=pp
    _sb=[ld('Sleighbells_Hit_v1_rr1_Mid.wav'),ld('Sleighbells_Hit_v1_rr2_Mid.wav')]; _sb=[x/np.abs(x).max() for x in _sb]
    sl=np.zeros((n_tot,2),np.float32)
    for i,(b,g) in enumerate(SLEIGH): add(sl,_sb[i%2]*g,T(b)-0.003)
    _sn={k:[ld(f'Snare2-HitSN_{k}_rr{j}_Sum.wav') for j in(1,2)] for k in('v5','v7','v9')}; sn=np.zeros((n_tot,2),np.float32)
    for i,(b,g) in enumerate(SNARE): k='v5' if g<.42 else 'v7' if g<.85 else 'v9'; x=_sn[k][i%2]; add(sn,x*(g**1.5/np.abs(x).max()),T(b)-0.0013)
    ST['snare']=bp(sn,lo=120,hi=9000)
    ST['sleigh']=bp(sl,lo=1500)*np.array([0.8,1.1],np.float32)
    for k,x in ST.items(): sf.write(PFX+k+'.wav',x.astype(np.float32),SR,subtype='FLOAT')
# ---- mix: loudness relative to the piano, church reverb, sub bass -0.5 dB vs the rest (RMS), gentle master
TGT={'drums':-0.38,'strings':0,'horn':-1.5,'woodwind':-2.5,'flute':-3.5,'trumpet':-3.0,'trombone':-3.5,'glock':-12.0,'bells':-8.0,'timp':-2.0,'celesta':-10.0,'harp':-9.0,'piano':-8.0,'perc':-6.5,'snare':-6.0,'choir':-7.0,'organ':-8.0}
WETS={'drums':0.15,'sleigh':0.4,'harp':0.5,'perc':0.5,'pizz':0.5,'celesta':0.55,'choir':0.6,'glock':0.5,'bells':0.55,'timp':0.45,'strings':0.72,'organ':0.5,'gorg':0.5,'pedal':0.4,'piano':0.3,'horn':0.5,'woodwind':0.45,'flute':0.6,'trumpet':0.5,'trombone':0.5,'bass':0.08,'snare':0.5}
CATH={'organ','gorg','pedal'}                       # cathedral acoustic for the organ (long, St. Peter's-like tail)
_rng=np.random.default_rng(3); _n=int(5.0*SR); _t=np.arange(_n)/SR
IRC=(_rng.standard_normal((_n,2))*np.exp(-6.9*_t/4.6)[:,None]).astype(np.float32); IRC=bp(IRC,lo=120,hi=6000); IRC[:int(0.03*SR)]*=np.linspace(0,1,int(0.03*SR))[:,None]; IRC/=np.sqrt((IRC**2).sum()/2)
from scipy.signal import fftconvolve
def cath(x): return np.stack([fftconvolve(x[:,c],IRC[:,c])[:len(x)] for c in range(2)],1).astype(np.float32)
Lp=loud(ST['strings']); out=np.zeros((n_tot,2),np.float32); rest=np.zeros((n_tot,2),np.float32)
for k,t in TGT.items():
    x=ST.get(k)
    if x is None: continue
    L=loud(x)
    if L<-69: continue
    x=x*10**((Lp+t-L)/20); y=0.85*x+WETS[k]*wet(x)+(0.28*cath(x) if k in CATH else 0); out+=y; rest+=x
bb=ST['bass'].copy(); _e=np.ones(n_tot,np.float32); _h=np.arange(int(0.9*SR))/SR; _w=(0.18*np.exp(-_h/0.30)*(1-np.exp(-_h/0.04))-0.22*np.exp(-_h/0.05)).astype(np.float32)
for t_,p_,v_ in json.load(open(PFX+'hits.json')):
    if p_=='K': i_=int(t_*SR); n_=min(len(_w),n_tot-i_); _e[i_:i_+n_]+=_w[:n_]*(v_/112)
bb*=np.clip(_e,0.3,1.6)[:,None]
act=np.abs(rest).max(1)>1e-3
bb=bb*(rms(rest[act])*10**(float(os.environ.get('BASS_REL','4.0'))/20)/rms(bb[act])); out+=0.85*bb+0.08*wet(bb)
out=biquad(out,'low',90,0.5); out=biquad(out,'peak',250,-3,0.8); out=biquad(out,'peak',3000,2.5,0.8); out=biquad(out,'high',6000,3.0)   # clear, not muffled
e=np.maximum(uniform_filter1d((out**2).mean(1),int(1.5*SR)),1e-12); refl=np.percentile(e[e>1e-9],70)
out*=uniform_filter1d(np.clip((e/refl)**(-0.05),0.88,1.2),int(2*SR)).astype(np.float32)[:,None]
t=np.arange(n_tot)/SR; f0,f1=T(FIN),T(END_B); w=t>=f0
gf=np.ones(n_tot,np.float32); gf[w]=10**(-20*np.clip((t[w]-f0)/(f1-f0+0.6),0,1)**1.3/20); out*=gf[:,None]
out=out[:int(end_last*SR)]; fo=int(2.5*SR); out[-fo:]*=(np.linspace(1,0,fo)**2)[:,None]
out*=10**((-20.0-loud(out))/20); sf.write(PFX+'full.wav',out,SR,subtype='FLOAT'); export_mp3(out,sys.argv[1] if len(sys.argv)>1 else PFX+'out.mp3')
