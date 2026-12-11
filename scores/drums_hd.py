# BE 52 drum stem v3: one natural acoustic "studio kit" -- every piece from SM Drums (recorded acoustic kit, CC0):
# kick, snare, cross-stick, toms, hats, ride, crashes.  Close and dry like a keyboard Studio Kit: light EQ, gentle glue
# compression, a small room only.  Kick with more punch (body 60-80 Hz + beater definition).
import numpy as np, soundfile as sf, json, os, sys
sys.path.insert(0,'/root/work/orch')
from orchlib import *
import smdkit, drumkit
from scipy.signal import butter as _bt, sosfilt as _sf
PFX='hd_'; hits=[tuple(h) for h in json.load(open(PFX+'hits.json')) if h[1]!='RS']
m=json.load(open(PFX+'meta.json')); n_tot=int((m['end']+4)*SR); total=n_tot/SR
def _fit(x): o=np.zeros((n_tot,2),np.float32); o[:min(len(x),n_tot)]=x[:n_tot]; return o
rr=lambda x: np.sqrt(np.mean(x**2))+1e-12
sel=lambda ps: [h for h in hits if h[1] in ps]
ref=lambda ps: rr(_fit(drumkit.render_drums(sel(ps),total)))
def grp(ps,db): x=_fit(smdkit.render(sel(ps),total)); return x*ref(ps)*10**(db/20)/rr(x)
hp=lambda x,f: _sf(_bt(2,f,'hp',fs=SR,output='sos'),x,axis=0)
kk=grp(('K',),4.0); kk=hp(kk,32); kk=biquad(kk,'peak',65,4.0,0.9); kk=biquad(kk,'peak',380,-4.0,1.0); kk=biquad(kk,'peak',3500,2.5,1.0)
sn=grp(('S','SE'),3.5); sn=hp(sn,90); sn=biquad(sn,'peak',200,2.0,0.9); sn=biquad(sn,'peak',700,-2.5,1.2); sn=biquad(sn,'peak',5000,-1.5,0.9)
xs=grp(('XS',),1.0)
tm=grp(('T1','T2','T3','T4'),1.0); tm=biquad(tm,'peak',400,-2.0,1.0)
hh=grp(('H','HP','HO'),-1.0); hh=hp(hh,300)
cy=grp(('C1','C2','R','RB'),-4.0); cy=hp(cy,300); cy=biquad(cy,'high',8000,-2.0)
dk=(kk+sn+xs+tm+hh+cy).astype(np.float32)
# gentle glue compression (2:1, slow attack keeps the transients), then a small room
e=np.sqrt(np.convolve((dk**2).mean(1),np.ones(int(0.01*SR))/int(0.01*SR),'same'))+1e-9
th=np.percentile(e[e>1e-4],90); g=np.where(e>th,(e/th)**(-0.5),1.0)
from scipy.ndimage import uniform_filter1d
g=uniform_filter1d(g,int(0.03*SR)).astype(np.float32); dk=dk*g[:,None]
dk=dk+0.10*wet(dk)
sf.write(PFX+'drums.wav',_fit(dk).astype(np.float32),SR,subtype='FLOAT'); print('drums written')
