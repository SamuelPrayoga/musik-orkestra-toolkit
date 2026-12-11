# BE-011 "Aha ma Endehononku" -- in the style of the KJ 397 v5 arrangement (Handel-"Hallelujah" symphony orchestra).
# As = do, 4/4, quarter = 83, 6 stanzas; lines 1-2 = part V, lines 3-4 = part R (bigger).  Intro = line 4.
# F = do, 3/4, quarter = 92, 5 stanzas (verse + refrain).  Intro = refrain line 2 ("Haleluya ... Jiwa kami Kaujadikan segar abadi").
# Instruments as in the Great Hallelujah v9: flutes, oboes, clarinets, bassoons, horns, trumpets (clear, not dominant), trombones,
# tuba, strings (Vn I left, Vn II right, violas, celli, basses), organ (soft), timpani, cymbals -- plus the round sub bass.
# Strings: sustained lines + spiccato pulse on beats 2-3 (oom-pah-pah) for drive; trumpets + timpani on the "Ha-le-lu-ya" fanfares.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_be011 import build
NV=6; PFX='be_'; BPM=83; q=60/BPM; LEAD=4.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-2); END_B=FIN+2.0                         # last chord: 2 beats -> 5 beats
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac=np.where((grid>=G(ib)-0.0)&(grid<G(ib)+0.25),1.6,fac)
fac+=0.45*np.clip((grid-G(TOT-7))/5,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,2.5,fac)
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def where(s):
    for a,b,lab,r,p in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    num=int(''.join(ch for ch in lab if ch.isdigit()) or 0)
    ln=1 if (lab.startswith('P') and lab.endswith('1')) or (not lab.startswith('P') and num<=4) else 2
    return n,p,ln,lab,s-a
LV={0:.62,1:.54,2:.59,3:.56,4:.61,5:.65,6:.71}
def base(B):
    if B<LEAD: return 0.4+0.22*B/LEAD
    s=B-LEAD; n,p,ln,lab,r=where(min(s,TOT-0.01))
    o=0.06 if p=='R' else 0.0
    if p=='V' and ln==2: o+=0.02
    if lab in('V4','V8','R4'): o-=0.02
    return LV[n]+o
gx=np.arange(0,END_B+10,0.25); gd=np.array([base(b) for b in gx]); gd=uniform_filter1d(gd,size=9,mode='nearest')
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
def put(name,v,tr=0,a=1.0,when=lambda n,p,l: True):
    for s,gs,ge,m in notes(v):
        n,p,ln,lab,r=where(s)
        if when(n,p,ln): addn(name,gs,ge,m+tr,a)
