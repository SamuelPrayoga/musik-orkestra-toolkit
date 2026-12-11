# "Hupillit Jesus Donganki" -- grand orchestral instrumental, F = do, 4/4, quarter = 83, 3 stanzas, no drums / tagading.
# Intro = bars 21-25 (the "Jesus di Ho au, mate mangolu" climax).  Stanza = pickup + bars 1-7 + 1st ending, repeat + 2nd ending,
# bars 9-16 (p - cresc - f), bars 17-24 (p - cresc - f), bar 25.  Ending: last chord 5 beats, dying away.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_hjd import build
NV=3; PFX='hj_'; BPM=83; q=60/BPM; LEAD=2.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-3); END_B=FIN+3.0                         # last bar (3 beats) -> 5 beats
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac+=0.25*np.clip((grid-G(ib-4))/3,0,1)*(grid<G(ib))           # small rit into stanza 1
fac=np.where((grid>=G(ib))&(grid<G(ib)+0.3),1.8,fac)
fac+=0.45*np.clip((grid-G(TOT-11))/8,0,1)*(grid<FIN)                               # final rit (bars 23-24)
fac=np.where(grid>=FIN,5/3,fac)
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
# ---- sections
def where(s):
    for a,b,lab,r in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    if n==0: g='I'
    elif lab in('PU1','E1') or lab.startswith('A'): g='A'
    elif lab=='PU2' or lab=='E2' or lab.startswith('a'): g='a'
    elif lab.startswith('B'): g='Bp' if int(lab[1:])<13 else 'Bf'
    elif lab.startswith('C'): g='Cp' if int(lab[1:])<21 else 'Cf'
    else: g='F'
    return n,g,lab,s-a
LV={0:.56,1:.52,2:.6,3:.67}
BAROFF={'A1':.02,'A2':.03,'A3':0,'A4':-.02,'A5':.02,'A6':.04,'A7':.0,'E1':-.02,
        'B9':-.08,'B10':-.06,'B11':-.03,'B12':.0,'B13':.07,'B14':.06,'B15':.05,'B16':.03,
        'C17':-.08,'C18':-.06,'C19':-.03,'C20':.0,'C21':.08,'C22':.07,'C23':.06,'C24':.05,'F25':0,'PU1':0,'PU2':0,'E2':-.02}
def base(B):
    if B<LEAD: return 0.35+0.25*B/LEAD
    s=B-LEAD; n,g,lab,r=where(min(s,TOT-0.01))
    o=BAROFF.get(lab,BAROFF.get('A'+lab[1:],0) if lab[:1]=='a' else 0)
    if n==NV and g=='Cf': o+=0.03
    return LV[n]+o
