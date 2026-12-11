# Extra taganing strokes answering the kick: high drum a 16th after each on-beat kick, low drum an 8th after.
# Strokes are single, isolated strokes cut from Samuel's own recording (natural ring intact), rotated so no two in a row
# are identical.  Nothing is processed.
import numpy as np, tagading3
SR=44100
def pools():
    x,b0,on,amp=tagading3.grid(); m=x.mean(1)
    def pitch(t):
        i=int(t*SR); w=m[i:i+3528]*np.hanning(3528); S=np.abs(np.fft.rfft(w,16384)); f=np.fft.rfftfreq(16384,1/SR); b=(f>70)&(f<1500); return f[b][np.argmax(S[b])]
    hi=[];lo=[]
    for i in range(1,len(on)-1):
        gap=on[i+1]-on[i]
        if gap<0.22 or on[i]-on[i-1]<0.05: continue
        f=pitch(on[i]); a=amp[i]; L=min(gap-0.004,0.5)
        s=x[int((on[i]-0.002)*SR):int((on[i]+L)*SR)].copy(); fo=int(0.012*SR); s[-fo:]*=np.linspace(1,0,fo)[:,None]
        (lo if f<200 else hi if f>260 else []).append((a,s))
    med=lambda P: np.median([a for a,_ in P])
    pick=lambda P: [s for a,s in sorted(P,key=lambda z:-z[0]) if 0.6*med(P)<a<1.6*med(P)][:8]   # typical-strength strokes, several variants
    return pick(hi),pick(lo)
def add(tg,kick_beats,Tb,level,g_hi=0.9,g_lo=1.1):
    """kick_beats: song beats of on-beat kicks; Tb: beat->seconds; level: seconds->stanza level"""
    H,L=pools(); n=len(tg)
    for k,b in enumerate(kick_beats):
        for off,P,g in ((0.25,H,g_hi),(0.5,L,g_lo)):
            s=P[k%len(P)]; t=Tb(b+off); i=int(t*SR); m=min(len(s),n-i)
            if m>0: tg[i:i+m]+=s[:m]*g*level(t)*np.array([np.cos(1.2*np.pi/4),np.sin(1.2*np.pi/4)],np.float32)*1.414
    return tg
