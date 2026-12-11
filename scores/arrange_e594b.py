# BE 594 "Sai Roma Ho Imanuel" (Veni Emmanuel) -- E minor (G = do), 4/4, quarter = 85, 5 stanzas, Advent.
# v4: FULL SYMPHONY ORCHESTRA with a pop-orchestra colour, laid out like a printed orchestral score:
#   Woodwinds  Piccolo, Flute 1-2, Oboe 1-2, Clarinet 1-2 in Bb, Bassoon 1-2, Contrabassoon
#   Brass      Horn 1-4 in F, Trumpet 1-2 in Bb, Trombone 1-2, Tuba
#   Percussion Timpani, Bass drum + Cymbals, Glockenspiel, Tubular bells, Celesta; Harp; Piano (pop colour)
#   Strings    Violin I, Violin II, Viola, Violoncello, Contrabass
# Every note comes from the written SATB (doublings at the octave only).  Each stanza keeps its orchestral style:
#   1 Roma (Italian, cantabile)  2 Jerman (dark, chorale)  3 Korea (drama orchestra + pop piano)  4 Roma hushed  5 Jerman finale
# Also writes a LilyPond full score (concert-pitch input, transposing instruments printed in written pitch).
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_e594 import build
NV=5; PFX='em_'; BPM=85; q=60/BPM; LEAD=-2.4
V,REG,SEC,TOT=build(NV); RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-3); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
fac+=0.12*np.clip((grid-G(RG['intro'][1]-3))/3,0,1)*(grid<G(RG['intro'][1]))
fac+=0.40*np.clip((grid-G(TOT-7))/4,0,1)*(grid<FIN); fac=np.where(grid>=FIN,5/3,fac)
for _a,_b,_k,_r in SEC:                                 # ROMA (stanzas 1, 4): a small breath before each new line (Italian rubato)
    if _r in('v1','v4') and _k in(3,6,9,12): fac+=0.18*((grid>=G(_a+2))&(grid<G(_a+3)))
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def sect(s):
    if s<SEC[0][0]: return SEC[0]
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: return a,b,k,r
    return SEC[-1]
def stz(r): return 0 if r=='intro' else int(r[1:])
def line(k): return 1 if k<=3 else 2 if k<=6 else 3 if k<=9 else 4 if k<=12 else 5
def bib(x):                                            # beat in bar (the stanza pickup follows the intro directly)
    a,b,k,r=sect(x)
    r0=RG[r][0]; return (x-(r0+1))%4
# ---- written dynamics (per stanza, per line) with hairpins:  p .40  mp .48  mf .56  f .66  ff .76
P_,MP,MF,F_,FF=.40,.48,.56,.66,.76
DYN={0:[MF]*5,1:[P_,P_,MP,MP,MF],2:[MP,MP,MF,MF,F_],3:[MP,MF,MF,F_,F_],4:[P_,P_,MP,P_,MP],5:[F_,F_,F_,FF,FF]}
HAIR={0:[0,0,0,0,+1],1:[0,0,+1,0,-1],2:[0,+1,0,+1,0],3:[+1,+1,+1,0,+1],4:[0,0,0,-1,-1],5:[0,+1,+1,0,0]}
LR={1:(0,3.75),2:(3.75,6.75),3:(6.75,9.75),4:(9.75,12.75),5:(12.75,20)}
def dyn_at(s):
    a,b,k,r=sect(s); st=stz(r); L=5 if st==0 else line(k)
    if k in(3,6,9,12) and s-a>=3-1e-6 and st: L=min(5,L+1)          # the pickup belongs to the next line
    v=DYN[st][L-1]; rng=LR[L]; x=np.clip((k+(s-a)/4-rng[0])/max(1,rng[1]-rng[0]),0,1)
    h=HAIR[st][L-1]
    if h>0: nxt=DYN[st][L] if L<5 else v+0.06; v=v+(nxt-v)*x
    elif h<0: v=v-0.07*x
    return v
