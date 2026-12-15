# BE 424 / BL 284 "Soara ni Tondi" -- Des mayor, 12/8, ketuk besar (seperempat bertitik) = 65, 5 bait; satuan skor = not 1/8.
# Intro = birama 7-8 (merah), interlude = birama 8 (hijau).  Orkestra simfoni diperbesar: + klarinet bas, horn 5-6, trumpet 3,
# bass drum konser, gong, triangle, organ pipa.  Strings oktaf tinggi hanya di frasa terpilih (HIGH).
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_st import build
NV=5; PFX='st_'; BPM=float(os.environ.get('BPM','65')); q=60/BPM/3; LEAD=0.1; T00=19.0
V,REG,SEC,TOT=build(NV,T00); RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FLEN=5; FIN=G(TOT-FLEN); END_B=FIN+FLEN
grid=np.arange(0,END_B+20.01,0.01); fac=np.ones_like(grid)
def stretch(b0,b1,amt): global fac; fac+=amt*((grid>=G(b0))&(grid<G(b1)))
a=RG['v1'][0]; stretch(a-5,a-2,0.12); stretch(a-2,a+1,0.28)      # melambat halus ke bait 1; setelah drum masuk tempo stabil
fac+=0.45*np.clip((grid-G(TOT-17))/11,0,1)*(grid<FIN); fac=np.where(grid>=FIN,3.0,fac)   # akor akhir = 5 ketuk besar
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def sect(s):
    if s<SEC[0][0]: return SEC[0]
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: return a,b,k,r
    return SEC[-1]
def stz(r): return 0 if r=='intro' else int(r[1:]) if r[0]=='v' else 10+int(r[1:])
def region_of(s): return sect(min(s,TOT-0.01))[3]
BOUNDS=[0,12,24,36,48,60,72,84]; SLEN=96
def soff(s):
    r=region_of(s); o=s-RG[r][0]
    return o+72 if r=='intro' else o+84 if r[0]=='i' else o
def line_of(s): return sum(1 for b in BOUNDS if b<=soff(s)+1e-6)
P_,MP,MF,F_,FF=.40,.48,.56,.66,.76
DYN={0:[MF]*6+[F_,MF],1:[MP,MP,MP,MF,MF,MF,MF,MP],2:[MF,MF,MF,MF,F_,F_,MF,MF],3:[MF,MF,F_,F_,F_,F_,F_,MF],4:[MP,MP,MP,MP,MF,MF,MP,MP],5:[F_,F_,F_,F_,FF,FF,FF,F_],12:[MF]*8,13:[MF]*8,14:[MP]*8,15:[MF]*8}
HAIR={0:[0]*6+[0,-1],1:[0,0,0,1,0,0,0,-1],2:[0,0,0,1,0,0,0,-1],3:[0,1,0,0,0,0,0,-1],4:[0,0,0,1,0,-1,0,-1],5:[0,0,0,1,0,0,0,0],12:[0]*8,13:[0]*8,14:[0]*8,15:[0]*8}
def dyn_at(s):
    r=region_of(s); st=stz(r); L=line_of(s); v=DYN[st][L-1]; h=HAIR[st][L-1]
    b0_=BOUNDS[L-1]; b1_=BOUNDS[L] if L<8 else SLEN; x=np.clip((soff(s)-b0_)/(b1_-b0_),0,1)
    if h<0: v=v-0.08*x
    if h>0 and L<8: v=v+(DYN[st][L]-v)*x
    if st==0 and L==8: v=MF+(MP-0.06-MF)*x                   # akhir intro mereda sampai selembut bait 1
    if st==15: v=v+(F_-v)*x                                  # interlude terakhir naik ke bait finale
    return v
gx=np.arange(0,END_B+20,0.25); gd=uniform_filter1d(np.array([dyn_at(min(max(b-LEAD,T00),TOT-0.01)) for b in gx]),size=17,mode='nearest')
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
# ---------------- pembawa melodi: strings selalu dicampur tiup; tidak ada solo flute ----------------
V8=lambda x: dict(zip(range(1,9),x))
LEADS={0:{7:'hn1',8:'ob1'},1:V8(['cl1','cl1','ob1','ob1','hn1','hn1','vn1','vn1']),2:V8(['hn1','hn1','cl1','cl1','vn1','vn1','ob1','ob1']),
       3:V8(['vc','vc','vn1','vn1','hn1','hn1','vn1','vn1']),4:V8(['ob1','ob1','cl1','cl1','hn1','hn1','ob1','ob1']),5:V8(['vn1']*8),
       12:{8:'ob1'},13:{8:'vn1'},14:{8:'cl1'},15:{8:'hn1'}}
