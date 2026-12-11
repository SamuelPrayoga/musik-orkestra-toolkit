import json,re
LY={1:["Las ma roham Tuhanta ro,","gumomgom sasude.","Ungkap roham, jangkon Rajam,","marende ma sude,","marende ma sude,","marende, marende ma sude."],
2:["Tano nang laut, harangan i,","nang awangawang i;","hauma i, nang sunge i","olophon Raja i,","olophon Raja i,","olophon, olophon Raja i."],
3:["Bura binaen ni dosa i","marujung ma disi.","Ai nunga ro Messias i","mamboan dame i,","mamboan dame i,","mamboan, mamboan dame i."],
4:["Ibana do Rajanta i,","parasiroha i.","Natigor i, na bonar i,","parholong roha i,","parholongroha i,","parholong, parholongroha i."]}
MUS={1:1,2:2,3:4,4:5}                      # lyric stanza -> musical stanza (musical stanza 3 = music only)
ONE={'ai','au','ao','oi','ui'}
def syl(w):
    w=re.sub(r'[^a-z]','',w.lower()); n=0
    for g in re.findall(r'[aeiou]+',w): n+= 1 if g in ONE else len(g)
    return max(1,n)
SN={int(k):v for k,v in json.load(open('/root/work/orch/jw_snotes.json')).items()}
mk=json.load(open('/root/work/orch/jw_meta.json'))
BOUNDS=[0,7.5,13.5,17.5,21.5,30.5,99]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[MUS[n]] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        seq=tot<=len(ns) and len(ns)-tot<=1
        for k,s in enumerate(ss):
            j=c if seq else round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
M=dict(mk['marks'])
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']
json.dump({'LY':LY,'WT':WT,'inter':inter,'musik':[M['v3']+PRE],'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(6)],[sum(syl(w) for w in l.split()) for l in LY[1]], round(mk['end']+2,2))
