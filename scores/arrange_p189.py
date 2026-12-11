# BE 189 "Paruak ma Harbangan i" -- F = do, 3/4, quarter = 82, 4 stanzas, Advent ("open the gates"), no drums.
# Form of a stanza (32 bars): A = bars 1-16 (mf, two 8-bar phrases), C = bars 17-24 (f -> ff, the call), D = bars 25-32 (mf).
# Intro = bars 25-32 (from the "5" on beat 3 of bar 25).  No interlude.
# Variation so the stanzas do not sound alike: every phrase has its own lead (clarinet, oboe, violins, horn, trumpet,
# violins in octaves) and every stanza its own accompaniment (piano arpeggios + celesta / pizzicato + woodwind chords /
# harp arpeggios + string tremolo / full orchestra + organ).  The flute only doubles softly an octave up in the f parts.
import numpy as np, soundfile as sf, json, sys, os
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_p189 import build
NV=4; PFX='pm_'; BPM=82; q=60/BPM; LEAD=-1.4          # no lead-in: the intro pickup starts after ~1 s
V,REG,SEC,TOT=build(NV)
RG={n:(a,b) for n,a,b in REG}
INTERS=[(a,b) for n,a,b in REG if n.startswith('inter')]
def G(s): return LEAD+s
LAST=TOT
FIN=G(TOT-3); END_B=FIN+3.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
ia,ib=RG['intro']; fac+=0.15*np.clip((grid-G(ib-3))/3,0,1)*(grid<G(ib))

fac+=0.45*np.clip((grid-G(TOT-8))/6,0,1)*(grid<FIN)
fac=np.where(grid>=FIN,5/3,fac)                    # last chord: 3 beats -> 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
# pass of each bar (bars 1-8 are sung twice)
PASS=[]; _seen={}
for _a,_b,_k,_r in SEC:
    _seen[(_r,_k)]=_seen.get((_r,_k),0)+1; PASS.append(_seen[(_r,_k)])
def sect(s):
    if s<SEC[0][0]: a,b,k,r=SEC[0]; return 0,a,b,k,r
    for i,(a,b,k,r) in enumerate(SEC):
        if a-1e-6<=s<b-1e-6: return i,a,b,k,r
    i=len(SEC)-1; a,b,k,r=SEC[i]; return i,a,b,k,r
# arrangement: stanza -> texture (1..4) and the lead for each line (A, A again, B first half, B second half)
class N_(int): pass
class P_(str): pass
LEADS={0:('hn','hn','hn','hn'),1:('ob','cl','vln','hn'),2:('vln','hn','tp','cl'),3:('ob','cl','vln','vln'),4:('vlo','tp','tp','vln')}
def stz(r): return 0 if r=='intro' else int(r[1:])
PASS=[]; _seen={}
for _a,_b,_k,_r in SEC:
    _seen[(_r,_k)]=_seen.get((_r,_k),0)+1; PASS.append(_seen[(_r,_k)])
def part(i,k,r):
    if r=='intro' or k==0 or k>=25: p=P_('B'); p.li=3; return p
    if k<=16: p=P_('A'); p.li=0 if k<=8 else 1; return p
    p=P_('C'); p.li=2; return p
def where(s):
    i,a,b,k,r=sect(s); st=stz(r); n=N_(st); n.st=st
    return n,part(i,k,r),k,s-a
# written dynamics from the book: mf (bars 1-16), f with crescendo hairpins (17-20), ff (21-24), mf (25-32);
# scaled per stanza (1 softest, 4 fullest); every 8-bar phrase swells a little and eases into its last bar
LV={0:(.50,.62),1:(.45,.57),2:(.46,.60),3:(.50,.66),4:(.58,.80)}
def dyn_at(s):
    i,a,b,k,r=sect(s); st=stz(r); lo,hi=LV[st]; sp=hi-lo; kk=25 if k==0 else k; x=(s-a)/3.0
    if kk<=16: v=lo+0.30*sp*((kk-1)/16)
    elif kk<=20: v=lo+0.62*sp+0.05*((kk-17)+x)/4
    elif kk<=24: v=hi
    else: v=lo+0.35*sp-0.05*((kk-25)+x)/8
    ph=(kk-1)%8+x; v+=0.03*np.sin(np.pi*min(ph,6)/6)-0.02*np.clip(ph-6,0,2)/2
    return v
