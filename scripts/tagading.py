# Tagading from the user's recording "Tagading_bpm_125_tagading_only_1.wav" (tagading only, 125 bpm, stereo).
# The recording is cut into single strokes on its 125-bpm beat grid; each beat of the song gets the strokes of one source beat,
# re-triggered at the same relative positions (not time-stretched), keeping the original phrases bar by bar.
# tgbeats = [(t0_sec, t1_sec, level, beat_in_bar 0..3)].
import numpy as np, soundfile as sf, functools, os
from scipy.signal import butter, sosfilt, find_peaks
from scipy.ndimage import uniform_filter1d
SR=44100
SRC=os.environ.get('TAGADING_SRC','tg125.wav'); SRC_BPM=125.0
@functools.lru_cache(None)
def analyse():
    x,sr=sf.read(SRC,always_2d=True,dtype='float32'); assert sr==SR
    m=x.mean(1); e=np.abs(sosfilt(butter(2,150,'hp',fs=SR,output='sos'),m)); env=uniform_filter1d(e,int(0.004*SR))
    d=np.clip(np.diff(env,prepend=0),0,None)
    pk,_=find_peaks(d,height=np.percentile(d,99.3)*0.4,distance=int(0.045*SR)); on=pk/SR
    beat=60/SRC_BPM; P=beat/4
    amp=np.array([np.abs(m[p:p+int(0.02*SR)]).max() for p in pk])
    off=(np.angle(np.sum(amp*np.exp(2j*np.pi*on/P)))/(2*np.pi))*P%P     # small latency of the export (about 14 ms)
    ph=off+beat*float(os.environ.get('TG_SHIFT_BEATS','0.5'))           # the recording's strong strokes sit on the 8th after the file grid: shift so they land on the beats
    strokes=[]
    for i,t in enumerate(on):
        t1=on[i+1] if i+1<len(on) else t+0.3
        L=int(min(0.3,max(0.03,(t1-t)-0.004))*SR); a=max(0,int(t*SR)-int(0.002*SR))       # stop before the next stroke (no ghost attacks)
        s=x[a:a+L].copy(); k=int(0.0015*SR); s[:k]*=np.linspace(0,1,k)[:,None]
        f=min(len(s),int(0.012*SR)); s[-f:]*=(np.linspace(1,0,f)**2)[:,None]
        strokes.append((t,s,float(np.abs(s).max())))
    beats={}
    allamp=np.array([a for _,_,a in strokes]); strong=np.percentile(allamp,60)
    for t,s,a in strokes:
        x_=(t-ph)/beat
        q=round(x_*4)/4                                      # lock every stroke to the 16th grid of the drums (no 32nd ornaments at this slow tempo)
        j=int(np.floor(q+1e-9)); rel=q-j
        if j>=0:
            lst=beats.setdefault(j,[]); hit=[i for i,(r_,s_) in enumerate(lst) if abs(r_-rel)<1e-6]
            if hit:                                              # two strokes on the same slot: keep the stronger one
                i=hit[0]
                if np.abs(lst[i][1]).max()<a: lst[i]=(rel,s)
            else: lst.append((rel,s))
    nb=max(beats)+1
    ok=[j for j in range(nb) if len(beats.get(j,[]))>=2]
    return beats,ok,float(np.abs(x).max())
def typical_bars(nsel=2):
    """the most typical (medoid) bar of the recording and the bar that follows it -> a steady 2-bar groove"""
    beats,ok,amax=analyse(); bars=sorted({j//4 for j in ok if all((j//4)*4+k in beats for k in range(4))})
    def vec(b):
        v=np.zeros(32)
        for k in range(4):
            for rel,s in beats.get(b*4+k,[]): i=int(round((k+rel)*8))%32; v[i]=max(v[i],np.abs(s).max())
        return v/(np.linalg.norm(v)+1e-9)
    V=np.array([vec(b) for b in bars]); S=V@V.T; avg=S.mean(1); m=bars[int(np.argmax(avg))]
    nxt=m+1 if (m+1 in bars and float(vec(m+1)@vec(m))>0.75) else m
    return [m,nxt]
def render(tgbeats,total,pan=0.2,steady=True):
    beats,ok,amax=analyse(); n=int(total*SR); out=np.zeros((n,2),np.float32)
    bars=typical_bars() if steady else sorted({j//4 for j in ok if all((j//4)*4+k in beats for k in range(4))}); bi=0; cur=None; last_bib=None
    for t0,t1,lvl,bib in sorted(tgbeats):
        bib=int(bib)%4
        if cur is None or bib<=last_bib: cur=bars[bi%len(bars)]; bi+=1          # new bar -> next source bar
        last_bib=bib
        for rel,s in beats.get(cur*4+bib,[]):
            i=int((t0+rel*(t1-t0))*SR); m=min(len(s),n-i)
            if m>0 and i>=0: out[i:i+m]+=s[:m]*(lvl/amax)
    if pan:
        g=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414; out*=g[None,:]
    return out
if __name__=='__main__':
    beats,ok,amax=analyse(); print('source beats',len(ok),'strokes/beat median',int(np.median([len(beats[j]) for j in ok])))
