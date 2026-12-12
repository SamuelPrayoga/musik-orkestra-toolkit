# BE 615 / BL 615 "Tarbege Surusuruan Marende" -- G = do, 4/4, 21 bars, 4 stanzas. Intro = bars 15-21 (red), interlude = bars 19-21 (green).
N={'C':0,'C#':1,'D':2,'E':4,'F#':6,'G':7,'A':9,'B':11}
def p(tok):
    n,b=tok.split(':'); 
    if n=='0': return None,float(b)
    return 12*(int(n[-1])+1)+N[n[:-1]],float(b)
S,A,T,B={},{},{},{}
def bar(k,s,a,t,b): S[k],A[k],T[k],B[k]=s,a,t,b
v13=('G4:1 A4:1 B4:1 C5:1','D4:1 D4:1 D4:.5 G4:.5 F#4:.5 E4:.5','G3:1 F#3:1 G3:1 G3:1','B2:1 D3:1 G3:1 C3:1')
g1=('D5:2 E5:.5 D5:.5 C5:.5 B4:.5','0:2 G4:2','0:1 D4:.5 C4:.5 B3:1 E4:1','0:2 G3:2')
bar(1,'B4:1 B4:1 B4:1 B4:.5 D5:.5','B4:1 A4:1 G4:1 F#4:1','G3:1 G3:1 G3:1 G3:1','G3:1 F#3:1 E3:1 D3:1')
bar(2,'D5:1.5 C5:.5 B4:1 G4:1','E4:1 D4:1 D4:1 D4:1','G3:1 F#3:1 G3:.5 A3:.5 B3:1','C3:1 D3:1 G3:.5 A3:.5 G3:1')
bar(3,'B4:1 B4:.5 A4:.5 B4:1 B4:.5 D5:.5','B4:1 A4:1 F#4:1 F#4:1','G3:1 G3:1 G3:1 G3:1','G3:1 F#3:1 E3:1 D3:1')
bar(4,'D5:1.5 C5:.5 B4:2','E4:1 D4:1 D4:2','G3:1 F#3:1 G3:2','C3:1 D3:1 G2:2')
bar(5,'B4:1 B4:.5 A4:.5 B4:1 B4:.5 D5:.5','D4:1 E4:.5 F#4:.5 G4:1 F#4:1','D4:1 C4:1 B3:1 A3:1','G3:1 G3:1 G3:1 D3:1')
bar(6,'D5:1.5 C5:.5 B4:1 G4:1','G4:1 G4:1 G4:1 G4:1','G3:1 D4:1 D4:.5 C4:.5 B3:1','E3:1 F#3:1 G3:1 G3:1')
bar(7,'B4:1 B4:.5 A4:.5 B4:1 B4:.5 D5:.5','D4:1 E4:.5 F#4:.5 G4:1 F#4:1','D4:1 D4:1 B3:1 A3:1','G3:1 G3:1 G3:1 D3:1')
bar(8,'D5:1.5 C5:.5 B4:2','G4:1 A4:1 G4:2','G3:1 D4:1 D4:2','E3:1 F#3:1 G3:2')
bar(9,*g1)
bar(10,'C5:2 D5:.5 C5:.5 B4:.5 A4:.5','E4:.5 G4:.5 F#4:.5 E4:.5 F#4:2','A3:1 C4:.5 B3:.5 A3:1 D4:1','A3:1.5 G3:.5 F#3:2')
bar(11,'B4:2 C5:.5 B4:.5 A4:.5 G4:.5','D4:.5 F#4:.5 E4:.5 D4:.5 E4:2','G3:1 B3:.5 A3:.5 G3:1 C4:1','G3:1.5 F#3:.5 E3:2')
bar(12,'A4:1.5 A4:.5 D4:2','C4:.5 E4:.5 D4:.5 C4:.5 D4:2','F#3:1 A3:.5 G3:.5 F#3:2','F#3:1.5 E3:.5 D3:.5 E3:.5 D3:.5 C3:.5')
bar(13,*v13)
bar(14,'B4:2 A4:2','D4:1 G4:1 F#4:2','G3:1 B3:.5 C4:.5 D4:2','D3:2 D3:2')
bar(15,*g1)
bar(16,'C5:2 D5:.5 C5:.5 B4:.5 A4:.5','D4:.5 G4:.5 F#4:.5 E4:.5 F#4:2','A3:1 C4:.5 B3:.5 A3:1 D4:1','A3:1.5 G3:.5 F#3:2')
bar(17,'B4:2 C5:.5 B4:.5 A4:.5 G4:.5','D4:.5 G4:.5 F#4:.5 E4:.5 F#4:2','G3:1 B3:.5 A3:.5 G3:1 C4:1','G3:1.5 F#3:.5 E3:2')
bar(18,'A4:1.5 A4:.5 D4:2','D4:1 C#4:1 D4:2','A3:1 A3:1 D3:2','F#3:.5 G3:.5 A3:1 D3:2')
bar(19,*v13)
bar(20,'B4:2 A4:2','D4:1 G4:2 F#4:1','G3:1 B3:.5 C4:.5 D4:2','D3:4')
bar(21,'G4:4','D4:4','B3:4','G2:4')
VO=('S','A','T','B'); SRC={'S':S,'A':A,'T':T,'B':B}; LENS={k:4 for k in S}
STANZA=list(range(1,22)); INTRO=list(range(15,22)); INTER=[19,20,21]
def build(nv=4,t0=6.0):
    V={v:[] for v in VO}; SEC=[]; REG=[]; t=t0
    def one(k,region):
        nonlocal t
        for v in VO:
            x=t
            for tk in SRC[v][k].split():
                m,b=p(tk)
                if m is not None: V[v].append((x,b,m))
                x+=b
            assert abs(x-t-4)<1e-9,(v,k,x-t)
        SEC.append((t,t+4,k,region)); t+=4
    def reg(name,bars):
        a=t
        for k in bars: one(k,name)
        REG.append((name,a,t))
    reg('intro',INTRO)
    for n in range(1,nv+1):
        if n>1: reg(f'i{n}',INTER)
        reg(f'v{n}',STANZA)
    V['L']=list(V['B'])
    return V,REG,SEC,t
if __name__=='__main__':
    V,REG,SEC,TOT=build(); PC='C C# D Eb E F F# G Ab A Bb B'.split()
    for s,e,k,r in SEC:
        if r!='v1': continue
        row=[];x=s
        while x<e-1e-6:
            ns=[next((m for a,d,m in V[v] if a<=x+1e-6<a+d),None) for v in ('B','T','A','S')]
            row.append('/'.join((PC[m%12]+str(m//12-1)) if m else '-' for m in ns)); x+=1
        print(k,' '.join(row))
