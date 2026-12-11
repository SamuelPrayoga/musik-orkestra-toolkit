# Tagading v3 (Des 2026): Samuel's recording kept exactly as recorded (no cutting, no reverb, no EQ).  The whole recording is
# stretched with Rubber Band R3 and every recorded beat is pinned to the song's beat times (same tempo map as the drums,
# including rallentando), so the strokes run with the drums and the natural ring of the drums stays continuous.
import numpy as np, soundfile as sf, subprocess, os, functools
from scipy.signal import butter, sosfilt, find_peaks
from scipy.ndimage import uniform_filter1d
SR=44100; SRC='tg_src.wav'; SBPM=125.0
@functools.lru_cache(None)
def grid():
    x,sr=sf.read(SRC,always_2d=True,dtype='float32'); m=x.mean(1)
    e=uniform_filter1d(np.abs(sosfilt(butter(2,150,'hp',fs=SR,output='sos'),m)),int(0.004*SR)); d=np.clip(np.diff(e,prepend=0),0,None)
    pk,_=find_peaks(d,height=np.percentile(d,99.3)*0.4,distance=int(0.045*SR)); on=pk/SR; amp=np.array([np.abs(m[p:p+1300]).max() for p in pk])
    P=60/SBPM/8; OFF=min(np.linspace(0,P,120),key=lambda o:np.median(np.abs((on-o)/P-np.round((on-o)/P))))
    sl=np.round((on-OFF)/P).astype(int); SH=int(np.argmax([amp[sl%8==k].mean() for k in range(8)]))
    fb=OFF+SH*P
    while fb-60/SBPM>=on[0]-0.02: fb-=60/SBPM
    # downbeat: beat position (mod 4) with the strongest on-beat strokes
    bp=np.round((on-fb)/(60/SBPM)).astype(int); onb=np.abs((on-fb)/(60/SBPM)-bp)<0.06
    k0=int(np.argmax([amp[onb&(bp%4==k)].mean() for k in range(4)]))
    return x,fb+k0*60/SBPM,on,amp
def sb(k): x,b0,on,amp=grid(); return b0+k*60/SBPM
def strokes_for_ending():
    """longest natural single strokes of a high and a low drum (for the final tremolo / hit)"""
    x,b0,on,amp=grid(); m=x.mean(1); out=[]
    for i in range(len(on)-1):
        L=on[i+1]-on[i]
        if L>=0.25: out.append((L,on[i],amp[i]))
    def pitch(t):
        i=int(t*SR); w=m[i:i+3528]*np.hanning(3528); S=np.abs(np.fft.rfft(w,16384)); f=np.fft.rfftfreq(16384,1/SR); b=(f>70)&(f<1500); return f[b][np.argmax(S[b])]
    cand=[(L,t,a,pitch(t)) for L,t,a in out]
    hi=max([c for c in cand if c[3]>250] or cand,key=lambda c:c[2]); lo=max([c for c in cand if c[3]<200] or cand,key=lambda c:c[2])
    cut=lambda c: x[int((c[1]-0.002)*SR):int((c[1]+min(c[0],0.6)-0.004)*SR)].copy()
    res=[]
    for c in (hi,lo):
        s=cut(c); f=int(0.01*SR); s[-f:]*=np.linspace(1,0,f)[:,None]; res.append(s)
    return res
def render(beat_time,nbeats,total,level=lambda t:1.0,src_start=0,tremolo=None,final=None,pan=0.2,tag='tg'):
    """beat_time(j): seconds of target beat j (j=0..nbeats); the source plays from beat src_start onward, beat for beat"""
    x,b0,on,amp=grid(); pre=0.015; a=int((sb(src_start)-pre)*SR); b=int((sb(src_start+nbeats)-pre)*SR)+int(0.02*SR)
    assert b<=len(x), 'recording too short for this many beats'
    src=x[a:b]; sf.write(f'_{tag}_src.wav',src,SR,subtype='FLOAT')
    pos=[int((sb(src_start+j)-sb(src_start)+pre)*SR) for j in range(nbeats+1)]
    t0=beat_time(0); tgt=[int((beat_time(j)-t0+pre)*SR) for j in range(nbeats+1)]
    with open(f'_{tag}_map.txt','w') as f:
        for s_,t_ in zip(pos,tgt): f.write(f'{s_} {t_}\n')
    subprocess.run(['rubberband','-q','-3','-M',f'_{tag}_map.txt','-D',f'{(tgt[-1]+int(0.3*SR))/SR:.6f}',f'_{tag}_src.wav',f'_{tag}_st.wav'],check=True)
    y,_=sf.read(f'_{tag}_st.wav',always_2d=True,dtype='float32')
    n=int(total*SR); out=np.zeros((n,2),np.float32); i0=int(t0*SR)
    L=min(len(y),int((beat_time(nbeats)-t0)*SR)+int(0.03*SR)); y=y[:L].copy(); f=int(0.03*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
    tt=(i0+np.arange(L))/SR; g=np.array([level(t) for t in tt[::441]],np.float32); g=np.repeat(g,441)[:L]
    g=np.convolve(g,np.ones(2205)/2205,'same').astype(np.float32); m=min(L,n-i0); out[i0:i0+m]=y[:m]*g[:m,None]
    amax=float(np.abs(x).max())
    hi,lo=strokes_for_ending()
    def put(s,t,gg):
        i=int(t*SR); mm=min(len(s),n-i)
        if mm>0: out[i:i+mm]+=s[:mm]*gg
    if tremolo:                                                     # (time_fn, b1, b2, level) in song beats
        Tf,b1,b2,lv=tremolo; xx=b1; j=0
        while xx<b2-1e-6:
            fr=(xx-b1)/(b2-b1); step=0.25 if fr<0.5 else 0.125
            put(hi if j%2==0 else lo,Tf(xx),lv*(0.35+0.65*fr)); xx+=step; j+=1
    if final:
        Tf,bb,lv=final
        for s in (hi,lo): put(s,Tf(bb),lv)
    gp=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)],np.float32)*1.414
    return out*gp[None,:]
