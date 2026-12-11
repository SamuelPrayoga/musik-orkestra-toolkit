# precision check for celesta / glockenspiel / bells / harp: notes on the beat grid, pitches inside the sounding chord,
# and audio onsets in the rendered stems where they should be
import sys, numpy as np, soundfile as sf, runpy
head=sys.argv[1]; pfx=sys.argv[2]
g=runpy.run_path(head)
tracks,T,G,voices_at,SEC,TOT=g['tracks'],g['T'],g['G'],g['voices_at'],g['SEC'],g['TOT']
bt_times=np.array([T(G(x)) for x in np.arange(0,TOT+0.01,0.5)])
for nm in ('celesta','glock','bells','harp'):
    nt=tracks.get(nm,[]); off=[]; bad=0
    for t0,t1,m,v in nt:
        off.append(np.min(np.abs(bt_times-t0)))
    print(f'{nm:8s} notes {len(nt):4d}  max distance from 8th grid {1000*max(off) if off else 0:6.1f} ms')
# pitch check (celesta/glock/bells): pitch class must be in the chord sounding at that moment
inv=lambda t: np.interp(t,[T(G(x)) for x in np.arange(0,TOT+0.01,0.25)],np.arange(0,TOT+0.01,0.25))
for nm in ('celesta','glock','bells','piano','pizz'):
    bad=0
    for t0,t1,m,v in tracks.get(nm,[]):
        x=float(inv(t0+1e-4))-0.0; c=voices_at(x)
        if c and m%12 not in {q%12 for q in c.values()}: bad+=1
    print(nm,'notes outside the chord:',bad)
# audio onsets of the glock / bells / celesta stems vs written times
from scipy.signal import find_peaks
for st in ('glock','bells','celesta'):
    try: x,sr=sf.read(f'{pfx}{st}.wav',dtype='float32')
    except Exception: continue
    m=np.abs(x.mean(1)); e=np.convolve(m,np.ones(64)/64,'same'); d=np.maximum(np.diff(e,prepend=0),0)
    pk,_=find_peaks(d,height=d.max()*0.15,distance=int(0.08*sr)); ons=pk/sr
    wt=np.array(sorted({round(t0,3) for t0,_,_,_ in tracks.get(st,[])}))
    if len(ons) and len(wt):
        err=[np.min(np.abs(ons-t)) for t in wt]; err=np.array(err)
        print(f'{st}: written {len(wt)} onsets, audio onset error median {1000*np.median(err):.0f} ms, 95% {1000*np.percentile(err,95):.0f} ms')
