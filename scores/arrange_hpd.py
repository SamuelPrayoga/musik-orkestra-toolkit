# BE 44 / BL 206 "Hamuna Na Porsea I" -- Es mayor, 4/4, seperempat = 84, 5 bait, versi DENGAN DRUM mulai bait 2 (versi tanpa drum: arrange_hp.py).  Nuansa Natal/Advent: celesta, glockenspiel, lonceng (tubular bells); tanpa sleigh bells.
# Intro = bagian B (merah), interlude = 9 ketuk terakhir (hijau).  Bait -> interlude: not akhir ditahan 1 ketuk ("1 ."); intro/interlude -> bait ditambah 2 ketuk
# (not akhir "1 . .") ; glissando harpa standar naik di ketuk terakhirnya.  Dinamika mengikuti cetakan: mf ... p / pp "ta-tap" / cresc / mf / f.
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_hp import build
NV=5; PFX='hpd_'; BPM=float(os.environ.get('BPM','84')); q=60/BPM; LEAD=0.1; T00=7.0
V,REG,SEC,TOT=build(NV,T00); RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FLEN=1; FIN=G(TOT-FLEN); END_B=FIN+FLEN
grid=np.arange(0,END_B+20.01,0.01); fac=np.ones_like(grid)
def stretch(b0,b1,amt): global fac; fac+=amt*((grid>=G(b0))&(grid<G(b1)))
a=RG['v1'][0]; stretch(a-1,a,0.10)                              # setelah drum masuk tempo stabil
fac+=0.40*np.clip((grid-G(TOT-8))/5,0,1)*(grid<FIN); fac=np.where(grid>=FIN,5.0,fac)        # akor akhir = 5 ketuk
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def sect(s):
    if s<SEC[0][0]: return SEC[0]
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: return a,b,k,r
    return SEC[-1]
def stz(r): return 0 if r=='intro' else int(r[1:]) if r[0]=='v' else 10+int(r[1:])
def region_of(s): return sect(min(s,TOT-0.01))[3]
BOUNDS=[0,8,16,24,32,40,48,57,71]; NL=9; SLEN=80            # 1-3 A, 4-6 A ulang, 7 "ta-tap", 8 cresc, 9 klimaks (i 7 6 5 4 3 2 . 1)
def soff(s):
    r=region_of(s); o=s-RG[r][0]
    return min(o+49,79.99) if r=='intro' else min(o+71,79.99) if r[0]=='i' else o
def line_of(s): return sum(1 for b in BOUNDS if b<=soff(s)+1e-6)
PP,P_,MP,MF,F_,FF=.38,.42,.48,.56,.66,.76
DYN={0:[MF]*6+[MP,MF,F_],1:[MP,MP,P_,MP,MF,P_,PP,MP,F_],2:[MF,MF,MP,MF,F_,MP,P_,MF,F_],3:[MF,F_,MF,F_,F_,MF,MP,MF,FF],4:[MP,MP,P_,MP,MP,P_,PP,MP,MF],5:[F_,F_,MF,F_,FF,F_,MP,F_,FF],
     12:[MF]*9,13:[MF]*9,14:[MP]*9,15:[F_]*9}
HAIR={k:[0,0,0,0,0,0,0,1,0] for k in range(6)}; HAIR.update({k:[0]*9 for k in(12,13,14,15)})
def dyn_at(s):
    r=region_of(s); st=stz(r); L=line_of(s); v=DYN[st][L-1]
    b0_=BOUNDS[L-1]; b1_=BOUNDS[L] if L<NL else SLEN; x=np.clip((soff(s)-b0_)/(b1_-b0_),0,1)
    if HAIR[st][L-1]>0 and L<NL: v=v+(DYN[st][L]-v)*x
    if r[0]=='i' and r!='i5':                                    # intro/interlude mereda ke dinamika bait berikutnya
        nx=DYN[1 if r=='intro' else int(r[1:])][0]; o=s-(RG[r][1]-7); v=v+(nx-v)*np.clip(o/6,0,1)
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
def P(name,v,tr=0,a=1.0,when=lambda st,L: True,lo=None,hi=None):
    for s0,gs,ge,m in notes(v):
        st=stz(region_of(s0)); L=line_of(s0); mm=m+tr
        if lo is not None and mm<lo: mm+=12
        if hi is not None and mm>hi: mm-=12
        if when(st,L): addn(name,gs,ge,mm,(30+80*D(gs))*a)
