# SM Drums (sfzinstruments, CC0) -- a fully recorded acoustic kit (stereo kit mix per articulation),
# 8-32 velocity layers and 4-8 round robins per piece.  hits = [(t_sec, piece, vel)] -> stereo buffer.
# Same piece names as drumkit.py so the existing patterns can drive it.
import numpy as np, soundfile as sf, re, functools, os
from scipy.signal import resample_poly, butter, sosfilt
SR=44100; ROOT='smd/'
MAP={'K':'kick','S':'snare65reg','SE':'snare65reg','XS':'sidestick','T1':'tom1','T2':'tom2','T3':'tom4','T4':'tom4',
     'H':'closedhat','HP':'foothat','HO':'closedopenhat','R':'ride20tip','RB':'ride20bell','C1':'crash16','C2':'crash17'}
@functools.lru_cache(None)
def regions(name):
    """-> list of (lorand, hirand, [(lovel, hivel, path)]) groups"""
    txt=open(f'{ROOT}Programs/mappings/smdrums_sfz_{name}.sfz').read()
    groups=[]; cur=None; lr,hr=0.0,1.0
    for blk in re.split(r'(?=<group>|<region>)',txt):
        if blk.startswith('<group>'):
            lr=float(re.search(r'lorand=([\d.]+)',blk).group(1)) if 'lorand' in blk else 0.0
            hr=float(re.search(r'hirand=([\d.]+)',blk).group(1)) if 'hirand' in blk else 1.0
            cur=(lr,hr,[]); groups.append(cur)
        elif blk.startswith('<region>') and cur is not None:
            s=re.search(r'sample=(.+\.wav)',blk)
            if not s: continue
            lo=int(re.search(r'lovel=(\d+)',blk).group(1)) if 'lovel' in blk else 1
            hi=int(re.search(r'hivel=(\d+)',blk).group(1)) if 'hivel' in blk else 127
            cur[2].append((lo,hi,ROOT+s.group(1).strip().replace('..\\','').replace('\\','/')))
    return [g for g in groups if g[2]]
@functools.lru_cache(maxsize=3000)
def load(path):
    x,sr=sf.read(path,always_2d=True,dtype='float32')
    if x.shape[1]==1: x=np.repeat(x,2,1)
    if sr!=SR: x=resample_poly(x,SR,sr,axis=0).astype(np.float32)
    k=int(0.0015*SR); x[:k]*=np.linspace(0,1,k)[:,None]
    return x
_rng=np.random.default_rng(11); _last={}
def sample(piece,vel):
    gs=regions(MAP[piece]); r=_rng.random()
    cand=[g for g in gs if g[0]<=r<g[1]] or gs
    g=cand[0]
    if _last.get(piece)==id(g) and len(gs)>1:                # never the same round robin twice in a row
        g=gs[(gs.index(g)+1)%len(gs)]
    _last[piece]=id(g)
    for lo,hi,p in g[2]:
        if lo<=vel<=hi: return load(p)
    return load(g[2][-1][2])
def render(hits,total,only=None):
    n=int(total*SR); out=np.zeros((n,2),np.float32); hits=sorted(hits)
    closed=[t for t,p,v in hits if p in('H','HP')]
    for t,p,v in hits:
        if only is not None and p not in only: continue
        v=int(np.clip(v,1,127)); x=sample(p,v)
        if p in('C1','C2'): x=x[:int(4.5*SR)].copy(); f=int(1.5*SR); x[-f:]*=np.linspace(1,0,f)[:,None]**2
        if p in('R','RB'): x=x[:int(3.0*SR)].copy(); f=int(1.0*SR); x[-f:]*=np.linspace(1,0,f)[:,None]**2
        if p=='HO':                                          # hi-hat choke: the next closed / pedal hat cuts the open hat
            nxt=[c for c in closed if c>t+0.01]
            if nxt:
                L=int((nxt[0]-t)*SR); f=int(0.03*SR); x=x[:L+f].copy(); x[-min(f,len(x)):]*=np.linspace(1,0,min(f,len(x)))[:,None]
        g=0.85 if p=='SE' else 1.0
        i=int(t*SR); m=min(len(x),n-i)
        if m>0 and i>=0: out[i:i+m]+=x[:m]*g
    return out