R_=lambda n,p,l: p=='R'
CHO=lambda n,p,l: n==4 and p=='V'                       # stanza 4 verse: brass chorale
LIGHT=lambda n,p,l: n==3 and p=='V'                     # stanza 3 verse: lighter, woodwinds lead
# strings
put('vln1','S',a=0.85,when=lambda n,p,l: not LIGHT(n,p,l) and not CHO(n,p,l))
put('vln2','A',a=0.8); put('vla','T',a=0.8); put('vc','B',a=0.85); put('cb','B',-12,a=0.85)
# Handel-style continuo bass: organ pedal (16') doubling the bass an octave down -- replaces the synth sub bass
put('ped','B',-12,a=0.8,when=lambda n,p,l: not LIGHT(n,p,l)); put('ped','B',-12,a=0.6,when=LIGHT)
put('vlo','S',12,a=0.6,when=lambda n,p,l: (n>=2 and p=='R') or n==0 or (n>=5))
for v_ in ('S','A','T','B'): put('pad',v_,a=0.6)
for m in (44,51,56,60,63,68): addn('pad',0,LEAD,m,0.5)
addn('cb',0,LEAD,32,0.6)
# woodwinds
put('ob','S',a=0.85,when=lambda n,p,l: (n==1 and p=='V') or p=='R' or n==0)
put('fl','S',a=0.8,when=lambda n,p,l: (n==2 and p=='V') or (n==3 and p=='V' and l==2) or (n<=2 and p=='R'))
put('fl','S',12,a=0.55,when=lambda n,p,l: (n>=3 and p=='R') or n==0 or (n>=5 and p=='V'))
put('cl','S',a=0.85,when=lambda n,p,l: LIGHT(n,p,l))
put('clw','A',a=0.75,when=lambda n,p,l: p=='R' or (n>=2 and p=='V' and not LIGHT(n,p,l)))
put('bsn','B',a=0.8,when=lambda n,p,l: n>=1)
put('bsn2','T',a=0.7,when=LIGHT)
# brass: horns inner voices, trumpets on the melody (clear, not dominant), trombones + tuba in the big parts
put('hn1','A',a=0.75,when=lambda n,p,l: p=='R' or n>=2 or n==0); put('hn2','T',a=0.75,when=lambda n,p,l: p=='R' or n>=2 or n==0)
put('tp1','S',a=0.72,when=lambda n,p,l: p=='R' or CHO(n,p,l) or n==0)
put('tp2','A',a=0.6,when=lambda n,p,l: (n>=2 and p=='R') or CHO(n,p,l) or n==0)
put('tb1','T',a=0.7,when=lambda n,p,l: (n>=2 and p=='R') or CHO(n,p,l) or n==0 or n>=5)
put('tb2','B',a=0.75,when=lambda n,p,l: (n>=2 and p=='R') or CHO(n,p,l) or n==0 or n>=5)
put('tu','B',-12,a=0.75,when=lambda n,p,l: (n>=3 and p=='R') or CHO(n,p,l) or n==0 or n>=5)
for v_ in ('S','A','T','B'): put('org',v_,a=0.65,when=lambda n,p,l: p=='R' or n>=4 or n==0)
# spiccato pulse (oom-pah-pah): celli/basses on beat 1, Vn II + violas chord tones on beats 2 and 3 (eighth-length)
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
spv=[]; spa=[]; spc=[]
for (a,b,lab,r,p) in SEC:
    n=0 if r=='intro' else int(r[1:])
    if lab.startswith('P'): continue
    if not (p=='R' or n==0 or (n in(2,4,5,6) and p=='V')): continue
    x=a
    while x<b-1e-6:
        c=voices_at(x); bt=int(round(x-a))
        if len(c)>=3:
            dv=D(G(x)); vel=np.clip((60+50*dv)*(1.0 if bt==0 else 0.8 if bt in(1,3) else 0.62),40,118)
            if bt==0: spc.append((T(G(x)),T(G(x+0.4)),c['B'],vel))
            else:
                spv.append((T(G(x)),T(G(x+0.35)),c['A'],vel)); spa.append((T(G(x)),T(G(x+0.35)),c['T'],vel))
        x+=1
# timpani (F2 = 41, C3 = 48): beat 1 of every refrain bar on the chord root, the "Ha-le" fanfare pickups, verses of stanzas 2-5 lighter
ROOT={5:41,0:48,10:41,2:48,9:41,7:48,4:48}
def troot(x):
    c=voices_at(x); bn=c.get('B',44)%12; return 44 if bn in(8,0,5,1) else 39
TIMP=[(0,44,0.45,'roll',LEAD),(LEAD,44,0.7,'hit',0)]; CYM=[(LEAD,0.8)]
for (a,b,lab,r,p) in SEC:
    n=0 if r=='intro' else int(r[1:])
    if lab.startswith('PR'):
        TIMP+=[(G(a),41,0.42+0.03*n,'hit',0),(G(a+0.75),41,0.38+0.03*n,'hit',0)]
    elif p=='R' and not lab.startswith('P'):
        TIMP+=[(G(a),troot(a),0.48+0.04*n,'hit',0)]
        if lab in('R4','R8') and n>=1: TIMP+=[(G(a+2),39,0.4,'roll',1.0)]
        if lab=='R1' and n>=2: CYM.append((G(a),0.55+0.08*n))
        if lab=='R5' and n>=3: CYM.append((G(a),0.45+0.06*n))
    elif p=='V' and n>=2 and lab in('V1','V3','V5','V7'):
        TIMP+=[(G(a),troot(a),0.32+0.03*n,'hit',0)]
TIMP=[t for t in TIMP if t[0]<FIN-1e-6]+[(FIN,44,0.65,'hit',0),(FIN+0.5,44,0.35,'roll',1.2)]
CYM.append((FIN,0.9))
# round sub bass
bn=[]; x=0.0; step=0.5
def low_at(x):
    for s,d,m in V['L']:
        if s<=x+1e-6<s+d: return m
    return None
while x<TOT-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>45: mb-=12
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-2+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
    x+=step
