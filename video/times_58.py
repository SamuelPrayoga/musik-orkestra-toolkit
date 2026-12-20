import json,re
RAW={1:"Martumbur tungkotungko na di si Jese i|Na tubu Posoposo na pinarbaga i,|I ma Tuhanta i|Sinuru ni AmaNa tu hita jolma i",
2:"Tumbur sinurirangkon ni si Jesayas i|I do na tinubuhon ni si Maria i|Na saut ma jumpa i|na pinarbagabaga ni Debatanta i",
3:"Mansai denggan rupaNa na marsinondang i|Nang pe pogos Ibana na gabe jolma i|Tiur ma baenon nii|roha ni hita jolma na di na holom i.",
4:"Pinuji ma Jahowa na asi roha i|Dilehon do AnakNa hangoluanta i|Girgir ma hita on|mamuji Debatanta ala basaninon",
5:"O Jesus Tuhannami naung ro tu tano on|Tu pardangolannami di hasiangan on|asi ma rohaMi|Sai togu tondinami tu hasangaponMi"}
LY={k:v.split('|') for k,v in RAW.items()}
ONE={'ai','au','ao','oi','ui'}; SPEC={'baenon':2,'nii':1}
def syl(w): w=re.sub(r'[^a-z]','',w.lower()); return SPEC.get(w) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
SKIP=[]
BOUNDS=[0,20,40,48,68]
SN={int(k):v for k,v in json.load(open('/root/work/orch/mt_snotes.json')).items()}; mk=json.load(open('/root/work/orch/mt_meta.json')); PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-3 for k in SKIP)]; ss=[syl(w) for w in l.split(' ')]; c=0; ts=[]
        if sum(ss)!=len(ns): print('mismatch',n,i,sum(ss),len(ns),l,ss); bad+=1
        for s in ss: ts.append(round(ns[min(c,len(ns)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| akhir',round(mk['end']+PRE,2),'frame',int((mk['end']+PRE)*30)); print(WT[1][0],mk['marks'][:2])
