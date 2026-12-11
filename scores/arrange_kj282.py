# KJ 282 "Seluruh Umat Tuhan Olehnya Dikenal" -- grand orchestral instrumental, G = do, 4/4, quarter = 83, 5 stanzas, no drums.
# Intro = line 4 (bars 13-16).  Stanza = lines 1-4 + line 2 again as the close (pickup + 4 bars each).  Line 3: the bass rests (bars 9-10) -> lighter colour.
# Ending: last chord 5 beats, dying away.  Orchestra + theatre orchestra + timpani + round sub bass, moderate dynamics.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_kj282 import build
NV=5; PFX='kj_'; BPM=83; q=60/BPM; LEAD=2.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-3); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac+=0.25*np.clip((grid-G(ib-4))/3,0,1)*(grid<G(ib))
fac=np.where((grid>=G(ib))&(grid<G(ib)+0.3),1.8,fac)
fac+=0.45*np.clip((grid-G(TOT-8))/5,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,5/3,fac)
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def where(s):
    for a,b,lab,r,ln in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    return n,min(ln,4),lab,s-a
LV={0:.56,1:.5,2:.55,3:.58,4:.53,5:.66}
LOFF={1:0.0,2:0.02,3:-0.03,4:0.04}
def base(B):
    if B<LEAD: return 0.35+0.2*B/LEAD
    s=B-LEAD; n,ln,lab,r=where(min(s,TOT-0.01))
    o=LOFF[ln]
    if ln==3 and lab in('b11','b12'): o+=0.04                       # crescendo out of the quiet line 3
    if lab in('b4','b8','b12','b16','b20'): o-=0.02
    if lab[:1]=='b' and int(lab[1:])>=17 or lab=='P5': o+=0.02
    return LV[n]+o
