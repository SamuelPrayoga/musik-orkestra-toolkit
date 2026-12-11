# BE 594 "Sai Roma Ho Imanuel" (Veni Emmanuel) -- E minor (G = do), 4/4, quarter = 83, 5 stanzas, Advent, solemn.
# Real symphony orchestra only (no organ, no piano, no choir): strings (Sonatina + VSCO, bright), woodwinds, horns,
# trumpet and trombone in the last stanza, timpani, tubular bells, glockenspiel, celesta, pizzicato, round sub bass.
# Every stanza has its own lead per line and its own texture:
# v3: three ORCHESTRA styles, always on the written SATB (only octave doublings, colour, articulation, dynamics):
#   ROMA (1, 4): Italian orchestra -- cantabile oboe/clarinet and violins, warm legato strings, small breaths (rubato) at line ends
#   JERMAN (2, 5): German orchestra -- dark and rich: horn/bassoon/trombone chorale on the inner voices, slightly detached strings
#   KOREA (3): Korean drama orchestra -- lush violins in octaves, cellos sing the tenor line, swelling dynamics, celesta/glockenspiel
# 1 clarinet -> oboe -> violins, celesta in the refrain (mysterious, p)
# 2 cellos sing -> horn -> violins with a soft flute octave, pizzicato basses (warmer, mp-mf)
# 3 violins -> oboe -> clarinet, horns + woodwind chords, glockenspiel in the refrain (mf-f)
# 4 hushed: horn -> violins, celesta, pizzicato, no timpani (p)
# 5 violins in octaves, trumpet sings the refrain, trombones, bells on "Las ma roham", timpani (f-ff)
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
def addn(name,gs,ge,m,vel): tracks.setdefault(name,[]).append((T(gs),T(ge)+0.02,int(m),int(np.clip(vel,10,120))))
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
def L_(s0):                                             # line of a note (pickups belong to the next line)
    a,b,k,r=sect(s0); st=stz(r)
    if st==0: return 5
    L=line(k)
    if k in(3,6,9,12) and s0-a>=3-1e-6: L+=1
    return L
LEADS={0:['hn']*5,1:['ob','ob','vln','vln','vln'],2:['hn','hn','vcm','vcm','vln'],3:['vln','vln','vlo','vlo','vlo'],4:['cl','cl','vln','vln','ob'],5:['vlo','vlo','tp','tp','tp']}
def lead_of(s0): return LEADS[where(s0)[0]][L_(s0)-1]
def putL(name,v,tr=0,a=1.0,when=lambda st,L: True):
    for s0,gs,ge,m in notes(v):
        st,k=where(s0)
        if name in('vln2','vla','vc') and STY.get(st)=='jerman' and ge-gs>0.6: ge=gs+(ge-gs)*0.85   # German: slightly detached
        if when(st,L_(s0)): addn(name,gs,ge,m+tr,(30+80*D(gs))*a)
