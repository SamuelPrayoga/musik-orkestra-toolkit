# ================= DRUMS (stanzas 3-5): varied band grooves, every 4 bars a different colour =================
# grooves:  L  = hi-hat (light) + cross-stick      G  = hi-hat 8ths + snare      G16 = soft 16th hi-hat + snare
#           HO = semi-open hi-hat + snare (bigger)  T  = floor-tom groove + snare  B   = ride + snare (3 ride figures)
# cross-stick only with the hi-hat, never with the ride.  Fills only at phrase ends, five different fills.
hits=[]; tgbeats=[]
def H(B,p,v): hits.append((B,p,int(np.clip(v,1,127))))
def KK(B,v): H(B,'K',min(118*v*0.88,100))
# groove per 4-bar group (bars 1-4, 5-8, 9-12, 13-16, 17-20, 21-24)
GRV={3:('L','L','G','G','B','B'),4:('G','HO','L','G','B','B'),5:('B','G','G','HO','B','B')}   # calm, for worship: no 16th hats, no tom grooves
# fills at the end of a group (bar -> fill name); None = no fill
FL={3:{16:'u2',24:'small'},4:{8:'snare8',16:'u2',24:'small'},5:{8:'small',16:'u2'}}     # few, simple fills
def f_u2(B,v):      # the user's fill: drag - snare 8th - hi tom 8th - snare + mid tom 16ths - floor tom   (2 beats)
    v*=0.85; H(B-0.11,'S',v*0.3); H(B-0.06,'S',v*0.35); H(B,'S',v*0.85); H(B+0.5,'T1',v*0.88)
    H(B+1,'S',v*0.8); H(B+1.25,'T2',v*0.92); H(B+1.5,'T3',v)
def f_small(B,v): v*=0.75; H(B,'S',v*0.75); H(B+0.5,'T3',v*0.85)                                  # 1 beat, two strokes                     # 1 beat
def f_toms(B,v):  v*=0.85; [H(B+j*0.25,p,v*(0.7+0.08*j)) for j,p in enumerate(('T1','T1','T2','T3'))]          # 1 beat
def f_toms2(B,v):                                                                                            # 2 beats, 8ths down the kit
    v*=0.85; [H(B+j*0.5,p,v*(0.72+0.07*j)) for j,p in enumerate(('S','T1','T2','T3'))]; KK(B+1.5,0.6)
def f_snare8(B,v): v*=0.85; [H(B+j*0.5,'S',v*(0.55+0.2*j)) for j in range(2)]                                # 1 beat, building
FLEN={'u2':2,'toms2':2,'small':1,'toms':1,'snare8':1}
FFN={'u2':f_u2,'toms2':f_toms2,'small':f_small,'toms':f_toms,'snare8':f_snare8}
KP=[((0,1),(2,.9)),((0,1),(2,.9),(2.5,.55)),((0,1),(1.5,.5),(2,.9)),((0,1),(2,.9),(3.5,.5))]
def dbar(n,k,a):
    if n not in GRV: return
    st=GRV[n][(k-1)//4]; b0=G(a); gf=lambda x: D(b0+x)/0.8
    if n==NV and k==24:                                  # final chord: one hit (soft crash + ride bell + kick), then let it ring
        H(b0,'C2',80*gf(0)); H(b0,'RB',70*gf(0)); KK(b0,0.9); return
    ft=FL[n].get(k); fl=FLEN.get(ft,0); upto=4-fl
    rng=np.random.default_rng(1000*n+k); pi=(k+n)%4
    # ---- cymbal / time-keeping layer
    if st=='B':
        rp=(n+k//2)%3
        for j in range(int(upto*2)):
            x=j*0.5; av=[1.0,0.6,0.85,0.6][j%4]*rng.uniform(0.93,1.05)
            if rp==0: H(b0+x,'RB' if j==0 else 'R',(86 if j==0 else 90*av)*gf(x))
            elif rp==1: H(b0+x,'R',92*av*gf(x)); (H(b0+x,'RB',60*gf(x)) if j in(0,4) else None)
            else:
                if j%2==0: H(b0+x,'RB',(72 if j==0 else 60)*gf(x))
                else: H(b0+x,'R',46*gf(x))
        if upto>=4: H(b0+1,'HP',40*gf(1)); H(b0+3,'HP',36*gf(3))
    elif st=='G16':
        for j in range(int(upto*4)):
            x=j*0.25; H(b0+x,'H',[64,30,46,30][j%4]*rng.uniform(0.92,1.06)*gf(x))
    elif st=='HO':
        for j in range(int(upto*2)):
            x=j*0.5
            if j in(3,7): H(b0+x,'HO',46*gf(x)*rng.uniform(0.94,1.05))
            else: H(b0+x,'H',[60,40,52,40][j%4]*gf(x)*rng.uniform(0.94,1.05))
    elif st=='T':
        for j in range(int(upto*2)):
            x=j*0.5; H(b0+x,'T3',[70,40,58,40][j%4]*rng.uniform(0.92,1.06)*gf(x))
        if upto>=4: H(b0+1,'HP',42*gf(1)); H(b0+3,'HP',38*gf(3))
    elif st=='G':
        for j in range(int(upto*2)):
            x=j*0.5; av=[1.0,0.6,0.8,0.6][j%4]*rng.uniform(0.92,1.06)
            if pi==3 and j==7: H(b0+x,'HO',56*gf(x))
            else: H(b0+x,'H',58*av*gf(x))
    else:                                                # L
        for j in range(int(upto*2)):
            x=j*0.5
            if j%2==0: H(b0+x,'H',42*rng.uniform(0.92,1.06)*gf(x))
            elif pi in(1,3): H(b0+x,'H',22*gf(x))
    # ---- kick + backbeat
    kv={'L':0.72,'G':0.86,'G16':0.84,'HO':0.9,'T':0.88,'B':0.95}[st]
    if st=='L':
        for x,k_ in ((0,1.0),(2,0.8))+(((3.5,0.45),) if pi==1 else ()):
            if x<upto: KK(b0+x,kv*k_*gf(x))
        for x in (1,3):
            if x<upto: H(b0+x,'XS',74*gf(x)*rng.uniform(0.94,1.05))
    else:
        for x,k_ in KP[pi]:
            if x<upto: KK(b0+x,kv*k_*gf(x)*rng.uniform(0.95,1.03))
        for x in (1,3):
            if x<upto:
                H(b0+x,'S',{'G':100,'G16':96,'HO':104,'T':102,'B':108}[st]*gf(x)*rng.uniform(0.95,1.04)); H(b0+x-0.25,'S',20*gf(x))
                if pi==0 and st=='B' and x==3: H(b0+x,'SE',56*gf(x))
        if st in('G16','T') and pi==2 and 2.75<upto: H(b0+2.75,'S',30*gf(2.75))           # ghost note
    if k==17: H(b0,'C2',78*gf(0))                        # one soft crash into the refrain
    if ft: FFN[ft](b0+4-fl,({'L':72,'G':90,'G16':90,'HO':96,'T':96,'B':100}[st])*gf(4-fl))
for (a,b,k,r) in SEC:
    if r!='intro': dbar(int(r[1:]),k,a)
