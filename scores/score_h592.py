# "Hosianna di Anak ni Raja Daud" (handwritten SATB) -- Bes = do (Bb major), 4/4, pickup of one beat ("0 1" in 8ths).
# Rhythm reading: overlined pair = two 8ths; a group ".x" = the previous note held half a beat more, then x as an 8th
# (so "3 .2" = dotted quarter + 8th); "x . ." = 3 beats.  Octave: nearest to the previous note in range; ^ = above, v = below.
# Bars (index: content):  0 pickup | 1-8 verse | 9-12 refrain I (sung twice) | 13-16 | 17-20 refrain II (sung twice)
#   20 = last refrain bar with its rest (4 beats, first time);  21 = the same chord as the 3-beat final / lead-in to the next pickup
B1S="2:.5 3:.5 3:1.5 2:.5 2:.5 1:.5"; B1A="5:1 5:1.5 5:.5 5:.5 5:.5"; B1T="7:.5 1:.5 1:1.5 7:.5 7:.5 5:.5"; B1B="1:1 1:1.5 5:.5 5:.5 3:.5"
R9 =("5:.5 6:.5 5:.5 3:.5 3:.5 2:.5 3:.5 5:.5","3:.5 4:.5 3:.5 1:.5 1:.5 7:.5 1:.5 3:.5","1:.5 2:.5 1:.5 5:.5 5:.5 4:.5 5:.5 1:.5","1:1 1:.5 3:.5 5:.5 4:.5 5:.5 1:.5")
R10=("5:1 0:.5 5:.5 5:.5 5:.5 5:.5 5:.5","3:1 0:.5 3:.5 3:.5 3:.5 3:.5 3:.5","1:1 0:.5 1:.5 1:.5 7:.5 1:.5 1:.5","1:1 0:.5 1:.5 1:.5 1:.5 1:.5 1:.5")
R11=("5:.5 6:.5 5:.5 3:.5 3:.5 2:.5 3:.5 5:.5","3:.5 4:.5 1:.5 1:.5 1:.5 7:.5 1:.5 3:.5","1:.5 2:.5 1:.5 5:.5 5:.5 4:.5 5:.5 5:.5","1:1 1:.5 3:.5 5:.5 5:.5 5:.5 5:.5")
R12=("5:3 0:1","3:3 0:1","1:3 0:1","1:3 0:1")
R19=("5:.5 6:.5 5:.5 3:.5 3:.5 2:.5 3:.5 5:.5","3:.5 4:.5 3:.5 1:.5 1:.5 7:.5 1:.5 3:.5","1:.5 2:.5 1:.5 5:.5 5:.5 4:.5 5:.5 5:.5","1:1 1:.5 3:.5 5:.5 5:.5 5:.5 5:.5")
BARS_RAW={
 0:("0:.5 1:.5","0:.5 5:.5","0:.5 3:.5","0:.5 1:.5"),
 1:(B1S,B1A,B1T,B1B),
 2:("6:.5 6:1 1:.5 6:.5 6:.5 0:.5 1:.5","4:.5 4:1 4:.5 4:.5 4:.5 0:.5 6:.5","1:.5 1:1 1:.5 1:.5 1:.5 0:.5 1:.5","4:.5 4:1 4:.5 4:.5 4:.5 0:.5 3:.5"),
 3:("2:1 2:1.5 1:.5 6:.5 5:.5","5:1 5:1.5 5:.5 4:.5 3:.5","7:1 7:1.5 3:.5 2:.5 1:.5","2:1 5:1.5 5:.5 5:.5 5v:.5"),
 4:("5:2 5:1 0:.5 1:.5","3:2 3:1 0:.5 5:.5","1:2 1:1 0:.5 3:.5","1:2 1:1 0:.5 5:.5"),
 5:(B1S,B1A,B1T,B1B),
 6:("6:.5 6:1 1:.5 6:1 0:.5 1:.5","4:.5 4:1 4:.5 4:1 0:.5 6:.5","1:.5 1:1 1:.5 1:1 0:.5 1:.5","4:.5 4:1 4:.5 4:1 0:.5 3:.5"),
 7:("2:1 2:1 0:.5 1:.5 6:.5 5:.5","5:1 5:1 0:.5 5:.5 4:.5 3:.5","7:1 7:1 0:.5 3:.5 2:.5 1:.5","2:1 5:1 0:.5 5:.5 5:.5 5v:.5"),
 8:("5:3 0:1","3:3 0:1","1:3 0:1","1:3 0:1"),
 9:R9, 10:R10, 11:R11, 12:R12,
 13:("3^:1.5 3:.5 2:.5 1:.5 2:.5 3:.5","5:1.5 5:.5 6:.5 5:.5 5:1","1:1.5 1:.5 4:.5 3:.5 7:.5 1:.5","1:1.5 1:.5 5:1 5:1"),
 14:("1:1.5 6:.5 5:2","3:1.5 4:.5 3:2","5:1.5 2^:.5 1:2","1:1.5 5:.5 1:2"),
 15:("3^:1.5 3:.5 2:.5 1:.5 2:.5 3:.5","5:1.5 5:.5 6:.5 5:.5 5:1","1:1.5 1:.5 4:.5 3:.5 7:.5 1:.5","1:1.5 3:.5 5:1 5:1"),
 16:("1:2 1:1 0:1","3:2 3:1 0:1","5:2 5:1 0:1","1:2 1:1 0:1"),
 17:R9, 18:R10, 19:R19, 20:R12,
 21:("5:3","3:3","1:3","1:3"),
}
LENS={k:(1 if k==0 else 3 if k==21 else 4) for k in BARS_RAW}
# one stanza in singing order (refrains repeated); the last bar is the 3-beat chord so the next pickup completes it
ORDER=[0,1,2,3,4,5,6,7,8,9,10,11,12,9,10,11,12,13,14,15,16,17,18,19,20,17,18,19,21]
INTRO=[17,18,19,21]
TONIC=58                                   # Bb3 = plain "1" of the soprano/alto line; dotted notes come out an octave up by proximity
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
RANGE={'S':(60,77,70),'A':(55,70,65),'T':(48,65,58),'B':(34,53,46)}
VO=('S','A','T','B')
def parse(seq_by_voice):
    out={v:{} for v in VO}
    for v_i,v in enumerate(VO):
        lo,hi,prev=RANGE[v]
        for k in ORDER_ALL:
            bar=BARS_RAW[k][v_i]; notes=[]
            for tk in bar.split():
                d,b=tk.split(':'); b=float(b)
                if d=='0': notes.append((None,b)); continue
                pc=(TONIC+DEG[d[0]]+(1 if '#' in d else 0))%12
                cands=[m for m in range(lo,hi+1) if m%12==pc]
                if '^' in d: cands=[m for m in cands if m>prev] or cands
                if 'v' in d: cands=[m for m in cands if m<prev] or cands
                m=min(cands,key=lambda c: abs(c-prev)); prev=m; notes.append((m,b))
            assert abs(sum(b for _,b in notes)-LENS[k])<1e-9,(v,k,bar)
            out[v].setdefault(k,notes)
    return out
ORDER_ALL=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21]
BARS=parse(None)
def build(nv=2):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=0.0
    def bar(k,region):
        nonlocal t
        for v in VO:
            x=t
            for m,d in BARS[v][k]:
                if m is not None: V[v].append((x,d,m))
                x+=d
        SEC.append((t,t+LENS[k],k,region)); t+=LENS[k]
    a0=t
    for k in INTRO: bar(k,'intro')
    REG.append(('intro',a0,t))
    for n in range(1,nv+1):
        a0=t
        for i,k in enumerate(ORDER): bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(2); print(REG[:2],TOT)
    PC='C Db D Eb E F Gb G Ab A Bb B'.split()
    seen=set()
    for s,e,k,r in SEC:
        if r!='v1' or k in seen: continue
        seen.add(k); row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=0.5
        print(k,' '.join(row))