# ---------------- pembawa melodi: strings selalu dicampur tiup ----------------
V9=lambda x: dict(zip(range(1,10),x))
LEADS={0:{7:'hn1',8:'ob1',9:'vn1'},1:V9(['cl1','cl1','ob1','hn1','hn1','ob1','cl1','hn1','vn1']),2:V9(['hn1','hn1','cl1','ob1','vn1','vn1','hn1','vn1','vn1']),
       3:V9(['vc','vc','vn1','vn1','vn1','hn1','ob1','vn1','vn1']),4:V9(['ob1','ob1','cl1','hn1','hn1','ob1','cl1','cl1','vn1']),5:V9(['vn1']*6+['hn1','vn1','vn1']),
       12:{9:'ob1'},13:{9:'hn1'},14:{9:'cl1'},15:{9:'vn1'}}
def lead(st,L): return LEADS[st].get(L)
HIGH={0:{9},1:{9},2:{5,9},3:{4,5,9},5:{1,2,4,5,8,9},15:{9}}       # Violin I satu oktaf di atas hanya di frasa ini (Violin II di nada asli)
HI8=lambda st,L: L in HIGH.get(st,())
FULL=lambda st: st in(2,3,5)
BIG=lambda st,L: (FULL(st) and L in(5,8,9)) or (st==3 and L==4) or (st==5 and L!=7) or (st==0 and L==9) or (st==1 and L==9)
TUT=lambda st,L: (FULL(st) and L!=7) or (st==1 and L>=8) or (st==0 and L>=8) or st>=12
CHO=lambda st,L: FULL(st) or st>=12 or st==0 or (st==1 and L>=3) or (st==4 and L>=4)
HPAD=lambda st,L: FULL(st) or st in(0,13,15) or (st==1 and L>=4) or (st==4 and L==9)
ACC=0.9; ww_lead=('ob1','cl1')
P('vn1','S',a=0.88,when=lambda st,L: lead(st,L)=='vn1' and not HI8(st,L)); P('vn1','S',12,a=0.50,when=HI8)
P('vn1','S',a=0.55,when=lambda st,L: lead(st,L)!='vn1' and not HI8(st,L))
P('vn2','S',a=0.70,when=HI8); P('vn2','A',a=0.58*ACC,when=lambda st,L: not HI8(st,L))
P('va','A',a=0.56*ACC,when=HI8); P('va','T',a=0.62*ACC,when=lambda st,L: not HI8(st,L))
P('vc','S',-12,a=0.9,when=lambda st,L: lead(st,L)=='vc')
P('vc','T',a=0.66,when=HI8); P('vc','B',a=0.68,when=lambda st,L: lead(st,L)!='vc' and not HI8(st,L))
P('cb','B',-12,a=0.82,lo=28)
for nm in ww_lead: P(nm,'S',a=0.98,when=lambda st,L,nm=nm: lead(st,L)==nm)
P('ob1','S',a=0.62,when=lambda st,L: lead(st,L) in('vn1','vc','hn1'))
P('cl1','S',-12,a=0.4,when=lambda st,L: lead(st,L)!='cl1' and BIG(st,L))
P('cl1','A',a=0.44*ACC,when=lambda st,L: CHO(st,L) and lead(st,L)!='cl1' and not BIG(st,L))
P('cl2','T',a=0.44*ACC,when=CHO); P('ob2','A',a=0.46*ACC,when=CHO); P('bcl','B',a=0.6)
P('fl1','S',12,a=0.30,when=lambda st,L: BIG(st,L) or st in(13,15),hi=96); P('fl2','A',12,a=0.26,when=BIG,hi=93)
P('picc','S',24,a=0.15,when=lambda st,L: st==5 and L==9,hi=99)
P('bn1','T',a=0.48*ACC,when=CHO); P('bn2','B',a=0.48*ACC,when=CHO); P('cbn','B',-12,a=0.5,when=CHO,lo=28)
P('hn1','S',a=0.95,when=lambda st,L: lead(st,L)=='hn1')
P('hn1','A',a=0.46*ACC,when=lambda st,L: lead(st,L)!='hn1' and HPAD(st,L)); P('hn2','A',a=0.46*ACC,when=HPAD)
P('hn3','T',a=0.62); P('hn4','B',a=0.44*ACC,when=HPAD)
P('hn5','S',-12,a=0.5,when=BIG); P('hn6','T',a=0.5,when=BIG)
P('tp1','S',a=0.5,when=BIG); P('tp2','A',a=0.4,when=TUT); P('tp3','T',a=0.38,when=lambda st,L: st==5 and L!=7)
P('tb1','T',a=0.44,when=TUT); P('tb2','B',a=0.5,when=TUT); P('tu','B',-12,a=0.52,when=TUT,lo=28)
v1,v2,v3,v4,v5=[RG[f'v{n}'][0] for n in range(1,6)]
# ---------------- HARPA: setelan standar toolkit (arrange_ot / arrange_dn), tidak diubah ----------------
def chord(x,vs=('S','A','T')): c=voices_at(x); return sorted({c[v] for v in vs if v in c})
SCALE={3,5,7,8,10,0,2}                                              # Es mayor
SCF=[m for m in range(41,100) if m%12 in SCALE]
for r,a0,b0 in REG:                                                 # akor guling di awal tiap baris (intro dan bait 1-4)
    st=stz(r)
    for x in [a0+bb for bb in BOUNDS if a0+bb<b0-1] if r[0]=='v' else [a0]:
        if st not in(0,1,2,3,4): continue
        c=voices_at(x) or voices_at(x+1); ch=sorted({c[v] for v in c}); dv=D(G(x))
        for j,m in enumerate(ch): addn('hp',G(x)+j*0.12,G(x)+3.5,m,32+38*dv)
