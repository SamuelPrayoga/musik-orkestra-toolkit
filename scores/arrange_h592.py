# "Hosianna di Anak ni Raja Daud" -- Bes = do, 4/4, quarter = 82, 2 stanzas, "mangurdot" (light Batak / Simalungun dance feel).
# Same orchestral palette as the standard (Boru Sion v10) but no drums, no tagading.  Groove comes from the written
# syncopations (dotted-quarter + 8th figures), light offbeat "chuk" in pizzicato, syncopated piano comping and a few
# horn stabs -- never busy.  Oboe as the sarune-like lead voice.  Bass line: only the round sub bass, articulated
# with the written bass rhythm (repeated notes re-struck) so the groove is felt.
# Intro = refrain II (bars 17-20).  Ending: last chord 3 beats -> 5 beats.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_h592 import build
NV=2; PFX='hs_'; BPM=82; q=60/BPM; LEAD=3.0
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
LAST=TOT
FIN=G(TOT-3); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']                                  # no slowing at the end of the intro: the groove runs straight into stanza 1
fac+=0.35*np.clip((grid-G(TOT-7))/4,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,5/3,fac)                    # last chord: 3 beats -> 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
# pass number of each bar inside its stanza (refrains are sung twice)
PASS=[]; _seen={}
for a,b,k,r in SEC:
    key=(r,k); _seen[key]=_seen.get(key,0)+1; PASS.append(_seen[key])
def where(s):
    for i,(a,b,k,r) in enumerate(SEC):
        if a-1e-6<=s<b-1e-6: break
    n=0 if r=='intro' else int(r[1:])
    p='A' if k<=8 else 'B' if k<=12 else 'C' if k<=16 else 'D'
    if p in('B','D') and PASS[i]==2: p=p+'2'
    return n,p,k,s-a
LV={0:.5,1:.5,2:.62}
POFF={'A':0.0,'B':0.02,'B2':0.05,'C':0.03,'D':0.06,'D2':0.09}
def base(B):
    if B<LEAD: return 0.33+0.17*B/LEAD
    s=B-LEAD; n,p,k,r=where(min(s,TOT-0.01))
    return LV[n]+POFF[p]+(-0.03 if k in(4,8,12,16,20,21) else 0)
gx=np.arange(0,END_B+10,0.25); gd=np.array([base(b) for b in gx]); gd=uniform_filter1d(gd,size=9,mode='nearest')
def D(B): return float(np.interp(B,gx,gd))
tsec=np.array([T(b) for b in gx])
def expr_fn(lo=0.5): return lambda t: lo+(1-lo)*min(1.0,float(np.interp(t,tsec,gd))/0.8)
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
# ---- plan (lead voice per part)
#  intro  oboe (sarune colour) over pizzicato offbeats, piano, soft strings
#  1  A oboe | B flute+violins, B2 violins + horn counter | C horn | D violins + flute 8va, D2 + soft trumpet
#  2  A violins, oboe on the alto line | B clarinet, B2 trumpet soft + Tutti | C strings + horn | D/D2 full, organ, Tutti
LEAD_={0:{'D':'ob'},1:{'A':'ob','B':'fl','B2':'vln','C':'hn','D':'vln','D2':'vln'},2:{'A':'vln','B':'cl','B2':'tp','C':'vln','D':'vln','D2':'tp'}}
lead=lambda n,p: LEAD_[n].get(p,'vln')
BIG=lambda n,p: (n==2 and p in('B2','D','D2')) or (n==1 and p=='D2')
put('vln1','S',a=0.85,when=lambda n,p: lead(n,p) in('vln','tp') or (n==1 and p=='B'))
put('vln2','A',a=0.78); put('vla','T',a=0.78); put('vc','T',a=0.75,when=lambda n,p: n>=1)
put('vlo','S',12,a=0.55,when=lambda n,p: n==2 and p in('D','D2'))
for v_ in ('S','A','T'): put('pad',v_,a=0.7)
for m in (46,53,58,62): addn('pad',0,LEAD,m,0.45)
put('ob','S',a=0.9,when=lambda n,p: lead(n,p)=='ob')
put('ob','A',a=0.6,when=lambda n,p: n==2 and p=='A')                        # oboe counter line in stanza 2
put('fl','S',a=0.85,when=lambda n,p: lead(n,p)=='fl')
put('fl','S',12,a=0.42,when=lambda n,p: (n==1 and p in('D','D2')) or (n==2 and p in('D','D2')))
put('cl','S',a=0.85,when=lambda n,p: lead(n,p)=='cl')
put('hn3','S',a=0.9,when=lambda n,p: lead(n,p)=='hn')
put('hn3','A',a=0.72,when=lambda n,p: (n==1 and p=='B2') or (n==2 and p=='C'))
put('tp1','S',a=0.66,when=lambda n,p: lead(n,p)=='tp' or (n==1 and p=='D2'))
put('tp2','A',a=0.55,when=lambda n,p: n==2 and p in('B2','D2'))
put('bsn','T',a=0.7,when=lambda n,p: n>=1 and p in('A','C'))
put('clw','A',a=0.65,when=lambda n,p: (n==1 and p in('B','C')) or (n==2 and p=='A'))
put('tb1','T',a=0.66,when=BIG)
for v_ in ('S','A','T'): put('org',v_,a=0.5,when=lambda n,p: n==2 and p in('D','D2'))
def voices_at(x): return {v:m for v in ('S','A','T','B') for s,d,m in V[v] if s<=x+1e-6<s+d}
def ch(x):
    c=voices_at(x); up=sorted({c[v] for v in ('S','A','T') if v in c}); top=c.get('S',up[-1]) if up else None
    return up,top
