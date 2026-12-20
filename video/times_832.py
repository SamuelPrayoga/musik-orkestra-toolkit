import json,re
LY={1:["Pintu na sasada i, i ma Jesus.","Tigor do dalanNa i, i ma tulus.","Sai tostosi ihot i, ro tu Jesus.","Beta, porsan silangmi, songon Kristus."],
2:["Hata na badia i sian ginjang.","Sai radoti hata i, hangoluan.","Angkal ni parjahat i hamagoan.","Tondi Porbadia i hasintongan."],
3:["Anak hatiuron i na porsea.","Sai radoti hata i hangoluan.","Mangihuthon Jesus i pos rohanta.","Nunga mungkap surgo i sambulonta."]}
ONE={'ai','au','ao','oi','ui'}
def syl(w): return max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',re.sub(r'[^a-z]','',w.lower()))))
SKIP={3.5,17.5,39,45.5}                  # not kedua dalam satu suku kata
SN={int(k):v for k,v in json.load(open('/root/work/orch/ps_snotes.json')).items()}; mk=json.load(open('/root/work/orch/ps_meta.json'))
BOUNDS=[0,14,28,42,58]; PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-6 for k in SKIP)]; ss=[syl(w) for w in l.split(' ')]; c=0; ts=[]
        if sum(ss)!=len(ns): print('mismatch',n,i,sum(ss),len(ns),l,ss); bad+=1
        for s in ss: ts.append(round(ns[min(c,len(ns)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| akhir',round(mk['end']+PRE,2)); print(WT[1][0],WT[1][2])
