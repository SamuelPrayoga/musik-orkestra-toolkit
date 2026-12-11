# BE 591 "Boru Sion" -- Es = do, 4/4, quarter = 87, 4 stanzas, Advent.  Same instrumentation and stanza plan as BE 590 "Advent":
# big film-style strings (Sonatina + VSCO sections + soft pad, legato), woodwinds, horns, soft trumpets, trombone,
# steady pipe organ, Salamander grand piano (chords + arpeggios), soft celesta / glockenspiel / tubular bells,
# a few soft harp glissandi, pizzicato, timpani, string tremolo, Tutti; the bass line is only the round sub bass.
# No sleigh bells, no fast sparkle runs.  Mood: Advent -- quiet expectation, candle light, growing hope -> "He comes".
# Intro = last 4 bars of the refrain (bars 21-24).  Ending: last chord (3 beats + rest) -> 5 beats, dying away.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_b591 import build
NV=4; PFX='bs_'; BPM=87; q=60/BPM; LEAD=3.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
LAST=TOT-1
FIN=G(TOT-4); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac+=0.25*np.clip((grid-G(ib-3))/3,0,1)*(grid<G(ib))
fac=np.where((grid>=G(ib))&(grid<G(ib)+0.3),1.8,fac)
fac+=0.4*np.clip((grid-G(TOT-10))/6,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,5/3,fac)                    # last chord: 3 beats -> 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def where(s):
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    p='A' if k<=8 else 'B' if k<=16 else 'C'
    return n,p,k,s-a
LV={0:.56,1:.47,2:.54,3:.62,4:.72}
POFF={'A':0.0,'B':0.02,'C':0.05}
def base(B):
    if B<LEAD: return 0.33+0.23*B/LEAD
    s=B-LEAD; n,p,k,r=where(min(s,TOT-0.01))
    o=POFF[p]+(-0.03 if k in(4,8,12,16,20,24) else 0)+(0.02 if k in(13,14,15) else 0)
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
        if s+d>=LAST-1e-6: ge=END_B
        yield s,gs,ge,m
def put(name,v,tr=0,a=1.0,when=lambda n,p: True):
    for s,gs,ge,m in notes(v):
        n,p,k,r=where(s)
        if when(n,p): addn(name,gs,ge,m+tr,a)
# ---- 4 stanzas (Beethoven-style growth: strings carry the line, woodwinds colour, horns hold harmony,
#      trumpets + timpani only in the big passages; growth by adding layers)
#  1 waiting in the dark: flute melody, piano arpeggios, soft strings, celesta glimmer
#  2 oboe -> clarinet, pizzicato under woodwind chords, horn counter-melody, glockenspiel touch in line 2
#  3 violins carry the melody, horns + woodwind chords, string tremolo and timpani rolls in line 2 (the call "0 0 5")
#  4 "He comes": full orchestra, organ, trumpets, Tutti, tubular bells, rit + 5-beat final chord
VL={1:('fl','fl','vln'),2:('ob','cl','vln'),3:('vln','vln','vln'),4:('vln','tp','tp')}
lead=lambda n,p: 'tp' if n==0 else VL[n]['ABC'.index(p)]
BIG=lambda n,p: n==4 or (n==3 and p=='C') or n==0
WCH=lambda n,p: (n==2 and p in('A','B')) or (n==3 and p in('A','B'))
put('vln1','S',a=0.85,when=lambda n,p: lead(n,p) in('vln','tp') )
put('vln2','A',a=0.8); put('vla','T',a=0.8); put('vc','T',a=0.8)
put('vlo','S',12,a=0.6,when=lambda n,p: (n==4 and p in('B','C')) or n==0)
for v_ in ('S','A','T'): put('pad',v_,a=0.75,when=lambda n,p: not (n==3 and p=='C'))
for v_ in ('S','A','T'): put('trem',v_,a=0.7,when=lambda n,p: n==3 and p=='C')
for m in (51,58,63,67): addn('pad',0,LEAD,m,0.5)
put('fl','S',a=0.9,when=lambda n,p: lead(n,p)=='fl')
put('fl','S',12,a=0.45,when=lambda n,p: (n==4 and p in('B','C')) or (n==3 and p=='C'))
put('ob','S',a=0.85,when=lambda n,p: lead(n,p)=='ob')
put('cl','S',a=0.85,when=lambda n,p: lead(n,p)=='cl')
put('hn3','A',a=0.8,when=lambda n,p: n==2 and p in('B','C'))               # horn counter-melody (alto line)
put('tp1','S',a=0.7,when=lambda n,p: lead(n,p)=='tp' or (n==3 and p=='C'))
put('tp2','A',a=0.58,when=lambda n,p: n==4 and p in('B','C'))
put('bsn','T',a=0.75,when=lambda n,p: n in(2,3,4))
put('clw','A',a=0.7,when=WCH); put('obw','S',a=0.5,when=lambda n,p: n==3 and p in('A','B'))
put('hn1','A',a=0.75,when=lambda n,p: n in(3,4) or (n==2 and p=='C') or n==0)
put('hn2','T',a=0.75,when=lambda n,p: n in(3,4) or (n==2 and p=='C') or n==0)
put('tb1','T',a=0.7,when=BIG)
for v_ in ('S','A','T'): put('org',v_,a=0.62,when=lambda n,p: n==4 or n==0)
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
def low_at(x):
    for s,d,m in V['L']:
        if s<=x+1e-6<s+d: return m
    return None
