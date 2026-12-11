import json,re
# pages of the one sung pass (lyric 'stanza' n = page), each line with its score-offset range (beats from bar 1)
PAGES={1:[("Pasangap ma, pasangap ma Debatanta,",0,19),("Debatanta na di ginjang.",19,32),("Dame ni Tuhan saor tu hita",32,46),("angka jolma halomoanNa.",46,64)],
2:[("Pasangap ma Debatanta,",64,76),("pasangap ma Debatanta.",76,92)],
3:[("Dame ni Tuhan saor tu hita,",92,108),("dame ni Tuhan saor tu hita;",108,123),("angka jolma, angka jolma halomoanNa.",123,139),("Angka jolma halomoanNa, halomoanNa.",139,156)],
4:[("Pasangap ma, pasangap ma Debatanta,",156,175),("Debatanta, na di ginjang.",175,188),("Dame ni Tuhan saor tu hita",188,203),("angka jolma halomoanNa.",203,220)],
5:[("Amen, Amen.",220,244)]}
ONE={'ai','au','ao','oi','ui'}
SPEC={'saor':2}
def syl(w):
    if re.sub(r'[^a-z]','',w.lower()) in SPEC: return SPEC[re.sub(r'[^a-z]','',w.lower())]
    w=re.sub(r'[^a-z]','',w.lower()); n=0
    for g in re.findall(r'[aeiou]+',w): n+= 1 if g in ONE else len(g)
    return max(1,n)
SN=json.load(open('/root/work/orch/ml_snotes.json'))['1']
mk=json.load(open('/root/work/orch/ml_meta.json')); PRE=2.0
LY={}; WT={}
for n,ls in PAGES.items():
    LY[n]=[l for l,a,b in ls]; WT[n]=[]
    for l,a,b in ls:
        ns=[t for o,t in SN if a-1e-6<=o<b-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        seq=tot<=len(ns) and len(ns)-tot<=1
        for k,s in enumerate(ss):
            j=c if seq else round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
        print(n,len(ns),tot,l)
json.dump({'LY':LY,'WT':WT,'inter':[],'fin':mk['fin'][0]+PRE,'music':PRE,'nohead':1},open('times.json','w'),ensure_ascii=False)
print(round(mk['end']+2,2))