def lead(st,L): return LEADS[st].get(L)
HIGH={1:{7,8},2:{5,6},3:{3,4,7,8},5:{1,2,5,6,7,8},13:{8},15:{8}}       # Violin I satu oktaf di atas (Violin II di nada asli)
HI8=lambda st,L: L in HIGH.get(st,())
FULL=lambda st: st in(2,3,5)
BIG=lambda st,L: (FULL(st) and L>=5) or st==5
TUT=lambda st,L: FULL(st) or (st==1 and L>=5) or st==0 or st>=12
CHO=lambda st,L: FULL(st) or st>=12 or st==0 or (st==1 and L>=3) or (st==4 and L>=5)
HPAD=lambda st,L: FULL(st) or st in(0,13,15) or (st==1 and L>=5)
ACC=0.9; ww_lead=('ob1','cl1')
P('vn1','S',a=0.88,when=lambda st,L: lead(st,L)=='vn1' and not HI8(st,L))
P('vn1','S',12,a=0.52,when=HI8)
P('vn1','S',a=0.55,when=lambda st,L: lead(st,L)!='vn1' and not HI8(st,L) and st!=4)
P('vn1','S',a=0.5,when=lambda st,L: st==4)
P('vn2','S',a=0.70,when=HI8); P('vn2','A',a=0.58*ACC,when=lambda st,L: not HI8(st,L))
P('va','A',a=0.56*ACC,when=HI8); P('va','T',a=0.62*ACC,when=lambda st,L: not HI8(st,L))
P('vc','S',-12,a=0.9,when=lambda st,L: lead(st,L)=='vc')
P('vc','T',a=0.66,when=lambda st,L: HI8(st,L)); P('vc','B',a=0.68,when=lambda st,L: lead(st,L)!='vc' and not HI8(st,L))
P('cb','B',-12,a=0.82,lo=28)
for nm in ww_lead: P(nm,'S',a=0.98,when=lambda st,L,nm=nm: lead(st,L)==nm)
P('ob1','S',a=0.62,when=lambda st,L: lead(st,L) in('vn1','vc','hn1') )                          # oboe menyatu dengan melodi strings/horn
P('cl1','S',-12,a=0.4,when=lambda st,L: lead(st,L) !='cl1' and BIG(st,L))
P('cl1','A',a=0.44*ACC,when=lambda st,L: CHO(st,L) and lead(st,L) !='cl1' and not BIG(st,L))
P('cl2','T',a=0.44*ACC,when=CHO); P('ob2','A',a=0.46*ACC,when=CHO)
P('bcl','B',a=0.6,when=lambda st,L: True)                                                       # klarinet bas
P('fl1','S',12,a=0.32,when=lambda st,L: BIG(st,L) or st in(0,13,15),hi=96); P('fl2','A',12,a=0.26,when=BIG,hi=93)
P('picc','S',24,a=0.15,when=lambda st,L: st==5 and L>=5,hi=99)
P('bn1','T',a=0.48*ACC,when=CHO); P('bn2','B',a=0.48*ACC,when=CHO); P('cbn','B',-12,a=0.5,when=CHO,lo=28)
P('hn1','S',a=0.95,when=lambda st,L: lead(st,L)=='hn1')
P('hn1','A',a=0.46*ACC,when=lambda st,L: lead(st,L)!='hn1' and HPAD(st,L)); P('hn2','A',a=0.46*ACC,when=HPAD)
P('hn3','T',a=0.62); P('hn4','B',a=0.44*ACC,when=HPAD)
P('hn5','S',-12,a=0.5,when=BIG); P('hn6','T',a=0.5,when=BIG)                                    # horn 5-6: menebalkan bagian besar
P('tp1','S',a=0.5,when=lambda st,L: BIG(st,L) or st==0); P('tp2','A',a=0.4,when=TUT); P('tp3','T',a=0.38,when=lambda st,L: st==5)
P('tb1','T',a=0.44,when=TUT); P('tb2','B',a=0.5,when=TUT); P('tu','B',-12,a=0.52,when=TUT,lo=28)
SCALE={0,1,3,5,6,8,10}                                                                          # Des mayor
# ---------------- garis jawaban di not panjang (birama 2, 4, 6): nada akor + satu nada lintas ----------------
ANS={2:(20,(65,66,68)),4:(44,(60,61,63)),6:(68,(65,66,68))}                                     # mi-fa-sol | si-do-re | mi-fa-sol
ANSI={1:{2:'hn3x',4:'cl2x',6:'cl2x'},2:{2:'cl2x',4:'hn3x',6:'hn3x'},3:{2:'ob2x',4:'hn3x',6:'cl2x'},4:{2:'cl2x',4:'hn3x',6:'cl2x'},5:{2:'hn3x',4:'hn3x',6:'hn3x'}}
for n in range(1,NV+1):
    a0=RG[f'v{n}'][0]
    for u,(o,ns) in ANS.items():
        nm=ANSI[n][u]
        for j,m in enumerate(ns): addn(nm,G(a0+o+j),G(a0+o+j+(1 if j<2 else 2)),m,(30+80*D(G(a0+o)))*0.66)
