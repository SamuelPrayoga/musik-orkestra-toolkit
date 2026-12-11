import runpy, numpy as np, soundfile as sf, sys
import drumkit, drumbus
g=runpy.run_path('arr_b591v3_head.py')
hits,T,G,RG,END_B=g['hits'],g['T'],g['G'],g['RG'],g['END_B']
total=T(END_B)+6
dd=drumkit.render_drums(hits,total)
a=int(T(G(RG['v3'][0]))*44100); dd=dd[a:]                         # drum stanzas only
np.save('/tmp/claude-0/-home-claude/32d180dd-8d0f-5275-953e-ea6ee799f701/scratchpad/dd_raw.npy',dd)
ref,_=sf.read('ref_kau_drums.wav',dtype='float32')
print('REF ',drumbus.feats(ref)); print('RAW ',drumbus.feats(dd))
for wet,side,ratio,par in ((0.32,0.45,3,0.55),(0.5,0.4,3.5,0.6),(0.7,0.4,4,0.65)):
    x,eq=drumbus.process(dd,ref,wet,side,ratio,par); print(wet,side,ratio,par,drumbus.feats(x))