gx=np.arange(0,END_B+10,0.25); gd=uniform_filter1d(np.array([dyn_at(min(b-LEAD,TOT-0.01)) for b in gx]),size=9,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tracks={}
SCORE={}                                                # part -> [(beat_start, beat_end, midi, dyn)] for the printed full score
def addn(name,gs,ge,m,vel,score=True):
    tracks.setdefault(name,[]).append((T(gs),T(ge)+0.02,int(m),int(np.clip(vel,10,120))))
    if score: SCORE.setdefault(name,[]).append((gs-LEAD,ge-LEAD,int(m)))
def where(s): a,b,k,r=sect(s); return stz(r),k
def notes(v):
    for s,d,m in V[v]:
        ge=G(s+d) if s+d<TOT-1e-6 else END_B
        yield s,G(s),ge,m
def put(name,v,tr=0,a=1.0,when=lambda st,k: True,short=1.0):
    for s,gs,ge,m in notes(v):
        st,k=where(s)
        if when(st,k): addn(name,gs,gs+(ge-gs)*short if short<1 else ge,m+tr,(30+80*D(gs))*a+(0 if name=='piano' else 0))
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}

def L_(s0):
    a,b,k,r=sect(s0); st=stz(r)
    if st==0: return 5
    L=line(k)
    if k in(3,6,9,12) and s0-a>=3-1e-6: L+=1
    return L
STY={0:'intro',1:'roma',2:'jerman',3:'korea',4:'roma',5:'jerman'}
def P(name,v,tr=0,a=1.0,when=lambda st,L: True,lo=None,hi=None):
    """one orchestral part = one SATB voice (optionally at the octave), only where 'when' is true"""
    for s0,gs,ge,m in notes(v):
        st,k=where(s0); L=L_(s0); mm=m+tr
        if lo is not None and mm<lo: mm+=12
        if hi is not None and mm>hi: mm-=12
        if name in('vn2','va','vc','cb') and STY.get(st)=='jerman' and ge-gs>0.6: ge=gs+(ge-gs)*0.85     # German: slightly detached
        if when(st,L): addn(name,gs,ge,mm,(30+80*D(gs))*a)