bn.insert(0,(T(0.2),T(LEAD),32,0.6))
# ---- render
end_last=T(END_B)+2.2; total=end_last+4; n_tot=int(total*SR)
marks=[('lead',T(0)),('intro',T(LEAD))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
EX=expr_fn()
import vengine
def vs(nm): return [(t0,t1,p,v/127,(v/127)**1.3) for t0,t1,p,v in tracks.get(nm,[])]
VCFG={'vln1':('vln',-0.45,0.9),'vln2':('vln',0.4,0.8),'vla':('vla',0.2,0.8),'vc':('vc',0.12,0.95),'cb':('cb',0.05,0.75),
      'vlo':('vln',-0.5,0.6),'vcs':('vc',-0.1,1.0),'fl':('fl',-0.15,0.6),'ob':('ob',-0.1,0.55),'obw':('ob',0.05,0.55),'cl':('cl',0.05,0.65),'clw':('cl',0.15,0.65),
      'bsn':('bsn',0.15,0.7),'bsn2':('bsn',0.22,0.6),'hn1':('hn',-0.35,0.6),'hn2':('hn',-0.25,0.6),'hn3':('hn',-0.3,0.65),'tp1':('tp',0.12,0.5),'tp2':('tp',0.2,0.42),
      'tb1':('tb',0.25,0.55),'tb2':('tb',0.32,0.6),'tu':('tu',0.35,0.6)}
def vstem(name,insts):
    acc=np.zeros((n_tot,2),np.float32)
    for nm in insts:
        if nm not in tracks: continue
        smp,pan,g=VCFG[nm]; low=smp in('vc','cb','tu','bsn')
        acc+=vengine.render(smp,[(a,b-(0.04 if low else 0),p,v,am) for a,b,p,v,am in vs(nm)],n_tot,pan=pan,release=0.18 if low else 0.35)*g
    if np.abs(acc).max()>0: sf.write(PFX+name+'.wav',acc,SR); print('stem',name,flush=True)
for name,insts in {'flute':['fl'],'oboe':['ob','obw'],'clarinet':['cl','clw'],'bassoon':['bsn','bsn2'],'horn':['hn1','hn2','hn3'],
                   'trumpet':['tp1','tp2'],'trombone':['tb1','tb2'],'tuba':['tu']}.items(): vstem(name,insts)
# strings = VSCO section lines layered with the soft-string pad (as before), softened 2-5 kHz
vv=np.zeros((n_tot,2),np.float32)
for nm in ('vln1','vln2','vla','vc','cb','vlo','vcs'):
    if nm in tracks:
        smp,pan,g=VCFG[nm]; low=smp in('vc','cb')
        vv+=vengine.render(smp,[(a,b-(0.04 if low else 0),p,min(v,0.55),am) for a,b,p,v,am in vs(nm)],n_tot,pan=pan,release=0.18 if low else 0.35)*g
for nm_,src,pan_ in (('vln_sp',spv,0.35),('vla_sp',spa,0.2)):          # no beat-1 cello spiccato (sounded like a knock)
    vv+=vengine.render(nm_,[(a,b,p,min(v/127,0.75),(v/127)**1.2*0.85) for a,b,p,v in src],n_tot,pan=pan_,short=True,maxlen=0.5)
ss=render_stem(PFX+'pad.wav',[dict(prog=49,pan=0,notes=tracks['pad'],expr=EX)],n_tot); os.remove(PFX+'pad.wav')
st=ss/rms(ss)*0.75+vv/rms(vv)*0.55; st=bp(st,lo=35,hi=9000); st=biquad(st,'peak',3400,-2.5,1.0); st=biquad(st,'peak',350,1.5,0.8)
st*=0.04/rms(st); sf.write(PFX+'strings.wav',st,SR); del st,ss,vv; print('stem strings',flush=True)
# steady pipe organ from real samples (no tremulant): manual chords and the 16' pedal line
for nm_,stem_,pan_ in (('org','organ',0.0),('ped','pedal',0.0)):
    if nm_ in tracks:
        o_=vengine.render_organ([(a,b,p,0.5,(v/127)) for a,b,p,v in tracks[nm_]],n_tot,pan=pan_,release=0.3)
        sf.write(PFX+stem_+'.wav',o_,SR); print('stem',stem_,flush=True)
STEMS={}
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
CR={k:sf.read(f'vsco/Percussion/cymbal-crash1_{k}_rr1.wav',always_2d=True,dtype='float32')[0] for k in ('mf','ff')}
for i,(b_,g_) in enumerate(CYM):
    x_=CR['ff' if g_>0.7 else 'mf']; x_=x_/np.abs(x_).max(); n_=min(len(x_),int(3.2*SR)); x_=x_[:n_].copy(); f_=int(1.4*SR); x_[n_-f_:]*=np.linspace(1,0,f_)[:,None]**2
    add(pb,x_,T(b_)-0.01,0.32*g_)
sf.write(PFX+'timp.wav',bp(pb,lo=35),SR); print('stem timp',flush=True)
print('done',flush=True)
