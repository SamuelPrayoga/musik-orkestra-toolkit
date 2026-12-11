# rebuild only the drum + tagading stems of Boru Sion (orchestra stems unchanged):
# AVL kit for kick/snare/toms/hats (approved), recorded SM Drums cymbals for crash + ride (warmer, smoother), band bus as v4
import runpy, numpy as np, soundfile as sf
import drumkit, smdkit, drumbus, tagading
from orchlib import biquad, SR
from scipy.signal import butter, sosfilt
g=runpy.run_path('arr_b591v4_head.py'); T,END_B=g['T'],g['END_B']
total=T(END_B)+2.2+4; n_tot=int(total*SR)
hits=g['hits']; CY=('C1','C2','R','RB')
avl=drumkit.render_drums([h for h in hits if h[1] not in CY],total)[:n_tot]
old=drumkit.render_drums([h for h in hits if h[1] in CY],total)[:n_tot]
cr=smdkit.render([(t,p,v) for t,p,v in hits if p in('C1','C2')],total)[:n_tot]*0.45     # crash much softer
rd=smdkit.render([(t,p,v) for t,p,v in hits if p in('R','RB')],total)[:n_tot]
cy=cr+rd
cy=sosfilt(butter(2,280,'hp',fs=SR,output='sos'),cy,axis=0); cy=biquad(cy,'high',7500,-3.0); cy=biquad(cy,'peak',3500,-1.5,1.0)
cy*=np.sqrt(np.mean(old**2)/(np.mean(cy**2)+1e-12))*0.8                     # a little below the old cymbal level
dk=avl+cy.astype(np.float32)
ref,_=sf.read('ref_kau_drums.wav',dtype='float32')
dk,_eq=drumbus.process(dk,ref,wet=0.3,side=1.25,ratio=3.0,par=0.5,limit=6.0)
o=np.zeros((n_tot,2),np.float32); o[:len(dk)]=dk[:n_tot]; sf.write('bs_drums.wav',o,SR); print('drums ok')
import os
if os.path.exists('bs_taganing.wav'): os.remove('bs_taganing.wav')                  # no tagading