R=lambda *sts: (lambda st,L: st in sts)
# ---------------- STRINGS (always) ----------------
P('vn1','S',a=0.85,when=lambda st,L: not (st in(1,4) and L<=2) and st!=3 and not (st==5 and L>=3))  # melody (solo winds sing first lines of 1 and 4)
P('vn1','S',12,a=0.7,when=lambda st,L: st==3 or (st==5 and L>=3))                                    # Korea / finale: violins I an octave up
P('vn1','A',12,a=0.5,when=lambda st,L: st in(1,4) and L<=2,hi=88)                                    # while the solo sings: violins I hold the alto 8va, soft
P('vn2','S',a=0.8,when=lambda st,L: st==3 or (st==5 and L>=3))                                       # Korea: violins II on the tune (octave with I)
P('vn2','A',a=0.72,when=lambda st,L: not (st==3 or (st==5 and L>=3)))
P('va','A',a=0.7,when=lambda st,L: st==3 or (st==5 and L>=3)); P('va','T',a=0.72,when=lambda st,L: not (st==3 or (st==5 and L>=3)))
P('vc','T',a=0.85,when=lambda st,L: st==3)                                                           # Korea: cellos sing the tenor line
P('vc','S',-12,a=0.9,when=lambda st,L: st==2 and L in(3,4))                                          # Jerman: cellos sing lines 3-4
P('vc','B',a=0.72,when=lambda st,L: st!=3 and not (st==2 and L in(3,4)))
P('cb','B',-12,a=0.7,lo=28)
# ---------------- WOODWINDS ----------------
P('ob1','S',a=0.9,when=lambda st,L: (st==1 and L<=2) or (st==4 and L==5) or (st==5))
P('cl1','S',a=0.9,when=lambda st,L: st==4 and L<=2)
P('fl1','S',12,a=0.4,when=lambda st,L: (st==1 and L==5) or (st==3 and L==5) or st==5,hi=96)
P('fl2','A',12,a=0.32,when=lambda st,L: st==5 and L>=3,hi=93)
P('picc','S',24,a=0.28,when=lambda st,L: st==5 and L==5,hi=105)
P('ob2','A',a=0.55,when=lambda st,L: st==5 or (st==1 and L>=3))
P('cl1','A',a=0.5,when=lambda st,L: (st in(1,4) and L>=3) or st==3 and L==5)
P('cl2','T',a=0.5,when=lambda st,L: (st in(1,4) and L>=3) or st==5)
P('bn1','T',a=0.55,when=lambda st,L: st in(2,5) or (st==1 and L==5))
P('bn2','B',a=0.55,when=lambda st,L: st in(2,5) or (st==1 and L==5))
P('cbn','B',-12,a=0.45,when=R(2,5),lo=28)
# ---------------- BRASS ----------------
P('hn1','S',a=0.85,when=lambda st,L: (st==2 and L<=2) or st==0)          # horn sings: stanza 2 lines 1-2 and the intro
P('hn1','A',a=0.6,when=lambda st,L: (st==2 and L>=3) or (st in(3,5) and L==5) or (st==1 and L==5))
P('hn2','A',a=0.6,when=lambda st,L: (st==2 and L<=2) or st==0 or st==5)
P('hn3','T',a=0.6,when=lambda st,L: st in(2,5) or st==0 or (st==3 and L==5) or (st==1 and L==5))
P('hn4','B',a=0.55,when=lambda st,L: st in(2,5) or st==0)
P('tp1','S',a=0.6,when=lambda st,L: st==5 and L>=3)
P('tp2','A',a=0.45,when=lambda st,L: st==5 and L==5)
P('tb1','T',a=0.55,when=lambda st,L: st==5 or (st==2 and L==5))
P('tb2','B',a=0.5,when=lambda st,L: st==5 or (st==2 and L==5))
P('tu','B',-12,a=0.5,when=lambda st,L: st==5 and L>=3,lo=28)
# ---------------- PIANO (pop colour: SATB chords in a gentle 8th pattern) -- Korea and finale refrain ----------------
for i8 in range(int(TOT*2)):
    x=i8*0.5; st,k=where(x)
    if not (st==3 or (st==5 and L_(x)==5)) or x>=TOT-3: continue
    c=voices_at(x); dv=D(G(x))
    if len(c)<4: continue
    if abs(x-round(x))<1e-6:                                    # on the beat: right hand S A T, left hand B (+ octave)
        for m in sorted({c['S'],c['A'],c['T']}): addn('pno',G(x),G(x)+0.9,m,30+40*dv)
        if bib(x) in(0,2): addn('pno',G(x),G(x)+1.9,c['B']-12 if c['B']-12>=28 else c['B'],34+40*dv); addn('pno',G(x),G(x)+1.9,c['B'],30+36*dv)
    else: addn('pno',G(x),G(x)+0.45,c['A'],22+28*dv)          # soft inner 8th (pop pulse)
# ---------------- HARP: rolled SATB chord at every line start (1, 3, 4; intro) ----------------
for a,b,k,r in SEC:
    st=stz(r)
    if st not in(0,1,3,4): continue
    for s0 in ([a] if (k in(1,13) and st) or (st==0 and k==13) else [])+([a] if k in(4,7,10) and st in(1,3,4) else []):
        c=voices_at(s0)
        if len(c)<4: continue
        ch=sorted({c['B'],c['T'],c['A'],c['S']}); dv=D(G(s0))
        for j,m in enumerate(ch): addn('hp',G(s0)+j*0.12,G(s0)+3.5,m,34+40*dv)
# ---------------- CELESTA / GLOCKENSPIEL / BELLS ----------------
for xi in range(int(TOT)):
    x=float(xi); c=voices_at(x); st,k=where(x)
    if len(c)<3: continue
    if (st==1 and L_(x)==5) or (st==4 and L_(x)<=2):
        up=sorted({c[v]+12 for v in ('A','T','S') if v in c and c[v]+12<=90}); addn('cel',G(x),G(x)+0.9,up[xi%len(up)],(22+34*D(G(x))))
for s0,d0,m0 in V['S']:
    st,k=where(s0)
    if ((st==3 and L_(s0)==5) or (st==5 and L_(s0) in(3,4))) and abs(bib(s0))<1e-6 and k!=19: addn('glk',G(s0),G(s0)+1.0,m0+12,34+30*D(G(s0)))
for a,b,k,r in SEC:
    st=stz(r)
    if (st==1 and k==1) or (st==5 and k in(13,14)) or (st==0 and k==13):
        c=voices_at(a)
        if 'S' in c: addn('bel',G(a)-0.057/q,G(a)+3,c['S'],62*D(G(a))+20)