for r,a0,b0 in REG:                                                 # glissando: tangga nada 3 oktaf NAIK dalam 1 ketuk
    if r[0]!='v': continue
    for x in (a0-1,a0+48,a0+70):                                    # sebelum bait (ketuk tambahan ke-2), istirahat sebelum "ta-tap", not panjang sebelum do tinggi
        run=[m for m in SCF if 53<=m<=89]; n=len(run)
        for j,m in enumerate(run): addn('hp',G(x+j/n),G(x+j/n)+0.8,m,30+50*j/n)
# ---------------- celesta, glockenspiel, piano ----------------
for n in range(1,NV+1):
    a0=RG[f'v{n}'][0]
    for i in range(0,80):
        x=a0+i; L=line_of(x); c=voices_at(x); dv=D(G(x))
        if len(c)<4 or x>=TOT-1: continue
        if (n in(1,3) and L in(1,2,7)) or n==4:
            up=sorted({c[v]+12 for v in('A','T','S') if c[v]+12<=91}); addn('cel',G(x),G(x)+.95,up[i%len(up)],24+30*dv); addn('cel',G(x+.5),G(x+.5)+.5,up[(i+1)%len(up)],17+22*dv)
        if FULL(n) and L in(4,5,8,9):
            for m in sorted({c['S'],c['A'],c['T']}): addn('pno',G(x),G(x)+.9,m,27+35*dv)
            if i%2==1: addn('pno',G(x),G(x)+1.9,c['B']-12,31+36*dv)
            cc=voices_at(x+.5); addn('pno',G(x+.5),G(x+.5)+.45,cc['A'],19+25*dv)
# ---------------- paduan suara "aah", organ pipa, lonceng ----------------
CHOIR=lambda st,L: BIG(st,L) or L==7 or st in(0,13,15) or (st==3 and L>=3) or (st==1 and L>=8)
for v in('S','A','T'):
    for s0,gs,ge,m0 in notes(v):
        if CHOIR(stz(region_of(s0)),line_of(s0)): addn('ch',gs,ge,m0,(40+50*D(gs))*(0.9 if v=='S' else 0.8))
ORG=lambda st,L: (st in(0,15) and L==9) or (st==3 and L>=8) or (st==5 and L!=7)
for v,tr,a in(('S',0,.8),('A',0,.7),('T',0,.7),('B',0,.7),('B',-12,.75)):
    for s0,gs,ge,m0 in notes(v):
        if ORG(stz(region_of(s0)),line_of(s0)): addn('org',gs,ge,m0+tr,(30+80*D(gs))*a)