gx=np.arange(0,END_B+10,0.25); gd=np.array([base(b) for b in gx]); gd=uniform_filter1d(gd,size=9,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tsec=np.array([T(b) for b in gx])
def expr_fn(lo=0.45):
    return lambda t: lo+(1-lo)*min(1.0,float(np.interp(t,tsec,gd))/0.8)
# ---- note collection
tracks={}
def addn(name,gs,ge,m,a=1.0,vel=None):
    dv=D(gs); v=vel if vel is not None else (34+78*dv)*a
    tracks.setdefault(name,[]).append((T(gs),T(ge)+0.03,int(m),int(np.clip(v,12,120))))
def notes(v):
    for s,d,m in V[v]:
        gs=G(s); ge=G(s+d)
        if s+d>=TOT-1e-6: ge=END_B
        yield s,gs,ge,m
def put(name,v,tr=0,a=1.0,when=lambda n,g: True):
    for s,gs,ge,m in notes(v):
        n,g,lab,r=where(s)
        if when(n,g): addn(name,gs,ge,m+tr,a)
F_=lambda n,g: g in('Bf','Cf')
# strings (Vn I = T1 melody, Vn II = T2, Va = B1, Vc = B2, Cb = B2 8vb), soft string pad on all four voices
SOLO=lambda n,g: (n==1 and g in('A','Bp','Cp')) or (n==2 and g=='Bp') or (n==3 and g in('a','Bp'))
put('vln1','T1',a=0.85,when=lambda n,g: not SOLO(n,g))
put('vln2','T2',a=0.8,when=lambda n,g: not (n==3 and g=='Bp')); put('vla','B1',a=0.8,when=lambda n,g: not (n==3 and g=='Bp'))
put('vc','B2',a=0.85,when=lambda n,g: not (n==3 and g=='Bp')); put('cb','B2',-12,a=0.8,when=lambda n,g: not (n==1 and g in('A','a')))
# continuo bass on the lowest voice (organ pedal 16' + contrabass) -- replaces the synth sub bass that glided between notes

put('vlo','T1',12,a=0.6,when=lambda n,g: (n==3 and g in('A','Bf','Cf')) or (n==2 and g=='Cf'))
for v_ in ('T1','T2','B1','B2'): put('pad',v_,a=0.75)
# extend the pad over the rest in the 2nd ending so the sound never drops out
for (a,b,lab,r) in SEC:
    if lab=='E2':
        for m in (48,52,55,60,64): addn('pad',G(b-1),G(b),m,0.6)
# melody colours rotating by stanza
put('ob','T1',a=0.9,when=lambda n,g: (n==1 and g in('A','Cp')) or (n==3 and g=='Bp') or n==0)
put('fl','T1',a=0.9,when=lambda n,g: (n==1 and g=='a') or (n==2 and g=='Cp'))
put('fl','T1',12,a=0.55,when=lambda n,g: (n==3 and g in('A','Cf')) or (n==3 and g=='Bp'))
put('cl','T1',a=0.85,when=lambda n,g: (n==1 and g=='Bp') or (n==2 and g=='A'))
put('cl','B1',12,a=0.7,when=lambda n,g: n==3 and g=='Bp')
put('hn3','T1',a=0.95,when=lambda n,g: (n==1 and F_(n,g)) or (n==2 and g=='a') or n==0)
put('tp1','T1',a=0.72,when=lambda n,g: (n==2 and F_(n,g)) or (n==3 and g in('a','Bf','Cf')))
put('tp2','T2',a=0.6,when=lambda n,g: (n==3 and g in('a','Cf')))
put('vcs','T1',-12,a=1.0,when=lambda n,g: n==2 and g=='Bp')
put('obw','T2',a=0.8,when=lambda n,g: n==3 and g=='Bp')
put('bsn','B2',a=0.8,when=lambda n,g: (n>=2 and not (n==3 and g=='a')) or (n==1 and g in('Bf','Cf')))
# harmony brass: horns on T2/B1, trombones/tuba in the big parts and in the stanza-3 brass chorale
CHO=lambda n,g: n==3 and g=='a'
put('hn1','T2',a=0.75,when=lambda n,g: F_(n,g) or (n>=2 and g in('A','a')) or n==0)
put('hn2','B1',a=0.75,when=lambda n,g: F_(n,g) or (n==3 and g in('A','a')) or n==0)
put('tb1','B1',a=0.7,when=lambda n,g: (n>=2 and F_(n,g)) or CHO(n,g) or n==0)
put('tb2','B2',a=0.75,when=lambda n,g: (n>=2 and F_(n,g)) or CHO(n,g) or n==0)
put('tu','B2',-12,a=0.75,when=lambda n,g: (n>=2 and F_(n,g)) or CHO(n,g) or n==0)
for v_ in ('T1','T2','B1','B2'): put('org',v_,a=0.7,when=lambda n,g: (n==2 and g=='Cf') or (n==3 and F_(n,g)) or n==0)
for m in (41,48,53,57,60,65): addn('pad',0,LEAD,m,0.5)
addn('cb',0,LEAD,29,0.6)
# piano arpeggios (8ths), harp, celesta, pizzicato, glockenspiel
def voices_at(x): return {v:m for v in ('T1','T2','B1','B2') for s,d,m in V[v] if s<=x+1e-6<s+d}
for xi in range(int(TOT)-3):
    x=float(xi); c=voices_at(x)
    if len(c)<3: continue
    n,g,lab,r=where(x); gb=G(x); dv=D(gb); bt=int(round(r))%4
    lo=min(c.get('B1',99),c.get('B2',99)); up=sorted({c[v] for v in ('T1','T2') if v in c}|({c['B1']} if 'B1' in c and c['B1']!=lo else set()))
    top=c.get('T1',up[-1]); soft=g in('A','a','Bp','Cp')
    arp=[lo-12,up[0],up[-1],top] if soft else [lo-12,lo,up[0],up[-1],top,min(top+12,89)]
    for j in range(2): addn('piano',gb+j*0.5,gb+j*0.5+0.9,arp[(xi*2+j)%len(arp)],vel=np.clip((50 if j==0 else 40)*dv/0.6,20,90))
    if ((n==1 and soft) or g=='Cp' or (n==2 and g=='A')) and bt in(0,2):
        for j,m in enumerate(sorted({lo-12,lo}|set(up))): addn('harp',gb+j*0.08,gb+2.5,m,vel=np.clip(62*dv/0.6,30,95))
    if (n==1 and g=='A') or (n==2 and g=='Bp'):
        if bt%2==0: addn('pizz',gb,gb+0.4,lo-12 if lo>=40 else lo,vel=np.clip(70*dv/0.6,30,100))
        else: [addn('pizz',gb,gb+0.35,m,vel=np.clip(55*dv/0.6,25,90)) for m in up[:2]]
    if (n==1 and g=='a') or (n==3 and g=='Cp') or (n==2 and g=='A'):
        ar2=sorted({m+12 for m in up})
        for j in range(2): addn('celesta',gb+j*0.5,gb+j*0.5+0.5,ar2[(xi*2+j)%len(ar2)],vel=np.clip(55*dv/0.6,25,90))
    if n==3 and F_(n,g) and bt in(0,2): addn('glock',gb,gb+0.9,top+12,vel=np.clip(40*dv/0.6,20,70))
def gliss(gb,root=53):
    tones=[m for m in range(50,86) if (m-root)%12 in(0,4,7)]; dv=D(gb)
    for j,m in enumerate(tones): addn('harp',gb-1+j/len(tones),gb+1.5,m,vel=np.clip((40+35*j/len(tones))*dv/0.6,25,100))
for n in range(1,NV+1): gliss(G(RG[f'v{n}'][0]+1))
for (a,b,lab,r) in SEC:
    if lab=='C21' and r!='intro': gliss(G(a))
    if lab=='B13' and r=='v3': gliss(G(a))
for j,m in enumerate([29,41,48,53,57,60,65,69,72]): addn('piano',FIN+j*0.06,END_B,m,vel=60-2*j)
for j,m in enumerate([41,53,57,60,65,69,72,77]): addn('harp',FIN+j*0.07,END_B+0.5,m,vel=60)
# PSR-style tutti: intro, stanza-2 bars 21-24, stanza-3 bars 13-16 and 21-24
TUTW=lambda n,g: n==0 or (n==2 and g=='Cf') or (n==3 and F_(n,g))
for s,gs,ge,m in notes('T1'):
    n,g,lab,r=where(s)
    if not TUTW(n,g): continue
    c=voices_at(s); nts=sorted(set(c.values()))
    for mm in nts: addn('tut_s',gs,ge,mm,0.8); addn('tut_h',gs,ge,mm,0.7)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.7)
