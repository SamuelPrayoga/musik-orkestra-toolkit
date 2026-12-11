# Full orchestral score (LilyPond) for BE 594 from em_score.pkl -- concert-pitch data, transposing parts printed written.
import pickle, sys
d=pickle.load(open('/root/work/orch/em_score.pkl','rb')); SC=d['SCORE']; SEC=d['SEC']; TOT=d['TOT']; DYN=d['DYN']; HAIR=d['HAIR']
START=3.0; Q=0.5                                   # pickup on beat 4 of bar 0; quantum = 8th
NAMES=['c','cis','d','dis','e','f','fis','g','gis','a','ais','b']
DRUMMAP=None
def pname(m):
    if DRUMMAP: return DRUMMAP[m]
    o=m//12-1; s=NAMES[m%12]; return s+("'"*(o-3) if o>=3 else ","*(3-o))
DUR={1:'8',2:'4',3:'4.',4:'2',6:'2.',8:'1'}
def split_units(u):
    out=[]
    for c in (8,6,4,3,2,1):
        while u>=c: out.append(c); u-=c
    return out
def bar_edges():
    e=[START]; x=4.0
    while x<TOT-1e-6: e.append(x); x+=4
    e.append(TOT); return e
EDGES=bar_edges()
def qz(x): return round(x/Q)*Q
def chords(evs):
    """group notes into chords by onset, truncate at the next onset -> [(s,e,[midis])]"""
    g={}
    for s,e,m in evs:
        s=qz(s); e=max(qz(e),s+Q); g.setdefault(s,[]).append((e,m))
    on=sorted(g); out=[]
    for i,s in enumerate(on):
        e=min(x for x,_ in g[s]); nxt=on[i+1] if i+1<len(on) else TOT
        e=min(e,nxt,TOT); out.append((s,e,sorted({m for _,m in g[s]})))
    return out
def lnote(ms): return pname(ms[0]) if len(ms)==1 else '<'+' '.join(pname(m) for m in ms)+'>'
def render(evs,dyn={}):
    cs=chords(evs); out=[]; i=0
    for bi in range(len(EDGES)-1):
        a,b=EDGES[bi],EDGES[bi+1]; seg=[(max(s,a),min(e,b),ms,s) for s,e,ms in cs if s<b-1e-9 and e>a+1e-9]
        if not seg:
            out.append('R1' if abs(b-a-4)<1e-9 else ' '.join('r'+DUR[u] for u in split_units(int(round((b-a)/Q)))))
            out.append('|'); continue
        x=a; tok=[]
        for s,e,ms,s0 in seg:
            if s>x+1e-9: tok+=['r'+DUR[u] for u in split_units(int(round((s-x)/Q)))]
            us=split_units(int(round((e-s)/Q))); n=lnote(ms)
            for j,u in enumerate(us):
                t=n+DUR[u]
                if j==0 and abs(s-s0)<1e-9 and s0 in dyn: t+=dyn[s0]
                if j<len(us)-1 or (e<b-1e-9 and False): t+='~'
                elif abs(e-b)<1e-9 and s0+0 < b and any(abs(ss-b)<1e-9 and mm==ms for ss,ee,mm in cs) and False: t+='~'
                tok.append(t)
            # tie over the barline when the same chord continues into the next bar
            if abs(e-b)<1e-9 and any(c[0]<b-1e-9 and c[1]>b+1e-9 for c in [(s0,ee,mm) for ss,ee,mm in cs if ss==s0]): tok[-1]+='~'
            x=e
        if x<b-1e-9: tok+=['r'+DUR[u] for u in split_units(int(round((b-x)/Q)))]
        out.append(' '.join(tok)); out.append('|')
    return ' '.join(out)
# dynamics: letter at the first note of each line of each stanza
LET={.40:'\\p',.48:'\\mp',.56:'\\mf',.66:'\\f',.76:'\\ff'}
def letter(v): return LET[min(LET,key=lambda k: abs(k-v))]
LINES=[]                                           # (start_beat, stanza, line)
for a,b,k,r in SEC:
    st=0 if r=='intro' else int(r[1:])
    if r=='intro' and k==20: LINES.append((a,0,5))
    if st and k==0: LINES.append((a,st,1))
    if st and k in(3,6,9,12): LINES.append((a+3,st,{3:2,6:3,9:4,12:5}[k]))
LINES.sort()
def dynmap(evs):
    dm={}; last=None; ons=sorted({qz(s) for s,e,m in evs})
    for i,(x,st,L) in enumerate(LINES):
        x1=LINES[i+1][0] if i+1<len(LINES) else TOT
        f=[o for o in ons if x-1e-9<=o<x1-1e-9]
        if not f: last=None; continue
        lt=letter(DYN[st][L-1]); h=HAIR[st][L-1]
        tag=(lt if lt!=last else '')+('_\\markup{\\italic cresc.}' if h>0 else '_\\markup{\\italic dim.}' if h<0 else '')
        if tag: dm[f[0]]=tag
        last=lt
    return dm
def part(name): ev=SC.get(name,[]); return render(ev,dynmap(ev)) if ev else render([])
def music(name,extra=''): return '{ \\key e \\minor '+extra+part(name)+' }'
# global: time, pickup, tempo, rehearsal marks at the first full bar of each section
marks=[]
for a,b,k,r in SEC:
    if r=='intro' and k==20: continue
    if (r!='intro' and k==1) or (r=='intro' and k==13):
        lab={'intro':'Intro (Reff)','v1':'Ayat 1 · Roma','v2':'Ayat 2 · Jerman','v3':'Ayat 3 · Korea','v4':'Ayat 4 · Roma','v5':'Ayat 5 · Jerman'}[r]
        marks.append((a,lab))