def base(B):
    return dyn_at(min(B-LEAD,TOT-0.01))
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
lead=lambda n,p: LEADS[getattr(n,'st',int(n))][getattr(p,'li',3)]
BIG=lambda n,p: n==4 or (n==3 and p=='C') or n==0
WCH=lambda n,p: (n==2 and p in('A','B')) or (n==3 and p in('A','B'))
put('vln1','S',a=0.85,when=lambda n,p: lead(n,p) in('vln','tp','vlo'))
put('vln1','S',a=0.45,when=lambda n,p: n==1 and p=='A')                     # stanza 1: violins softly under the woodwind lead (clearer)
put('vln2','A',a=0.8); put('vla','T',a=0.8); put('vc','T',a=0.8,when=lambda n,p: lead(n,p)!='vc')
put('vc','S',-12,a=0.95,when=lambda n,p: lead(n,p)=='vc')               # stanza 3: cellos sing the melody
put('vla','A',a=0.55,when=lambda n,p: lead(n,p)=='vc')
put('vlo','S',12,a=0.6,when=lambda n,p: lead(n,p)=='vlo' or (n==4 and p=='C'))
for v_ in ('S','A','T'): put('pad',v_,a=0.75,when=lambda n,p: not (n==3 and p=='C'))
for v_ in ('S','A','T'): put('trem',v_,a=0.7,when=lambda n,p: n==3 and p=='C')
put('fl','S',12,a=0.3,when=lambda n,p: n in(3,4) and p=='C')      # flute only as a soft octave colour
put('ob','S',a=0.85,when=lambda n,p: lead(n,p)=='ob')
put('cl','S',a=0.85,when=lambda n,p: lead(n,p)=='cl')
put('hn3','S',a=0.85,when=lambda n,p: lead(n,p)=='hn')                      # horn sings the phrase
put('hn3','A',a=0.75,when=lambda n,p: n==3 and p=='A')                     # horn counter-melody (alto line)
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
        pass
    return int(round(x))%4
def ch8(x):
    c=voices_at(x); u=sorted({c[v] for v in ('S','A','T') if v in c}) or [65]; return u,c.get('S',u[-1])