# melody
putL('cl','S',a=0.9,when=lambda st,L: LEADS[st][L-1]=='cl')
putL('ob','S',a=0.9,when=lambda st,L: LEADS[st][L-1]=='ob')
putL('hn','S',a=0.85,when=lambda st,L: LEADS[st][L-1]=='hn')
putL('vcm','S',-12,a=0.95,when=lambda st,L: LEADS[st][L-1]=='vcm')
putL('vln1','S',a=0.85,when=lambda st,L: LEADS[st][L-1] in('vln','vlo','tp'))
putL('vlo','S',12,a=0.55,when=lambda st,L: LEADS[st][L-1]=='vlo' or (st==5 and L==5))
putL('tp','S',a=0.6,when=lambda st,L: LEADS[st][L-1]=='tp')
putL('fl','S',12,a=0.28,when=lambda st,L: st==2 and L==5)                       # flute only a soft octave colour
# harmony
STY={0:'intro',1:'roma',2:'jerman',3:'korea',4:'roma',5:'jerman'}
putL('vln2','A',a=0.72); putL('vla','T',a=0.72); putL('vc','B',a=0.72)
def in_drone(x): return False
putL('bsn','B',a=0.55,when=lambda st,L: STY[st]=='jerman')                         # German: bassoons + horns + trombones carry the inner voices
putL('cl','A',a=0.5,when=lambda st,L: STY[st]=='roma' and L>=3); putL('fl','A',12,a=0.22,when=lambda st,L: st==3 and L==5)
for v_ in ('A','T'): putL('hn',v_,a=0.6,when=lambda st,L: STY[st]=='jerman' or (st==3 and L==5) or (st==1 and L==5) or st==0)
putL('bsn','T',a=0.5,when=lambda st,L: STY[st]=='jerman'); putL('tb','T',a=0.55,when=lambda st,L: st==5 or (st==2 and L==5)); putL('tb','B',a=0.5,when=lambda st,L: st==5 and L>=3)
putL('tp','A',a=0.45,when=lambda st,L: st==5 and L==5)
# pizzicato basses on every beat (stanzas 2 and 4)
for xi in range(int(TOT)):
    x=float(xi); c=voices_at(x); st,k=where(x)
    if st==2 and 'B' in c:
        addn('pizz',G(x),G(x)+0.35,c['B'],(40+50*D(G(x))))
putL('vcm','T',a=0.85,when=lambda st,L: STY[st]=='korea')                           # Korea: cellos sing the tenor line
# celesta: soft quarter-note broken chords, high, on the beat -- stanza 1 refrain, stanza 4 lines 1-2
for xi in range(int(TOT)):
    x=float(xi); c=voices_at(x); st,k=where(x)
    if len(c)<3: continue
    if (st==1 and L_(x)==5) or (st==4 and L_(x)<=2):
        up=sorted({c[v]+12 for v in ('A','T','S') if v in c and c[v]+12<=90}); addn('celesta',G(x),G(x)+0.9,up[xi%len(up)],(22+34*D(G(x))))
# glockenspiel: melody 8va on bar downbeats -- stanza 3 refrain, stanza 5 lines 3-4
for s0,d0,m0 in V['S']:
    st,k=where(s0)
    if ((st==3 and L_(s0)==5) or (st==5 and L_(s0) in(3,4))) and abs(bib(s0))<1e-6 and k!=19: addn('glock',G(s0),G(s0)+1.0,m0+12,34+30*D(G(s0)))
# tubular bells: stanza 1 first downbeat, "Las ma roham" (bars 13 and 14) in stanza 5 and the intro, final chord
for a,b,k,r in SEC:
    st=stz(r)
    if (st==1 and k==1) or (st==5 and k in(13,14)) or (st==0 and k==13):
        c=voices_at(a)
        if 'S' in c: addn('bells',G(a)-0.057/q,G(a)+3,c['S'],62*D(G(a))+20)
for m_ in (52,64): addn('bells',FIN-0.057/q,END_B,m_,72)
# timpani (E2 40, G2 43, A2 45, B2 47, D3 50): single strokes on cadences and on "Las ma roham", felt, never loud; no rolls
TIMP=[]
PAT={1:[],2:[(13,0,50)],3:[(6,0,40),(13,0,50),(14,0,47)],4:[],5:[(6,0,40),(9,0,50),(13,0,50),(14,0,47),(16,0,40)],0:[(13,0,50),(14,0,47),(16,0,40)]}
for a,b,k,r in SEC:
    st=stz(r); z={0:0.32,1:0.26,2:0.30,3:0.34,4:0.26,5:0.40}[st]
    for kk,off,m in PAT[st]:
        if k==kk: TIMP+=[(G(a+off),m,z)]
    if k==19 and b<TOT-1e-6 and st in(1,2,3,5,0): TIMP+=[(G(a),40,z)]
TIMP+=[(FIN,40,0.46)]
# ---- sub bass (one octave below the bass line, round)
bn=[]
for s,d,m in V['B']:
    if in_drone(s): m=40
    mb=m-12
    while mb>40: mb-=12
    gs=G(s); ge=G(s+d) if s+d<TOT-1e-6 else END_B
    if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
    else: bn.append((T(gs),T(ge),mb,(0.25+0.75*D(gs))*(0.6 if in_drone(s) else 1.0)))   # lighter under the Roma drone (not muffled)