# ---------------- harpa, celesta, glockenspiel, piano ----------------
def chord(x,vs=('S','A','T')): c=voices_at(x); return sorted({c[v] for v in vs if v in c})
ARP=lambda st,L: st==4 or (st in(1,2) and L in(5,6)) or (st==5 and L in(3,4))
for r,a0,b0 in REG:
    st=stz(r)
    if r[0]=='v':
        for x in [a0+b+1 for b in BOUNDS]:
            if x<TOT-FLEN-1 and not ARP(st,line_of(x)):
                for j,m in enumerate(chord(x,('S','A','T','B'))): addn('hp',G(x)+j*0.18,G(x)+9,m,32+38*D(G(x)))
        for i in range(96):                                                                     # alunan 12/8 (3 not per ketuk)
            x=a0+i; L=line_of(x)
            if i<1 or not ARP(st,L) or x>=TOT-FLEN: continue
            c=voices_at(x); k=(i-1)%6; tri=sorted({c['T'],c['A'],c['S'],c['A']+12 if c['A']+12<=82 else c['A']})
            m=[c['B'],tri[0],tri[1%len(tri)],tri[-1],tri[-2],tri[1%len(tri)]][k]
            addn('hp',G(x),G(x)+3,m,(24+34*D(G(x)))*(1.1 if k%3==0 else 0.85))
        if st in(2,3,5):                                                                        # glissando nada akor As7 di not panjang birama 4 -> klimaks
            run=[m for m in range(56,93) if m%12 in{8,0,3,6}]; n_=len(run)
            for j,m in enumerate(run): addn('hp',G(a0+45+3.6*j/n_),G(a0+45+3.6*j/n_)+2.5,m,26+34*j/n_)
    else:
        for j,m in enumerate(chord(a0+1,('S','A','T','B'))): addn('hp',G(a0+1)+j*0.18,G(a0+1)+9,m,52)
