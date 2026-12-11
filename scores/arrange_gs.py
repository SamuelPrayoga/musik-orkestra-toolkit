# KJ 99 "Gita Sorga Bergema" (Hark! the herald angels sing) -- played in F major, 4/4, quarter = 86, 3 stanzas, Christmas, majestic.
# Full-orchestra setting.  Intro = last line; interlude (last 1.5 bars) between stanzas.  Extra ornaments (16th scale
# fills on held notes, descant, pizzicato pulse, scale runs into each stanza) only in the gaps; harmony stays SATB.
import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/root/work/orch')
from scipy.ndimage import uniform_filter1d
from orchlib import *
from score_gs import build
NV=3; PFX='gs_'; BPM=86; q=60/BPM; LEAD=-1.4
V,REG,SEC,TOT=build(NV); RG={n:(a,b) for n,a,b in REG}
def G(s): return LEAD+s
FIN=G(TOT-2); END_B=FIN+2.0
grid=np.arange(0,END_B+10.01,0.01); fac=np.ones_like(grid)
def stretch(b0,b1,amt): global fac; fac+=amt*((grid>=G(b0))&(grid<G(b1)))
stretch(RG['intro'][1]-1,RG['intro'][1],0.12)
for n in (1,2): stretch(RG[f'v{n}'][1]-1,RG[f'v{n}'][1],0.08)
fac+=0.35*np.clip((grid-G(TOT-6))/4,0,1)*(grid<FIN); fac=np.where(grid>=FIN,2.5,fac)   # final chord = 5 beats
cum=np.concatenate([[0],np.cumsum(fac[:-1]*0.01)]); T0=0.5
def T(B): return T0+np.interp(B,grid,cum)*q
def sect(s):
    if s<SEC[0][0]: return SEC[0]
    for a,b,k,r in SEC:
        if a-1e-6<=s<b-1e-6: return a,b,k,r
    return SEC[-1]