# timpani (F2 = 41, C3 = 48) and cymbal swells
TIMP=[(0,41,0.45,'roll',LEAD),(LEAD,41,0.7,'hit',0),(G(4),41,0.5,'hit',0),(G(8),48,0.5,'hit',0),(G(12),48,0.45,'roll',2),(G(14),41,0.6,'hit',0)]
CYM=[LEAD]
for (a,b,lab,r) in SEC:
    if r=='intro': continue
    n=int(r[1:])
    if lab=='B13': TIMP+=[(G(a-2),48,0.35+0.05*n,'roll',2),(G(a),41,0.5+0.06*n,'hit',0),(G(a+8),41,0.45,'hit',0)]
    if lab=='C21': TIMP+=[(G(a-2),48,0.4+0.05*n,'roll',2),(G(a),41,0.55+0.07*n,'hit',0),(G(a+4),48,0.45,'hit',0),(G(a+8),41,0.5,'hit',0)]; CYM.append(G(a)) if n>=2 else None
    if lab=='PU1' and n>1: TIMP+=[(G(a+1),41,0.45,'hit',0)]
TIMP+=[(FIN,41,0.6,'hit',0)]
# organ pedal (16') on the lowest sounding voice
_x=0.0
while _x<TOT-3-1e-6:
    _c=voices_at(_x); _ls=[_c[v] for v in ('B1','B2') if v in _c]
    if _ls:
        _m=min(_ls)-12; _n,_g,_l,_r=where(_x)
        if tracks.get('ped') and tracks['ped'][-1][2]==_m and abs(tracks['ped'][-1][1]-0.03-T(G(_x)))<1e-3: _t=tracks['ped'][-1]; tracks['ped'][-1]=(_t[0],T(G(_x+0.5))+0.03,_t[2],_t[3])
        else: addn('ped',G(_x),G(_x+0.5),_m,0.8 if not (_n==1 and _g in('A','a')) else 0.6)
    _x+=0.5
