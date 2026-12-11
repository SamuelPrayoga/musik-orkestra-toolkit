import json,re
LY={1:["Ria ma hita sasude mamuji Debata,","Girgir ma parendenta be,","ai i do na tama,","ai i do na tama."],
2:["Diungkap Debatanta i banuaginjang i.","Disuru do AnakNa i","Hangoluanta i,","Hangoluanta i."],
3:["Ampuan ni AmaNa do tinadingkonNa i,","tu hasiangan on do ro","tu pardangolan i,","tu pardangolan i."],
4:["Sitompa nasa na adong, sigomgom sasude,","ro songon i tu tano on,","manaon na porsuk i,","manaon na porsuk i."],
5:["Dibahen i las situtu do rohangkon nuaeng,","hujangkon Jesus i tutu,","ai sonang au dibaen,","ai sonang au dibaen."],
6:["Antong hamuna sasude pardosa na tungki,","sai ungkap rohamuna be","manjangkon Jesus i,","manjangkon Jesus i."],
7:["Ringgas ma hita sasude mamuji Debata,","gogo ma taendehon be","Amen Haleluya,","Amen Haleluya."]}
SN={int(k):v for k,v in json.load(open('../rh_snotes.json')).items()}
mk=json.load(open('../rh_meta.json'))
def syl(w): return max(1,len(re.findall(r'[aeiou]+',w.lower())))
BOUNDS=[0,14,22,30,99]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        for k,s in enumerate(ss):
            j=round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']
json.dump({'LY':LY,'WT':WT,'inter':inter,'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(4)], round(mk['end'],2))
