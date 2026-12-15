# Naked Drums (Wilkinson Audio, CC-BY 4.0): Yamaha Recording Custom, kit studio pop/rock, banyak mikrofon.
# Setiap pukulan memakai rekaman yang sama di semua mikrofon (dekat + overhead + ruang dekat), 10 round-robin, 1-5 lapis kekuatan.
import re, os, functools, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
SR=44100; REPO=os.path.expanduser('~/work/orch/kits/WilkinsonAudio.NakedDrums'); SUB='Wilkinson Audio/Naked Drums'; R=f'{REPO}/{SUB}/'
RRN='one two three four five six seven eight nine ten'.split()
# piece: (label grup, {mikrofon: (berkas grup, gain, pan)})
def mk(close,oh,cr): return {**close,**{oh[0]:(oh[1],0.0)},**{cr[0]:(cr[1],0.0)}}
PIECES={
 'K':('center',mk({'kick_in':(1.0,0),'kick_sub':(.55,0)},('kick_oh',-.35),('kick_cr',.22))),
 'S':('center',mk({'snare_top1':(1.0,-.05),'snare_bot':(.28,-.05)},('snare_oh',.65),('snare_cr',.35))),
 'XS':('sidestick',mk({'snare_top1':(1.0,-.05)},('snare_oh',-.7),('snare_cr',.35))),
 'T1':('center',mk({'tom2_di':(1.0,-.3)},('tom2_oh',.6),('tom2_cr',.3))),
 'T2':('center',mk({'tom3_di':(1.0,.0)},('tom3_oh',.6),('tom3_cr',.3))),
 'T3':('center',mk({'tom5_di':(1.0,.35)},('tom5_oh',.6),('tom5_cr',.3))),
 'H':('closed',mk({'hats_di':(.55,-.35)},('hats_oh',1.0),('hats_cr',.35))),
 'HO':('half',mk({'hats_di':(.55,-.35)},('hats_oh',1.0),('hats_cr',.35))),
 'HP':('pedal',mk({'hats_di':(.55,-.35)},('hats_oh',1.0),('hats_cr',.35))),
 'R':('bow',mk({'ride_di':(.5,.35)},('ride_oh',1.0),('ride_cr',.35))),
 'RB':('bell',mk({'ride_di':(.5,.35)},('ride_oh',1.0),('ride_cr',.35))),
 'C1':('edge',mk({},('crash1_oh',1.0),('crash1_cr',.4))),'C2':('edge',mk({},('crash2_oh',1.0),('crash2_cr',.4)))}
def rd(p): return open(R+'Data/'+p).read()
@functools.lru_cache(None)
def files(grp,label):
    """-> [lapis pelan..keras][rr] nama berkas"""
    for blk in rd(f'group/{grp}.txt').split('<group>')[1:]:
        if f'group_label=${label}' not in blk: continue
        d=dict(re.findall(r'#define \$(\w+) (\S+)',rd(re.search(r'file/\w+\.txt',blk).group(0))))
        out={}
        pos=0;env={}
        for line in rd(re.search(r'region/\w+\.txt',blk).group(0)).splitlines():
            m=re.match(r'#define \$(\w+) (\S+)',line)
            if m: env[m[1]]=m[2]; continue
            m=re.search(r'region_label=\$(\w+).*sample=(\S+)',line)
            if not m: continue
            nm=m[2]; E={**d,**env,'ext':'flac'}
            for k in sorted(E,key=len,reverse=True): nm=nm.replace('$'+k,E[k])
            out.setdefault(int(d[m[1]]),[]).append(nm)
        return [out[k] for k in sorted(out)]
    raise KeyError((grp,label))
def fetch():
    need=set()
    for lab,m in PIECES.values():
        for g in m:
            for L in files(g,lab): need|=set(L)
    miss=[f'{SUB}/Samples/{n}' for n in sorted(need) if not os.path.exists(f'{R}Samples/{n}')]
    print('perlu',len(need),'unduh',len(miss),flush=True)
    for i in range(0,len(miss),300): subprocess.run(['git','-C',REPO,'-c','gc.auto=0','checkout','HEAD','--']+miss[i:i+300],check=True,capture_output=True)
@functools.lru_cache(None)
def load(n):
    x,sr=sf.read(R+'Samples/'+n,always_2d=True,dtype='float32')
    if sr!=SR: x=resample_poly(x,SR//300,sr//300,axis=0).astype(np.float32)
    return x if x.shape[1]==2 else np.repeat(x,2,1)
@functools.lru_cache(None)
def hit(piece,lay,rr):
    lab,m=PIECES[piece]; parts=[]; i0=None
    for g,(gain,pan) in m.items():
        x=load(files(g,lab)[lay][rr]); 
        if i0 is None: a=np.abs(x[:int(.2*SR)]).max(1); i0=max(0,int(np.argmax(a>.25*a.max()))-int(.0015*SR))   # semua sampel mulai tepat di ketukan
        l=np.array([min(1,1-pan),min(1,1+pan)],np.float32); parts.append(x[i0:]*gain*l)
    n=max(map(len,parts)); o=np.zeros((n,2),np.float32)
    for p in parts: o[:len(p)]+=p
    k=int(.001*SR); o[:k]*=np.linspace(0,1,k)[:,None]; return o
@functools.lru_cache(None)
def ref(piece,lay):                      # puncak rata-rata satu lapis: kekuatan diatur halus, beda antar round-robin tetap alami
    return float(np.mean([np.abs(hit(piece,lay,r)).max() for r in range(len(files(next(iter(PIECES[piece][1])),PIECES[piece][0])[lay]))]))
def render(hits,total,gain):
    n=int(total*SR); out=np.zeros((n,2),np.float32); hits=sorted(hits); cnt={}
    hat=[t for t,p,v in hits if p in('H','HP','HO')]
    for t,p,v in hits:
        lab,m=PIECES[p]; nl=len(files(next(iter(m)),lab)); lay=min(nl-1,int((v/127)**1.1*nl)); c=cnt.get(p,0); cnt[p]=c+1
        x=hit(p,lay,(c*3)%10 if len(files(next(iter(m)),lab)[lay])==10 else c%len(files(next(iter(m)),lab)[lay]))
        x=x*((v/127)**1.5/ref(p,lay)*10**(gain[p]/20))
        if p=='HO':
            nx=[h for h in hat if h>t+.02]; L=int(((nx[0]-t) if nx else 1.2)*SR); f=int(.045*SR)
            x=x[:L+f].copy(); x[-min(f,len(x)):]*=np.linspace(1,0,min(f,len(x)))[:,None]
        i=int(t*SR); k=min(len(x),n-i)
        if k>0 and i>=0: out[i:i+k]+=x[:k]
    return out
if __name__=='__main__':
    fetch()
    for p,(lab,m) in PIECES.items():
        g=next(iter(m)); L=files(g,lab); x=hit(p,len(L)-1,0); e=np.abs(x).max(1); print(p,lab,'lapis',len(L),'rr',len(L[0]),'durasi',round(len(x)/SR,2),'puncak ms',round(1000*np.argmax(e)/SR,1),'sr',sf.info(R+'Samples/'+L[0][0]).samplerate, sf.info(R+'Samples/'+L[0][0]).channels)
