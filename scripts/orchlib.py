# Lean orchestral render toolkit: fluidsynth + GeneralUser GS per stem, VSCO timpani, synthesized round sub bass,
# loudness-based gain solving, light room reverb, master EQ/leveling, -16 LUFS MP3 export.
import numpy as np, soundfile as sf, subprocess, os, json, functools
import pretty_midi as pm, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, fftconvolve, resample
SR=44100
SF2='gugs_repo/GeneralUser-GS.sf2'
def rms(x): return float(np.sqrt(np.mean(np.asarray(x,np.float64)**2)))+1e-12
def bp(x,lo=None,hi=None,order=2):
    if lo: x=sosfilt(butter(order,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(order,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x.astype(np.float32)
def biquad(x,kind,f0,gdb,Q=0.8):
    A=10**(gdb/40); w=2*np.pi*f0/SR; al=np.sin(w)/(2*Q); c=np.cos(w)
    if kind=='peak': b=[1+al*A,-2*c,1-al*A]; a=[1+al/A,-2*c,1-al/A]
    else:
        sA=2*np.sqrt(A)*al
        if kind=='high': b=[A*((A+1)+(A-1)*c+sA),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-sA)]; a=[(A+1)-(A-1)*c+sA,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-sA]
        else: b=[A*((A+1)-(A-1)*c+sA),2*A*((A-1)-(A+1)*c),A*((A+1)-(A-1)*c-sA)]; a=[(A+1)+(A-1)*c+sA,-2*((A-1)+(A+1)*c),(A+1)+(A-1)*c-sA]
    return sosfilt(np.array([b+a])/a[0],x,axis=0).astype(np.float32)
# ---- MIDI stem rendering
def render_stem(path_wav,tracks,n_tot,expr=None):
    """tracks: list of dict(prog, pan(-1..1), notes=[(t0,t1,pitch,vel)], expr=callable(t)->0..1 or None)"""
    mid=pm.PrettyMIDI(initial_tempo=120)
    for ch,tr in enumerate(tracks):
        if not tr['notes']: continue
        ins=pm.Instrument(program=tr['prog'],is_drum=bool(tr.get('drum')))
        ins.control_changes.append(pm.ControlChange(7,100,0.0)); ins.control_changes.append(pm.ControlChange(10,int(np.clip(64+63*tr.get('pan',0),0,127)),0.0))
        ins.control_changes.append(pm.ControlChange(91,0,0.0)); ins.control_changes.append(pm.ControlChange(93,0,0.0))
        ex=tr.get('expr')
        if ex:
            T1=max(e for _,e,_,_ in tr['notes'])+2
            for t in np.arange(0,T1,0.05): ins.control_changes.append(pm.ControlChange(11,int(np.clip(127*ex(t),1,127)),float(t)))
        for t0,t1,p,v in tr['notes']: ins.notes.append(pm.Note(velocity=int(np.clip(v,1,127)),pitch=int(p),start=float(max(0,t0)),end=float(max(t0+0.05,t1))))
        mid.instruments.append(ins)
    if not mid.instruments: return None
    mp=path_wav[:-4]+'.mid'; mid.write(mp); raw=path_wav[:-4]+'_raw.wav'
    subprocess.run(['fluidsynth','-ni','-R','0','-C','0','-g','0.6','-r',str(SR),'-F',raw,SF2,mp],capture_output=True)
    x,_=sf.read(raw,always_2d=True,dtype='float32'); os.remove(raw)
    o=np.zeros((n_tot,2),np.float32); o[:min(len(x),n_tot)]=x[:n_tot]
    sf.write(path_wav,o,SR); return o
# ---- VSCO timpani (Timpani1 ~ F2, Timpani3 ~ C3-ish)
TP='vsco/Percussion/Timpani/'
TBASE={1:41.5,2:44.0,3:49.6,4:52.0,5:55.0}
@functools.lru_cache(None)
def timp_sample(midi,layer,rr):
    d=min(TBASE,key=lambda k: abs(TBASE[k]-midi))
    for f in (f'{TP}Timpani{d}_Hit_{layer}_rr{rr}_Sum.wav',f'{TP}Timpani{d}_Hit_v3_rr{rr}_Sum.wav',f'{TP}Timpani{d}_Hit_v3_rr1_Sum.wav',f'{TP}Timpani{d}_Hit_v1_rr1_Sum.wav'):
        if os.path.exists(f): break
    x,sr=sf.read(f,always_2d=True,dtype='float32')
    ratio=2**((TBASE[d]-midi)/12)*SR/sr                       # pitch shift by resampling
    x=resample(x,int(len(x)*ratio),axis=0).astype(np.float32); x/=np.abs(x).max()+1e-9
    k=int(0.004*SR); x[:k]*=np.linspace(0,1,k)[:,None]
    n=min(len(x),int(2.6*SR)); x=x[:n].copy(); f=int(0.9*SR); x[n-f:]*=np.linspace(1,0,f)[:,None]**2   # no long noisy tail
    return x
def add(buf,x,t,g=1.0):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(buf)-i)
    if n>0: buf[i:i+n]+=x[:n]*g
def cym_swell(buf,t_peak,length=2.5,g=0.3,seed=1):
    n=int(length*SR); rng=np.random.default_rng(seed)
    x=rng.standard_normal((n,2)).astype(np.float32); x=bp(x,lo=3000,hi=12000,order=2)
    env=np.linspace(0,1,n)**2.5; x*=env[:,None]/ (np.abs(x).max()+1e-9)
    tail=int(1.5*SR); y=rng.standard_normal((tail,2)).astype(np.float32); y=bp(y,lo=3500,hi=11000)
    y*=np.exp(-np.linspace(0,5,tail))[:,None]/(np.abs(y).max()+1e-9)
    add(buf,x*g,t_peak-length); add(buf,y*g*0.8,t_peak)
# ---- round, continuous sub bass (additive, legato, subwoofer friendly)
def sub_bass(notes,n_tot,glide=0.03):
    """notes: [(t0,t1,midi,amp)] -- consecutive notes are tied smoothly"""
    f=np.zeros(n_tot,np.float32); a=np.zeros(n_tot,np.float32)
    notes=sorted(notes)
    for i,(t0,t1,m,amp) in enumerate(notes):
        i0=int(t0*SR); i1=min(n_tot,int(t1*SR))
        f[i0:i1]=440*2**((m-69)/12); a[i0:i1]=amp
    from scipy.ndimage import uniform_filter1d
    # fill tiny gaps so the bass stays continuous, then smooth pitch (glide) and amplitude
    on=a>0; idx=np.where(on)[0]
    if len(idx):
        last=0.0; lastf=f[idx[0]]
        gapmax=int(0.25*SR); cnt=0
        for j in range(idx[0],len(a)):
            if a[j]>0: lastf=f[j]; last=a[j]; cnt=0
            else:
                cnt+=1
                if cnt<gapmax: f[j]=lastf; a[j]=last*0.9
    f=uniform_filter1d(f,int(glide*SR)); a=uniform_filter1d(a,int(0.04*SR))
    ph=2*np.pi*np.cumsum(f)/SR
    y=(np.sin(ph)+0.28*np.sin(2*ph)+0.08*np.sin(3*ph))*a
    y=bp(y[:,None].repeat(2,1),lo=28,hi=260,order=2)
    return y
# ---- light room reverb (synthetic IR, clear, not too long)
@functools.lru_cache(None)
def ir(rt=1.7,pre=0.018,seed=3):
    n=int(rt*SR*1.1); t=np.arange(n)/SR; rng=np.random.default_rng(seed)
    x=rng.standard_normal((n,2))*np.exp(-6.9*t/rt)[:,None]
    x=bp(x.astype(np.float32),lo=180,hi=7500,order=2); x[:int(0.012*SR)]*=np.linspace(0,1,int(0.012*SR))[:,None]
    x=np.concatenate([np.zeros((int(pre*SR),2),np.float32),x]); return x/np.sqrt(np.sum(x**2)/2)
def wet(x): return np.stack([fftconvolve(x[:,c],ir()[:,c])[:len(x)] for c in range(2)],1).astype(np.float32)*0.35
def loud(x,sr=SR):
    m=pyln.Meter(sr); act=np.abs(x).max(1)>1e-4
    if act.sum()<sr: return -70.0
    return m.integrated_loudness(x[act])
def export_mp3(x,dst,target=-16.0,br='256k'):
    m=pyln.Meter(SR); L=m.integrated_loudness(x); x=x*10**((target-L)/20)
    pk=np.abs(x).max(); lim=10**(-1/20)
    if pk>lim:                                                   # gentle peak limiting of the rare top peaks
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        env=maximum_filter1d(np.abs(x).max(1),int(0.005*SR)); gr=np.minimum(1,lim/(env+1e-9)); gr=uniform_filter1d(gr,int(0.004*SR))
        x=x*gr[:,None]
    x=np.clip(x,-0.999,0.999); L2=m.integrated_loudness(x)
    tmp=dst[:-4]+'_tmp.wav'; sf.write(tmp,x,SR,subtype='PCM_24')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-b:a',br,dst]); os.remove(tmp)
    print(f'export {dst}: {L2:.1f} LUFS, peak {20*np.log10(np.abs(x).max()):.1f} dBFS',flush=True)

def denoise(x,lo_hz=3000,over=1.6,floor=0.12,pct=12):
    """gentle spectral gate for sample hiss: above lo_hz, attenuate bins that sit near the stem's own noise floor"""
    from scipy.signal import stft, istft
    from scipy.ndimage import uniform_filter
    out=np.zeros_like(x)
    for c in range(x.shape[1]):
        f,t,Z=stft(x[:,c],SR,nperseg=2048,noverlap=1536); M=np.abs(Z)
        act=M.sum(0)>1e-6*M.sum(0).max()
        if act.sum()<10: out[:,c]=x[:,c]; continue
        nz=np.percentile(M[:,act],pct,axis=1)[:,None]
        g=np.clip((M-over*nz)/(M+1e-12),floor,1.0); g=uniform_filter(g,size=(3,5))
        g[f<lo_hz,:]=1.0
        y=istft(Z*g,SR,nperseg=2048,noverlap=1536)[1]; out[:,c]=y[:len(x)] if len(y)>=len(x) else np.pad(y,(0,len(x)-len(y)))
    return out.astype(np.float32)
def sub_bass_clean(notes,n_tot):
    """round subwoofer bass with NO glide and NO hold-over: pitch changes exactly at the note start (phase-continuous, so no
    click), every note stops at its own end with a short 25 ms release -> never drags into the next chord"""
    from scipy.ndimage import uniform_filter1d
    f=np.zeros(n_tot,np.float64); a=np.zeros(n_tot,np.float32)
    for t0,t1,m,amp in sorted(notes):
        i0=int(t0*SR); i1=min(n_tot,int(t1*SR))
        if i1<=i0: continue
        f[i0:i1]=440*2**((m-69)/12); a[i0:i1]=amp
    # keep the last frequency through silences so the phase stays continuous (amplitude is zero there)
    last=0.0
    for i in np.flatnonzero(np.diff(np.r_[0,(f>0).astype(int)])==1): pass
    idx=np.where(f>0)[0]
    if len(idx):
        ff=f.copy(); ff[:idx[0]]=f[idx[0]]
        for j in range(idx[0]+1,n_tot):
            if ff[j]==0: ff[j]=ff[j-1]
        f=ff
    a=uniform_filter1d(a,int(0.008*SR))                      # 8 ms ramps only
    ph=2*np.pi*np.cumsum(f)/SR
    y=(np.sin(ph)+0.16*np.sin(2*ph)+0.03*np.sin(3*ph))*a
    return bp(y[:,None].repeat(2,1),lo=26,hi=180,order=2)

def sub_bass_round(notes,n_tot,hold=0.9,bright=False):
    """round bass modelled on the Debatangku reference: fundamental + 2nd..5th harmonics (-6/-14/-22/-30 dB),
    pitch changes exactly at each note (phase-continuous, no glide), held through rests shorter than `hold` s
    so the bass never drops out, 8 ms attack, gentle low-pass"""
    from scipy.ndimage import uniform_filter1d
    notes=sorted(notes); f=np.zeros(n_tot,np.float64); a=np.zeros(n_tot,np.float32)
    for i,(t0,t1,m,amp) in enumerate(notes):
        nxt=notes[i+1][0] if i+1<len(notes) else t1
        if 0<nxt-t1<hold: t1=nxt                                   # bridge short rests
        i0=int(t0*SR); i1=min(n_tot,int(t1*SR))
        if i1>i0: f[i0:i1]=440*2**((m-69)/12); a[i0:i1]=amp
    idx=np.where(f>0)[0]
    if len(idx):
        f[:idx[0]]=f[idx[0]]
        for j in range(idx[0]+1,n_tot):
            if f[j]==0: f[j]=f[j-1]
    a=uniform_filter1d(a,int(0.008*SR))
    ph=2*np.pi*np.cumsum(f)/SR
    y=(np.sin(ph)+0.50*np.sin(2*ph)+0.20*np.sin(3*ph)+0.08*np.sin(4*ph)+0.03*np.sin(5*ph))*a
    if bright: y=y+(0.022*np.sin(6*ph)+0.014*np.sin(7*ph)+0.009*np.sin(8*ph))*a      # definition for small speakers / headsets
    return bp(y[:,None].repeat(2,1),lo=26,hi=(700 if bright else 320),order=2)
def match_eq(x,ref,lo=30,hi=12000,limit=6.0,ntaps=4097):
    """FIR EQ that moves the long-term spectrum of x toward the reference (1/3-octave smoothed, limited to +-limit dB)"""
    from scipy.signal import welch, firwin2, fftconvolve
    fx,px=welch(x.mean(1)[:SR*300],SR,nperseg=8192); fr,pr=welch(ref.mean(1)[:SR*300],SR,nperseg=8192)
    cen=np.geomspace(lo,hi,40); g=[]
    for c in cen:
        m=(fx>=c/2**(1/6))&(fx<c*2**(1/6)); g.append(10*np.log10((pr[m].mean()+1e-20)/(px[m].mean()+1e-20)))
    g=np.array(g); g-=np.median(g); g=np.clip(g,-limit,limit)
    freq=np.r_[0,cen,SR/2]; gain=10**(np.r_[g[0],g,g[-1]]/20); taps=firwin2(ntaps,freq/(SR/2),gain)
    y=np.stack([fftconvolve(x[:,c],taps,'same') for c in range(x.shape[1])],1).astype(np.float32)
    match_eq.taps=taps
    return y,dict(zip([int(c) for c in cen],[round(float(v),1) for v in g]))

def apply_fir(x,taps):
    from scipy.signal import fftconvolve
    return np.stack([fftconvolve(x[:,c],taps,'same') for c in range(x.shape[1])],1).astype(np.float32)