# ---- render
end_last=T(END_B)+2.2; n_tot=int((end_last+4)*SR)
marks=[('intro',T(G(RG['intro'][0])))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
import piano_sal, vengine
ST={}
b_=sub_bass_round(sorted(bn),n_tot,bright=True); ST['bass']=b_
def vrend(nm,smp,pan,g=1.0,**kw): return vengine.render(smp,[(a,b,p,v/127,(v/127)**1.3) for a,b,p,v in tracks.get(nm,[])],n_tot,pan=pan,**kw)*g
# strings: Sonatina hall sections + VSCO sections, legato, bright (no dull pad)
so=np.zeros((n_tot,2),np.float32); vv=np.zeros((n_tot,2),np.float32)
for nm,s1,s2,pan in (('vln1','svn1','vln',-0.45),('vln2','svn2','vln',0.4),('vla','sva','vla',0.2),('vc','svc','vc',0.1),('vlo','svn1','vln',-0.5),('vcm','svc','vc',0.0)):
    if nm in tracks:
        so+=vrend(nm,s1,-pan*0.8,release=0.8,even=0.7,legato=True); vv+=vrend(nm,s2,pan,release=0.5,even=0.7,legato=True)
st_=so/rms(so)*0.7+vv/rms(vv)*0.6; st_=bp(st_,lo=40,hi=16000); st_=biquad(st_,'peak',300,-2.0,0.8); st_=biquad(st_,'peak',3500,2.0,0.9); ST['strings']=biquad(st_,'high',7000,3.0); ST['strings']*=0.04/rms(ST['strings'])
ST['horn']=vrend('hn','hn',-0.3,release=0.35,even=True,legato=True)
ST['woodwind']=vrend('fl','fl',-0.15,release=0.3,even=True,legato=True)+vrend('ob','ob',-0.05,release=0.3,even=True,legato=True)+vrend('cl','cl',0.1,release=0.3,even=True,legato=True)+vrend('bsn','bsn',0.15,release=0.2,even=True,legato=True)
ST['trumpet']=vrend('tp','tp',0.12,release=0.35,even=True,legato=True); ST['trombone']=vrend('tb','tb',0.25,release=0.3,even=True,legato=True)
print('orchestra',flush=True)
tracks['pizz']=[(a-0.022,b,m,v) for a,b,m,v in tracks.get('pizz',[])]
for nm,prog in (('glock',9),('bells',14),('celesta',8),('pizz',45)):
    o=render_stem(PFX+nm+'.wav',[dict(prog=prog,pan=0.15,notes=tracks.get(nm,[]))],n_tot); os.remove(PFX+nm+'.wav'); ST[nm]=o if o is not None else np.zeros((n_tot,2),np.float32)
pb=np.zeros((n_tot,2),np.float32)
for i,(b,m,g) in enumerate(TIMP): add(pb,timp_sample(m,'v4' if g>=0.45 else 'v3',1+i%2),T(b)-0.004,g*(0.6+0.5*D(b)))
ST['timp']=bp(pb,lo=35)
for k,x in ST.items(): sf.write(PFX+k+'.wav',x.astype(np.float32),SR,subtype='FLOAT')
# ---- mix: loudness relative to the piano, church reverb, sub bass -0.5 dB vs the rest (RMS), gentle master
TGT={'strings':0,'horn':-4.0,'woodwind':-4.5,'trumpet':-6.0,'trombone':-8.0,'glock':-16.0,'bells':-11.0,'timp':-3.0,'celesta':-12.0,'pizz':-7.0}
WETS={'pizz':0.5,'celesta':0.55,'choir':0.6,'glock':0.5,'bells':0.55,'timp':0.45,'strings':0.6,'organ':0.5,'gorg':0.5,'pedal':0.4,'piano':0.3,'horn':0.5,'woodwind':0.45,'trumpet':0.5,'trombone':0.5,'bass':0.08}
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