# grand piano: chords + arpeggios (never on the bass line, top kept below C6); pizzicato; flute shimmer; celesta; glockenspiel
for xi in range(int(TOT)-2):
    x=float(xi); c=voices_at(x)
    if len(c)<2: continue
    n,p,k,r=where(x); gb=G(x); dv=D(gb); bt=beat_in_bar(x)
    up=sorted({c[v] for v in ('S','A','T') if v in c}); top=c.get('S',up[-1]); lo=up[0]; mid=up[len(up)//2]
    pv=lambda b_: float(np.clip(b_*dv/0.55,18,82))
    if n==3 and p=='A':                                      # stanza 3: calm, one soft piano chord per bar (no running notes)
        if bt==0: [addn('piano',gb,gb+2.9,mm,vel=pv(34)) for mm in up]
    elif n==1 or (n==2 and p=='B'):                          # flowing 8th-note arpeggio
        for j in range(2):
            u_,t_=ch8(x+j*0.5); arp=[u_[0],u_[len(u_)//2],t_,u_[len(u_)//2]]
            addn('piano',gb+j*0.5,gb+j*0.5+1.2,arp[(xi*2+j)%4],vel=pv(40 if j==0 else 31))
    elif BIG(n,p):                                           # chords on every beat, top doubled an octave up
        for mm in up+([top+12] if top+12<=84 else []): addn('piano',gb,gb+0.95,mm,vel=pv(42 if bt==0 else 32))
    else:                                                    # chord on beat 1, arpeggio on beats 2-3
        if bt==0: [addn('piano',gb,gb+1.0,mm,vel=pv(38)) for mm in up]
        else:
            for j in range(2):
                u_,t_=ch8(x+j*0.5); m_=u_[len(u_)//2]; ar=[m_,t_] if t_+12>84 else [m_,t_+12]
                addn('piano',gb+j*0.5,gb+j*0.5+0.8,ar[j],vel=pv(30))
    if n==2 and p in('A','B'):                               # pizzicato
        if bt in(0,2): addn('pizz',gb,gb+0.4,lo,vel=np.clip(66*dv/0.6,30,100))
        else: [addn('pizz',gb,gb+0.35,mm,vel=np.clip(52*dv/0.6,25,90)) for mm in up[1:3]]
    if n==1 and p in('B','C'):                               # celesta glimmer (candle light)
        for j in range(2):
            ar2=sorted({mm+12 for mm in ch8(x+j*0.5)[0] if mm+12<=88})
            addn('celesta',gb+j*0.5,gb+j*0.5+0.5,ar2[(xi*2+j)%len(ar2)],vel=np.clip(44*dv/0.6,25,70))
    if (n in(2,4) and p=='C') and bt==0: addn('glock',gb,gb+0.9,top+12,vel=np.clip(32*dv/0.6,18,55))
# tubular bells: soft, on the big downbeats of line 2 and on the final chord
for (a,b,k,r) in SEC:
    n=where(a)[0]
    if (k==21 and n==4) or (k==17 and n==3):
        c=voices_at(a)
        if 'S' in c: addn('bells',G(a)-0.057/q,G(a)+3,c['S'],vel=np.clip(62*D(G(a))/0.6,40,90)); addn('bells',G(a)-0.057/q,G(a)+3,c['S']-12,vel=44)
for m_ in (65,77): addn('bells',FIN-0.057/q,END_B,m_,vel=70)
# harp: only a few soft glissandi (not into the high register)
def gliss(gb,root=51):
    tones=[m for m in range(51,80) if (m-root)%12 in(0,4,7)]; dv=D(gb)
    for j,m in enumerate(tones): addn('harp',gb-1+j/len(tones),gb+1.5,m,vel=np.clip((28+22*j/len(tones))*dv/0.6,18,70))
# no harp glissandi at the transitions
for j,m in enumerate([53,57,60,65,69,72]): addn('harp',FIN+j*0.09,END_B+0.5,m,vel=42)
for j,m in enumerate([53,57,60,65,69,72]): addn('piano',FIN+j*0.07,END_B,m,vel=56-2*j)
# PSR-style Tutti on the big parts
for s,gs,ge,m in notes('S'):
    n,p,k,r=where(s)
    if not ((n==4 and p in('B','C')) or (n==3 and p=='C') or n==0): continue
    c=voices_at(s); nts=sorted({c[v] for v in ('S','A','T') if v in c})
    for mm in nts: addn('tut_s',gs,ge,mm,0.8); addn('tut_h',gs,ge,mm,0.7)
    for mm in nts[1:]: addn('tut_b',gs,ge,mm,0.7)
# timpani (Eb2 = 39 tuned up to Eb3? use Bb2 = 46 and Eb3 = 51 region of the drum: Eb 39, Bb 46)
# timpani (three drums: F2 41, Bb2 46, C3 48), played as notes on the strong moments, following the bass root:
#   refrain: Bb on the downbeat of "6. 6 1 6", F on "5 3 5 5 5", C on the last 8th before the held "3.", F on the held note.
#   stanza 2 only touches; stanzas 3, 5, 6 and the intro play the pattern; stanzas 1 and 4 stay without timpani.
#   rolls only where a roll belongs, all slow-swelling recorded rolls: the 3 held beats after the intro, into stanza 6,
#   and under the final chord.
TIMP=[]; CYM=[]
# timpani on F2 41, Bb2 46, C3 48, D3 50, on the bass roots of the strong bars.
# THE PEAK of every stanza (bar 21, ff): crescendo roll -- timpani roll on Bb (bar 20, 3 beats, soft mallets, swelling)
# together with a suspended-cymbal roll (mallets, recorded crescendo) -- arriving on the downbeat of bar 21 as a
# tutti hit: timpani D (low punch) + orchestral crash cymbal (shimmer, mf sample, softened top: not harsh).
# Size grows with the stanza: stanza 1 gentle, stanza 4 fullest.  Other hits: C at 17, Bb at 19, Bb at 22-24, C at 28, F at 32.
SZ={1:0.55,2:0.72,3:0.86,4:1.0}
for i,(a,b,k,r) in enumerate(SEC):
    n=where(a)[0]; st=getattr(n,'st',0); g=0.34 if r=='intro' else 0.30+0.05*(st-3)
    if r=='intro':
        if k==28: TIMP+=[(G(a),48,0.30,'hit',0)]
        if k==32: TIMP+=[(G(a),41,0.30,'hit',0)]
        continue
    z=SZ[st]
    # the marked peaks (bars 18, 19 and 22, 23 -- the crescendo bars): a 2-beat crescendo roll (timpani +
    # suspended cymbal, 35% softer than before) on beats 2-3 of the bar before, peaking on the downbeat with one timpani
    # stroke on the bass root and the orchestral crash
    if k in(17,18,21,22):                                   # peaks on bars 18, 19, 22, 23 only
        nxt={17:46,18:46,21:46,22:46}[k]; ff=1.0 if k>=21 else 0.85
        TIMP+=[(G(a+3),nxt,(0.50*z+0.12)*ff*0.5*0.55,'hit',0)]; CYM.append((G(a+3),2.0,z*ff*0.55))   # no roll: straight to the peak (timpani + crash), soft
    if st>=2:
        if k==17: TIMP+=[(G(a),48,g if st>2 else 0.26,'hit',0)]
        if k==28: TIMP+=[(G(a),48,g-0.04 if st>2 else 0.26,'hit',0)]
    if st>=3:
        if k==24: TIMP+=[(G(a+1),41,g-0.08,'hit',0)]
        if k==32 and b<TOT-1e-6: TIMP+=[(G(a),41,g-0.04,'hit',0)]
TIMP+=[(FIN,41,0.52,'hit',0),(FIN+0.5,41,0.22,'rollend',END_B-FIN+1.0)]
# round sub bass from the bass part
bn=[]; x=0.0; step=0.5
while x<TOT-1e-6:
    m=low_at(x)
    if m is not None:
        mb=m-12
        while mb>40: mb-=12
        gs=G(x); ge=G(min(x+step,TOT)) if x+step<TOT-3+1e-6 else END_B
        if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
        else: bn.append((T(gs),T(ge),mb,(0.15+0.85*D(gs))*(0.75 if where(x)[0].st==1 else 1.0)))   # stanza 1: lighter bass (not muffled)
    x+=step
# ---- render
end_last=T(END_B)+2.2; total=end_last+4; n_tot=int(total*SR)
marks=[('lead',T(0)),('intro',T(G(RG['intro'][0])))]+[(n,T(G(a))) for n,a,b in REG if n!='intro']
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
ROLLD='vsco/Percussion/Timpani/Rolls/'
def timp_roll(midi,length):
    d=min(TBASE,key=lambda k_: abs(TBASE[k_]-midi)); x,sr=sf.read(f'{ROLLD}Timpani{d}_Roll_v3_rr1_Sum.wav',always_2d=True,dtype='float32')
    x=x[int(1.0*sr):int((1.0+length*2**((midi-TBASE[d])/12)+0.2)*sr)]
    x=resample(x,int(len(x)*2**((TBASE[d]-midi)/12)*SR/sr),axis=0).astype(np.float32)[:int(length*SR)]
    ref=timp_sample(midi,'v3',1); return x*(0.45*rms(ref[:int(0.4*SR)])/(rms(x)+1e-9))
pb=np.zeros((n_tot,2),np.float32); rng=np.random.default_rng(5); k_=0
for b,m,g,kind,dur in TIMP:
    t0=T(b)
    if kind=='hit': k_+=1; add(pb,timp_sample(m,'v4' if g>=0.55 else 'v3',1+k_%2),t0-0.004,g*(0.6+0.5*D(b)))
    else:                                       # recorded roll (VSCO), steady middle part, shaped: swell in, short release
        t1=T(b+dur); L=t1-t0; seg=timp_roll(m,L+0.6); nn=len(seg); tt=np.arange(nn)/SR
        if kind=='roll': env=0.35+0.65*np.clip(tt/max(L,1e-3),0,1)**1.5          # gentle crescendo into the next downbeat
        elif kind=='swell': env=0.12+0.88*np.clip(tt/max(L,1e-3),0,1)**2.0       # crescendo roll from almost nothing to the peak
        else: env=np.clip(tt/0.4,0,1)*np.clip(1-(tt-0.3)/max(L,1e-3),0,1)**1.2    # under the final chord: fade in, die away
        rel=np.clip((t1+0.25-(t0+tt))/0.25,0,1); seg=seg*(env*rel)[:,None]
        add(pb,seg.astype(np.float32),t0,g*(0.6+0.5*D(b)))
# orchestral cymbals (VSCO): suspended-cymbal crescendo roll (mallets) ending exactly on the peak, then a crash on it
PER='vsco/Percussion/'
def cyl(f):
    x,sr=sf.read(PER+f,always_2d=True,dtype='float32')
    if sr!=SR: x=resample(x,int(len(x)*SR/sr),axis=0).astype(np.float32)
    if x.shape[1]==1: x=np.repeat(x,2,1)
    return x
SUS=cyl('susCymb1-cresc-Median_v1.wav'); SUS_PK=3.70
CR=[cyl('cymbal-crash1_mf_rr1.wav'),cyl('cymbal-crash1_mf_rr2.wav')]
TREF=np.abs(timp_sample(50,'v4',1)).max()
for i,(b_,lb,z) in enumerate(CYM):
    tp=T(b_); L=tp-T(b_-lb); a0=int(max(0,SUS_PK-L)*SR); a1=int(SUS_PK*SR)
    seg=SUS[a0:a1].copy(); nn=len(seg); fo=int(0.03*SR); seg[-fo:]*=np.linspace(1,0,fo)[:,None]
    seg*=(np.linspace(0,1,nn)**0.6)[:,None]                                   # starts from silence
    c=bp(CR[i%2],hi=9000)                                                    # soften the very top: shimmer, not harsh
    add(pb,c*(1.02*z*TREF/(np.abs(c).max()+1e-9)),tp-0.004)
sf.write(PFX+'timp.wav',bp(pb,lo=35),SR); print('stem timp',flush=True)
# round subwoofer bass (sub only, no glide, no other bass instrument)
b_=sub_bass_round(sorted(bn),n_tot,bright=True); sf.write(PFX+'bass.wav',(b_*0.05/rms(b_)).astype(np.float32),SR); print('stem bass',flush=True)
# string tremolo (GM 44) and sleigh bells (GM percussion, jingle bell)
if 'trem' in tracks: render_stem(PFX+'trem.wav',[dict(prog=44,pan=0,notes=tracks['trem'],expr=EX)],n_tot); print('stem trem',flush=True)
import piano_sal
pn=piano_sal.render(tracks.get('piano',[]),n_tot); sf.write(PFX+'piano.wav',pn,SR); print('stem piano',flush=True)
print('done',flush=True)
