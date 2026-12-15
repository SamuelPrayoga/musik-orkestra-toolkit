# Loud master (Samuel: "volume master mentok"): gentle glue compression, then gain into a brickwall limiter at -1 dBFS,
# 2 passes to land at the target integrated loudness (default -12 LUFS, limiter halus 10/300 ms; standar sejak 15 Des 2026).
import os, sys, subprocess, numpy as np, soundfile as sf, pyloudnorm as pl
from scipy.ndimage import uniform_filter1d, maximum_filter1d
src,dst=sys.argv[1],sys.argv[2]; target=float(sys.argv[3]) if len(sys.argv)>3 else -12.0
x,sr=sf.read(src,dtype='float32',always_2d=True)
lvl=np.sqrt(uniform_filter1d((x**2).mean(1),int(0.05*sr))+1e-12); act=lvl>1e-4
thr=np.percentile(lvl[act],70); g=np.minimum(1.0,(np.maximum(lvl,1e-9)/thr)**(1/2.0-1))
g=uniform_filter1d(np.minimum(g,maximum_filter1d(g,int(0.01*sr))),int(0.25*sr)); y=(x*g[:,None]).astype(np.float32)
y=y*10**((-20-pl.Meter(sr).integrated_loudness(y))/20); sf.write('/tmp/claude-0/mst_in.wav',y,sr,subtype='FLOAT')
def run(gain,out):
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/claude-0/mst_in.wav','-af',
        f'highpass=f=28,volume={gain}dB,alimiter=limit=0.794:attack={os.environ.get("LIM_ATK","10")}:release={os.environ.get("LIM_REL","300")}:asc=1:level=disabled','-c:a','pcm_f32le',out],check=True)
    z,_=sf.read(out,dtype='float32'); return pl.Meter(sr).integrated_loudness(z)
gain=target+20; L=run(gain,'/tmp/claude-0/mst_out.wav'); gain+=target-L; L=run(gain,'/tmp/claude-0/mst_out.wav')
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/claude-0/mst_out.wav','-b:a','256k',dst],check=True)
z,_=sf.read('/tmp/claude-0/mst_out.wav',dtype='float32'); print('LUFS',round(L,2),'peak dBFS',round(20*np.log10(np.abs(z).max()),2),'gain',round(gain,1))