addn('ped',FIN,END_B,41,0.8)
# (old) round sub bass from the lowest voice -- no longer rendered
def low_at(x):
    c=voices_at(x); ls=[c[v] for v in ('B1','B2') if v in c]; return min(ls) if ls else None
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
bn.insert(0,(T(0.2),T(LEAD),29,0.6))
# ---- render
end_last=T(END_B)+2.2; total=end_last+4; n_tot=int(total*SR)
marks=[('lead',T(0)),('intro',T(LEAD))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
EX=expr_fn()
import vengine
def vs(nm): return [(t0,t1,p,v/127,(v/127)**1.3) for t0,t1,p,v in tracks.get(nm,[])]
VCFG={'vln1':('vln',-0.45,0.9),'vln2':('vln',0.4,0.8),'vla':('vla',0.2,0.8),'vc':('vc',0.12,0.95),'cb':('cb',0.05,0.75),
      'vlo':('vln',-0.5,0.6),'vcs':('vc',-0.1,1.0),'fl':('fl',-0.15,0.6),'ob':('ob',-0.1,0.55),'obw':('ob',0.05,0.55),'cl':('cl',0.05,0.65),
      'bsn':('bsn',0.15,0.7),'hn1':('hn',-0.35,0.6),'hn2':('hn',-0.25,0.6),'hn3':('hn',-0.3,0.65),'tp1':('tp',0.12,0.5),'tp2':('tp',0.2,0.42),
      'tb1':('tb',0.25,0.55),'tb2':('tb',0.32,0.6),'tu':('tu',0.35,0.6)}
def vstem(name,insts):
    acc=np.zeros((n_tot,2),np.float32)
    for nm in insts:
        if nm not in tracks: continue
        smp,pan,g=VCFG[nm]; low=smp in('vc','cb','tu','bsn')
        acc+=vengine.render(smp,[(a,b-(0.04 if low else 0),p,v,am) for a,b,p,v,am in vs(nm)],n_tot,pan=pan,release=0.18 if low else 0.35)*g
    if np.abs(acc).max()>0: sf.write(PFX+name+'.wav',acc,SR); print('stem',name,flush=True)
for name,insts in {'flute':['fl'],'oboe':['ob','obw'],'clarinet':['cl'],'bassoon':['bsn'],'horn':['hn1','hn2','hn3'],
                   'trumpet':['tp1','tp2'],'trombone':['tb1','tb2'],'tuba':['tu']}.items(): vstem(name,insts)
# strings = VSCO section lines layered with the soft-string pad (as before), softened 2-5 kHz
vv=np.zeros((n_tot,2),np.float32)
for nm in ('vln1','vln2','vla','vc','cb','vlo','vcs'):
    if nm in tracks:
        smp,pan,g=VCFG[nm]; low=smp in('vc','cb')
        vv+=vengine.render(smp,[(a,b-(0.04 if low else 0),p,min(v,0.55),am) for a,b,p,v,am in vs(nm)],n_tot,pan=pan,release=0.18 if low else 0.35)*g
ss=render_stem(PFX+'pad.wav',[dict(prog=49,pan=0,notes=tracks['pad'],expr=EX)],n_tot); os.remove(PFX+'pad.wav')
st=ss/rms(ss)*0.75+vv/rms(vv)*0.55; st=bp(st,lo=35,hi=9000); st=biquad(st,'peak',3400,-2.5,1.0); st=biquad(st,'peak',350,1.5,0.8)
st*=0.04/rms(st); sf.write(PFX+'strings.wav',st,SR); del st,ss,vv; print('stem strings',flush=True)
# harp and pizzicato from VSCO samples (left to ring)
hp=vengine.render('harp',[(a,b,p,v/127,(v/127)*0.9) for a,b,p,v in tracks.get('harp',[])],n_tot,pan=-0.3,short=True,maxlen=3.5); sf.write(PFX+'harp.wav',hp,SR)
pz=vengine.render('pizz',[(a,b,p,v/127,(v/127)) for a,b,p,v in tracks.get('pizz',[])],n_tot,pan=0.1,short=True,maxlen=0.7); sf.write(PFX+'pizz.wav',pz,SR); del hp,pz
for nm_,stem_ in (('org','organ'),('ped','pedal')):          # steady pipe organ from real samples (no tremulant)
    if nm_ in tracks: sf.write(PFX+stem_+'.wav',vengine.render_organ([(a,b,p,0.5,(v/127)) for a,b,p,v in tracks[nm_]],n_tot,release=0.3),SR); print('stem',stem_,flush=True)
STEMS={'piano':[('piano',0,0.0)],'celesta':[('celesta',8,0.25)],'glock':[('glock',9,0.2)],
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
print('done',flush=True)
