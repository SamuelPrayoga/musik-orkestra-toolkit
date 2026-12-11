# BL 154 "Padiri Rohamuna" -- G minor (F = do), 4/4, quarter = 82, 4 stanzas, Advent-Christmas, solemn (hikmat), quarter = 78; Christmas colour from celesta, glockenspiel,
# tubular bells and a soft wordless choir (no sleigh bells).
# Symphony orchestra + church organ (cathedral acoustic) + soft grand piano + round sub bass, with tubular bells,
# glockenspiel and timpani (clearly felt, never loud).  Variation:
# 1 oboe sings over strings + soft organ, bells call once;  2 organ sings (8'+4') with woodwinds, glockenspiel lines 3-4;
# 3 violins sing, horn counter-line, quiet;  4 full organ + orchestra, trumpet, bells at every line, G major final.
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_d154 import build
NV=4; PFX='pr_'; BPM=78; q=60/BPM; LEAD=-2.4
V,REG,SEC,TOT=build(NV); RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-3); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
fac+=0.12*np.clip((grid-G(RG['intro'][1]-3))/3,0,1)*(grid<G(RG['intro'][1]))
fac+=0.40*np.clip((grid-G(TOT-7))/4,0,1)*(grid<FIN); fac=np.where(grid>=FIN,5/3,fac)
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def sect(s):
    if s<SEC[0][0]: return SEC[0]
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: return a,b,k,r
    return SEC[-1]
def stz(r): return 0 if r=='intro' else int(r[1:])
def line(k): return 1 if k<=4 else 2 if k<=8 else 3 if k<=11 else 4
def bib(x):                                            # beat in bar (the stanza pickup follows the intro directly)
    a,b,k,r=sect(x)
    r0=RG[r][0]; return (x-(r0+1))%4
