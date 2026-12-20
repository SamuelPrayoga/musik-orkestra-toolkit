import json,re
RAW={1:"Hupuji holong ni rohaMu|O Tuhan Jesus rajangki|Tu Ho hulehon ma tondingku|Ai i do pinangidoMi|Huhalupahon ma diringku|Mamingkir holong ni rohaMu",
2:"Sai dilului Ho do ahu|Au pe huhalungunhon Ho|Ditaiti rohaMi rohangku|Dibahen i hulehon do|Dipillit Ho hian tondingku|I pe hutodo Ho Tuhanku",
3:"Huhilala ingkon martuhan|Ingkon mangolu au di Ho|Ndang jumpang au be hangoluan|Aut unang dipatupa Ho|Sai Ho do paradiananku|Sai gok di Ho nama langkangku",
4:"Di Ho saleleng ni lelengna|Au on, o Jesus Tuhanki|Ho ma nampuna sasudena|Gogongku ro di artangki|Ai naung dilehon Ho mudarMu|Manggarar utang ni dosangku",
5:"Ai nunga tung diparhatoban|Sibolis dohot dosa au|Tuani ma Ho ro o Tuhan|Mamorsan uhum na tu au|Ditaoni Ho do hamatean|Mambaen di ahu hangoluan",
6:"O Jesus uhir ma goarMu|Torang bagas tu rohangkon|Asa tarsurat di jolongku|Holong ni rohaMi tongtong|Hatangku ro di parangengku|Ingkon dipuji do goarMu"}
LY={k:v.split('|') for k,v in RAW.items()}
ONE={'ai','au','ao','oi','ui'}; SPEC={'dilului':4,'mambaen':2}
def syl(w): w=re.sub(r'[^a-z]','',w.lower()); return SPEC.get(w) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
SKIP=[8,20,32,44.5,45.5,56,68,73]                                   # not kedua yang bersambung satu suku kata
BOUNDS=[0,13,24,37,48,61,80]                                        # "-Mu" jatuh di nada angkat frasa berikutnya
SN={int(k):v for k,v in json.load(open('/root/work/orch/hu_snotes.json')).items()}; mk=json.load(open('/root/work/orch/hu_meta.json')); PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-3 for k in SKIP)]; ss=[syl(w) for w in l.split(' ')]; c=0; ts=[]
        if sum(ss)!=len(ns): print('mismatch',n,i,sum(ss),len(ns),l,ss); bad+=1
        for s in ss: ts.append(round(ns[min(c,len(ns)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| akhir',round(mk['end']+PRE,2),'frame',int((mk['end']+PRE)*30)); print(WT[1][0],mk['marks'][:2])