for m_ in (52,64): addn('bel',FIN-0.057/q,END_B,m_,72)
# ---------------- TIMPANI + BASS DRUM / CYMBALS ----------------
TIMP=[]
PAT={1:[],2:[(13,0,50)],3:[(6,0,40),(13,0,50),(14,0,47)],4:[],5:[(6,0,40),(9,0,50),(13,0,50),(14,0,47),(16,0,40)],0:[(13,0,50),(14,0,47),(16,0,40)]}
for a,b,k,r in SEC:
    st=stz(r); z={0:0.32,1:0.26,2:0.30,3:0.34,4:0.26,5:0.40}[st]
    for kk,off,m in PAT[st]:
        if k==kk: TIMP+=[(G(a+off),m,z)]
    if k==19 and b<TOT-1e-6 and st in(1,2,3,5,0): TIMP+=[(G(a),40,z)]
TIMP+=[(FIN,40,0.46)]
for b,m,g in TIMP: SCORE.setdefault('tim',[]).append((b-LEAD,b-LEAD+1,m))
PERC=[]                                                          # (G-beat, 'bd'|'cym', gain): finale refrain only, soft
for a,b,k,r in SEC:
    if stz(r)==5 and k in(13,14): PERC+=[(G(a),'bd',0.30)]+([(G(a),'cym',0.22)] if k==13 else [])
PERC+=[(FIN,'bd',0.34),(FIN,'cym',0.24)]
for b,kind,g in PERC: SCORE.setdefault('perc',[]).append((b-LEAD,b-LEAD+1,{'bd':43,'cym':49}[kind]))

# ---- sub bass (one octave below the bass line, round)
bn=[]
for s,d,m in V['B']:
    mb=m-12
    while mb>40: mb-=12
    gs=G(s); ge=G(s+d) if s+d<TOT-1e-6 else END_B
    if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
    else: bn.append((T(gs),T(ge),mb,0.25+0.75*D(gs)))
