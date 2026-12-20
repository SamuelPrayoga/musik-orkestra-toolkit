# Suku kata -> nada sopran (offset ketuk dalam bait); "Haleluya" melisma: satu suku kata per dua ketuk.
import json,re
RAW={1:"Puji Tuhan Debata, Haleluya;|ale HuriaNa i, Haleluya.|Nang surusuruan i, Haleluya;|ita somba Tuhan i, Haleluya.",
2:"Ale parlangitan i, Haleluya;|pangiar soarami, Haleluya.|Tano dohot laut i, Haleluya;|pasangap ma Tuhan i, Haleluya.",
3:"Puji ma holongNa i, Haleluya;|nang denggan basaNa i, Haleluya.|Namanongos Jesus i, Haleluya;|baen hangoluanta i, Haleluya."}
LY={k:v.split('|') for k,v in RAW.items()}
ONE={'ai','au','ao','oi','ui'}; SPEC={'laut':2,'baen':1}
def syl(w): w=re.sub(r'[^a-z]','',w.lower()); return SPEC.get(w) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
H=lambda b:[b,b+2,b+4,b+6]
OFS=[[0,1,2,3,4,5,6]+H(8),[16,17,18,19,20,21,22]+H(24),[32,33,34,35,36,37,38]+H(40),[48,49,50,51,52,53,54]+H(56)]
SN={int(k):dict((round(o,3),t) for o,t in v) for k,v in json.load(open('/root/work/orch/pt_snotes.json')).items()}; mk=json.load(open('/root/work/orch/pt_meta.json')); PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ss=[syl(w) for w in l.split(' ')]
        if sum(ss)!=len(OFS[i]): print('mismatch',n,i,sum(ss),l,ss); bad+=1
        c=0; ts=[]
        for s in ss: ts.append(round(SN[n][OFS[i][min(c,len(OFS[i])-1)]]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| frame',int((mk['end']+PRE)*30)); print(WT[1][0])