def beat_in_bar(x):
    for a,b,k,r in SEC:
        if a-1e-6<=x<b-1e-6: return (x-a)+(3 if k==0 else 0)
    return 0
# groove layer, on the 8th grid, every note from the chord sounding at that 8th
for i8 in range(int((TOT-3)*2)):
    x=i8*0.5; up,top=ch(x)
    if len(up)<2: continue
    n,p,k,r=where(x); gb=G(x); dv=D(gb); bt=beat_in_bar(x); off=abs(bt-round(bt))>0.25
    pv=lambda b_: float(np.clip(b_*dv/0.55,18,84))
    inner=[m for m in up if m!=top] or up
    pos=bt%4
    # pizzicato "chuk": short, only on the & of 2 and the & of 4 (a light backbeat), never on the bass line
    if (n==0 or (n==1 and p in('A','C')) or (n==2 and p in('A','C'))) and pos in(1.5,3.5):
        for m in inner[:2]: addn('pizz',gb,gb+0.22,m,vel=np.clip(46*dv/0.55,24,78))
    # piano keeps the mangurdot rhythm all the way through (soft, under the melody): 1, &2, 3, &4
    if pos in(0.0,1.5,2.0,3.5):
        L_=0.9 if pos in(0.0,2.0) else 0.45
        for m in up: addn('piano',gb,gb+L_,m,vel=pv({0.0:38,1.5:32,2.0:34,3.5:28}[pos]))
    # horn stabs on the syncopated accent (the & of 2) in the refrains of stanza 2 and the last refrain of stanza 1
    if pos==1.5 and ((n==2 and p in('B2','D','D2')) or (n==1 and p=='D2')):
        for nm,m in zip(('hn1','hn2'),sorted(inner)[-2:]): addn(nm,gb,gb+0.4,m,vel=pv(54))
    # celesta 8ths (refrain I, second time, stanza 1) and glockenspiel on refrain II downbeats (stanza 2)
    if n==1 and p=='B2':
        ar=sorted({m+12 for m in up if m+12<=88}); addn('celesta',gb,gb+0.45,ar[i8%len(ar)],vel=np.clip(42*dv/0.6,24,66))
    if n==2 and p in('D','D2') and pos==0: addn('glock',gb,gb+0.9,top+12,vel=np.clip(34*dv/0.6,18,58))
# tubular bells: refrain II downbeat of stanza 2 (melody note, 30 ms early for the slow attack) and the final chord
for i,(a,b,k,r) in enumerate(SEC):
    if r=='v2' and k==17 and PASS[i]==1:
        c=voices_at(a); addn('bells',G(a)-0.057/q,G(a)+3,c['S'],vel=np.clip(60*D(G(a))/0.6,40,86))
for m_ in (58,70): addn('bells',FIN-0.057/q,END_B,m_,vel=66)
# harp: glissando landing exactly on the first downbeat of each stanza (Bb major), final arpeggio
def gliss(gb,root=46):
    tones=[m for m in range(46,79) if (m-root)%12 in(0,4,7)]; dv=D(gb); L=len(tones)
    for j,m in enumerate(tones): addn('harp',gb-1+(j+1)/L,gb+1.5,m,vel=np.clip((28+22*j/L)*dv/0.6,18,70))
# (no glissandi at the transitions)
for j,m in enumerate([46,50,53,58,62,65]): addn('harp',FIN+j*0.09,END_B+0.5,m,vel=42)
for j,m in enumerate([46,50,53,58,62,65]): addn('piano',FIN+j*0.07,END_B,m,vel=56-2*j)
# Tutti on the biggest parts
for s,gs,ge,m in notes('S'):
    n,p,k,r=where(s)
    if not (n==2 and p in('B2','D2')): continue
    c=voices_at(s); nts=sorted({c[v] for v in ('S','A','T') if v in c})
    for mm in nts: addn('tut_s',gs,ge,mm,0.75); addn('tut_h',gs,ge,mm,0.65)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.65)
# timpani: light, only into refrain II and on the final chord (Bb = 46, F = 41)
TIMP=[]; CYM=[]
for i,(a,b,k,r) in enumerate(SEC):
    if r in('v1','v2') and k==17 and PASS[i]==1: TIMP+=[(G(a-1),41,0.3,'roll',1),(G(a),46,0.42+0.04*int(r[1:]),'hit',0)]
TIMP+=[(FIN,46,0.5,'hit',0)]
tracks['pizz']=[(a-0.022,b,m,v) for a,b,m,v in tracks.get('pizz',[])]
tracks['piano']=[(a-0.008,b,m,v) for a,b,m,v in tracks.get('piano',[])]
# round sub bass: the written bass rhythm (repeated notes re-struck = groove), one octave deep
bn=[]
for s,d,m in V['B']:
    mb=m-12
    while mb>40: mb-=12
    gs=G(s); ge=G(s+d) if s+d<TOT-1e-6 else END_B
    bn.append((T(gs),T(ge),mb,0.5+0.5*D(gs)))
bn.insert(0,(T(0.2),T(LEAD),34,0.55))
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
