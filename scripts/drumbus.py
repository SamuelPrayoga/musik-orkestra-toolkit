# "Band" drum bus, tuned by measurement to the drums of "Kau Yang Lama Dinantikan" 10 bait v3 (the approved reference):
# deep round kick, warm (darker) cymbals, less boxy mids, glued (lower crest), narrower stereo, a live room tail.
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from orchlib import match_eq, biquad, SR
def room_ir(rt=1.1,seed=3):
    n=int(rt*1.2*SR); t=np.arange(n)/SR; r=np.random.default_rng(seed)
    ir=r.standard_normal((n,2))*np.exp(-6.91*t/rt)[:,None]
    ir=sosfilt(butter(2,[180,6500],'bandpass',fs=SR,output='sos'),ir,axis=0)
    ir[:int(0.012*SR)]=0                                   # 12 ms pre-delay
    return (ir/np.sqrt((ir**2).sum(0).mean())).astype(np.float32)
def comp(x,ratio=3.0,pct=80,att=0.004,rel=0.12):
    lvl=np.sqrt(np.maximum(uniform_filter1d((x**2).mean(1),int(0.006*SR)),0)+1e-12); act=lvl>1e-4
    thr=np.percentile(lvl[act],pct) if act.any() else 1
    g=np.minimum(1.0,(np.maximum(lvl,1e-9)/thr)**(1/ratio-1))
    g=uniform_filter1d(np.minimum(g,maximum_filter1d(g,int(att*SR))),int(rel*SR))      # fast attack, smooth release
    return x*g[:,None].astype(np.float32)
def process(dd,ref,wet=0.32,side=0.45,ratio=3.0,par=0.55,limit=12.0):
    x,eq=match_eq(dd,ref,lo=30,hi=14000,limit=limit)
    x=par*comp(x,ratio)+(1-par)*x                          # parallel glue
    m=(x[:,0]+x[:,1])/2; s=(x[:,0]-x[:,1])/2*side; x=np.stack([m+s,m-s],1)
    r=np.stack([fftconvolve(x[:,c],room_ir()[:,c])[:len(x)] for c in range(2)],1)
    x=x+wet*r*np.sqrt(np.mean(x**2)/(np.mean(r**2)+1e-12))*0.5
    x=sosfilt(butter(2,28,'hp',fs=SR,output='sos'),x,axis=0)
    return x.astype(np.float32),eq
def feats(d,sr=SR):
    from scipy.signal import welch
    f,p=welch(d.mean(1),sr,nperseg=8192)
    bands=[(40,80),(80,150),(150,300),(300,600),(600,1200),(1200,2500),(2500,5000),(5000,10000),(10000,16000)]
    v=[10*np.log10(p[(f>=lo)&(f<hi)].mean()+1e-20) for lo,hi in bands]; spec=[round(a-v[4],1) for a in v]
    e=np.sqrt(np.maximum(uniform_filter1d((d.mean(1))**2,int(0.005*sr)),1e-14)); a=e>e.max()*0.01
    crest=round(20*np.log10(np.percentile(e[a],99.5)/np.sqrt(np.mean(d.mean(1)[a]**2))),1)
    S=d[:,0]+d[:,1]; D=d[:,0]-d[:,1]; width=round(10*np.log10(np.mean(D**2)/np.mean(S**2)+1e-12),1)
    pk=np.where((e[1:-1]>e[:-2])&(e[1:-1]>=e[2:])&(e[1:-1]>np.percentile(e[a],97)))[0]
    tail=round(float(np.median([20*np.log10(e[i+int(0.15*sr)]/e[i]) for i in pk if i+int(0.15*sr)<len(e)])),1)
    return dict(spec=spec,crest=crest,width=width,tail=tail)