# glockenspiel: hanya beberapa not aksen di klimaks; lonceng: satu dentang per klimaks dan di akor akhir (lebih dari ini terasa berisik)
def glk(s0,g): m=voices_at(s0)['S']; addn('glk',G(s0),G(s0)+1.4,m+12,(28+28*D(G(s0)))*g)
def bell(s0,g): addn('bel',G(s0)-0.057/q,G(s0)+2.6,voices_at(s0)['S'],(50*D(G(s0))+20)*g)
for r,a0,b0 in REG:
    st=stz(r)
    if r=='intro': glk(a0+22,.9); glk(a0+24,.8); bell(a0+22,.8)
    elif r[0]=='i': glk(a0,.85); glk(a0+2,.75)
    elif st in(2,3,5):
        for o in(71,73,77): glk(a0+o,1)
        bell(a0+71,{2:.85,3:.9,5:1.0}[st])
    elif st==1: glk(a0+71,.9); glk(a0+73,.8)
bell(v5+1,.8)
for m_ in(63,75): addn('bel',FIN-0.057/q/5,END_B,m_,58)
# ---------------- timpani, simbal, bass drum, gong, triangle ----------------
def tpitch(m):
    m=m%12+36
    while m<38: m+=12
    return m
TIMP=[]; PERC=[]; ROLLS=[]; SWELL=[]; SLEIGH=[]
ROLLS.append((1.2,G(T00),46,0.05,0.28)); SWELL.append((G(T00),0.26)); TIMP.append((G(T00),46,0.36)); PERC+=[(G(T00),'cym',0.18),(G(T00),'bd',0.2)]      # pembuka memuncak di ketuk 1 intro
def hit(x,g,cym=True,bd=False,gong=False):
    TIMP.append((G(x),tpitch(voices_at(x)['B']),0.44*g))
    if cym: PERC.append((G(x),'cym',0.26*g))
    if bd: PERC.append((G(x),'bd',0.30*g))
    if gong: PERC.append((G(x),'gong',0.16*g))
def roll(x0,x1,g,sw=0.3): ROLLS.append((G(x0),G(x1),tpitch(voices_at(x0)['B']),0.04,0.32*g)); SWELL.append((G(x1),sw*g))
roll(T00+20,T00+22,.8,.26); hit(T00+22,.8)                          # klimaks intro
roll(v1+69,v1+71,.8); hit(v1+71,.8)                                  # timpani hanya di intro dan bait 1; sesudahnya drum yang memegang puncak
for x,g in((v2+71,.9),(v3+71,1.0),(v5+1,1.0),(v5+71,1.1),(TOT-FLEN,1.1)): SWELL.append((G(x),0.26*g))
PERC+=[(G(v5+71),'gong',0.16),(FIN,'gong',0.20)]
for n in(1,4):
    for o in(1,25,49): PERC.append((G(RG[f'v{n}'][0]+o),'tri',0.05))
# di 2 ketuk tambahan logam tiup, organ, dan tiup kayu lepas lebih dulu; strings, horn tenor, dan paduan suara menahan akor di bawah harpa
for r,a0,b0 in REG:
    if r[0]!='i' or r=='i5': continue
    lo=float(T(G(b0-3)))-.03; hi=float(T(G(b0)))-.05; cut=float(T(G(b0-2)))+.25
    for nm in('tp1','tp2','tp3','tb1','tb2','tu','org','hn1','hn2','hn4','hn5','hn6','ob1','ob2','cl1','fl1','fl2','bn2','cbn'):
        if nm in tracks: tracks[nm]=[(a,(min(b,cut) if lo<=a<hi else b),m,v) for a,b,m,v in tracks[nm]]
# ---------------- DRUM bait 2 - selesai: 4/4, kit dan balans standar BE 424 ----------------
# Bagian A (baris 1-3)      : hi-hat tutup + cross-stick
# Bagian A ulang (baris 4-6): hi-hat buka-tutup + snare
# Bagian B (baris 7-9) dan interlude: ride kombinasi (badan/bell) + snare
# Fill hanya dua macam, ketentuan toolkit (arrange_hk): u2 = fill khas Samuel 2 ketuk, small = 1 ketuk; selalu mendarat di ketuk 1.
hits=[]; _hr=np.random.default_rng(5)
def H(x,p,v): hits.append((x,p,v))
def u2(x,v):
    H(x-.11,'S',v*.30); H(x-.06,'S',v*.35); H(x,'S',v*.85); H(x+.5,'T1',v*.88); H(x+1,'S',v*.80); H(x+1.25,'T2',v*.92); H(x+1.5,'T3',v)