gx=np.arange(0,END_B+10,0.25); gd=np.array([base(b) for b in gx]); gd=uniform_filter1d(gd,size=11,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tsec=np.array([T(b) for b in gx])
def expr_fn(lo=0.45): return lambda t: lo+(1-lo)*min(1.0,float(np.interp(t,tsec,gd))/0.8)
tracks={}
def addn(name,gs,ge,m,a=1.0,vel=None):
    dv=D(gs); v=vel if vel is not None else (34+78*dv)*a
    tracks.setdefault(name,[]).append((T(gs),T(ge)+0.03,int(m),int(np.clip(v,12,120))))
def notes(v):
    for s,d,m in V[v]:
        gs=G(s); ge=G(s+d)
        if s+d>=TOT-1e-6: ge=END_B
        yield s,gs,ge,m
def put(name,v,tr=0,a=1.0,when=lambda n,l: True):
    for s,gs,ge,m in notes(v):
        n,ln,lab,r=where(s)
        if when(n,ln): addn(name,gs,ge,m+tr,a)
# ---- plan: s1 gentle theatre, s2 clarinet / violins, s3 horn, cello solo, s4 woodwind choir + brass chorale, s5 grand
SOLO=lambda n,l: (n==1 and l in(1,2,3)) or (n==2 and l in(1,2)) or (n==3 and l==3) or (n==4 and l in(1,2))
WW=lambda n,l: n==4 and l in(1,2)
CHO=lambda n,l: n==4 and l==4
BIG=lambda n,l: n==0 or (n==5 and l in(2,4)) or (n==3 and l==4) or (n==2 and l==4)
put('vln1','S',a=0.85,when=lambda n,l: not SOLO(n,l))
put('vln2','A',a=0.8,when=lambda n,l: not WW(n,l)); put('vla','T',a=0.8,when=lambda n,l: not WW(n,l))
put('vc','B',a=0.85,when=lambda n,l: not WW(n,l)); put('cb','B',-12,a=0.8,when=lambda n,l: not (n==1 and l in(1,2)) and not WW(n,l))
put('vlo','S',12,a=0.6,when=lambda n,l: (n==5 and l!=3) or (n==3 and l==4))
for v_ in ('S','A','T','B'): put('pad',v_,a=0.75)
for m in (43,50,55,59,62,67): addn('pad',0,LEAD,m,0.5)
addn('cb',0,LEAD,31,0.6)
put('ob','S',a=0.9,when=lambda n,l: (n==1 and l in(1,2)) or n==0)
put('fl','S',a=0.9,when=lambda n,l: (n==1 and l==3) or (n==3 and l==1))
put('fl','S',12,a=0.55,when=lambda n,l: n==5 and l in(1,2,4))
put('cl','S',a=0.85,when=lambda n,l: n==2 and l in(1,2))
put('hn3','S',a=0.95,when=lambda n,l: (n==3 and l in(1,2)) or (n==1 and l==4) or n==0)
put('vcs','S',-12,a=1.0,when=lambda n,l: n==3 and l==3)
put('tp1','S',a=0.72,when=lambda n,l: CHO(n,l) or (n==5 and l in(2,4)) or (n==3 and l==4))
put('tp2','A',a=0.6,when=lambda n,l: CHO(n,l) or (n==5 and l==4))
# woodwind choir (stanza 4, lines 1-2)
put('fl','S',a=0.85,when=WW); put('obw','A',a=0.8,when=WW)
put('clw','T',a=0.8,when=WW); put('bsn','B',a=0.85,when=lambda n,l: WW(n,l) or (n>=2 and not CHO(n,l)))
put('hn1','A',a=0.75,when=lambda n,l: BIG(n,l) or CHO(n,l) or (n>=2 and l==4) or (n==5))
put('hn2','T',a=0.75,when=lambda n,l: BIG(n,l) or CHO(n,l) or (n==5))
put('tb1','T',a=0.7,when=lambda n,l: BIG(n,l) or CHO(n,l))
put('tb2','B',a=0.75,when=lambda n,l: BIG(n,l) or CHO(n,l))
put('tu','B',-12,a=0.75,when=lambda n,l: BIG(n,l) or CHO(n,l))
for v_ in ('S','A','T','B'): put('org',v_,a=0.7,when=lambda n,l: n==0 or (n==5 and l in(2,4)) or (n==3 and l==4))
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
def low_at(x):
    for s,d,m in V['L']:
        if s<=x+1e-6<s+d: return m
    return None
for xi in range(int(TOT)-3):
    x=float(xi); c=voices_at(x)
    if len(c)<3: continue
    n,ln,lab,r=where(x); gb=G(x); dv=D(gb); bt=xi%4
    lo=low_at(x) or min(c.values()); up=sorted({c[v] for v in ('S','A','T') if v in c})
    top=c.get('S',up[-1]); soft=not BIG(n,ln)
    arp=[lo-12,up[0],up[-1],top] if soft else [lo-12,lo,up[0],up[1] if len(up)>1 else up[0],up[-1],min(top+12,90)]
    for j in range(2): addn('piano',gb+j*0.5,gb+j*0.5+0.9,arp[(xi*2+j)%len(arp)],vel=np.clip((50 if j==0 else 40)*dv/0.6,20,90))
    if ((n==1) or (n==3 and ln==3) or (n==2 and ln==3) or WW(n,ln)) and bt in(0,2):
        for j,m in enumerate(sorted({lo-12,lo}|set(up))): addn('harp',gb+j*0.08,gb+2.5,m,vel=np.clip(62*dv/0.6,30,95))
    if (n==1 and ln in(1,2)) or (n==3 and ln==3):
        if bt%2==0: addn('pizz',gb,gb+0.4,lo-12 if lo>=40 else lo,vel=np.clip(70*dv/0.6,30,100))
        else: [addn('pizz',gb,gb+0.35,m,vel=np.clip(55*dv/0.6,25,90)) for m in up[:2]]
    if (n==1 and ln==3) or (n==2 and ln==2) or (n==4 and ln==3):
        ar2=sorted({m+12 for m in up})
        for j in range(2): addn('celesta',gb+j*0.5,gb+j*0.5+0.5,ar2[(xi*2+j)%len(ar2)],vel=np.clip(55*dv/0.6,25,90))
    if n==5 and ln in(2,4) and bt in(0,2): addn('glock',gb,gb+0.9,top+12,vel=np.clip(40*dv/0.6,20,70))
def gliss(gb,root=55):
    tones=[m for m in range(50,86) if (m-root)%12 in(0,4,7)]; dv=D(gb)
    for j,m in enumerate(tones): addn('harp',gb-1+j/len(tones),gb+1.5,m,vel=np.clip((40+35*j/len(tones))*dv/0.6,25,100))
for n in range(1,NV+1): gliss(G(RG[f'v{n}'][0]+1))
for (a,b,lab,r,ln) in SEC:
    if lab=='P4' and r in('v3','v5'): gliss(G(a+1))
for j,m in enumerate([31,43,50,55,59,62,67,71,74]): addn('piano',FIN+j*0.06,END_B,m,vel=60-2*j)
for j,m in enumerate([43,55,59,62,67,71,74,79]): addn('harp',FIN+j*0.07,END_B+0.5,m,vel=60)
for s,gs,ge,m in notes('S'):
    n,ln,lab,r=where(s)
    if not (n==0 or (n==5 and ln in(2,4)) or (n==3 and ln==4)): continue
    c=voices_at(s); nts=sorted(set(c.values()))
    for mm in nts: addn('tut_s',gs,ge,mm,0.8); addn('tut_h',gs,ge,mm,0.7)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.7)