def beat_in_bar(x):
    for a,b,k,r in SEC:
        if a-1e-6<=x<b-1e-6: return int(round(x-a))
    return 0
# grand piano: chords + arpeggios (never on the bass line, top kept below C6); pizzicato; flute shimmer; celesta; glockenspiel
for xi in range(int(TOT)-4):
    x=float(xi); c=voices_at(x)
    if len(c)<2: continue
    n,p,k,r=where(x); gb=G(x); dv=D(gb); bt=beat_in_bar(x)
    up=sorted({c[v] for v in ('S','A','T') if v in c}); top=c.get('S',up[-1]); lo=up[0]; mid=up[len(up)//2]
    pv=lambda b_: float(np.clip(b_*dv/0.55,18,82))
    if n==1 or (n==2 and p=='A'):                            # flowing 8th-note arpeggio
        arp=[lo,mid,top,mid]
        for j in range(2): addn('piano',gb+j*0.5,gb+j*0.5+1.2,arp[(xi*2+j)%4],vel=pv(40 if j==0 else 31))
    elif BIG(n,p):                                           # chords on every beat, top doubled an octave up
        for mm in up+([top+12] if top+12<=84 else []): addn('piano',gb,gb+0.95,mm,vel=pv(42 if bt in(0,2) else 32))
    else:                                                    # chord on beats 1 and 3, arpeggio on beats 2 and 4
        if bt in(0,2): [addn('piano',gb,gb+1.0,mm,vel=pv(38)) for mm in up]
        else:
            ar=[mid,top] if top+12>84 else [mid,top+12]
            for j in range(2): addn('piano',gb+j*0.5,gb+j*0.5+0.8,ar[j],vel=pv(30))
    if n==2 and p in('A','B'):                               # pizzicato
        if bt in(0,2): addn('pizz',gb,gb+0.4,lo,vel=np.clip(66*dv/0.6,30,100))
        else: [addn('pizz',gb,gb+0.35,mm,vel=np.clip(52*dv/0.6,25,90)) for mm in up[1:3]]
    if n==1 and p in('B','C'):                               # celesta glimmer (candle light)
        ar2=sorted({mm+12 for mm in up if mm+12<=88})
        for j in range(2): addn('celesta',gb+j*0.5,gb+j*0.5+0.5,ar2[(xi*2+j)%len(ar2)],vel=np.clip(44*dv/0.6,25,70))
    if ((n==2 and p=='C') or n==4 or n==0) and bt in(0,2) and k%2==1 and bt==0: addn('glock',gb,gb+0.9,top+12,vel=np.clip(32*dv/0.6,18,55))
# tubular bells: soft, on the big downbeats of line 2 and on the final chord
for (a,b,k,r) in SEC:
    n=0 if r=='intro' else int(r[1:])
    if (k in(17,21) and n in(3,4)) or (k==21 and n==0) or (k==1 and n==4):
        c=voices_at(a)
        if 'S' in c: addn('bells',G(a),G(a)+3,c['S'],vel=np.clip(62*D(G(a))/0.6,40,90)); addn('bells',G(a),G(a)+3,c['S']-12,vel=44)
for m_ in (63,75): addn('bells',FIN,END_B,m_,vel=70)
# harp: only a few soft glissandi (not into the high register)
def gliss(gb,root=51):
    tones=[m for m in range(51,80) if (m-root)%12 in(0,4,7)]; dv=D(gb)
    for j,m in enumerate(tones): addn('harp',gb-1+j/len(tones),gb+1.5,m,vel=np.clip((28+22*j/len(tones))*dv/0.6,18,70))
for n in (1,4): gliss(G(RG[f'v{n}'][0]))
for j,m in enumerate([51,55,58,63,67,70]): addn('harp',FIN+j*0.09,END_B+0.5,m,vel=42)
for j,m in enumerate([51,55,58,63,67,70]): addn('piano',FIN+j*0.07,END_B,m,vel=56-2*j)
# PSR-style Tutti on the big parts
for s,gs,ge,m in notes('S'):
    n,p,k,r=where(s)
    if not ((n==4 and p in('B','C')) or (n==3 and p=='C') or n==0): continue
    c=voices_at(s); nts=sorted({c[v] for v in ('S','A','T') if v in c})
    for mm in nts: addn('tut_s',gs,ge,mm,0.8); addn('tut_h',gs,ge,mm,0.7)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.7)