def clx(x,v): H(x,'S',v*.80); H(x+.5,'S',v*.68); u2(x+1,v)                # 3 ketuk: dua snare lalu fill khas, mendarat di do tinggi
def small(x,v): H(x,'S',v*.75); H(x+.25,'T2',v*.85); H(x+.5,'T3',v*.90)
RIDE=[(0,),(0,2),(0,),(0,2,3)]                                      # letak bell dalam birama; sisanya badan ride
for r,a0,b0 in REG:
    st=stz(r)
    if r in('intro','v1'): continue
    lv=.86 if r in('v4','i4') else 1.05 if r=='v5' else 1.0
    if r[0]=='i': bars=[(a0,2),(a0+2,4),(a0+6,4),(a0+10,2)]; F={a0+10:('u2',110 if r=='i5' else 102*lv)}
    else: bars=[(a0+1+4*k,4) for k in range(20)]; F={a0+24:('small',98*lv),a0+48:('small',92*lv),a0+68:('clx',104*lv)}                # oranye: titik sesudah 2 + '1 .', habis sebelum do tinggi
    if r=='v5': F[TOT-FLEN-2]=('u2',110)
    L2={'u2':2,'small':1,'clx':3}
    free=lambda x: not any(f-1e-6<=x<f+L2[t]-1e-6 for f,(t,_) in F.items())
    if r!='i2':
        for k_,(b,n_) in enumerate(bars):
            L=line_of(b) if r[0]=='v' else 9; part='ungu' if L<=3 else 'merah' if L<=6 else 'hijau'
            g=lv*(.86 if L==7 else 1)
            for e in range(2*n_):
                x=b+e*.5
                if not free(x) or x>=TOT-FLEN-1e-6: continue
                ac=(1,.76,.90,.76)[e%4]
                if part=='hijau': H(x,'RB',80*g) if e*.5 in RIDE[k_%4] else H(x,'R',84*ac*g)
                elif part=='merah' and (e==7 or (e==3 and k_%2==1)): H(x,'HO',78*g)
                else: H(x,'H',90*ac*g)
            for e in range(n_):
                x=b+e
                if x>=TOT-FLEN-1e-6: continue
                if e==0 or (e==2 and free(x)): H(x,'K',(106 if e==0 else 98)*g)
                if e in(1,3) and free(x): H(x,'XS' if part=='ungu' else 'S',(92 if part=='ungu' else 100)*g)
            if part!='ungu' and k_%2==1 and n_==4 and free(b+2.5) and b+2.5<TOT-FLEN: H(b+2.5,'K',74*g)
    for x,(t,v_) in F.items():
        {'u2':u2,'small':small,'clx':clx}[t](x,v_)
        if t=='u2' and r!='i2': H(x,'K',92*lv)
    if r[0]=='v':
        H(a0+1,'C1',{2:82,3:86,4:66,5:100}[st]); H(a0+71,'C2',{2:88,3:94,4:72,5:102}[st]); H(a0+71,'K',108*lv)
        if st in(3,5): H(a0+25,'C2',78)
