# Virtuosity Drums (Versilian Studios, CC0) -- close-mic snare / cross-stick / kick, mixed with a little overhead and room
# so it sounds like a real kit in a room, not distant.  hits=[(t_sec,piece,vel)], piece in S (snare centre), RS (rimshot),
# XS (cross-stick), K (kick).  Returns stereo float32.
import numpy as np, soundfile as sf, glob, re, functools
from scipy.signal import resample_poly, butter, sosfilt
SR=44100; R='vd/Samples/'
ART={'R':('ride','ride_ride'),'RB':('ride','ride_bell'),'C1':('crash','crash_crash'),'C2':('crash','crash_crash'),'S':('snare','snare_center'),'RS':('snare','snare_rimshot'),'XS':('snare','snare_crossstick'),'K':('kick','kick_snoff')}
MICS={'R':{'oh':1.0,'room':0.25},'RB':{'oh':1.0,'room':0.25},'C1':{'oh':1.0,'room':0.25},'C2':{'oh':1.0,'room':0.25},'S':{'snaremic':1.0,'oh':0.32,'room':0.10},'RS':{'snaremic':1.0,'oh':0.32,'room':0.10},
      'XS':{'snaremic':1.0,'oh':0.25,'room':0.06},'K':{'kickmic':1.0,'mid':0.22,'room':0.05}}
PAN={'R':0.4,'RB':0.4,'C1':-0.45,'C2':0.5,'S':-0.12,'RS':-0.12,'XS':-0.15,'K':0.0}
@functools.lru_cache(None)
def _load(f):
    x,sr=sf.read(f,dtype='float32',always_2d=True); x=x.mean(1)
    return resample_poly(x,441,480).astype(np.float32) if sr==48000 else x
@functools.lru_cache(None)
def layers(piece):
    """list of velocity layers (soft -> loud); each a list of round-robin mixes (mono)"""
    folder,art=ART[piece]; main=list(MICS[piece])[0]
    fs=glob.glob(f'{R}{main}/{folder}/{main}_{art}_vl*.flac')
    key=lambda f:(int(re.search(r'_vl(\d+)',f).group(1)),int(re.search(r'_rr(\d+)',f).group(1)) if '_rr' in f else 1)
    groups={}
    for f in sorted(fs,key=key): groups.setdefault(key(f)[0],[]).append(f)
    out=[]
    for vl in sorted(groups):
        rrs=[]
        for f in groups[vl]:
            mix=None
            for mic,g in MICS[piece].items():
                ff=f.replace(f'/{main}/',f'/{mic}/').replace(f'/{main}_',f'/{mic}_')
                try: y=_load(ff)*g
                except Exception: continue
                if mix is None: mix=y.copy()
                else: L=min(len(mix),len(y)); mix=mix[:L]+y[:L]
            rrs.append(mix)
        out.append(rrs)
    # order layers by actual peak level (robust against naming)
    out.sort(key=lambda rr: np.mean([np.abs(r).max() for r in rr]))
    return out
_rr={}
def sample(piece,vel):
    L=layers(piece); i=int(np.clip(round((vel/127)**1.1*(len(L)-1)),0,len(L)-1)); rr=L[i]
    k=_rr.get((piece,i),0); _rr[(piece,i)]=k+1; return rr[k%len(rr)]
def _peak(x,f0,gdb,Q=0.9):
    A=10**(gdb/40); w=2*np.pi*f0/SR; al=np.sin(w)/(2*Q); c=np.cos(w); b=[1+al*A,-2*c,1-al*A]; a=[1+al/A,-2*c,1-al/A]
    return sosfilt(np.array([b+a])/a[0],x,axis=0)
@functools.lru_cache(None)
def round_kick():
    n=int(0.45*SR); t=np.arange(n)/SR; f=46+54*np.exp(-t/0.03); ph=2*np.pi*np.cumsum(f)/SR
    y=np.sin(ph)*np.exp(-t/0.22); k=int(0.003*SR); y[:k]*=np.linspace(0,1,k); return y.astype(np.float32)
def render(hits,total):
    n=int(total*SR); out=np.zeros((n,2),np.float32)
    kick=np.zeros(n,np.float32)
    for t,p,v in sorted(hits):
        if p not in ART: continue
        v=int(np.clip(v,1,127)); x=sample(p,v); g=(0.3+0.7*(v/127)**1.5)
        i=int(t*SR); m=min(len(x),n-i)
        if m<=0 or i<0: continue
        if p in('C1','C2'): x=x[:int(3.5*SR)].copy(); f=int(1.2*SR); x[-f:]*=np.linspace(1,0,f)**2; m=min(len(x),n-i)
        if p in('R','RB'): x=x[:int(2.5*SR)].copy(); f=int(0.8*SR); x[-f:]*=np.linspace(1,0,f)**2; m=min(len(x),n-i)
        if p=='K':
            kick[i:i+m]+=x[:m]*g; s=round_kick(); mm=min(len(s),n-i); kick[i:i+mm]+=s[:mm]*g*0.55   # round low layer
            continue
        pan=PAN[p]; l=np.cos((pan+1)*np.pi/4)*1.414; r=np.sin((pan+1)*np.pi/4)*1.414
        out[i:i+m,0]+=x[:m]*g*l; out[i:i+m,1]+=x[:m]*g*r
    # kick: round and deep -- beater click softened, body at 55-65 Hz, boxiness removed
    kick=sosfilt(butter(2,3000,'lp',fs=SR,output='sos'),kick); kick=_peak(kick,60,3.5,0.8); kick=_peak(kick,380,-4.0,1.0)
    return out, np.stack([kick,kick],1).astype(np.float32)
