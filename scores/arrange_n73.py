# BL 73 "Ndang Tadingkononku Ho (1)" -- B flat major (Bes = do), 2/4, quarter = 84, 7 stanzas.
# Full symphony orchestra (same setting as BE 594 v4): woodwinds incl. piccolo/contrabassoon, 4 horns, 2 trumpets,
# 2 trombones, tuba, timpani, bass drum/cymbals, glockenspiel, bells, celesta, harp, piano (pop colour), strings.
# One stanza = A (bars 1-9) twice + B (bars 10-17).  Intro = B.  Interlude = bars 14-17 between stanzas.
# All harmony from the SATB; additions only in the spaces (8th-note woodwind fills on held notes = chord tones).
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_n73 import build
NV=7; PFX='nt_'; BPM=84; q=60/BPM; LEAD=0.6
V,REG,SEC,TOT=build(NV); RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-2); END_B=FIN+2.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
def stretch(b0,b1,amt): global fac; fac+=amt*((grid>=G(b0))&(grid<G(b1)))
for a,b,k,r in SEC:
    if k==17 and r!='v7': stretch(a+1,a+2,0.10)                  # small breath before the next stanza
    if k==109 and r in('v2','v4','v6'): stretch(a+1,a+2,0.10)
    if k==9 and r=='v6': stretch(a+1,a+2,0.06)
fac+=0.35*np.clip((grid-G(TOT-6))/4,0,1)*(grid<FIN); fac=np.where(grid>=FIN,2.5,fac)   # final chord = 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def sect(s):
    if s<SEC[0][0]: return SEC[0]
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: return a,b,k,r
    return SEC[-1]
def stz(r): return 0 if r=='intro' else int(r[1:]) if r[0]=='v' else 20+int(r[1:])
def line(k): return 1 if k<=4 else 2 if k<=9 else 5 if k<=13 else 6 if k<=17 else 3 if k<=104 else 4
def bib(x): return x%2
P_,MP,MF,F_,FF=.40,.48,.56,.66,.76
DYN={0:[MF]*4+[MP,MF],1:[MP,MP,MP,MF,MF,MP],2:[P_,P_,P_,MP,MP,P_],3:[MF,MF,MF,F_,F_,MF],4:[MP,MP,MP,MP,MF,MP],
     5:[F_,F_,F_,F_,FF,F_],6:[P_,P_,MP,MP,MF,MF],7:[F_,F_,FF,FF,FF,FF],
     22:[MP]*6,23:[MP]*6,24:[MF]*6,25:[MP]*6,26:[MF]*6,27:[MF]*6}
HAIR={0:[0]*4+[+1,0],1:[0,0,0,+1,0,0],2:[0,0,+1,0,0,0],3:[0,0,+1,0,0,-1],4:[0,0,0,+1,0,0],5:[0,0,0,+1,0,-1],6:[0,0,+1,+1,0,+1],7:[0,+1,0,0,0,0],
      22:[0]*6,23:[0]*6,24:[0]*5+[+1],25:[0]*5+[-1],26:[0]*5+[+1],27:[0]*5+[+1]}
NXT={22:2,23:3,24:4,25:5,26:6,27:7}
LSPAN={}                                                       # (region, line) -> (start beat, end beat)
for a,b,k,r in SEC:
    key=(r,line(k)); s0,e0=LSPAN.get(key,(a,b)); LSPAN[key]=(min(s0,a),max(e0,b))
def L_(s0): a,b,k,r=sect(s0); return line(k)
def dyn_at(s):
    a,b,k,r=sect(s); st=stz(r); L=line(k); v=DYN[st][L-1]; h=HAIR[st][L-1]
    s0,e0=LSPAN[(r,L)]; x=np.clip((s-s0)/max(1,e0-s0),0,1)
    if h>0:
        if L<6: nxt=DYN[st][L]
        else: nxt=DYN[NXT[st]][0] if st in NXT else DYN[st+21][5] if st+21 in DYN else v+0.06
        v=v+(nxt-v)*x
    elif h<0: v=v-0.07*x
    return v
