# BE 615 "Tarbege Surusuruan Marende" (tune: Gloria / "Angels We Have Heard on High") -- G = do, 4/4.
# SATB transcribed from the user's handwritten score; octaves set by voice range (the handwriting marks only some low dots).
# Each bar: list of (midi, beats) per voice; None = rest.
G4,A4,B4,C5,D5,E5=67,69,71,72,74,76; Fs4,E4,D4,C4,Cs4=66,64,62,60,61
G3,A3,B3,C4_,D4_,E4_,Fs3,E3,D3,C3,B2,G2=55,57,59,60,62,64,54,52,50,48,47,43
S={1:[(B4,1),(B4,1),(B4,1),(B4,.5),(D5,.5)],2:[(D5,1.5),(C5,.5),(B4,1),(G4,1)],3:[(B4,1),(B4,.5),(A4,.5),(B4,1),(B4,.5),(D5,.5)],
   4:[(D5,1.5),(C5,.5),(B4,2)],9:[(D5,2),(E5,.5),(D5,.5),(C5,.5),(B4,.5)],10:[(C5,2),(D5,.5),(C5,.5),(B4,.5),(A4,.5)],
   11:[(B4,2),(C5,.5),(B4,.5),(A4,.5),(G4,.5)],12:[(A4,1.5),(A4,.5),(D5,2)],13:[(G4,1),(A4,1),(B4,1),(C5,1)],14:[(B4,2),(A4,2)],21:[(G4,4)]}
for a,b in ((5,3),(6,2),(7,3),(8,4),(15,9),(16,10),(17,11),(18,12),(19,13),(20,14)): S[a]=S[b]
A={1:[(B4,1),(A4,1),(G4,1),(Fs4,1)],2:[(E4,1),(D4,1),(D4,1),(D4,1)],3:[(B4,1),(A4,1),(Fs4,1),(Fs4,1)],4:[(E4,1),(D4,1),(D4,2)],
   5:[(D4,1),(E4,.5),(Fs4,.5),(G4,1),(Fs4,1)],6:[(G4,1),(G4,1),(G4,1),(G4,1)],7:[(D4,1),(E4,.5),(Fs4,.5),(G4,1),(Fs4,1)],8:[(G4,1),(A4,1),(G4,2)],
   9:[(None,2),(G4,2)],10:[(E4,.5),(G4,.5),(Fs4,.5),(E4,.5),(Fs4,2)],11:[(D4,.5),(Fs4,.5),(E4,.5),(D4,.5),(E4,2)],12:[(C4,.5),(E4,.5),(D4,.5),(C4,.5),(D4,2)],
   13:[(D4,1),(D4,1),(D4,.5),(G4,.5),(Fs4,.5),(E4,.5)],14:[(D4,1),(G4,2),(Fs4,1)],15:[(None,2),(G4,2)],16:[(D4,.5),(G4,.5),(Fs4,.5),(E4,.5),(Fs4,2)],
   17:[(D4,.5),(G4,.5),(Fs4,.5),(E4,.5),(Fs4,2)],18:[(D4,1),(Cs4,1),(D4,2)],21:[(D4,4)]}
A[19]=A[13]; A[20]=A[14]
T={1:[(G3,1)]*4,2:[(G3,1),(Fs3,1),(G3,.5),(A3,.5),(B3,1)],3:[(G3,1)]*4,4:[(G3,1),(Fs3,1),(G3,2)],5:[(D4_,1),(C4_,1),(B3,1),(A3,1)],
   6:[(G3,1),(D4_,1),(D4_,.5),(C4_,.5),(B3,1)],7:[(D4_,1),(D4_,1),(B3,1),(A3,1)],8:[(G3,1),(D4_,1),(D4_,2)],
   9:[(None,1),(D4_,.5),(C4_,.5),(B3,1),(E4_,1)],10:[(A3,1),(C4_,.5),(B3,.5),(A3,1),(D4_,1)],11:[(G3,1),(B3,.5),(A3,.5),(G3,1),(C4_,1)],
   12:[(Fs3,1),(A3,.5),(G3,.5),(Fs3,2)],13:[(G3,1),(Fs3,1),(G3,1),(G3,1)],14:[(G3,1),(B3,.5),(C4_,.5),(D4_,2)],18:[(A3,1),(A3,1),(D4_,2)],21:[(B3,4)]}
for a,b in ((15,9),(16,10),(17,11),(19,13),(20,14)): T[a]=T[b]
B={1:[(G3,1),(Fs3,1),(E3,1),(D3,1)],2:[(C3,1),(D3,1),(G3,.5),(A3,.5),(G3,1)],3:[(G3,1),(Fs3,1),(E3,1),(D3,1)],4:[(C3,1),(D3,1),(G2,2)],
   5:[(G3,1),(G3,1),(G3,1),(D3,1)],6:[(E3,1),(Fs3,1),(G3,1),(G3,1)],7:[(G3,1),(G3,1),(G3,1),(D3,1)],8:[(E3,1),(Fs3,1),(G3,2)],
   9:[(None,2),(G3,2)],10:[(A3,1),(G3,1),(Fs3,2)],11:[(G3,1),(Fs3,1),(E3,2)],12:[(Fs3,1),(E3,1),(D3,.5),(E3,.5),(D3,.5),(C3,.5)],
   13:[(B2,1),(D3,1),(G3,1),(C3,1)],14:[(D3,2),(D3,2)],15:[(None,2),(G3,2)],18:[(Fs3,.5),(G3,.5),(A3,1),(D3,2)],20:[(D3,4)],21:[(G2,4)]}
for a,b in ((16,10),(17,11),(19,13)): B[a]=B[b]
VO=('S','A','T','B')
for v in (S,A,T,B):
    for k in range(1,22): assert abs(sum(d for _,d in v[k])-4)<1e-9,(k,v[k])
INTRO=list(range(15,22)); STANZA=list(range(1,22))
def build(nv=5):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=0.0
    def bar(k,region):
        nonlocal t
        for v,src in zip(VO,(S,A,T,B)):
            x=t
            for m,d in src[k]:
                if m is not None: V[v].append((x,d,m))
                x+=d
        SEC.append((t,t+4,k,region)); t+=4
    a0=t
    for k in INTRO: bar(k,'intro')
    REG.append(('intro',a0,t))
    for n in range(1,nv+1):
        a0=t
        for k in STANZA: bar(k,f'v{n}')
        REG.append((f'v{n}',a0,t))
    # bass line for the sub: the bass part; tenor an octave down where the bass rests (bar 9/15 beats 1-2)
    Lw=[(s,d,m-12) for s,d,m in V['T'] if not any(bs<=s+1e-6<bs+bd for bs,bd,_ in V['B'])]
    V['L']=sorted(V['B']+Lw)
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(5); print(REG,TOT)
    PC='C C# D D# E F F# G G# A A# B'.split()
    for s,e,k,r in SEC:
        if r!='v1': continue
        row=[]; x=s
        while x<e-1e-6:
            ns=[next((m for t0,d,m in V[v] if t0<=x+1e-6<t0+d),None) for v in ('B','T','A','S')]
            row.append('/'.join(PC[m%12] if m else '-' for m in ns)); x+=1
        print(k,row)
