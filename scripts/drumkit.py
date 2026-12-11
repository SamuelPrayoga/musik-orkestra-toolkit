# AVL Drumkits (Black Pearl 5pc) sample player.  hits = [(t_sec, piece, vel)] -> stereo buffer.
# pieces: K kick, S snare, SE snare edge, XS cross-stick, H closed hat, HP pedal hat, HO semi-open hat, R ride, RB ride bell,
#         C1 16" crash, C2 17" crash, T1 12" tom, T2 13" tom, T3 16" floor tom, T4 floor tom edge
import numpy as np, soundfile as sf, re, functools, os
SR=44100; ROOT='avl/'
KEY={'K':36,'XS':37,'S':38,'SE':40,'T3':41,'H':42,'T4':43,'HP':44,'T1':45,'HO':46,'T2':47,'C1':49,'R':51,'RB':53,'C2':57}
PAN={'K':0,'XS':-0.2,'S':-0.2,'SE':-0.2,'T3':0.4,'H':-0.36,'T4':0.4,'HP':-0.36,'T1':-0.1,'HO':-0.36,'T2':0.15,'C1':-0.5,'R':0.45,'RB':0.45,'C2':0.55}
@functools.lru_cache(None)
def regions():
    txt=open(ROOT+'Black_Pearl_5pc.sfz').read(); out={}; gkey=None
    for line in txt.splitlines():
        m=re.search(r'<group>.*?key=(\d+)',line)
        if line.startswith('<group>'): gkey=int(m.group(1)) if m else None
        if line.startswith('<region>'):
            k=re.search(r'key=(\d+)',line); key=int(k.group(1)) if k else gkey
            lo=int(re.search(r'lovel=(\d+)',line).group(1)) if 'lovel' in line else 1
            hi=int(re.search(r'hivel=(\d+)',line).group(1)) if 'hivel' in line else 127
            smp=re.search(r'sample=(\S+)',line).group(1)
            out.setdefault(key,[]).append((lo,hi,smp))
    return out
@functools.lru_cache(None)
def load(path):
    x,sr=sf.read(ROOT+path,always_2d=True,dtype='float32')
    if x.shape[1]==1: x=np.repeat(x,2,1)
    return x
def sample(piece,vel):
    regs=regions()[KEY[piece]]
    for lo,hi,s in regs:
        if lo<=vel<=hi: return load(s)
    return load(regs[-1][2])
from scipy.signal import butter, sosfilt
def _shelf(x,f0,gdb,kind):
    A=10**(gdb/40); w=2*np.pi*f0/SR; al=np.sin(w)/2*np.sqrt(2); c=np.cos(w); sA=2*np.sqrt(A)*al
    if kind=='high': b=[A*((A+1)+(A-1)*c+sA),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-sA)]; a=[(A+1)-(A-1)*c+sA,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-sA]
    else: b=[A*((A+1)-(A-1)*c+sA),2*A*((A-1)-(A+1)*c),A*((A+1)-(A-1)*c-sA)]; a=[(A+1)+(A-1)*c+sA,-2*((A-1)+(A+1)*c),(A+1)+(A-1)*c-sA]
    return sosfilt(np.array([b+a])/a[0],x,axis=0)
def _peak(x,f0,gdb,Q=0.9):
    A=10**(gdb/40); w=2*np.pi*f0/SR; al=np.sin(w)/(2*Q); c=np.cos(w); b=[1+al*A,-2*c,1-al*A]; a=[1+al/A,-2*c,1-al/A]
    return sosfilt(np.array([b+a])/a[0],x,axis=0)
@functools.lru_cache(None)
def round_kick():
    n=int(0.5*SR); t=np.arange(n)/SR
    f=48+62*np.exp(-t/0.035); ph=2*np.pi*np.cumsum(f)/SR
    y=np.sin(ph)*np.exp(-t/0.20); y[:int(0.002*SR)]*=np.linspace(0,1,int(0.002*SR))
    y=np.tanh(1.4*y)/np.tanh(1.4); return np.stack([y,y],1).astype(np.float32)
def render_drums(hits,total):
    n=int(total*SR); hits=sorted(hits)
    kick=np.zeros((n,2),np.float32); kit=np.zeros((n,2),np.float32)
    for t,p,v in hits:
        if p!='K': continue
        v=int(np.clip(v,1,127)); g=(0.25+0.75*(v/127)**1.6); i=int(t*SR)
        x=sample('K',v)*g; s=round_kick()*g*0.5
        for z in (x,s):
            m=min(len(z),n-i)
            if m>0 and i>=0: kick[i:i+m]+=z[:m]
    kick=sosfilt(butter(2,2500,'lp',fs=SR,output='sos'),kick,axis=0)        # soften the beater click -> round, deep kick
    kick=_peak(kick,60,3.0,0.8); kick=_peak(kick,350,-3.0,1.0)
    out=kit; hits=[h for h in hits if h[1]!='K']
    closed=[t for t,p,v in hits if p in('H','HP')]
    for t,p,v in hits:
        v=int(np.clip(v,1,127)); x=sample(p,v)*(0.25+0.75*(v/127)**1.6)
        if p in('C1','C2'): x=x[:int(3.5*SR)].copy(); f=int(1.2*SR); x[-f:]*=np.linspace(1,0,f)[:,None]**2   # tame long noisy tails
        if p in('R','RB'): x=x[:int(2.5*SR)].copy(); f=int(0.8*SR); x[-f:]*=np.linspace(1,0,f)[:,None]**2
        if p=='HO':                                          # hi-hat choke: the next closed / pedal hat cuts the open hat
            nxt=[c for c in closed if c>t+0.01]
            if nxt:
                L=int((nxt[0]-t)*SR); f=int(0.03*SR); x=x[:L+f].copy(); x[-f:]*=np.linspace(1,0,min(f,len(x)))[:,None]
        i=int(t*SR); m=min(len(x),n-i)
        if m<=0 or i<0: continue
        pan=PAN[p]; l=np.cos((pan+1)*np.pi/4)*1.414; r=np.sin((pan+1)*np.pi/4)*1.414
        seg=x[:m].copy(); seg[:,0]*=l; seg[:,1]*=r; out[i:i+m]+=seg
    # kit tone: less harsh hats / cymbals / snare crack, warmer body
    return (out+kick).astype(np.float32)