FX=TOT-FLEN
for p_,v_ in(('C1',106),('C2',94),('K',112)): H(FX,p_,v_)
# buang kick ganda di titik yang sama
seen={}; 
for x,p_,v_ in hits: seen[(round(x*100),p_)]=(x,p_,max(v_,seen.get((round(x*100),p_),(0,0,0))[2]))
hits=sorted(seen.values())
hits=[(float(T(G(x)))+float(np.clip(_hr.normal(0,.0015),-.003,.003)),p_,int(np.clip(v_+_hr.normal(0,1.5),1,122))) for x,p_,v_ in hits]
json.dump(hits,open(PFX+'hits.json','w'))
addn('cb',G(2.5),G(T00),34,30); addn('vc',G(4),G(T00),46,26)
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
    ST['woodwind']=ww('picc','fl',-0.2,0.7)+ww('fl1','fl',-0.15)+ww('fl2','fl',-0.1,0.8)+ww('ob1','ob',-0.05)+ww('ob2','ob',0.0,0.8)+ww('cl1','cl',0.1)+ww('cl2','cl',0.15,0.8)+ww('bn1','bsn',0.15)+ww('bn2','bsn',0.2,0.9)+ww('cbn','bsn',0.2,0.6)+ww('bcl','cl',0.22,0.8)+ww('cl2x','cl',0.12)+ww('ob2x','ob',-0.05)
    ST['horn']=sum(vrend(n,'hn',p,release=0.35,even=True,legato=True) for n,p in (('hn1',-0.35),('hn2',-0.3),('hn3',-0.25),('hn4',-0.2),('hn5',-0.4),('hn6',-0.15),('hn3x',-0.3)))
    ST['trumpet']=vrend('tp1','tp',0.12,release=0.35,even=True,legato=True)+vrend('tp2','tp',0.16,0.8,release=0.35,even=True,legato=True)+vrend('tp3','tp',0.2,0.7,release=0.35,even=True,legato=True)
    ST['trombone']=vrend('tb1','tb',0.25,release=0.3,even=True,legato=True)+vrend('tb2','tb',0.3,release=0.3,even=True,legato=True)+vrend('tu','tu',0.3,release=0.3,even=True,legato=True)
    ST['harp']=vrend('hp','harp',-0.2,release=1.5)
    _clr(); ST['organ']=vengine.render_organ([(a,b,p,0.5,v/127) for a,b,p,v in tracks['org']],n_tot,release=0.4)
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
    GO=bp(ld('gongHit_mf.wav')[:int(7*SR)],lo=40,hi=5000).copy(); GO*=(np.linspace(1,0,len(GO))**1.5)[:,None]; TR=ld('Triangle3-Hit_v2_rr1_Sum.wav')[:int(3*SR)].copy(); TR*=np.linspace(1,0,len(TR))[:,None]
    for b,kind,g in PERC: x={'bd':BD,'gong':GO,'tri':TR}.get(kind,CY); add(pp,x*(g/(np.abs(x).max()+1e-9)),T(b)-0.004)
    SW=bp(ld('susCymb1-cresc-Short_v1.wav'),hi=10000); SW=SW[:int(4.5*SR)].copy(); SW[int(3.0*SR):]*=np.linspace(1,0,len(SW)-int(3.0*SR))[:,None]**2; SW/=np.abs(SW).max()
    for b,g in SWELL: add(pp,SW*g,T(b)-1.5)
    ST['perc']=pp
    _sb=[ld('Sleighbells_Hit_v1_rr1_Mid.wav'),ld('Sleighbells_Hit_v1_rr2_Mid.wav')]; _sb=[x/np.abs(x).max() for x in _sb]
    sl=np.zeros((n_tot,2),np.float32)
    for i,(b,g) in enumerate(SLEIGH): add(sl,_sb[i%2]*g,T(b)-0.003)
    ST['sleigh']=bp(sl,lo=1500)*np.array([0.8,1.1],np.float32)
    for k,x in ST.items(): sf.write(PFX+k+'.wav',x.astype(np.float32),SR,subtype='FLOAT')
# ---- mix: loudness relative to the piano, church reverb, sub bass -0.5 dB vs the rest (RMS), gentle master
TGT={'drums':-0.38,'strings':0,'horn':-1.5,'woodwind':-2.5,'trumpet':-3.0,'trombone':-3.5,'glock':-12.0,'bells':-8.0,'timp':-2.0,'celesta':-10.0,'harp':-9.0,'piano':-8.0,'perc':-6.5,'choir':-7.0,'organ':-8.0}
WETS={'drums':0.15,'sleigh':0.4,'harp':0.5,'perc':0.5,'pizz':0.5,'celesta':0.55,'choir':0.6,'glock':0.5,'bells':0.55,'timp':0.45,'strings':0.72,'organ':0.5,'gorg':0.5,'pedal':0.4,'piano':0.3,'horn':0.5,'woodwind':0.45,'trumpet':0.5,'trombone':0.5,'bass':0.08,}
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
