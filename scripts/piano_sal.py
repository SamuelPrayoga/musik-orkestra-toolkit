# Salamander Grand Piano (Yamaha C5, 16 velocity layers) renderer: notes [(t0,t1,midi,vel127)] -> stereo buffer
import numpy as np, soundfile as sf, functools, glob, re, os
from fractions import Fraction
from scipy.signal import resample_poly
SR=44100; DIR='salamander/Samples/'; PC={'C':0,'D#':3,'F#':6,'A':9}
@functools.lru_cache(None)
def index():
    out={}
    for f in glob.glob(DIR+'*.flac'):
        m=re.match(r'([A-G]#?)(\d)v(\d+)\.flac$',os.path.basename(f))
        if m: out.setdefault((int(m.group(2))+1)*12+PC[m.group(1)],{})[int(m.group(3))]=f
    return out
@functools.lru_cache(maxsize=2048)
def tone(midi,layer):
    idx=index(); root=min(idx,key=lambda r:abs(r-midi)); lays=idx[root]; L=min(lays,key=lambda l:abs(l-layer))
    x,sr=sf.read(lays[L],dtype='float32',always_2d=True)
    a=np.abs(x).max(1); i=max(0,int(np.argmax(a>0.01*a.max()))-int(0.002*sr)); x=x[i:i+int(9*sr)]
    fr=Fraction(SR/sr/2**((midi-root)/12)).limit_denominator(1000)
    y=resample_poly(x,fr.numerator,fr.denominator,axis=0).astype(np.float32)
    k=int(0.002*SR); y[:k]*=np.linspace(0,1,k)[:,None]; return y
def render(notes,n_tot,release=0.45,gain=0.5):
    out=np.zeros((n_tot,2),np.float32)
    for t0,t1,midi,vel in notes:
        v=vel/127; layer=int(np.clip(round(1+v*15),1,16)); y=tone(int(midi),layer)
        n=min(len(y),int((t1-t0+release)*SR)); seg=y[:n].copy(); r=min(n,int(release*SR))
        seg[n-r:]*=np.linspace(1,0,r)[:,None]**2
        i=int(t0*SR); m=min(n,n_tot-i)
        if m>0: out[i:i+m]+=seg[:m]*gain*(0.55+0.45*v)
    return out