g=['\\time 4/4','\\partial 4','\\tempo "Andante maestoso" 4 = 85','s4']
for bi in range(1,len(EDGES)-1):
    a,b=EDGES[bi],EDGES[bi+1]
    for x,lab in marks:
        if abs(x-a)<1e-9: g.append('\\mark \\markup \\box "%s"'%lab)
    g.append('s1' if abs(b-a-4)<1e-9 else '\\set Timing.measureLength = #(ly:make-moment 3/4) s2.')
GLOBAL='{ '+' '.join(g)+' \\bar "|." }'
def staff(name,label,short,body,clef='treble',trans=None,instr=None):
    m=body
    if trans: m='\\transpose %s { %s }'%(trans,m)
    return '\\new Staff \\with { instrumentName = \\markup \\center-column { %s } shortInstrumentName = "%s" %s } << \\global \\clef "%s" %s >>'%(label,short,('midiInstrument = "%s"'%instr) if instr else '',clef,m)
def pc(a,b): return '\\partCombine %s %s'%(music(a),music(b))
def grand(name,label,short):
    ev=SC.get(name,[]); rh=[e for e in ev if e[2]>=60]; lh=[e for e in ev if e[2]<60]
    return '\\new PianoStaff \\with { instrumentName = "%s" shortInstrumentName = "%s" } << \\new Staff << \\global \\clef treble { \\key e \\minor %s } >> \\new Staff << \\global \\clef bass { \\key e \\minor %s } >> >>'%(label,short,render(rh,dynmap(rh)),render(lh,dynmap(lh)))
WW=['\\new StaffGroup <<',
 staff('picc','"Piccolo"','Picc.',music('picc'),trans="c'' c'"),
 staff('fl','"2 Flute"','Fl.',pc('fl1','fl2')),
 staff('ob','"2 Oboe"','Ob.',pc('ob1','ob2')),
 staff('cl','"2 Clarinet" "in B♭"','Cl.',pc('cl1','cl2'),trans="bes c'"),
 staff('bn','"2 Bassoon"','Bn.',pc('bn1','bn2'),clef='bass'),
 staff('cbn','"Contrabassoon"','Cbn.',music('cbn'),clef='bass',trans="c c'"),'>>']
BR=['\\new StaffGroup <<',
 staff('hn12','"Horn in F" "I. II."','Hn. I.II',pc('hn1','hn2'),trans="f c'"),
 staff('hn34','"Horn in F" "III. IV."','Hn. III.IV',pc('hn3','hn4'),trans="f c'"),
 staff('tp','"Trumpet" "in B♭ I. II."','Tpt.',pc('tp1','tp2'),trans="bes c'"),
 staff('tb','"Trombone" "I. II."','Tbn.',pc('tb1','tb2'),clef='bass'),
 staff('tu','"Tuba"','Tba.',music('tu'),clef='bass'),'>>']
perc_ev=SC.get('perc',[])
def drums():
    cs=chords(perc_ev); toks=[]
    global DRUMMAP; DRUMMAP={43:'bd',49:'cymc'}; body=render(perc_ev); DRUMMAP=None
    return '\\new DrumStaff \\with { instrumentName = \\markup \\center-column { "Bass Drum" "Cymbals" } shortInstrumentName = "Perc." } << \\global \\drummode { %s } >>'%body
PE=['\\new StaffGroup <<',
 staff('tim','"Timpani" "in E. B. D."','Timp.',music('tim'),clef='bass'),
 drums(),
 staff('glk','"Glockenspiel"','Glk.',music('glk'),trans="c''' c'"),
 staff('bel','"Tubular Bells"','T.Bells',music('bel')),
 staff('cel','"Celesta"','Cel.',music('cel'),trans="c'' c'"),'>>',
 grand('hp','Harp','Hp.'), grand('pno','Piano','Pno.')]
STR=['\\new StaffGroup <<',
 staff('vn1','"Violin I"','Vln. I',music('vn1')),
 staff('vn2','"Violin II"','Vln. II',music('vn2')),
 staff('va','"Viola"','Vla.',music('va'),clef='alto'),
 staff('vc','"Violoncello"','Vc.',music('vc'),clef='bass'),
 staff('cb','"Contrabass"','Cb.',music('cb'),clef='bass',trans="c c'"),'>>']
LY=r'''\version "2.24.0"
#(set-global-staff-size 11)
\paper { #(set-paper-size "a4") top-margin = 8 bottom-margin = 8 left-margin = 10 right-margin = 8 system-system-spacing.basic-distance = #14 indent = 24 short-indent = 10 }
\header { title = "SAI ROMA HO IMANUEL" subtitle = "Buku Ende 594 · Untuk Orkes Simfoni" composer = "Melodi: Veni Emmanuel" arranger = "Aransemen: Samuel Prayoga Tampubolon" tagline = ##f }
global = '''+GLOBAL+r'''
\score {
  << '''+'\n'.join(WW+BR+PE+STR)+r''' >>
  \layout { \context { \Staff \RemoveEmptyStaves \override VerticalAxisGroup.remove-first = ##f } \context { \DrumStaff \RemoveEmptyStaves } \context { \Score \override BarNumber.break-visibility = ##(#f #t #t) } }
}
'''
open('/root/work/orch/score594/sai_roma_ho_imanuel.ly','w').write(LY); print('ok', len(LY))