# timpani (G2 = 43, D3 = 50): intro, the start of stanzas, the big lines; cymbal swells into the big lines
TIMP=[(0,43,0.45,'roll',LEAD),(LEAD,43,0.7,'hit',0),(G(4),43,0.5,'hit',0),(G(8),50,0.45,'hit',0),(G(11),43,0.55,'hit',0)]
CYM=[LEAD]
for (a,b,lab,r,ln) in SEC:
    if r=='intro': continue
    n=int(r[1:])
    if lab=='b1': TIMP+=[(G(a),43,0.4+0.04*n,'hit',0)]
    if lab=='b13' and (n in(2,3,5)): TIMP+=[(G(a-1.5),50,0.35+0.04*n,'roll',1.5),(G(a),43,0.5+0.05*n,'hit',0),(G(a+4),50,0.45,'hit',0),(G(a+8),43,0.45,'hit',0)]; CYM.append(G(a)) if n>=3 else None
    if lab=='b17' and n>=2: TIMP+=[(G(a),43,0.45+0.04*n,'hit',0)]
    if lab=='b5' and n==5: TIMP+=[(G(a-1),50,0.45,'roll',1),(G(a),43,0.6,'hit',0)]
    if lab=='b11' and n>=2: TIMP+=[(G(a),45,0.35,'hit',0),(G(a+4),50,0.4,'hit',0)]
TIMP+=[(FIN,43,0.6,'hit',0)]
# round sub bass from the low line (bass; tenor an octave down where the bass rests)
bn=[]; x=0.0; step=0.5
while x<TOT-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>45: mb-=12
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-3+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
    x+=step
