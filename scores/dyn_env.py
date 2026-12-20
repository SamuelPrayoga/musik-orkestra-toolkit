# Lengkung volume per baris mengikuti DYN (tanda dinamik partitur), dihaluskan 0.8 s; dipasang sebelum master.
import sys,json,numpy as np,soundfile as sf,re
pfx,bpm=sys.argv[1],float(sys.argv[2]); src=open(sys.argv[3]).read()
DYN=eval(re.search(r"DYN=(\{.*?\})\n",src,re.S).group(1).replace('MP','.49').replace('MF','.57').replace('F_','.67').replace('FF','.78'))
BOUNDS=eval(re.search(r"BOUNDS=(\[[^\]]*\])",src).group(1)); SLEN=int(re.search(r"SLEN=(\d+)",src).group(1))
x,sr=sf.read(pfx+'full.wav'); m=json.load(open(pfx+'meta.json')); q=60/bpm; K=float(sys.argv[4]) if len(sys.argv)>4 else 22
g=np.zeros(len(x)); marks=m['marks']+[['end',m['fin'][0]]]; ref=.62
for (nm,t0),(_,t1) in zip(marks,marks[1:]):
    st=0 if nm=='intro' else int(nm[1:])+(10 if nm[0]=='i' else 0) if nm[0]=='i' else int(nm[1:])
    if nm[0]=='i' and nm!='intro': st=int(nm[1:])+10
    OI=float(sys.argv[5]) if len(sys.argv)>5 else 32; OX=float(sys.argv[6]) if len(sys.argv)>6 else 40
    off={'intro':OI}.get(nm,OX if nm[0]=='i' else 0)
    a,b=int(t0*sr),int(t1*sr)
    for i in range(b-a):
        pass
    t=np.arange(a,b)/sr; o=off+(t-t0)/q
    L=np.searchsorted(BOUNDS,o,side='right')-1; d=np.array(DYN[st])[np.clip(L,0,7)]; g[a:b]=K*(d-ref)
g[int(m['fin'][0]*sr):]=g[int(m['fin'][0]*sr)-1]
k=int(.8*sr); g=np.convolve(np.pad(g,(k,k),mode='edge'),np.ones(k)/k,'same')[k:-k]
x=x*(10**(g/20))[:,None]; sf.write(pfx+'full.wav',x,sr,subtype='FLOAT'); print('gain dB min/max',round(g.min(),1),round(g.max(),1))
