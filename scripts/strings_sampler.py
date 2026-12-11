# 10 orchestral-strings variants on the same passage (BE 189 intro + stanza 4 bars 17-24), strings only, same hall + EQ chain
import sys; sys.path.insert(0,'/root/work/orch')
import numpy as np, soundfile as sf, json, os, subprocess, sys
sys.argv=['x']
src=open('arrange_p189.py').read(); exec(src[:src.index('# ---- render')])
import vengine, orchlib
from orchlib import SR, bp, biquad, render_stem, rms
# windows in score beats
v4=RG['v4'][0]; b17=[a for a,b,k,r in SEC if r=='v4' and k==17][0]; b25=[a for a,b,k,r in SEC if r=='v4' and k==25][0]
WIN=[(RG['intro'][0],RG['intro'][1]+1.0),(b17-0.0,b25+2.0)]
gap=1.0; segs=[]; off=0.5
for a,b in WIN: segs.append((T(G(a)),T(G(b)),off)); off+=T(G(b))-T(G(a))+gap
N=int((off+2.0)*SR)
def part(v,tr=0,big_only=False):
    out=[]
    for s,d,m in V[v]:
        for (ta,tb,o),(wa,wb) in zip(segs,WIN):
            if wa-1e-6<=s<wb-1e-6:
                if big_only and o<1.0: continue
                t0=T(G(s))-ta+o; t1=T(G(min(s+d,wb)))-ta+o; dv=D(G(s)); vel=float(np.clip(0.35+0.55*dv,0.3,0.9))
                out.append((t0,t1+0.05,m+tr,vel,vel**1.3))
    return out
P={'vln1':part('S'),'vln2':part('A'),'vla':part('T'),'vc':part('B'),'vlo':part('S',12,True)}
P['vc']=[(a,b,m if m>=48 else m+12,v,am) for a,b,m,v,am in P['vc']]
PAN={'vln1':-0.45,'vln2':0.4,'vla':0.2,'vc':0.12,'vlo':-0.5}
def vsco(vcap=1.0,even=0.7,octave=False):
    acc=np.zeros((N,2),np.float32)
    for nm,smp in (('vln1','vln'),('vln2','vln'),('vla','vla'),('vc','vc'))+((('vlo','vln'),) if octave else ()):
        nl=[(a,b,m,min(v,vcap),am) for a,b,m,v,am in P[nm]]
        acc+=vengine.render(smp,nl,N,pan=PAN[nm],release=0.5,even=even,legato=True)*(0.6 if nm=='vlo' else 0.9)
    return acc
def sso(octave=False):
    acc=np.zeros((N,2),np.float32)
    for nm,smp in (('vln1','svn1'),('vln2','svn2'),('vla','sva'),('vc','svc'))+((('vlo','svn1'),) if octave else ()):
        acc+=vengine.render(smp,P[nm],N,pan=-PAN[nm]*0.8,release=0.8,even=0.7,legato=True)*(0.6 if nm=='vlo' else 0.9)
    return acc
def gm(sf2,prog,octave=False):
    orchlib.SF2=sf2
    tr=[dict(prog=prog,pan=PAN[nm],notes=[(a,b,m,int(40+80*v)) for a,b,m,v,am in P[nm]]) for nm in ('vln1','vln2','vla','vc')+(('vlo',) if octave else ())]
    o=render_stem('strtest/tmp.wav',tr,N); os.remove('strtest/tmp.wav'); return o
GU='gugs_repo/GeneralUser-GS.sf2'; FR='/usr/share/sounds/sf2/FluidR3_GM.sf2'
def nrm(x): return x/(rms(x)+1e-9)
def dark(x): x=bp(x,lo=35,hi=10000); x=biquad(x,'peak',3200,-2.0,1.0); return biquad(x,'peak',300,1.5,0.8)
def bright(x,air=3.0,pres=2.0): x=bp(x,lo=40,hi=16000); x=biquad(x,'peak',300,-2.0,0.8); x=biquad(x,'peak',3500,pres,0.9); return biquad(x,'high',7000,air)
print('rendering sources',flush=True)
S_=sso(); V_=vsco(vcap=0.55); VH=vsco(vcap=1.0); PAD=gm(GU,49)
S8=sso(True); V8=vsco(vcap=1.0,octave=True)
FR48=gm(FR,48); FR49=gm(FR,49); GU48=gm(GU,48); FR48o=gm(FR,48,True)
VAR={
 1:('Sekarang (Sonatina + VSCO + pad, EQ gelap)', dark(nrm(S_)*0.75+nrm(V_)*0.55+nrm(PAD)*0.45)),
 2:('Sonatina hall, EQ cerah', bright(nrm(S_))),
 3:('VSCO section, dinamika penuh, EQ cerah', bright(nrm(VH))),
 4:('Sonatina + VSCO tanpa pad, cerah', bright(nrm(S_)*0.7+nrm(VH)*0.6)),
 5:('Sonatina + VSCO + biola oktaf atas (berkilau)', bright(nrm(S8)*0.7+nrm(V8)*0.6,air=3.5)),
 6:('FluidR3 String Ensemble (klasik, cerah)', bright(nrm(FR48),air=1.5,pres=1.0)),
 7:('FluidR3 Slow Strings (lembut, luas)', bright(nrm(FR49),air=2.0,pres=1.0)),
 8:('GeneralUser String Ensemble', bright(nrm(GU48),air=2.0,pres=1.5)),
 9:('Hybrid sinematik: Sonatina + FluidR3 Ensemble', bright(nrm(S_)*0.65+nrm(FR48o)*0.6,air=2.5)),
 10:('Hybrid megah: Sonatina + VSCO + FluidR3 + oktaf', bright(nrm(S8)*0.55+nrm(V8)*0.45+nrm(FR48o)*0.45,air=3.0)),
}
json.dump({str(k):v[0] for k,v in VAR.items()},open('strtest/names.json','w'),indent=1)
for k,(nm,x) in VAR.items():
    p=f'strtest/s{k}_'; x=(x*0.05/rms(x)).astype(np.float32); sf.write(p+'strings.wav',x,SR)
    json.dump({'strings':0.0},open(p+'gains.json','w')); json.dump({'fin':[off,off+1.5],'marks':[]},open(p+'meta.json','w'))
print('ok',round(off,1),flush=True)
