import json,re
LY={1:["Marende ma hamu, on ma dohononmu;","Holong ni rohanta do Posoposo on,","na mareakhon hita tu atas tano on:","Tuhanki do Ho, Tuhanki do Ho!"],
2:["Malungun au di Ho, o Jesuski naung ro,","apul ma rohangku saleleng au dison.","Asi rohaM di ahu, marnida dangolhon,","taiti au tu Ho, taiti au tu Ho!"],
3:["Basa do Ama i, disuru Anak i,","asa gararonNa sude utangta i,","huhut padirionNa hasonanganta i.","Aut na sahat au, aut na sahat au!"],
4:["Tongtong di surgo i hasonanganta i,","sai mariaia disi suruan i,","nang angka na badia naung tolhas ro disi.","Na masihol au, naeng tusi ma au."]}
SN={int(k):v for k,v in json.load(open('../mh_snotes.json')).items()}
mk=json.load(open('../mh_meta.json'))
def syl(w): return max(1,len(re.findall(r'[aeiou]+',w.lower())))
BOUNDS=[0,25,48,73,99]; PRE=2.0; WT={}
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
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(4)], round(mk['end']+2,2))