# ---- written dynamics (per stanza, per line) with hairpins:  p .40  mp .48  mf .56  f .66  ff .76
P_,MP,MF,F_,FF=.40,.48,.56,.66,.76
DYN={0:[MP,MP,MF,MF],1:[MP,MP,MF,MP],2:[MF,MF,F_,MF],3:[P_,P_,MP,P_],4:[MF,F_,F_,F_]}
HAIR={0:[0,0,0,0],1:[0,+1,0,-1],2:[0,+1,0,-1],3:[+1,+1,0,-1],4:[+1,0,+1,0]}
def dyn_at(s):
    a,b,k,r=sect(s); st=stz(r); L=(3 if k<=11 else 4) if st==0 else line(k)
    v=DYN[st][L-1]
    rng={1:(0,5),2:(5,9),3:(9,12),4:(12,17)}[L]; x=np.clip((k+(s-a)/4-rng[0])/max(1,rng[1]-rng[0]),0,1)
    h=HAIR[st][L-1]
    if h>0: nxt=DYN[st][L] if L<4 else v+0.06; v=v+(nxt-v)*x
    elif h<0: v=v-0.06*x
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
# ---- piano: soft, underneath (chords in 1 and 3, broken chords in 2 and the intro, chords on 1 and 3 in stanza 4)
for v_,a_ in (('S',0.7),('A',0.55),('T',0.55),('B',0.6)): put('piano',v_,a=a_,when=lambda st,k: st in(1,3),short=0.96)
for i8 in range(int(TOT*2)):
    x=i8*0.5; c=voices_at(x)
    if len(c)<3: continue
    st,k=where(x); gb=G(x); dv=D(gb); bt=bib(x)
    up=sorted({c[v] for v in ('A','T','S') if v in c})
    if (st==1 and line(k)>=3) or (st==3 and line(k)<=2):          # celesta: soft quarter-note broken chords, high, on the beat (Christmas)
        if abs(x-round(x))<1e-6:
            ar=sorted({m+12 for m in up if m+12<=90}); addn('celesta',gb,gb+0.9,ar[int(round(x))%len(ar)],(22+34*dv))
    if st in(0,2):
        arp=[up[0],up[len(up)//2],up[-1],up[len(up)//2]]; m=arp[i8%4]; addn('piano',gb,gb+0.9,m+12 if m<60 else m,(24+36*dv))
    if st==4 and bt in(0,2):
        for m in up: addn('piano',gb,gb+1.9,m,(24+40*dv))
# ---- organ (cathedral)
put('org','S',a=0.85,when=lambda st,k: st in(2,4))                                   # organ sings in 2 and 4
put('org','S',12,a=0.33,when=lambda st,k: st in(2,4))                                # + 4'
for v_ in ('A','T'): put('org',v_,a=0.6,when=lambda st,k: st in(1,2,4) or st==0)
for v_ in ('S','A','T'): put('org',v_,a=0.35,when=lambda st,k: st==3)                 # stanza 3: soft bed
for v_ in ('S','A','T'): put('gorg',v_,a=0.6,when=lambda st,k: st==4 or (st==2 and line(k)>=3) or st==0)
put('ped','B',-12,a=0.75,when=lambda st,k: st in(2,4) or st==0)
# ---- symphony orchestra
for v_,nm in (('A','vln2'),('T','vla'),('B','vc')): put(nm,v_,a=0.75)
for v_ in ('S','A','T'): put('choir',v_,a=0.6,when=lambda st,k: st in(3,4) or st==0)    # wordless choir (Christmas night), soft
put('vln1','S',a=0.85,when=lambda st,k: st==3 or (st==4 and line(k)>=2) or st==0)
put('vlo','S',12,a=0.5,when=lambda st,k: st==4 and line(k)>=3)
put('ob','S',a=0.8,when=lambda st,k: st==1)                                           # stanza 1: oboe (Advent colour)
put('cl','A',a=0.5,when=lambda st,k: st in(1,2)); put('bsn','B',a=0.5,when=lambda st,k: st in(1,2))
put('fl','S',12,a=0.28,when=lambda st,k: st==2 and line(k)>=3)                       # flute only a soft octave colour
put('hn','A',a=0.65,when=lambda st,k: st==3)                                          # horn counter-line (alto)
for v_ in ('A','T'): put('hn',v_,a=0.6,when=lambda st,k: st==4 or st==0)
put('tp','S',a=0.5,when=lambda st,k: st==4 and line(k)>=2); put('tb','T',a=0.5,when=lambda st,k: st==4 and line(k)>=3)
# ---- glockenspiel: melody 8va on bar downbeats -- stanza 2 lines 3-4, stanza 4 line 2
for s0,d0,m0 in V['S']:
    st,k=where(s0)
    if ((st==2 and line(k)>=3) or (st==4 and line(k)==2)) and abs(bib(s0))<1e-6 and k!=16: addn('glock',G(s0),G(s0)+1.0,m0+12,34+30*D(G(s0)))
# ---- tubular bells (soft, melody note): stanza 1 first downbeat, stanza 4 every line, the intro's first chord, final
for a,b,k,r in SEC:
    st=stz(r)
    if (st==1 and k==1) or (st==4 and k in(1,5,9,12)) or (st==0 and k==9):
        c=voices_at(a)
        if 'S' in c: addn('bells',G(a)-0.057/q,G(a)+3,c['S'],62*D(G(a))+20)
for m_ in (55,67): addn('bells',FIN-0.057/q,END_B,m_,72)
# ---- timpani (G2 43, A2 45, Bb2 46, C3 48, D3 50): single strokes on the cadences, felt but never loud; no rolls
TIMP=[]
PAT={1:[(4,0,43)],2:[(4,0,43),(9,0,48),(12,0,48)],3:[(1,0,43),(4,0,43),(9,0,48),(12,0,48),(14,0,45),(15,3,50)],
     4:[(1,0,43),(4,0,43),(8,0,50),(9,0,48),(10,0,46),(12,0,48),(14,0,45),(15,3,50)],0:[(9,0,48),(10,0,46),(12,0,48),(14,0,45),(15,3,50)]}
for a,b,k,r in SEC:
    st=stz(r); z={0:0.32,1:0.28,2:0.32,3:0.34,4:0.40}[st]
    for kk,off,m in PAT[st]:
        if k==kk: TIMP+=[(G(a+off),m,z)]
    if k==16 and b<TOT-1e-6 and (st>=2 or st==0): TIMP+=[(G(a),43,z)]
TIMP+=[(FIN,43,0.46)]
# final chord: piano arpeggio + organ
for j,m in enumerate([43,50,55,59,62,67]): addn('piano',FIN+j*0.08,END_B,m,44-2*j)
# ---- sub bass (one octave below the bass line, round)
bn=[]
for s,d,m in V['B']:
    mb=m-12
    while mb>40: mb-=12
    gs=G(s); ge=G(s+d) if s+d<TOT-1e-6 else END_B
    if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
    else: bn.append((T(gs),T(ge),mb,0.25+0.75*D(gs)))
# ---- render
end_last=T(END_B)+2.2; n_tot=int((end_last+4)*SR)
marks=[('intro',T(G(RG['intro'][0])))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
import piano_sal, vengine
ST={}
ST['piano']=piano_sal.render(tracks['piano'],n_tot); ST['piano']=biquad(biquad(biquad(ST['piano'],'peak',220,-2.5,0.8),'peak',3000,4.0,0.8),'high',8000,3.0); print('piano',flush=True)   # open, clear piano
ST['organ']=vengine.render_organ([(a,b,p,0.5,v/127) for a,b,p,v in tracks['org']],n_tot,release=0.35); print('organ',flush=True)
ST['pedal']=vengine.render_organ([(a,b,p,0.5,v/127) for a,b,p,v in tracks['ped']],n_tot,release=0.35)
g=render_stem(PFX+'gorg.wav',[dict(prog=19,pan=0.05,notes=tracks['gorg'])],n_tot); os.remove(PFX+'gorg.wav'); ST['gorg']=g
b_=sub_bass_round(sorted(bn),n_tot,bright=True); ST['bass']=b_
def vrend(nm,smp,pan,g=1.0,**kw): return vengine.render(smp,[(a,b,p,v/127,(v/127)**1.3) for a,b,p,v in tracks.get(nm,[])],n_tot,pan=pan,**kw)*g
# strings: Sonatina hall sections + VSCO sections, legato, bright (no dull pad)
so=np.zeros((n_tot,2),np.float32); vv=np.zeros((n_tot,2),np.float32)
for nm,s1,s2,pan in (('vln1','svn1','vln',-0.45),('vln2','svn2','vln',0.4),('vla','sva','vla',0.2),('vc','svc','vc',0.1),('vlo','svn1','vln',-0.5)):
    if nm in tracks:
        so+=vrend(nm,s1,-pan*0.8,release=0.8,even=0.7,legato=True); vv+=vrend(nm,s2,pan,release=0.5,even=0.7,legato=True)
st_=so/rms(so)*0.7+vv/rms(vv)*0.6; st_=bp(st_,lo=40,hi=16000); st_=biquad(st_,'peak',300,-2.0,0.8); st_=biquad(st_,'peak',3500,2.0,0.9); ST['strings']=biquad(st_,'high',7000,3.0); ST['strings']*=0.04/rms(ST['strings'])
ST['horn']=vrend('hn','hn',-0.3,release=0.35,even=True,legato=True)
ST['woodwind']=vrend('fl','fl',-0.15,release=0.3,even=True,legato=True)+vrend('ob','ob',-0.05,release=0.3,even=True,legato=True)+vrend('cl','cl',0.1,release=0.3,even=True,legato=True)+vrend('bsn','bsn',0.15,release=0.2,even=True,legato=True)
ST['trumpet']=vrend('tp','tp',0.12,release=0.35,even=True,legato=True); ST['trombone']=vrend('tb','tb',0.25,release=0.3,even=True,legato=True)
print('orchestra',flush=True)
for nm,prog in (('glock',9),('bells',14),('celesta',8),('choir',52)):
    o=render_stem(PFX+nm+'.wav',[dict(prog=prog,pan=0.15,notes=tracks.get(nm,[]))],n_tot); os.remove(PFX+nm+'.wav'); ST[nm]=o if o is not None else np.zeros((n_tot,2),np.float32)
pb=np.zeros((n_tot,2),np.float32)
for i,(b,m,g) in enumerate(TIMP): add(pb,timp_sample(m,'v4' if g>=0.45 else 'v3',1+i%2),T(b)-0.004,g*(0.6+0.5*D(b)))
ST['timp']=bp(pb,lo=35)
for k,x in ST.items(): sf.write(PFX+k+'.wav',x.astype(np.float32),SR,subtype='FLOAT')
# ---- mix: loudness relative to the piano, church reverb, sub bass -0.5 dB vs the rest (RMS), gentle master
TGT={'strings':0,'organ':-3.0,'gorg':-5.0,'pedal':-9.0,'piano':-10.0,'horn':-4.0,'woodwind':-5.0,'trumpet':-7.0,'trombone':-8.0,'glock':-16.0,'bells':-11.0,'timp':-2.5,'celesta':-12.0,'choir':-7.0}
WETS={'celesta':0.55,'choir':0.6,'glock':0.5,'bells':0.55,'timp':0.45,'strings':0.6,'organ':0.5,'gorg':0.5,'pedal':0.4,'piano':0.3,'horn':0.5,'woodwind':0.45,'trumpet':0.5,'trombone':0.5,'bass':0.08}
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
