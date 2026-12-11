# Tagading from Samuel's recording "Tagading_bpm_125_tagading_only_2.wav" (125 bpm, 4/4).  The playing sits on a 32nd grid
# (median deviation ~5 ms).  Every stroke is cut at its onset and re-triggered at the same grid slot (bar, 32nd) at the song's
# tempo: the sound is untouched (no time-stretch), the recording is played in order bar after bar so its variations flow.
import numpy as np, soundfile as sf, functools
from scipy.signal import butter, sosfilt, find_peaks
from scipy.ndimage import uniform_filter1d
SR=44100; SRC='tg125_2.wav'; BPM=125.0; DIV=8; OFF=0.0088
SHIFT=4      # the recording's strong strokes sit on the 8th after the file's grid: shift half a beat so they land on the beats
@functools.lru_cache(None)
def analyse():
    x,sr=sf.read(SRC,always_2d=True,dtype='float32'); assert sr==SR
    m=x.mean(1); e=np.abs(sosfilt(butter(2,150,'hp',fs=SR,output='sos'),m)); env=uniform_filter1d(e,int(0.004*SR))
    d=np.clip(np.diff(env,prepend=0),0,None)
    pk,_=find_peaks(d,height=np.percentile(d,99.3)*0.4,distance=int(0.045*SR)); on=pk/SR
    P=60/BPM/DIV; bars={}
    for i,t in enumerate(on):
        t1=on[i+1] if i+1<len(on) else t+0.3
        L=int(min(0.28,max(0.03,(t1-t)-0.003))*SR); a=max(0,int(t*SR)-int(0.002*SR))
        s=x[a:a+L].copy(); k=int(0.0015*SR); s[:k]*=np.linspace(0,1,k)[:,None]
        f=min(len(s),int(0.012*SR)); s[-f:]*=(np.linspace(1,0,f)**2)[:,None]
        q=(t-OFF)/P; slot=int(round(q))-SHIFT; dev=(q-round(q))*P; b,sl=divmod(slot,4*DIV)
        bars.setdefault(b,{}); old=bars[b].get(sl)
        if old is None or np.abs(old[1]).max()<np.abs(s).max(): bars[b][sl]=(dev,s)
    amax=float(np.abs(x).max())
    # the two strongest single strokes (high and low drum) for the final tremolo
    allst=[(np.abs(s).max(),s) for b in bars.values() for _,s in b.values()]
    allst.sort(key=lambda a:-a[0]); hi=allst[0][1]
    def cent(s): S=np.abs(np.fft.rfft(s.mean(1),4096)); f=np.fft.rfftfreq(4096,1/SR); return (S*f).sum()/(S.sum()+1e-9)
    c0=cent(hi); lo=next(s for a,s in allst[1:40] if abs(cent(s)-c0)>150)
    return bars,amax,(hi,lo) if cent(hi)>cent(lo) else (lo,hi)
def render(groups,total,tremolo=None,final=None,pan=0.2):
    """groups: [(T_fn, b0_beat, level)] one per 4-beat song group, in order; T_fn maps beats -> seconds"""
    bars,amax,(hi,lo)=analyse(); n=int(total*SR); out=np.zeros((n,2),np.float32)
    order=[b for b in sorted(bars) if len(bars[b])>=6]
    for gi,(Tf,b0,lvl) in enumerate(groups):
        src=bars[order[gi%len(order)]]
        for sl,(dev,s) in src.items():
            t=Tf(b0+sl/DIV)+dev; i=int(t*SR); m=min(len(s),n-i)       # keep the player's own micro-timing
            if m>0: out[i:i+m]+=s[:m]*(lvl/amax)
    if tremolo:                                                # (Tf, b_start, b_end, lvl): alternating high/low, faster and louder
        Tf,b1,b2,lvl=tremolo; x=b1; j=0
        while x<b2-1e-6:
            fr=(x-b1)/(b2-b1); step=0.25 if fr<0.5 else 0.125
            s=hi if j%2==0 else lo; i=int(Tf(x)*SR); m=min(len(s),n-i)
            if m>0: out[i:i+m]+=s[:m]*(lvl*(0.35+0.65*fr)/amax)
            x+=step; j+=1
    if final:
        Tf,b,lvl=final
        for s in (hi,lo):
            i=int(Tf(b)*SR); m=min(len(s),n-i); out[i:i+m]+=s[:m]*(lvl/amax)
    g=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414
    return out*g[None,:]
if __name__=='__main__':
    bars,amax,_=analyse(); print('bars',len(bars),'full bars',sum(len(b)>=6 for b in bars.values()))
