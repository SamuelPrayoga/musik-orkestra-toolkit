import json,re
LY={1:["Hamuna na porsea i sai tomu Tuhan Jesus i,","pahehe rohamuna.","Jonok do ari pesta ni saluhut huriaNa i,","i ma hatutubuNa.","I pe hehe ma hamuna, baen pantunna lao manjangkon","na manopot hajolmaon."],
2:["Marlas ni roha situtu saluhut halak na burju","lao mangihuthon Jesus.","I pe pataridahon ma las ni roham di Debata,","sangkapNa ma patulus.","Puji, puji, Jesus Kristus na manobus tondimuna,","sian hamagoanmuna."],
3:["Sigati rohamuna be, sai tanda dosamu sude,","paringkot rohamuna;","manjangkon Sipalua i, na tuat sian surgo i","manggarar utangmuna.","Tanda hata hangoluan na binoan ni Tuhanta,","na pasae sude dosanta."],
4:["Ai molo so diboan ho dosam tu Jesus i na ro,","ndang saut be ho malua.","Tongtong ma songgop rimas ni Jahowa Debatanta i,","tu ho na hum manjua.","I pe sude angka dosa hinaroa ni rohamu","pasesahon tu Tuhanmu."],
5:["O Debata, asi rohaM tumatap hami huriaM,","sai taiti rohanami.","Tu Jesus Kristus AnakMi, naung ro tu hajolmaon i,","baen hatuaonnami.","Tomos, gomos, baen ma hami mardalani tu na sonang,","sahat tu banuaginjang."]}
ONE={'ai','au','ao','oi','ui','ae'}; SPEC={'hajolmaon':4,'hatuaonnami':6}
def syl(w):
    w=re.sub(r'[^a-z]','',w.lower()); return SPEC.get(w) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
SN={int(k):v for k,v in json.load(open('/root/work/orch/hpd_snotes.json')).items()}; mk=json.load(open('/root/work/orch/hpd_meta.json'))
BOUNDS=[0,16,24,40,49,71,82]; PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6]; ss=[syl(w) for w in l.split(' ')]; c=0; ts=[]
        if sum(ss)!=len(ns): print('mismatch',n,i,sum(ss),len(ns),l,ss); bad+=1
        for s in ss: ts.append(round(ns[min(c,len(ns)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| akhir',round(mk['end']+PRE,2)); print(WT[1][4:],WT[2][0][:2])
