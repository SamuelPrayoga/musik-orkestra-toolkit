import json,re
LY={1:["Tarbege surusuruan marende mansai uli.","Angka dolok dohot rura, gok do saringar na i.","Sangap ma, sangap ma di Tuhan,","sangap ma, sangap ma di Tuhan."],
2:["Las roham ale parmahan, nunga tubu Kristus i.","Rap marende ma hamuna, pasangaphon Raja i.","Sangap ma, sangap ma di Tuhan,","sangap ma, sangap ma di Tuhan."],
3:["Borhat ma hamu marnida tu huta Betlehem i.","Somba Kristus Sipalua naimbaru tubu i.","Sangap ma, sangap ma di Tuhan,","sangap ma, sangap ma di Tuhan."],
4:["Ida ma di panggagatan Sipalua na ro i.","Sigomgomi parluhutan, langit dohot tano i.","Sangap ma, sangap ma di Tuhan,","sangap ma, sangap ma di Tuhan."]}
ONE={'ai','au','ao','oi','ui'}; SPEC={'naimbaru':4}
def syl(w):
    w=re.sub(r'[^a-z]','',w.lower())
    if w in SPEC: return SPEC[w]
    n=0
    for g in re.findall(r'[aeiou]+',w): n+= 1 if g in ONE else len(g)
    return max(1,n)
SKIP={3.5,9.5,11.5,17.5,19.5,25.5,27.5,34,34.5,35,35.5,36,38,38.5,39,39.5,40,42,42.5,43,43.5,51,58,58.5,59,59.5,60,62,62.5,63,63.5,64,66,66.5,67,67.5,75,78}
SN={int(k):v for k,v in json.load(open('/root/work/orch/hs615_snotes.json')).items()}
mk=json.load(open('/root/work/orch/hs615_meta.json'))
BOUNDS=[0,16,32,56,99]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-6 for k in SKIP)]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        seq=tot<=len(ns)
        for k,s in enumerate(ss):
            j=c if seq else round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
        if tot!=len(ns): print('mismatch',n,i,tot,len(ns),l)
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']
json.dump({'LY':LY,'WT':WT,'inter':inter,'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print('end',round(mk['end']+2,2))