# timpani (Eb2 = 39 tuned up to Eb3? use Bb2 = 46 and Eb3 = 51 region of the drum: Eb 39, Bb 46)
TIMP=[(0,39,0.42,'roll',LEAD),(LEAD,39,0.6,'hit',0)]
CYM=[LEAD]
for (a,b,k,r) in SEC:
    if r=='intro':
        if k==23: TIMP+=[(G(a-2),46,0.35,'roll',2),(G(a),39,0.5,'hit',0)]
        continue
    n=int(r[1:])
    if k==1 and n in(3,4): TIMP+=[(G(a),39,0.42+0.04*n,'hit',0)]
    if k==9 and n in(3,4): TIMP+=[(G(a-2),46,0.35,'roll',2),(G(a),39,0.5,'hit',0)]
    if k==17 and n in(2,3,4): TIMP+=[(G(a-2),46,0.3+0.05*n,'roll',2),(G(a),39,0.42+0.04*n,'hit',0)]; CYM.append(G(a)) if n>=3 else None
    if k==21 and n in(3,4): TIMP+=[(G(a-2),46,0.38,'roll',2),(G(a),39,0.55,'hit',0)]
    if n==3 and k in(19,23): TIMP+=[(G(a),46,0.32,'roll',3)]
TIMP+=[(FIN,39,0.58,'hit',0)]
# round sub bass from the bass part
bn=[]; x=0.0; step=0.5
while x<TOT-1-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>45: mb-=12
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-4+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
    x+=step