bn.insert(0,(T(0.2),T(LEAD),31,0.6))
# ---- render
end_last=T(END_B)+2.2; total=end_last+4; n_tot=int(total*SR)
marks=[('lead',T(0)),('intro',T(LEAD))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
EX=expr_fn()
import vengine
def vs(nm): return [(t0,t1,p,v/127,(v/127)**1.3) for t0,t1,p,v in tracks.get(nm,[])]
VCFG={'vln1':('vln',-0.45,0.9),'vln2':('vln',0.4,0.8),'vla':('vla',0.2,0.8),'vc':('vc',0.12,0.95),'cb':('cb',0.05,0.75),
      'vlo':('vln',-0.5,0.6),'vcs':('vc',-0.1,1.0),'fl':('fl',-0.15,0.6),'ob':('ob',-0.1,0.55),'obw':('ob',0.05,0.55),'cl':('cl',0.05,0.65),'clw':('cl',0.15,0.65),
      'bsn':('bsn',0.15,0.7),'hn1':('hn',-0.35,0.6),'hn2':('hn',-0.25,0.6),'hn3':('hn',-0.3,0.65),'tp1':('tp',0.12,0.5),'tp2':('tp',0.2,0.42),
      'tb1':('tb',0.25,0.55),'tb2':('tb',0.32,0.6),'tu':('tu',0.35,0.6)}
def vstem(name,insts):
    acc=np.zeros((n_tot,2),np.float32)
    for nm in insts:
        if nm not in tracks: continue
        smp,pan,g=VCFG[nm]; acc+=vengine.render(smp,vs(nm),n_tot,pan=pan)*g
    if np.abs(acc).max()>0: sf.write(PFX+name+'.wav',acc,SR); print('stem',name,flush=True)
for name,insts in {'flute':['fl'],'oboe':['ob','obw'],'clarinet':['cl','clw'],'bassoon':['bsn'],'horn':['hn1','hn2','hn3'],
                   'trumpet':['tp1','tp2'],'trombone':['tb1','tb2'],'tuba':['tu']}.items(): vstem(name,insts)
# strings = VSCO section lines layered with the soft-string pad (as before), softened 2-5 kHz
vv=np.zeros((n_tot,2),np.float32)
for nm in ('vln1','vln2','vla','vc','cb','vlo','vcs'):
    if nm in tracks: smp,pan,g=VCFG[nm]; vv+=vengine.render(smp,[(a,b,p,min(v,0.55),am) for a,b,p,v,am in vs(nm)],n_tot,pan=pan)*g
ss=render_stem(PFX+'pad.wav',[dict(prog=49,pan=0,notes=tracks['pad'],expr=EX)],n_tot); os.remove(PFX+'pad.wav')
st=ss/rms(ss)*0.75+vv/rms(vv)*0.55; st=bp(st,lo=35,hi=9000); st=biquad(st,'peak',3400,-2.5,1.0); st=biquad(st,'peak',350,1.5,0.8)
st*=0.04/rms(st); sf.write(PFX+'strings.wav',st,SR); del st,ss,vv; print('stem strings',flush=True)
# harp and pizzicato from VSCO samples (left to ring)
hp=vengine.render('harp',[(a,b,p,v/127,(v/127)*0.9) for a,b,p,v in tracks.get('harp',[])],n_tot,pan=-0.3,short=True); sf.write(PFX+'harp.wav',hp,SR)
pz=vengine.render('pizz',[(a,b,p,v/127,(v/127)) for a,b,p,v in tracks.get('pizz',[])],n_tot,pan=0.1,short=True); sf.write(PFX+'pizz.wav',pz,SR); del hp,pz
STEMS={'organ':[('org',19,0.0)],'piano':[('piano',0,0.0)],'celesta':[('celesta',8,0.25)],'glock':[('glock',9,0.2)],
 'tutti':[('tut_s',48,0.0),('tut_h',60,-0.1),('tut_b',61,0.1)]}
for st_,lst in STEMS.items():
    trs=[dict(prog=p,pan=pan,notes=tracks.get(nm,[]),expr=EX if nm not in('piano','celesta','glock') else None) for nm,p,pan in lst]
    if not any(t['notes'] for t in trs): continue
    render_stem(PFX+st_+'.wav',trs,n_tot); print('stem',st_,flush=True)
pb=np.zeros((n_tot,2),np.float32); rng=np.random.default_rng(5); k_=0
for b,m,g,kind,dur in TIMP:
    t0=T(b)
    if kind=='hit': k_+=1; add(pb,timp_sample(m,'v4' if g>=0.55 else 'v3',1+k_%2),t0-0.004,g*(0.6+0.5*D(b)))
    else:
        t1=T(b+dur); t=t0; j=0
        while t<t1:
            fr=(t-t0)/max(1e-3,t1-t0); add(pb,timp_sample(m,'v3',1+j%2),t,g*(0.25+0.6*fr)*rng.uniform(0.88,1.04)); t+=1/14*rng.uniform(0.94,1.06); j+=1
for i,b_ in enumerate(CYM): cym_swell(pb,T(b_)-0.03,length=T(b_)-T(b_-2),g=0.18,seed=i)
sf.write(PFX+'timp.wav',bp(pb,lo=35),SR); print('stem timp',flush=True)
sf.write(PFX+'bass.wav',sub_bass(bn,n_tot),SR); print('stem bass',flush=True)
print('done',flush=True)
