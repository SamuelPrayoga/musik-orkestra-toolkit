# "Hupillit Jesus Donganki" (TTBB adpt. N. Simanungkalit) -- played in F = do, 4/4.
# Voices: T1 (melody), T2, B1, B2.  T1/T2 do = F4 (65); B1/B2 do = F3 (53).  Token "deg[#|b][,|']:beats", 0 = rest.
# Slashed 7 in the score = b7 (Eb), slashed 1/2/5 = sharp.
PU={'T1':"5,:1",'T2':"5,:1",'B1':"5,:1",'B2':"5,:1"}
A={'T1':["1:2 2:2","3:2 4:1 3:1","2:2 1:1 3:1","2:2 0:1 5,:1","2:2 3:2","4:1 6:1 5:1 4:1","3:4"],
   'T2':["5,:2 1:1 7,:1","1:3 1:1","7,:2 1:1 1:1","7,:2 0:1 5,:1","7,:2 7,:1 1#:1","2:1 4:1 3:1 2:1","1:4"],
   'B1':["3,:2 6,:1 5,:1","5,:2 4,:1 5,:1","5,:3 5,:1","5,:2 0:1 5,:1","5,:2 5#,:1 6,:1","6,:1 4,:1 5,:1 5,:1","1:2 3:2"],
   'B2':["1,:1 3,:1 4,:1 5,:1","1:1 7,:1 6,:1 5,:1","5,:1 4,:1 3,:1 1,:1","5,:3 5,:1","5,:1 4,:1 3,:1 6,:1","2,:2 3,:1 4,:1","5,:4"]}
E1={'T1':"2:3",'T2':"7,:3",'B1':"5,:3",'B2':"5,:3"}
E2={'T1':"2:3 0:1",'T2':"7,:3 0:1",'B1':"5,:3 0:1",'B2':"5,:3 0:1"}
B={'T1':["3:2 2:1 3:1","5:2 4:2","4:2 3:1 4:1","6:2 5:2","1':2 7:1 6:1","5:2 4:1 3:1","2:2 3:1 4:1","3:2 2:2"],
   'T2':["1:2 1:1 1:1","1:2 1:2","1:2 1:1 1:1","4:1 2#:1 3:2","6:2 5:1 4:1","3:2 2:1 1:1","1:2 1#:1 2:1","1:2 7,:2"],
   'B1':["5,:2 4,:1 5,:1","7b,:2 6,:2","6,:2 7b,:1 6,:1","1:2 1:2","3:2 1:1 1:1","1:1 7b,:1 6,:1 5,:1","6,:2 6,:1 6,:1","5,:2 5,:2"],
   'B2':["1,:2 1,:1 1,:1","3,:2 4,:2","4,:2 5,:1 4,:1","4,:2 1:1 7,:1","6,:2 3,:1 4,:1","3,:1 1,:1 2,:1 3,:1","4,:2 3,:1 2,:1","1,:1 3,:1 5,:2"]}
C={'T1':["3:2 2:1 3:1","5:2 4:2","4:2 3:1 4:1","6:2 5:2","1':2 7:1 6:1","5:2 4:1 3:1","2:1 4:1 3:1 2:1","1:2 7,:2"],
   'T2':["1:2 1:1 1:1","1:2 1:2","1:2 1:1 1:1","4:1 2#:1 3:2","6:2 5:1 4:1","3:2 2:1 1:1","1:2 1:1 2:1","1:2 7,:2"],
   'B1':["5,:2 4,:1 5,:1","7b,:2 6,:2","6,:2 7b,:1 6,:1","1:2 1:2","3:2 3:1 1:1","1:1 7b,:1 6,:1 5,:1","6,:2 5,:1 6,:1","5,:2 4,:2"],
   'B2':["1,:2 1,:1 1,:1","3,:2 4,:2","4,:2 5,:1 4,:1","4,:2 1:1 7,:1","6,:2 5,:1 4,:1","3,:1 1,:1 2,:1 3,:1","4,:1 2,:1 3,:1 4,:1","5,:4"]}
FINAL={'T1':"1:3",'T2':"5,:3",'B1':"3,:3",'B2':"1,:3"}
BASE={'T1':65,'T2':65,'B1':53,'B2':53}
DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
def tok(t,base):
    d,b=t.split(':'); b=float(b)
    if d[0]=='0': return None,b
    m=base+DEG[d[0]]
    for ch in d[1:]:
        m+={'#':1,'b':-1,',':-12,"'":12}[ch]
    return m,b
VOICES=('T1','T2','B1','B2')
def seq_parts():
    """ordered list of (label, {voice: token string}) for one stanza (without the leading pickup)"""
    parts=[]
    for i in range(7): parts.append(('A%d'%(i+1),{v:A[v][i] for v in VOICES}))
    parts.append(('E1',E1)); parts.append(('PU2',PU))
    for i in range(7): parts.append(('a%d'%(i+1),{v:A[v][i] for v in VOICES}))
    parts.append(('E2',E2))
    for i in range(8): parts.append(('B%d'%(i+9),{v:B[v][i] for v in VOICES}))
    for i in range(8): parts.append(('C%d'%(i+17),{v:C[v][i] for v in VOICES}))
    return parts
def build(nv=3):
    """V[voice] = [(start, dur, midi)], REG = region table, SEC = [(start,end,label)] per bar, TOT"""
    V={v:[] for v in VOICES}; SEC=[]; REG=[]
    t=0.0
    def emit(lab,d,region):
        nonlocal t
        lens=set()
        for v in VOICES:
            x=t
            for tk in d[v].split():
                m,b=tok(tk,BASE[v])
                if m is not None: V[v].append((x,b,m))
                x+=b
            lens.add(round(x-t,6))
        assert len(lens)==1,(lab,lens)
        L=lens.pop(); SEC.append((t,t+L,lab,region)); t+=L
    # intro = bars 21-24 + bar 25 (3 beats) ; then pickup of stanza 1
    a0=t
    for i in range(4,8): emit('C%d'%(i+17),{v:C[v][i] for v in VOICES},'intro')
    emit('F25',FINAL,'intro'); REG.append(('intro',a0,t))
    for k in range(1,nv+1):
        a0=t; emit('PU1',PU,f'v{k}')
        for lab,d in seq_parts(): emit(lab,d,f'v{k}')
        emit('F25',FINAL,f'v{k}'); REG.append((f'v{k}',a0,t))
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(3); print(REG,TOT)
    PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,lab,r in SEC:
        if r!='v1': continue
        row=[]
        x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B2','B1','T2','T1')]
            row.append('/'.join(PC[m%12] if m else '-' for m in ns)); x+=1
        print(lab,row)
