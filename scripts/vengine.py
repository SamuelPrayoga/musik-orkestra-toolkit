# VSCO-2-CE sample engine: sustained orchestral lines (strings, woodwinds, brass), pizzicato and harp.
# Note names in VSCO use middle C = C3  ->  midi = (octave + 2) * 12 + pitch class.
import numpy as np, soundfile as sf, glob, re, os, functools
from scipy.signal import resample_poly
SR=44100; R='vsco/'
DIRS={'vln':'Strings/Violin Section/susVib','vla':'Strings/Viola Section/susvib','vc':'Strings/Cello Section/susvib',
      'cb':'Strings/Solo Contrabass/SusVib','fl':'Woodwinds/Flute/susvib','ob':'Woodwinds/Oboe/Vib','cl':'Woodwinds/Clarinet/susLong',
      'bsn':'Woodwinds/Bassoon/sus','hn':'Brass/F Horn/sus','tp':'Brass/Trumpet/sus','tb':'Brass/Tenor Trombone/sus','tu':'Brass/Tuba/sus',
      'pizz':'Strings/Violin Section/Pizz','harp':'Strings/Harp',
      'vln_sp':'Strings/Violin Section/Spic','vla_sp':'Strings/Viola Section/spic','vc_sp':'Strings/Cello Section/spic','organ':'Keys/Organ/Quiet'}
