import json,re
L1="HolongNa i, holongNa i, ala ni HolongNa i malua au."
RAW={1:["Lea situtu do au alani dosangki.","Loja jala sorat au, ponjot pingkiranhi.","Debata parholong i umbege angguk i.","Ala ni holongNa i malua au.",L1,"HolongNa i, holongNa i, ala ni holongNa i malua au."],
2:["Na so hatudosan do holong ni Tuhanhi.","Parhatopotonhu do denggan basaNa i.","Sai na radotanhu do pinatikhonNa i.","Ala ni HolongNa i malua au.",L1,L1],
3:["Di na ro galumbang i manosak ngolungki.","Naeng harom solungki di tonga laut i.","Ala Jesus donganhi menak galumbang i.","Ala ni HolongNa i malua au.",L1,L1]}
LY=RAW
ONE={'ai','au','ao','oi','ui','ae'}; SPEC={'naeng':2,'laut':2}
def syl(w): w=re.sub(r'[^a-z]','',w.lower()); return SPEC.get(w) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
SN={int(k):sorted((round(o,3),t) for o,t in v) for k,v in json.load(open('/root/work/orch/ls_snotes.json')).items()}; mk=json.load(open('/root/work/orch/ls_meta.json')); PRE=2.0; WT={}; bad=0
BD=[0,8,16,24,32,48,64]
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ts_=[t for o,t in SN[n] if BD[i]-1e-6<=o<BD[i+1]-1e-6]
        ss=[syl(w) for w in l.split(' ')]
        if sum(ss)!=len(ts_): print('mismatch',n,i,sum(ss),len(ts_),l,ss); bad+=1
        c=0; ts=[]
        for s in ss: ts.append(round(ts_[min(c,len(ts_)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| frame',int((mk['end']+PRE)*30))