gx=np.arange(0,END_B+10,0.25); gd=uniform_filter1d(np.array([dyn_at(min(b-LEAD,TOT-0.01)) for b in gx]),size=7,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tracks={}; SCORE={}
def addn(name,gs,ge,m,vel,score=True):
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
        st,k=where(s0); L=line(k); mm=m+tr
        if lo is not None and mm<lo: mm+=12
        if hi is not None and mm>hi: mm-=12
        if when(st,L): addn(name,gs,ge,mm,(30+80*D(gs))*a)
# ---------------- melody plan: who sings the tune (st, line) ----------------
LEADS={0:{5:'hn1',6:'vn1'},1:dict.fromkeys(range(1,7),'vn1'),2:{1:'cl1',2:'cl1',3:'fl1',4:'fl1',5:'vn1',6:'vn1'},
       3:{1:'hn1',2:'hn1',3:'vn1',4:'vn1',5:'vn1',6:'vn1'},4:{1:'ob1',2:'ob1',3:'vc',4:'vc',5:'vn1',6:'vn1'},
       5:{1:'tp1',2:'tp1',3:'vn1',4:'vn1',5:'tp1',6:'tp1'},6:{1:'fl1',2:'fl1',3:'vn1',4:'vn1',5:'vn1',6:'vn1'},
       7:dict.fromkeys(range(1,7),'vn1'),22:{6:'ob1'},23:{6:'fl1'},24:{6:'cl1'},25:{6:'vn1'},26:{6:'hn1'},27:{6:'tp1'}}
def lead(st,L): return LEADS.get(st,{}).get(L)
HI8=lambda st,L: st==7 or (st==5 and L>=5) or (st==3 and L>=5)        # violins I an octave up
# ---------------- STRINGS ----------------
P('vn1','S',a=0.85,when=lambda st,L: lead(st,L)=='vn1' and not HI8(st,L))
P('vn1','S',12,a=0.7,when=lambda st,L: HI8(st,L))
P('vn1','A',12,a=0.42,when=lambda st,L: lead(st,L) not in('vn1',None) and lead(st,L)!='tp1' and not HI8(st,L),hi=86)
P('vn1','S',a=0.6,when=lambda st,L: lead(st,L)=='tp1' and not HI8(st,L))
P('vn2','S',a=0.75,when=lambda st,L: HI8(st,L))
P('vn2','A',a=0.7,when=lambda st,L: not HI8(st,L))
P('va','A',a=0.65,when=lambda st,L: HI8(st,L)); P('va','T',a=0.7,when=lambda st,L: not HI8(st,L))
P('vc','S',-12,a=0.9,when=lambda st,L: lead(st,L)=='vc')
P('vc','T',a=0.75,when=lambda st,L: (st==25 or (st==7 and L>=5)))                      # cellos sing the tenor in i5 and the finale refrain
P('vc','B',a=0.72,when=lambda st,L: lead(st,L)!='vc' and not (st==25 or (st==7 and L>=5)))
P('cb','B',-12,a=0.7,lo=28,when=lambda st,L: not (st in(2,6) and L<=2))
P('cb','B',-12,a=0.45,lo=28,when=lambda st,L: st in(2,6) and L<=2)
# ---------------- WOODWINDS ----------------
for nm in ('ob1','cl1','fl1'): P(nm,'S',a=0.9,when=lambda st,L,nm=nm: lead(st,L)==nm)
P('fl1','S',12,a=0.42,when=lambda st,L: (st==3 and L>=5) or (st==7 and L>=3) or (st==5 and L>=5),hi=96)
P('picc','S',24,a=0.26,when=lambda st,L: st==7 and L>=5,hi=105)
P('fl2','A',12,a=0.32,when=lambda st,L: st==7 and L>=3,hi=93)
P('ob1','S',a=0.5,when=lambda st,L: st==7 and L<=4)
P('ob2','A',a=0.52,when=lambda st,L: st in(5,7) or (st==3 and L>=3))
P('cl1','A',a=0.5,when=lambda st,L: (st in(3,5,7) or (st==4 and L>=5) or (st==1 and L>=5)) and lead(st,L)!='cl1')
P('cl2','T',a=0.5,when=lambda st,L: st in(3,5,7) or (st==4 and L>=5) or (st==1 and L>=5) or st==24)
P('bn1','T',a=0.55,when=lambda st,L: st in(3,5,7) or st==0 or (st==2 and L>=5))
P('bn2','B',a=0.55,when=lambda st,L: st in(3,5,7) or st==0 or (st==2 and L>=5))
P('cbn','B',-12,a=0.45,when=lambda st,L: st==7 or (st==5 and L>=5),lo=28)
# ---------------- BRASS ----------------
P('hn1','S',a=0.85,when=lambda st,L: lead(st,L)=='hn1')
P('hn1','S',a=0.5,when=lambda st,L: st==7 and L<=2)
P('hn1','A',a=0.55,when=lambda st,L: lead(st,L)!='hn1' and (st in(3,5) or (st==7 and L>=3) or st in(25,27)))
P('hn2','A',a=0.55,when=lambda st,L: st in(0,1,3,5,7,26,27) and not (st==1 and L<=2))
P('hn3','T',a=0.55,when=lambda st,L: st in(0,1,3,5,7,25,26,27) and not (st==1 and L<=2))
P('hn4','B',a=0.5,when=lambda st,L: st in(0,1,3,5,7,26,27) and not (st==1 and L<=2))
P('tp1','S',a=0.75,when=lambda st,L: lead(st,L)=='tp1')
P('tp1','S',a=0.6,when=lambda st,L: st==7 and L>=3)
P('tp2','A',a=0.45,when=lambda st,L: (st==7 and L>=5) or (st==5 and L>=5))
P('tb1','T',a=0.52,when=lambda st,L: (st==5 and L>=3) or st==7 or st==27)
P('tb2','B',a=0.5,when=lambda st,L: (st==5 and L>=3) or st==7 or st==27)
P('tu','B',-12,a=0.5,when=lambda st,L: (st==5 and L>=5) or (st==7 and L>=3),lo=28)
# ---------------- FILLS: on every held melody note (2 beats), a soft 2-note woodwind figure on beat 2 (chord tones) ----------------
FILL={0:'fl1',1:'fl1',2:'cel',3:'fl2',4:'fl1',5:'glk',6:'fl2',7:'picc',22:'fl1',23:'cl1',24:'fl1',25:'fl1',26:'cl1',27:'fl1'}
for s0,d0,m0 in V['S']:
    st,k=where(s0)
    if d0<2-1e-6 or s0>=TOT-2-1e-6: continue
    if st==7 and k in(13,17): continue
    nm=FILL[st]
    if lead(st,line(k))==nm: nm='fl2'
    c=voices_at(s0+1); pcs={c[v]%12 for v in c}
    up=[m for m in range(m0+1,m0+12) if m%12 in pcs][-2:]
    if len(up)<2: continue
    tr=12 if nm in('picc',) else 0
    dv=D(G(s0+1))
    for j,mm in enumerate(reversed(up)): addn(nm,G(s0+1+0.5*j),G(s0+1+0.5*j)+0.48,mm+tr,(26+52*dv)*(0.8 if nm=='glk' else 1))
# ---------------- PIANO (pop colour) ----------------
for i8 in range(int(TOT*2)):
    x=i8*0.5; st,k=where(x); L=line(k)
    if not ((st==4 and L>=3) or (st in(5,7) and L>=5)) or x>=TOT-2: continue
    c=voices_at(x); dv=D(G(x))
    if len(c)<4: continue
    if abs(x-round(x))<1e-6:
        for m in sorted({c['S'],c['A'],c['T']}): addn('pno',G(x),G(x)+0.9,m,30+40*dv)
        if bib(x)<1e-6: addn('pno',G(x),G(x)+1.9,c['B']-12 if c['B']-12>=28 else c['B'],34+40*dv); addn('pno',G(x),G(x)+1.9,c['B'],30+36*dv)
    else: addn('pno',G(x),G(x)+0.45,c['A'],22+28*dv)
# ---------------- HARP: rolled chord at line starts in the soft stanzas ----------------
for a,b,k,r in SEC:
    st=stz(r)
    if st not in(0,2,4,6,22,24,26) or k not in(1,5,101,105,10,14): continue
    c=voices_at(a); ch=sorted({c[v] for v in c}); dv=D(G(a))
    for j,m in enumerate(ch): addn('hp',G(a)+j*0.12,G(a)+3.5,m,34+40*dv)
# ---------------- CELESTA / GLOCKENSPIEL / BELLS ----------------
for xi in range(int(TOT)):
    x=float(xi); c=voices_at(x); st,k=where(x); L=line(k)
    if len(c)<3: continue
    if (st==2 and L>=3 and L<=4) or (st==6 and L<=2):
        up=sorted({c[v]+12 for v in ('A','T','S') if v in c and c[v]+12<=91}); addn('cel',G(x),G(x)+0.9,up[xi%len(up)],(22+34*D(G(x))))
for s0,d0,m0 in V['S']:
    st,k=where(s0); L=line(k)
    if ((st==3 and L>=5) or (st==7 and L>=5)) and bib(s0)<1e-6 and s0<TOT-2: addn('glk',G(s0),G(s0)+1.0,m0+12,34+30*D(G(s0)))
for a,b,k,r in SEC:
    st=stz(r)
    if (st==7 and k in(1,10,14)) or (st==0 and k==10) or (st==5 and k==10):
        c=voices_at(a); addn('bel',G(a)-0.057/q,G(a)+3,c['S'],62*D(G(a))+20)
for m_ in (58,70): addn('bel',FIN-0.057/q,END_B,m_,72)
# ---------------- TIMPANI (no rolls) + BASS DRUM / CYMBALS ----------------
def tpitch(m):
    m=m%12+36
    while m<41: m+=12
    return m
TIMP=[]
PAT={0:[10,14,17],3:[10,14,17],5:[1,5,101,105,10,12,14,16,17],7:[1,5,7,101,105,107,10,12,14,16],25:[14,16],27:[14,16,17]}
ZG={0:0.32,3:0.32,5:0.40,7:0.42,25:0.30,27:0.36}
for a,b,k,r in SEC:
    st=stz(r)
    if k in PAT.get(st,[]): TIMP+=[(G(a),tpitch(voices_at(a)['B']),ZG[st])]
TIMP+=[(FIN,46,0.46)]
for b,m,g in TIMP: SCORE.setdefault('tim',[]).append((b-LEAD,b-LEAD+1,m))
PERC=[]
for a,b,k,r in SEC:
    if stz(r)==7 and k in(10,14): PERC+=[(G(a),'bd',0.30)]+([(G(a),'cym',0.22)] if k==14 else [])
PERC+=[(FIN,'bd',0.34),(FIN,'cym',0.24)]
for b,kind,g in PERC: SCORE.setdefault('perc',[]).append((b-LEAD,b-LEAD+1,{'bd':43,'cym':49}[kind]))
bn=[]
for s,d,m in V['B']:
    mb=m-12
    while mb>40: mb-=12
    gs=G(s); ge=G(s+d) if s+d<TOT-1e-6 else END_B
    if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
    else: bn.append((T(gs),T(ge),mb,0.25+0.75*D(gs)))
LETTER={}
for (r,L),(s0,e0) in LSPAN.items(): LETTER[s0]=(stz(r),L)
import pickle; pickle.dump({'SCORE':SCORE,'SEC':SEC,'REG':REG,'TOT':TOT,'DYN':DYN,'HAIR':HAIR,'BPM':BPM,'LINES':LETTER},open(PFX+'score.pkl','wb'))
_vt={}
for a,b,k,r in SEC:
    if r[0]=='v' and k in(1,5,101,105,10,14): _vt.setdefault(r[1:],[]).append(round(float(T(G(a))),2))
json.dump({'v':_vt},open(PFX+'times.json','w'))
print({k:len(v) for k,v in SCORE.items()})
if os.environ.get('SCORE_ONLY'): sys.exit(0)
# ---- render
end_last=T(END_B)+2.2; n_tot=int((end_last+4)*SR)
marks=[(n,T(G(a))) for n,a,b in REG]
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
