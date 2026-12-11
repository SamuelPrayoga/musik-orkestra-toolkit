# gain solve (BS.1770 loudness relative to strings) + mix + master + export.  Usage: python mix_hjd.py PFX out.mp3 [gains_override.json]
import sys, json, os, numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from orchlib import *
PFX=sys.argv[1]; OUT=sys.argv[2]
TGT={'strings':0,'flute':-3,'oboe':-4,'clarinet':-5,'bassoon':-9,'horn':-3,'trumpet':-6,'trombone':-5,'tuba':-7,'organ':-14,
     'piano':-5,'harp':-12,'celesta':-9,'pizz':-5,'glock':-16,'tutti':-3,'timp':-1.5,'drums':-1.5,'taganing':-2.5,'bells':-10,'trem':-3,'sleigh':-17}
WET={'strings':.6,'flute':.45,'oboe':.45,'clarinet':.45,'bassoon':.4,'horn':.5,'trumpet':.5,'trombone':.5,'tuba':.45,'organ':.45,
     'piano':.3,'harp':.4,'celesta':.55,'pizz':.45,'glock':.5,'tutti':.45,'timp':.45,'bass':.08,'pedal':.3,'drums':.12,'taganing':.2,'bells':.55,'trem':.45,'sleigh':.35}
gpath=PFX+'gains.json'
st,_=sf.read(PFX+'strings.wav',dtype='float32'); Ls=loud(st)
if os.path.exists(gpath): G=json.load(open(gpath))
else:
    G={}
    for k,t in TGT.items():
        if not os.path.exists(PFX+k+'.wav'): continue
        x,_=sf.read(PFX+k+'.wav',dtype='float32'); L=loud(x); G[k]=round(Ls+t-L,1) if L>-69 else 0.0
        print(f'{k:9s} {L:6.1f} -> {G[k]:+.1f}')
    act=np.abs(st).max(1)>1e-3
    for k_,db_ in (('bass',2.0),('pedal',-1.0)):            # low end set by RMS relative to the strings
        if os.path.exists(PFX+k_+'.wav'):
            b,_=sf.read(PFX+k_+'.wav',dtype='float32'); G[k_]=round(20*np.log10(rms(st[act])*10**(db_/20)/rms(b[act])),1); print(k_,G[k_])
    json.dump(G,open(gpath,'w'),indent=1)
out=None
for k,g in G.items():
    if not os.path.exists(PFX+k+'.wav'): continue
    x,_=sf.read(PFX+k+'.wav',dtype='float32'); x=(x if k in('drums','taganing','timp','bass') else denoise(x))*10**(g/20)   # no spectral gate on percussion (keeps the attacks clean)
    y=0.85*x+WET.get(k,.4)*wet(x)
    out=y if out is None else out+y; del x,y
# master EQ: clear the mud, a little presence and air
out=biquad(out,'low',90,0.5); out=biquad(out,'peak',280,-2,0.8); out=biquad(out,'peak',2500,float(os.environ.get('PRES','1.0')),0.8); out=biquad(out,'high',6000,float(os.environ.get('AIR','0.5')))
# very light leveling (keeps the dynamics, avoids extremes)
e=np.maximum(uniform_filter1d((out**2).mean(1),int(1.5*SR)),1e-12); refl=np.percentile(e[e>1e-9],70)
gg=np.clip((e/refl)**(-0.05),0.88,1.2); out*=uniform_filter1d(gg,int(2*SR)).astype(np.float32)[:,None]
meta=json.load(open(PFX+'meta.json')); f0,f1=meta['fin']; t=np.arange(len(out))/SR
gfin=np.ones(len(out),np.float32); w=t>=f0; gfin[w]=10**(-20*np.clip((t[w]-f0)/(f1-f0+0.6),0,1)**1.3/20); out*=gfin[:,None]
f=int(2.5*SR); out[-f:]*=(np.linspace(1,0,f)**2)[:,None]
sf.write(PFX+'full.wav',out,SR,subtype='PCM_24')
export_mp3(out,OUT)