bn.insert(0,(T(0.2),T(LEAD),39-12 if 39>45 else 39,0.6))
# ---- render
end_last=T(END_B)+2.2; total=end_last+4; n_tot=int(total*SR)
marks=[('lead',T(0)),('intro',T(LEAD))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
json.dump({'marks':marks,'end':end_last,'fin':[T(FIN),T(END_B)]},open(PFX+'meta.json','w')); print('length',round(end_last,1),flush=True)
EX=expr_fn()
import vengine
def vs(nm): return [(t0,t1,p,v/127,(v/127)**1.3) for t0,t1,p,v in tracks.get(nm,[])]
VCFG={'vln1':('vln',-0.45,0.9),'vln2':('vln',0.4,0.8),'vla':('vla',0.2,0.8),'vc':('vc',0.12,0.95),'cb':('cb',0.05,0.75),
      'vlo':('vln',-0.5,0.6),'vcs':('vc',-0.1,1.0),'fl':('fl',-0.15,0.6),'ob':('ob',-0.1,0.55),'obw':('ob',0.05,0.55),'clw':('cl',0.15,0.5),'cl':('cl',0.05,0.65),'fl2':('fl',0.3,0.45),
      'bsn':('bsn',0.15,0.7),'hn1':('hn',-0.35,0.6),'hn2':('hn',-0.25,0.6),'hn3':('hn',-0.3,0.65),'tp1':('tp',0.12,0.5),'tp2':('tp',0.2,0.42),
      'tb1':('tb',0.25,0.55),'tb2':('tb',0.32,0.6),'tu':('tu',0.35,0.6)}
def vstem(name,insts):
    acc=np.zeros((n_tot,2),np.float32)
    for nm in insts:
        if nm not in tracks: continue
        smp,pan,g=VCFG[nm]; low=smp in('vc','cb','tu','bsn')
        acc+=vengine.render(smp,[(a,b-(0.04 if low else 0),p,v,am) for a,b,p,v,am in vs(nm)],n_tot,pan=pan,release=0.18 if low else 0.35,even=True,legato=True)*g
    if np.abs(acc).max()>0: sf.write(PFX+name+'.wav',acc,SR); print('stem',name,flush=True)
for name,insts in {'flute':['fl','fl2'],'oboe':['ob','obw'],'clarinet':['cl','clw'],'bassoon':['bsn'],'horn':['hn1','hn2','hn3'],
                   'trumpet':['tp1','tp2'],'trombone':['tb1','tb2'],'tuba':['tu']}.items(): vstem(name,insts)
# strings = big orchestral section: Sonatina hall string sections + VSCO sections + soft string pad, legato, long release
SMAP={'vln1':'svn1','vlo':'svn1','vln2':'svn2','vla':'sva','vc':'svc'}
vv=np.zeros((n_tot,2),np.float32); so=np.zeros((n_tot,2),np.float32)
for nm in ('vln1','vln2','vla','vc','cb','vlo','vcs'):
    if nm in tracks:
        smp,pan,g=VCFG[nm]; low=smp in('vc','cb'); nl=[(a,b-(0.04 if low else 0),p,min(v,0.55),am) for a,b,p,v,am in vs(nm)]
        vv+=vengine.render(smp,nl,n_tot,pan=pan,release=0.5,even=0.7,legato=True)*g
        if nm in SMAP: so+=vengine.render(SMAP[nm],nl,n_tot,pan=-pan*0.8,release=0.8,even=0.7,legato=True)*g
ss=render_stem(PFX+'pad.wav',[dict(prog=49,pan=0,notes=tracks['pad'],expr=EX)],n_tot); os.remove(PFX+'pad.wav')
st=so/rms(so)*0.75+vv/rms(vv)*0.55+ss/rms(ss)*0.45; st=bp(st,lo=35,hi=10000); st=biquad(st,'peak',3200,-2.0,1.0); st=biquad(st,'peak',300,1.5,0.8)
st*=0.04/rms(st); sf.write(PFX+'strings.wav',st,SR); del st,ss,vv,so; print('stem strings',flush=True)
# harp and pizzicato from VSCO samples (left to ring)
hp=vengine.render('harp',[(a,b,p,v/127,(v/127)*0.9) for a,b,p,v in tracks.get('harp',[])],n_tot,pan=-0.3,short=True,maxlen=3.5); sf.write(PFX+'harp.wav',hp,SR)
pz=render_stem(PFX+'pizz.wav',[dict(prog=45,pan=0.1,notes=tracks.get('pizz',[]),expr=None)],n_tot)   # GM pizzicato strings (as in the earlier songs)
if pz is not None: sf.write(PFX+'pizz.wav',pz,SR)
del hp
for nm_,stem_ in (('org','organ'),('ped','pedal')):          # steady pipe organ from real samples (no tremulant)
    if nm_ in tracks: sf.write(PFX+stem_+'.wav',vengine.render_organ([(a,b,p,0.5,(v/127)) for a,b,p,v in tracks[nm_]],n_tot,release=0.3),SR); print('stem',stem_,flush=True)
STEMS={'bells':[('bells',14,0.15)],'celesta':[('celesta',8,0.25)],'glock':[('glock',9,0.2)],
 'tutti':[('tut_s',48,0.0),('tut_h',60,-0.1),('tut_b',61,0.1)]}
for st_,lst in STEMS.items():
    trs=[dict(prog=p,pan=pan,notes=tracks.get(nm,[]),expr=EX if nm not in('celesta','glock','bells') else None) for nm,p,pan in lst]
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
# round subwoofer bass (sub only, no glide, no other bass instrument)
b_=sub_bass_round(sorted(bn),n_tot,bright=True); sf.write(PFX+'bass.wav',(b_*0.05/rms(b_)).astype(np.float32),SR); print('stem bass',flush=True)
# string tremolo (GM 44) and sleigh bells (GM percussion, jingle bell)
if 'trem' in tracks: render_stem(PFX+'trem.wav',[dict(prog=44,pan=0,notes=tracks['trem'],expr=EX)],n_tot); print('stem trem',flush=True)
import piano_sal
pn=piano_sal.render(tracks.get('piano',[]),n_tot); sf.write(PFX+'piano.wav',pn,SR); print('stem piano',flush=True)
print('done',flush=True)