def stz(r): return 0 if r=='intro' else int(r[1:]) if r[0]=='v' else 10+int(r[1:])
def region_of(s): return sect(min(s,TOT-0.01))[3]
def line_of(s):
    r=region_of(s); a=RG[r][0]; L=int((s-a+1e-6)//16)+1
    return 5 if r[0]!='v' else min(5,L)
def bib(x): return x%4
P_,MP,MF,F_,FF=.40,.48,.56,.66,.76
DYN={0:[F_]*5,1:[MF,MF,F_,F_,F_],2:[MP,MP,MF,MF,F_],3:[F_,F_,FF,FF,FF],12:[MF]*5,13:[MF]*5}
HAIR={0:[0]*5,1:[0,+1,0,0,0],2:[0,+1,0,+1,0],3:[0,+1,0,0,0],12:[0]*5,13:[0]*4+[+1]}
def dyn_at(s):
    r=region_of(s); st=stz(r); L=line_of(s); v=DYN[st][L-1]; h=HAIR[st][L-1]
    a=RG[r][0]+(0 if r[0]!='v' else (L-1)*16); span=(RG[r][1]-RG[r][0]) if r[0]!='v' else 16; x=np.clip((s-a)/span,0,1)
    if h>0: v=v+((DYN[st][L] if L<5 else v+0.1)-v)*x
    return v
gx=np.arange(0,END_B+10,0.25); gd=uniform_filter1d(np.array([dyn_at(min(max(b-LEAD,2.0),TOT-0.01)) for b in gx]),size=7,mode='nearest')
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
        st=stz(region_of(s0)); L=line_of(s0); mm=m+tr
        if lo is not None and mm<lo: mm+=12
        if hi is not None and mm>hi: mm-=12
        if when(st,L): addn(name,gs,ge,mm,(30+80*D(gs))*a)
# ---------------- melody plan ----------------
LEADS={0:{5:'tp1'},1:{1:'vn1',2:'vn1',3:'hn1',4:'tp1',5:'vn1'},2:{1:'ob1',2:'fl1',3:'vc',4:'vn1',5:'vn1'},3:dict.fromkeys(range(1,6),'vn1'),12:{5:'ob1'},13:{5:'hn1'}}
def lead(st,L): return LEADS[st].get(L)
HI8=lambda st,L: st==3 or (st in(0,1,2) and L==5)
TUT=lambda st,L: st in(0,3) or (st==1 and L>=4) or (st==2 and L==5)
# ---------------- STRINGS ----------------
P('vn1','S',a=0.85,when=lambda st,L: lead(st,L)=='vn1' and not HI8(st,L))
P('vn1','S',12,a=0.72,when=lambda st,L: HI8(st,L))
P('vn1','A',12,a=0.42,when=lambda st,L: lead(st,L)!='vn1' and not HI8(st,L) and lead(st,L)!='tp1',hi=86)
P('vn1','S',a=0.62,when=lambda st,L: lead(st,L)=='tp1' and not HI8(st,L))
P('vn2','S',a=0.75,when=lambda st,L: HI8(st,L)); P('vn2','A',a=0.7,when=lambda st,L: not HI8(st,L))
P('va','A',a=0.65,when=lambda st,L: HI8(st,L)); P('va','T',a=0.7,when=lambda st,L: not HI8(st,L))
P('vc','S',-12,a=0.9,when=lambda st,L: lead(st,L)=='vc')
P('vc','T',a=0.75,when=lambda st,L: st==3 and L>=3)
P('vc','B',a=0.72,when=lambda st,L: lead(st,L)!='vc' and not (st==3 and L>=3),hi=55)
P('cb','B',-12,a=0.7,lo=28,hi=48,when=lambda st,L: not (st==2 and L<=2))
P('cb','B',-12,a=0.45,lo=28,hi=48,when=lambda st,L: st==2 and L<=2)
# ---------------- WOODWINDS ----------------
for nm in ('ob1','fl1'): P(nm,'S',a=0.9,when=lambda st,L,nm=nm: lead(st,L)==nm)
P('fl1','S',12,a=0.42,when=lambda st,L: lead(st,L)!='fl1' and (HI8(st,L) or (st==1 and L in(2,4))),hi=96)
P('picc','S',24,a=0.26,when=lambda st,L: (st==3 and L>=3) or (st==0),hi=105)
P('fl2','A',12,a=0.32,when=lambda st,L: st in(0,3) or (st==1 and L==5),hi=93)
P('ob1','S',a=0.5,when=lambda st,L: lead(st,L)!='ob1' and st in(0,3))
P('ob2','A',a=0.52,when=lambda st,L: st in(0,3,12) or (st==1 and L>=3) or (st==2 and L>=4))
P('cl1','A',a=0.5,when=lambda st,L: st in(0,3,12,13) or (st==1 and L>=2) or (st==2 and L>=3))
P('cl2','T',a=0.5,when=lambda st,L: st in(0,3,12,13) or (st==1 and L>=2) or (st==2 and L>=3))
P('bn1','T',a=0.55,when=lambda st,L: st in(0,3,12) or (st==1 and L>=3) or (st==2 and L>=4))
P('bn2','B',a=0.55,when=lambda st,L: st in(0,3,12) or (st==1 and L>=3) or (st==2 and L>=4),hi=57)
P('cbn','B',-12,a=0.45,when=lambda st,L: TUT(st,L),lo=28,hi=48)
# ---------------- BRASS ----------------
P('hn1','S',a=0.85,when=lambda st,L: lead(st,L)=='hn1')
P('hn1','S',a=0.55,when=lambda st,L: lead(st,L)=='tp1' or (st==3 and L<=2))
P('hn1','A',a=0.55,when=lambda st,L: lead(st,L) not in('hn1','tp1') and ((st==3 and L>=3) or (st in(1,2) and L==5)))
P('hn2','A',a=0.55,when=lambda st,L: st in(0,3,13) or (st==1 and L>=2) or (st==2 and L==5))
P('hn3','T',a=0.55,when=lambda st,L: st in(0,3,13) or (st==1 and L>=2) or (st==2 and L>=4))
P('hn4','B',a=0.5,when=lambda st,L: st in(0,3,13) or (st==1 and L>=2) or (st==2 and L==5),hi=57)
P('tp1','S',a=0.78,when=lambda st,L: lead(st,L)=='tp1')
P('tp1','S',a=0.62,when=lambda st,L: lead(st,L)!='tp1' and (st==3 or (st in(1,2) and L==5)))
P('tp2','A',a=0.45,when=lambda st,L: (st==3 and L>=3) or st==0 or (st==1 and L==5))
P('tb1','T',a=0.52,when=lambda st,L: TUT(st,L))
P('tb2','B',a=0.5,when=lambda st,L: TUT(st,L),hi=55)
P('tu','B',-12,a=0.5,when=lambda st,L: TUT(st,L),lo=28,hi=48)
# ---------------- ORNAMENTS (only in the gaps; built from the chord / G-major scale) ----------------
SCALE={5,7,9,10,0,2,4}
def scale_dn(top,n):
    out=[]; m=top
    while len(out)<n:
        if m%12 in SCALE: out.append(m)
        m-=1
    return out
FILL={0:'fl1',1:'fl1',2:'fl2',3:'picc',12:'cl1',13:'fl1'}
for s0,d0,m0 in V['S']:
    st=stz(region_of(s0))
    if d0<2-1e-6 or s0>=TOT-2-1e-6: continue
    rr=region_of(s0)
    if rr[0]!='v' and s0>=RG[rr][1]-2-1e-6: continue
    c=voices_at(s0+1); pcs={c[v]%12 for v in c}
    tops=[m for m in range(m0+1,m0+13) if m%12 in pcs]
    if not tops: continue
    dv=D(G(s0+1)); nm=FILL[st]
    if lead(st,line_of(s0))==nm: nm='fl2'
    if st==2:                                   # calm stanza: two 8ths
        for j,mm in enumerate(scale_dn(tops[-1],2)): addn(nm,G(s0+1+0.5*j),G(s0+1+0.5*j)+0.48,mm,26+52*dv)
    else:                                       # 16th-note scale ornament, doubled by glockenspiel an octave up
        tr=12 if nm=='picc' else 0
        for j,mm in enumerate(scale_dn(tops[-1],4)):
            addn(nm,G(s0+1+0.25*j),G(s0+1+0.25*j)+0.24,mm+tr,(28+50*dv)*(1.0 if j==0 else 0.85))
            if j==0 and st in(0,1,3): addn('glk',G(s0+1),G(s0+1)+0.6,mm+12,30+26*dv)
# runs into every stanza: descending 16th scale G5..A4 on the 2nd half of the last held chord (flute + violins I)
for r,a0,b0 in REG:
    if r[0]=='v': continue
    x=b0-1.0; dv=D(G(x))
    for j,mm in enumerate(scale_dn(77,4)):
        addn('fl1',G(x+0.25*j),G(x+0.25*j)+0.24,mm,34+40*dv); addn('vn1',G(x+0.25*j),G(x+0.25*j)+0.24,mm,30+36*dv)
    for j,mm in enumerate(scale_dn(72,4)):
        addn('fl2',G(x+0.25*j),G(x+0.25*j)+0.24,mm-12+12,24+30*dv)
# descant: flute 2 + violins II sustain the highest chord tone above the melody in half notes (stanza 1 lines 3-4, stanza 3 line 3)
for r,a0,b0 in REG:
    st=stz(r)
    if st not in(1,3): continue
    for x in np.arange(a0,b0-2,2.0):
        L=line_of(x)
        if not ((st==1 and L in(3,4)) or (st==3 and L==3)): continue
        c=voices_at(x)
        if 'S' not in c: continue
        up=[m for m in range(c['S']+3,c['S']+10) if m%12 in {c[v]%12 for v in c}]
        if up:
            m=up[0]; dv=D(G(x)); addn('fl2' if st==1 else 'ob2',G(x),G(x+2)-0.05,m,26+40*dv)
# pizzicato pulse (alto + tenor on every beat) under stanza 1 lines 1-2, the first thing listeners hear after the intro
for xi in range(int(RG['v1'][0]),int(RG['v1'][0])+32):
    x=float(xi); c=voices_at(x); dv=D(G(x))
    for v in ('A','T'):
        if v in c: addn('pz',G(x),G(x)+0.5,c[v],34+40*dv)
# celesta doubles the melody an octave up, softly, in stanza 1 lines 1-2
for s0,d0,m0 in V['S']:
    if stz(region_of(s0))==1 and line_of(s0)<=2: addn('cel',G(s0),G(s0)+min(d0,1.5),m0+12,30+30*D(G(s0)))
# ---------------- PIANO (pop colour) ----------------
for i8 in range(int(TOT*2)):
    x=i8*0.5
    if x<2 or x>=TOT-2: continue
    st=stz(region_of(x)); L=line_of(x)
    if not ((st==2 and L>=3) or (st==3 and L>=4)): continue
    c=voices_at(x); dv=D(G(x))
    if len(c)<4: continue
    if abs(x-round(x))<1e-6:
        for m in sorted({c['S'],c['A'],c['T']}): addn('pno',G(x),G(x)+0.9,m,30+40*dv)
        if bib(x)%2<1e-6: addn('pno',G(x),G(x)+1.9,c['B']-12 if c['B']-12>=28 else c['B'],34+40*dv); addn('pno',G(x),G(x)+1.9,c['B'],30+36*dv)
    else: addn('pno',G(x),G(x)+0.45,c['A'],22+28*dv)
# ---------------- HARP: rolled chords at line starts (stanza 2, intro) ----------------
for r,a0,b0 in REG:
    st=stz(r)
    if st not in(0,2): continue
    for x in np.arange(a0,b0-1,16.0):
        c=voices_at(x); ch=sorted({c[v] for v in c}); dv=D(G(x))
        for j,m in enumerate(ch): addn('hp',G(x)+j*0.12,G(x)+3.5,m,34+40*dv)
# ---------------- CELESTA / GLOCKENSPIEL / BELLS ----------------
for xi in range(2,int(TOT)):
    x=float(xi); c=voices_at(x); st=stz(region_of(x)); L=line_of(x)
    if len(c)<3: continue
    if st==2 and L<=2:
        up=sorted({c[v]+12 for v in ('A','T','S') if v in c and c[v]+12<=91}); addn('cel',G(x),G(x)+0.9,up[xi%len(up)],(22+34*D(G(x))))
for s0,d0,m0 in V['S']:
    st=stz(region_of(s0)); L=line_of(s0)
    if ((st==1 and L>=3) or (st==3 and L>=3) or (st==0 and L==5)) and bib(s0)%2<1e-6 and s0<TOT-2: addn('glk',G(s0),G(s0)+1.0,m0+12,34+30*D(G(s0)))
BELLS=[]
for r,a0,b0 in REG:
    st=stz(r)
    for x in np.arange(a0,b0-1,16.0):
        L=line_of(x)
        if st==0 or (st==1 and L in(1,3,5)) or (st==3) or (st==2 and L==5): BELLS.append(x) if r[0]=='v' or r=='intro' else None
for x in BELLS:
    c=voices_at(x); addn('bel',G(x)-0.057/q,G(x)+3,c['S'],60*D(G(x))+20)
for m_ in (53,65): addn('bel',FIN-0.057/q,END_B,m_,72)
# ---------------- TIMPANI (no rolls) + BASS DRUM / CYMBALS ----------------
def tpitch(m):
    m=m%12+36
    while m<41: m+=12
    return m
PAT={0:[17,18,19,20],1:[1,5,9,11,13,15,17,19],2:[9,11,13,17,19],3:[1,3,5,7,9,10,11,12,13,15,16,17,19],12:[19],13:[19,20]}
ZG={0:0.42,1:0.36,2:0.32,3:0.44,12:0.30,13:0.36}
# Timpani / cymbal peaks exactly where Samuel marked them (beat offsets inside a stanza; stanza starts on the pickup).
GREEN=[32,33,34,35,41,42,43]                 # single timpani strokes ("Bangsa-bangsa ... bersoraklah")
RED=[40,52,54,64,68,70]                      # cymbal peaks (+ timpani)
SG={1:1.0,2:0.75,3:1.15}
TIMP=[]; PERC=[]
for r,a0,b0 in REG:
    if r=='intro': hits=[(a0+0,'r'),(a0+4,'r'),(a0+6,'r')]; g=1.0
    else: g=SG[int(r[1:])]; hits=[(a0+o,'g') for o in GREEN]+[(a0+o,'r') for o in RED]
    for x,kind in hits:
        TIMP.append((G(x),tpitch(voices_at(x)['B']),(0.34 if kind=='g' else 0.42)*g))
        if kind=='r':
            PERC.append((G(x),'cym',0.22*g))
            if r in('v3','intro'): PERC.append((G(x),'bd',0.26*g))
TIMP+=[(FIN,41,0.48)]; PERC+=[(FIN,'bd',0.34),(FIN,'cym',0.26)]
for b,m,g in TIMP: SCORE.setdefault('tim',[]).append((b-LEAD,b-LEAD+1,m))
for b,kind,g in PERC: SCORE.setdefault('perc',[]).append((b-LEAD,b-LEAD+1,{'bd':43,'cym':49}[kind]))
bn=[]
for s,d,m in V['B']:
    mb=m-12
    while mb>40: mb-=12
    gs=G(s); ge=G(s+d) if s+d<TOT-1e-6 else END_B
    if bn and bn[-1][2]==mb and abs(bn[-1][1]-T(gs))<1e-3: bn[-1]=(bn[-1][0],T(ge),mb,bn[-1][3])
    else: bn.append((T(gs),T(ge),mb,0.25+0.75*D(gs)))
_vt={}
for r,a0,b0 in REG:
    if r[0]=='v': _vt[r[1:]]=[round(float(T(G(a0+16*i))),2) for i in range(5)]
json.dump({'v':_vt},open(PFX+'times.json','w'))
_sn={}
for r,a0,b0 in REG:
    if r[0]=='v': _sn[r[1:]]=[(s_-a0,round(float(T(G(s_))),3)) for s_,d_,m_ in V['S'] if a0-1e-6<=s_<b0-1e-6]
json.dump(_sn,open(PFX+'snotes.json','w'))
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
ST['pizz']=vrend('pz','pizz',0.15,release=0.4)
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
TGT={'strings':0,'horn':-4.0,'woodwind':-4.0,'trumpet':-6.0,'trombone':-7.0,'glock':-16.0,'bells':-11.0,'timp':-3.0,'celesta':-12.0,'harp':-9.0,'piano':-8.0,'perc':-10.0,'pizz':-9.0}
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