SSO={'svn1':'1st Violins','svn2':'2nd Violins','sva':'Violas','svc':'Celli'}
SSOR='sso/Sonatina Symphonic Orchestra/Samples/'
PCS={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
@functools.lru_cache(None)
def index(inst):
    out=[]
    if inst in SSO:                                     # Sonatina Symphonic Orchestra section sustains (big hall strings)
        for f in glob.glob(SSOR+SSO[inst]+'/*-sus-*.wav'):
            m=re.search(r'-sus-([a-g]#?)(\d)\.wav$',f)
            if m: out.append(((int(m.group(2))+1)*12+PCS[m.group(1).upper()],2,f))
        return out
    if inst=='organ':                                   # pipe organ (soft flue stop): file number - 86 = midi
        return [(int(re.search(r'_(\d+)_rr',os.path.basename(f)).group(1))-86,2,f) for f in glob.glob(R+DIRS[inst]+'/NT5_Man3Quiet_*.wav')]
    for f in glob.glob(R+DIRS[inst]+'/*.wav'):
        b=os.path.basename(f); m=re.search(r'_([A-G]#?)(-?\d)_',b+'_')
        if not m: continue
        midi=(int(m.group(2))+(1 if inst=='harp' else 2))*12+PCS[m.group(1)]
        v=re.search(r'_v(\d)',b); dyn=int(v.group(1)) if v else 2
        if 'mp' in b.split('_')[-1]: dyn=1
        if b.endswith('_f.wav'): dyn=3
        out.append((midi,dyn,f))
    return out
@functools.lru_cache(None)
def load(f):
    x,sr=sf.read(f,always_2d=True,dtype='float32')
    if x.shape[1]==1: x=np.repeat(x,2,1)
    a=np.abs(x).max(1); thr=0.02*a.max(); i=max(0,int(np.argmax(a>thr))-int(0.004*SR))
    x=x[i:]; x/=a.max()+1e-9; return x
@functools.lru_cache(maxsize=4096)
def shifted(f,semi):
    x=load(f)
    if semi==0: return x
    r=2**(semi/12); up,down=_frac(1/r)
    return resample_poly(x,up,down,axis=0).astype(np.float32)
def _frac(x,maxd=200):
    from fractions import Fraction
    fr=Fraction(x).limit_denominator(maxd); return fr.numerator,fr.denominator
def pick(inst,midi,vel):
    idx=index(inst); dyns=sorted({d for _,d,_ in idx})
    want=dyns[min(len(dyns)-1,int(vel*len(dyns)))] if len(dyns)>1 else dyns[0]
    cand=[c for c in idx if c[1]==want] or idx
    m,d,f=min(cand,key=lambda c:(abs(c[0]-midi),c[0]<midi))
    return f,midi-m
from scipy.ndimage import uniform_filter1d as _uf
@functools.lru_cache(maxsize=4096)
def flat(f,semi,strength=1.0):
    """even sustain: remove the slow swells / dips of the sustain samples (keeps vibrato), quick natural attack"""
    x=shifted(f,semi); m=x.mean(1).astype(np.float64)
    e=np.sqrt(_uf(m**2,int((0.12 if strength>=1 else 0.3)*SR))+1e-12)
    a=int(0.25*SR); b=max(a+1,len(e)-int(0.4*SR)); tgt=np.percentile(e[a:b],60)
    g=np.clip(tgt/np.maximum(e,1e-9),0.3,8.0)**strength; g=_uf(g,int(0.05*SR))
    y=(x*g[:,None]).astype(np.float32); k=int((0.07 if strength>=1 else 0.15)*SR); y[:k]*=(np.linspace(0,1,k)**1.5)[:,None]
    return y/(tgt**strength*np.sqrt(np.mean(x**2))**(1-strength)+1e-9)*0.25
def render(inst,notes,n_tot,pan=0.0,release=0.35,short=False,maxlen=None,even=False,legato=False,double=False):
    """notes: [(t0,t1,midi,vel01,amp)] -> stereo float32 buffer"""
    out=np.zeros((n_tot,2),np.float32)
    notes=sorted(notes)
    for i,(t0,t1,midi,vel,amp) in enumerate(notes):
        passes=[(0,0.0,1.0)]+([(1,0.014,0.8)] if double else [])
        lin=legato and i>0 and notes[i-1][1]>=t0-0.06 and notes[i-1][0]<t0
        lout=legato and i+1<len(notes) and notes[i+1][0]<=t1+0.06 and notes[i+1][0]>t0
        for alt,dly,ga in passes:
            if alt:
                idx=index(inst); cand=sorted({c[0] for c in idx}, key=lambda c:abs(c-midi))
                mm=cand[1] if len(cand)>1 else cand[0]
                f=min([c for c in idx if c[0]==mm],key=lambda c:abs(c[1]-1-int(vel*2)))[2]; semi=midi-mm
            else: f,semi=pick(inst,midi,vel)
            x=flat(f,semi,float(even)) if (even and not short) else shifted(f,semi)
            rel=0.12 if lout else release
            off=int(0.09*SR) if (lin and even) else 0
            dur=t1-t0+(0.05 if lout else 0); n=int((dur+rel)*SR) if not short else (len(x) if maxlen is None else int(maxlen*SR))
            n=min(n,len(x)-off); seg=x[off:off+n].copy()
            if short:
                k0=min(n,int(0.003*SR)); seg[:k0]*=np.linspace(0,1,k0)[:,None]
            if short and maxlen is not None:
                k=min(n,int(0.12*SR)); seg[n-k:]*=np.linspace(1,0,k)[:,None]**2
            if not short:
                k=min(int((0.06 if lin else 0.012)*SR),n); seg[:k]*=np.linspace(0,1,k)[:,None]
                r=int(rel*SR); s0=max(0,n-r); seg[s0:]*=np.linspace(1,0,n-s0)[:,None]**1.5
            st=t0-(0.04 if lin else 0)+dly; i0=max(0,int(st*SR)); m=min(n,n_tot-i0)
            if m>0:
                sg=seg[:m]*amp*ga
                if alt: sg=sg[:,::-1]
                out[i0:i0+m]+=sg
    l=np.cos((pan+1)*np.pi/4); rr=np.sin((pan+1)*np.pi/4)
    out[:,0]*=l*1.414; out[:,1]*=rr*1.414
    return out
# ---- steady pipe organ: real attack from the sample, then a looped stable section (no swelling / tremulant)
@functools.lru_cache(None)
def organ_tone(f,midi,length=12.0):
    """steady pipe tone: one long, phase-matched loop (about 2 s) with an 80 ms equal-power crossfade -> no seam clicks"""
    x=load(f); fr=440*2**((midi-69)/12); P=SR/fr
    a=int(1.5*SR); xf=int(0.08*SR); mono=x.mean(1)
    ref=mono[a:a+xf]
    best=None
    for L0 in np.arange(int(1.8*SR),int(2.6*SR),max(1,int(P))):
        for d in range(-int(P),int(P)+1,max(1,int(P/24))):
            L=int(L0+d)
            if a+L+xf>=len(mono): continue
            c=np.dot(ref,mono[a+L:a+L+xf])/(np.linalg.norm(ref)*np.linalg.norm(mono[a+L:a+L+xf])+1e-9)
            if best is None or c>best[0]: best=(c,L)
    L=best[1]
    seg=x[a:a+L+xf].astype(np.float64)
    g=np.sqrt(np.mean(seg**2))+1e-9
    t=np.linspace(0,np.pi/2,xf)[:,None]
    loop=seg[:L].copy(); loop[:xf]=seg[:xf]*np.sin(t)+seg[L:L+xf]*np.cos(t)     # end of the loop flows into its start
    n=int(length*SR); reps=int(np.ceil(n/L))+1
    out=np.tile(loop,(reps,1))[:n]/g
    k=int(0.05*SR); out[:k]*=np.linspace(0,1,k)[:,None]**1.5          # smooth pipe onset, no sampled action / wind noise
    return (out*0.25).astype(np.float32)
import json as _js
@functools.lru_cache(maxsize=512)
def _organ_at(f,m,midi):
    tone=organ_tone(f,m); semi=midi-m-_OT.get(str(m),0)/100.0
    if abs(semi)>1e-3:
        up,down=_frac(1/2**(semi/12),2000); tone=resample_poly(tone,up,down,axis=0).astype(np.float32)
    return tone
_OT=_js.load(open('organ_tuning.json')) if os.path.exists('organ_tuning.json') else {}
def render_organ(notes,n_tot,pan=0.0,release=0.3):
    out=np.zeros((n_tot,2),np.float32); idx=index('organ')
    for t0,t1,midi,vel,amp in notes:
        m,_,f=min(idx,key=lambda c: abs(c[0]-midi)); tone=_organ_at(f,m,midi)
        n=min(int((t1-t0+release)*SR),len(tone)); seg=tone[:n].copy()
        r_=int(release*SR); s=max(0,n-r_); seg[s:]*=np.linspace(1,0,n-s)[:,None]
        i=int(t0*SR); mm=min(n,n_tot-i)
        if mm>0: out[i:i+mm]+=seg[:mm]*amp
    l=np.cos((pan+1)*np.pi/4); rr=np.sin((pan+1)*np.pi/4); out[:,0]*=l*1.414; out[:,1]*=rr*1.414
    return out