import pickle; pickle.dump({'SCORE':SCORE,'SEC':SEC,'REG':REG,'TOT':TOT,'DYN':DYN,'HAIR':HAIR,'BPM':BPM},open(PFX+'score.pkl','wb'))
if os.environ.get('SCORE_ONLY'): sys.exit(0)
# ---- render
end_last=T(END_B)+2.2; n_tot=int((end_last+4)*SR)
marks=[('intro',T(G(RG['intro'][0])))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
import piano_sal, vengine
ST={}
ST['bass']=sub_bass_round(sorted(bn),n_tot,bright=True)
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
    so+=vrend(nm,s1,-pan*0.8,release=0.8,even=0.7,legato=True); vv+=vrend(nm,s2,pan,release=0.5,even=0.7,legato=True)
cbx=vrend('cb','cb',0.2,release=0.5,even=0.7,legato=True)
st_=so/rms(so)*0.7+vv/rms(vv)*0.6+cbx/(rms(cbx)+1e-9)*0.25
st_=bp(st_,lo=30,hi=16000); st_=biquad(st_,'peak',300,-2.0,0.8); st_=biquad(st_,'peak',3500,2.0,0.9); ST['strings']=biquad(st_,'high',7000,3.0); ST['strings']*=0.04/rms(ST['strings'])
ww=lambda nm,smp,pan,g=1.0: vrend(nm,smp,pan,g,release=0.3,even=True,legato=True)
ST['woodwind']=ww('picc','fl',-0.2,0.7)+ww('fl1','fl',-0.15)+ww('fl2','fl',-0.1,0.8)+ww('ob1','ob',-0.05)+ww('ob2','ob',0.0,0.8)+ww('cl1','cl',0.1)+ww('cl2','cl',0.15,0.8)+ww('bn1','bsn',0.15)+ww('bn2','bsn',0.2,0.9)+ww('cbn','bsn',0.2,0.6)
ST['horn']=sum(vrend(n,'hn',p,release=0.35,even=True,legato=True) for n,p in (('hn1',-0.35),('hn2',-0.3),('hn3',-0.25),('hn4',-0.2)))
ST['trumpet']=vrend('tp1','tp',0.12,release=0.35,even=True,legato=True)+vrend('tp2','tp',0.16,0.8,release=0.35,even=True,legato=True)
ST['trombone']=vrend('tb1','tb',0.25,release=0.3,even=True,legato=True)+vrend('tb2','tb',0.3,release=0.3,even=True,legato=True)+vrend('tu','tu',0.3,release=0.3,even=True,legato=True)
ST['harp']=vrend('hp','harp',-0.2,release=1.5)
ST['piano']=piano_sal.render(tracks.get('pno',[]),n_tot); ST['piano']=biquad(biquad(ST['piano'],'peak',220,-2.5,0.8),'high',7000,2.5)
print('orchestra',flush=True)
for nm,prog,key in (('glk',9,'glock'),('bel',14,'bells'),('cel',8,'celesta')):
    o=render_stem(PFX+nm+'.wav',[dict(prog=prog,pan=0.15,notes=tracks.get(nm,[]))],n_tot); os.remove(PFX+nm+'.wav'); ST[key]=o if o is not None else np.zeros((n_tot,2),np.float32)
pb=np.zeros((n_tot,2),np.float32)
for i,(b,m,g) in enumerate(TIMP): add(pb,timp_sample(m,'v4' if g>=0.45 else 'v3',1+i%2),T(b)-0.004,g*(0.6+0.5*D(b)))
ST['timp']=bp(pb,lo=35)
def ld(f):
    x,sr=sf.read('vsco/Percussion/'+f,always_2d=True,dtype='float32')
    if sr!=SR: x=resample(x,int(len(x)*SR/sr),axis=0).astype(np.float32)
    return np.repeat(x,2,1) if x.shape[1]==1 else x
BD=ld('BDrumNewhit_v3_rr1_Sum.wav'); CY=bp(ld('cymbal-crash1_mf_rr1.wav'),hi=9000)
pp=np.zeros((n_tot,2),np.float32)
for b,kind,g in PERC: x=BD if kind=='bd' else CY; add(pp,x*(g/(np.abs(x).max()+1e-9)),T(b)-0.004)
ST['perc']=pp
for k,x in ST.items(): sf.write(PFX+k+'.wav',x.astype(np.float32),SR,subtype='FLOAT')
# ---- mix: loudness relative to the piano, church reverb, sub bass -0.5 dB vs the rest (RMS), gentle master
TGT={'strings':0,'horn':-4.0,'woodwind':-4.0,'trumpet':-6.0,'trombone':-7.0,'glock':-16.0,'bells':-11.0,'timp':-3.0,'celesta':-12.0,'harp':-9.0,'piano':-8.0,'perc':-12.0}
WETS={'harp':0.5,'perc':0.5,'pizz':0.5,'celesta':0.55,'choir':0.6,'glock':0.5,'bells':0.55,'timp':0.45,'strings':0.6,'organ':0.5,'gorg':0.5,'pedal':0.4,'piano':0.3,'horn':0.5,'woodwind':0.45,'trumpet':0.5,'trombone':0.5,'bass':0.08}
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
bb=bb*(rms(rest[act])*10**(float(os.environ.get('BASS_REL','1.0'))/20)/rms(bb[act])); out+=0.85*bb+0.08*wet(bb)
out=biquad(out,'low',90,0.5); out=biquad(out,'peak',250,-3,0.8); out=biquad(out,'peak',3000,2.5,0.8); out=biquad(out,'high',6000,3.0)   # clear, not muffled
e=np.maximum(uniform_filter1d((out**2).mean(1),int(1.5*SR)),1e-12); refl=np.percentile(e[e>1e-9],70)
out*=uniform_filter1d(np.clip((e/refl)**(-0.05),0.88,1.2),int(2*SR)).astype(np.float32)[:,None]
t=np.arange(n_tot)/SR; f0,f1=T(FIN),T(END_B); w=t>=f0
gf=np.ones(n_tot,np.float32); gf[w]=10**(-20*np.clip((t[w]-f0)/(f1-f0+0.6),0,1)**1.3/20); out*=gf[:,None]
out=out[:int(end_last*SR)]; fo=int(2.5*SR); out[-fo:]*=(np.linspace(1,0,fo)**2)[:,None]
out*=10**((-20.0-loud(out))/20); sf.write(PFX+'full.wav',out,SR,subtype='FLOAT'); export_mp3(out,sys.argv[1] if len(sys.argv)>1 else PFX+'out.mp3')