for n in range(1,NV+1):
    a0=RG[f'v{n}'][0]
    for i in range(1,96,3):
        x=a0+i; L=line_of(x); c=voices_at(x); dv=D(G(x))
        if x>=TOT-FLEN: break
        if (n in(1,3) and L<=2) or n==4:
            up=sorted({c[v]+12 for v in('A','T','S') if c[v]+12<=91}); j=(i//3)%len(up)
            addn('cel',G(x),G(x)+2.6,up[j],24+30*dv); addn('cel',G(x+2),G(x+2)+1.2,up[(j+1)%len(up)],18+24*dv)
        if FULL(n) and (i-1)%12==0 and L in(5,7): addn('glk',G(x),G(x)+3,c['S']+12,30+28*dv)      # hanya beberapa not
        if BIG(n,L) and (n!=5 or L>=5 or L<=2):
            for m in sorted({c['S'],c['A'],c['T']}): addn('pno',G(x),G(x)+2.6,m,26+34*dv)
            if (i-1)%6==0: addn('pno',G(x),G(x)+5.5,c['B']-12,30+36*dv)
            for j in(1,2): cc=voices_at(x+j); addn('pno',G(x+j),G(x+j)+1.0,cc['A' if j==1 else 'T'],18+24*dv)
# paduan suara "aah" + organ pipa
CHOIR=lambda st,L: BIG(st,L) or st==0 or st>=12 or (st==3 and L>=3) or (st==1 and L>=7) or (st==4 and L in(5,6))
for v in('S','A','T'):
    for s0,gs,ge,m0 in notes(v):
        if CHOIR(stz(region_of(s0)),line_of(s0)): addn('ch',gs,ge,m0,(40+50*D(gs))*(0.9 if v=='S' else 0.8))
ORG=lambda st,L: st in(0,5,15) or (st==3 and L>=5)
for v,tr,a in(('S',0,.8),('A',0,.7),('T',0,.7),('B',0,.7),('B',-12,.75)):
    for s0,gs,ge,m0 in notes(v):
        if ORG(stz(region_of(s0)),line_of(s0)): addn('org',gs,ge,m0+tr,(30+80*D(gs))*a)
# lonceng: awal bait, klimaks, akor akhir
for r,a0,b0 in REG:
    st=stz(r)
    for o,g in (((1,0.6),)+(((49,0.8),) if FULL(st) else ())) if r[0]=='v' and st>1 else ():
        x=a0+o; addn('bel',G(x)-0.057/q,G(x)+9,voices_at(x)['S'],(50*D(G(x))+18)*g)
for m_ in(61,73): addn('bel',FIN-0.057/q,END_B,m_,70)
# ---------------- timpani, simbal, bass drum, gong, triangle ----------------
def tpitch(m):
    m=m%12+36
    while m<38: m+=12
    return m
TIMP=[]; PERC=[]; ROLLS=[]; SWELL=[]
X0=T00+1                                                        # ketuk pertama intro (birama 7)
ROLLS.append((1.5,G(X0),49,0.05,0.28)); SWELL.append((G(X0),0.26)); TIMP.append((G(X0),42,0.36)); PERC+=[(G(X0),'cym',0.2),(G(X0),'bd',0.22),(G(X0),'gong',0.12)]
def hit(x,g,cym=True,bd=False,gong=False):
    TIMP.append((G(x),tpitch(voices_at(x)['B']),0.44*g))
    if cym: PERC.append((G(x),'cym',0.26*g))
    if bd: PERC.append((G(x),'bd',0.30*g))
    if gong: PERC.append((G(x),'gong',0.16*g))
def roll(x0,x1,g,sw=0.3): ROLLS.append((G(x0),G(x1),tpitch(voices_at(x0)['B']),0.04,0.32*g)); SWELL.append((G(x1),sw*g))
v1,v2,v3,v4,v5=[RG[f'v{n}'][0] for n in range(1,6)]
roll(v1+67,v1+73,0.75,0.24); hit(v1+73,0.75)                     # bait 1: satu puncak lembut (Ges, birama 7)
for x,g in((v2+49,.8),(v3+49,.9),(v3+73,.9),(v5+1,1.0),(v5+49,1.1),(v5+73,1.1),(TOT-FLEN,1.1)): SWELL.append((G(x),0.26*g))   # suspended cymbal naik ke puncak
PERC+=[(G(v5+1),'gong',0.14),(G(v5+73),'gong',0.14),(FIN,'gong',0.22)]
for n in(1,3,4):                                                  # triangle halus di ketuk berat
    for o in((49,61) if n==1 else (25,37) if n==3 else (1,25,49,73)): PERC.append((G(RG[f'v{n}'][0]+o),'tri',0.05))
SLEIGH=[]
# ---------------- jembatan intro -> bait 1: tiup logam & organ lepas di akor akhir, akor Des ditahan horn/klarinet/paduan suara ----------------
tc=float(T(G(v1-5)))-0.05; te=float(T(G(v1)))
for nm in('tp1','tp2','tb1','tb2','tu','org','picc'): tracks[nm]=[n for n in tracks.get(nm,[]) if not(tc<=n[0]<te-0.05)]
for nm,m,vv_ in(('hn3x',56,40),('cl2x',61,38),('hn3x',65,34)): addn(nm,G(v1-5),G(v1+6.6),m,vv_)
tracks['ch']=[(a,b+(0.9 if tc<=a<te-0.05 else 0),m,(int(v*.8) if tc<=a<te-0.05 else v)) for a,b,m,v in tracks['ch']]
# ---------------- DRUM bait 2 - selesai: 12/8 pelan, sederhana dan tetap ----------------
# kick ketuk 1 & 3, snare/cross-stick ketuk 2 & 4, hi-hat atau ride 12 not rata per birama.
# Fill hanya di: setiap interlude -> bait, akhir birama 4 dan birama 8.  Tanpa ghost note, tanpa kick sisipan acak.
hits=[]; _hr=np.random.default_rng(5)
BELL={('v2',5):(0,),('v2',6):(0,6),('v2',7):(0,),('v2',8):(0,6,9),
      ('v3',5):(0,6),('v3',6):(0,6,11),('v3',7):(0,3,6,9),('v3',8):(0,6),
      ('i4',8):(0,),('v4',1):(0,),('v4',3):(0,6),('v4',5):(0,),('v4',6):(6,),('v4',7):(0,6),('v4',8):(0,9),
      ('v5',5):(0,3,6,9),('v5',6):(0,3,6,9,11),('v5',7):(0,3,6,9),('v5',8):(0,)}
def H(x,p,v): hits.append((x,p,v))
TRANS=[(6,'S',88),(7,'S',84),(7.5,'S',70),(8,'T1',92),(9,'T1',94),(10,'T2',96),(10.5,'T2',80),(11,'T3',104)]       # interlude -> bait
MID=[(9,'S',90),(10,'T1',92),(10.5,'T1',76),(11,'T3',100)]                                                          # birama 4 -> 5
END=[(10,'T1',86),(11,'T3',94)]                                                                                     # bait -> interlude
BIG=[(3,'S',70),(4,'S',74),(5,'S',78),(6,'T1',88),(7,'T1',90),(7.5,'T1',76),(8,'T1',92),(9,'T2',98),(10,'T2',98),(10.5,'T3',88),(11,'T3',108)]   # ke finale
for r,a0,b0 in REG:
    if r in('intro','v1'): continue
    for L in (range(1,9) if r[0]=='v' else [8]):
        x=a0+(12*(L-1) if r[0]=='v' else 0)+1; last=(x+6>=TOT-FLEN-1e-6)
        inter=r[0]=='i'; soft=r in('i4','v4'); lv=.84 if soft else 1.06 if r=='v5' else 1.0
        F=BIG if r=='i5' else TRANS if inter else MID if L==4 else END if L==8 and not last else []
        nf=int(F[0][0]) if F else 12
        if last: nf=3
        ride=soft or r=='i5' or (not inter and L>=5); xs=(r in('v2','v3') and L<=4)
        if r!='i2':
            for k in range(nf):
                if ride:                                                                   # badan ride + kubah (bell), polanya berganti tiap birama
                    if k in BELL.get((r,L),()): H(x+k,'RB',(88 if k%6==0 else 78)*lv)
                    else: H(x+k,'R',((86,62,72) if L%2 else (82,66,76))[k%3]*lv)
                elif k==11 and L in(1,3): H(x+k,'HO',80*lv)                              # buka, lalu menutup di ketuk 1 berikutnya
                elif k==5 and r=='i3': H(x+k,'HO',80*lv)
                else: H(x+k,'H',(90,74,80)[k%3]*lv)
            for k in(3,9):
                if k<nf: H(x+k,'XS' if xs else 'S',(92 if xs else 100)*lv)
            H(x,'K',106*lv)
            if not last and r!='i5': H(x+6,'K',100*lv)
            if not inter and L>=5 and nf>6 and not soft: H(x+5,'K',78*lv)
        else: H(x+6,'K',90)
        if r=='i5': H(x+6,'K',96); H(x+9,'K',100)
        for o,p_,v_ in F: H(x+o,p_,v_*(.9 if soft else 1))
        if last:
            for o,p_,v_ in((3,'S',94),(4,'T1',98),(4.5,'T2',86),(5,'T3',108)): H(x+o,p_,v_)
        c={('v2',1):84,('v2',5):86,('v3',1):88,('v3',5):92,('v4',1):70,('v5',1):102,('v5',5):100,('v5',7):92}.get((r,L))
        if c: H(x,'C1' if L==1 else 'C2',c)
FX=TOT-FLEN
for p_,v_ in(('C1',106),('C2',94),('K',112)): H(FX,p_,v_)
hits=[(float(T(G(x)))+float(np.clip(_hr.normal(0,.0015),-.003,.003)),p_,int(np.clip(v_+_hr.normal(0,1.5),1,122))) for x,p_,v_ in hits]
json.dump(hits,open(PFX+'hits.json','w'))
addn('cb',G(6),G(T00),37,30); addn('vc',G(10),G(T00),49,26)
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
TGT={'drums':-0.38,'strings':0,'horn':-1.5,'woodwind':-2.5,'trumpet':-3.0,'trombone':-3.5,'glock':-13.0,'bells':-9.0,'timp':-2.0,'celesta':-10.0,'harp':-9.0,'piano':-8.0,'perc':-6.5,'choir':-7.0,'organ':-8.0}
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
