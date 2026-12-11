import sys
PFX=sys.argv[1]; TIMP_UP=float(sys.argv[2]) if len(sys.argv)>2 else 0.0; BASS_REL=float(sys.argv[3]) if len(sys.argv)>3 else -0.5
import os, json, glob, numpy as np, soundfile as sf
G=json.load(open(PFX+'gains.json')); G['timp']=float(G['timp'])+TIMP_UP
st={}
for p in glob.glob(PFX+'*.wav'):
    k=p[len(PFX):-4]
    if k=='full' or k not in G: continue
    st[k]=sf.read(p,dtype='float32')[0].mean(1)*10**(G[k]/20)
rest=sum(v for k,v in st.items() if k!='bass'); db=lambda z: float(10*np.log10(np.mean(z**2)+1e-12))
cur=db(st['bass'])-db(rest); G['bass']=round(float(G['bass'])+(BASS_REL-cur),1)
json.dump({k:float(v) for k,v in G.items()},open(PFX+'gains.json','w'),indent=1); print('timp',G['timp'],'bass vs rest',round(cur,1),'->',BASS_REL,'dB')
