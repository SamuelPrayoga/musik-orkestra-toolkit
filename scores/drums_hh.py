# Drum Debata Na Songkal (4/4, bait 3-4): Naked Drums (Yamaha Recording Custom, CC-BY 4.0 Wilkinson Audio).
# Karakter: pop akustik modern, close-mic dengan sedikit ruang, kick padat, snare tebal.  Tanpa pengolahan selain EQ ringan satu bus.
import numpy as np, soundfile as sf, json, sys
sys.path.insert(0,'/root/work/orch')
from orchlib import *
import ndkit
PFX='hh_'; hits=[tuple(h) for h in json.load(open(PFX+'hits.json'))]
n_tot=int((json.load(open(PFX+'meta.json'))['end']+4)*SR)
GAIN={'K':-1,'S':-0.5,'XS':-3,'T1':-2.5,'T2':-2.5,'T3':-2,'H':-19.5,'HO':-19,'HP':-20,'R':-11.5,'RB':-13,'C1':-8,'C2':-8}
dk=ndkit.render(hits,n_tot/SR,GAIN)[:n_tot]; o=np.zeros((n_tot,2),np.float32); o[:len(dk)]=dk
o=bp(o,lo=32); o=biquad(o,'peak',380,-2.0,0.9); o=o+0.12*wet(o)
sf.write(PFX+'drums.wav',o.astype(np.float32),SR,subtype='FLOAT'); print('drums written',len(hits))
