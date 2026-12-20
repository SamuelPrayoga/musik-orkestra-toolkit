import json,re
REF=["Las roham, las roham,","mardonganhon Jesus i las roham;","marsinondang ma di ho, bintang panghirimon i,","mardonganhon Jesus i las roham."]
LY={1:["Molo Jesus donganmi las roham,","Jesus i pangurupim las roham.","Hot haporseaonmi dohot pos ni rohami,","mardonganhon Jesus i las roham."]+REF,
2:["Molo Jesus donganmi las roham,","jagaonNa tondimi las roham.","Tiruonmu ma tongtong dame nang holongNa i,","saleleng dingolumi las roham."]+REF}
ONE={'ai','au','ao','oi','ui'}
SPEC={'jagaonna':4}
def syl(w): return SPEC.get(re.sub(r'[^a-z]','',w.lower())) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',re.sub(r'[^a-z]','',w.lower()))))
SKIP=[40+2/3]                             # triol "3 4 3" = dua suku kata
SN={int(k):v for k,v in json.load(open('/root/work/orch/mj_snotes.json')).items()}; mk=json.load(open('/root/work/orch/mj_meta.json'))
BOUNDS=[0,8,16,24,32,40,48,56,65]; PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-3 for k in SKIP)]; ss=[syl(w) for w in l.split(' ')]; c=0; ts=[]
        if sum(ss)!=len(ns): print('mismatch',n,i,sum(ss),len(ns),l,ss); bad+=1
        for s in ss: ts.append(round(ns[min(c,len(ns)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| akhir',round(mk['end']+PRE,2)); print(WT[1][5])
