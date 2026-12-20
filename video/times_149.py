import json,re
LY={1:["Ho tongtong ihuthononhu Jesus Sipangolu au.","Tung na so tadinghononhu, Ho na paluahon au.","Sian sasude dosangku, dohot sian uhum i.","Na tongtong habiaranhu, ala pardosaonhi."],
2:["Tung di dia jumpang ahu, Tuhan sada songon Ho","Na manogunogu ahu, tu na sonang songon Ho?","Naung ditaon Ho hamatean, lao humophop tondingki","Asa masuk au manean, tohap na sumurung i."],
3:["Manang aha pe na masa, las ni roha arsak pe","Tioponku Ho na basa, na marholong roha pe","Tung saleleng au mangolu, nang dung suda bohalhon","Ingkon Ho, o Sipangolu, pujionku sai tongtong"],
4:["Sai ingani ma rohangku, Jesus dohot TondiMi","Ro di ujung ni langkangku, togu au o Tuhanki","Di na tos muse hosangku, di na homur matangki","Sai tiopi ma tanganku, togu au tu lambungMi."]}
ONE={'ai','au','ao','oi','ui'}; SPEC={'pardosaonhi':5}
def syl(w): return SPEC.get(re.sub(r'[^a-z]','',w.lower())) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',re.sub(r'[^a-z]','',w.lower()))))
SKIP=[b+o for b in(0,16) for o in(3.5,4.5,6.5,9.5,10.5)]+[54.5,57.5,58.5]     # not kedua yang bersambung satu suku kata
SN={int(k):v for k,v in json.load(open('/root/work/orch/hid_snotes.json')).items()}; mk=json.load(open('/root/work/orch/hid_meta.json'))
BOUNDS=[0,16,32,48,64]; PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-3 for k in SKIP)]; ss=[syl(w) for w in l.split(' ')]; c=0; ts=[]
        if sum(ss)!=len(ns): print('mismatch',n,i,sum(ss),len(ns),l,ss); bad+=1
        for s in ss: ts.append(round(ns[min(c,len(ns)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| akhir',round(mk['end']+PRE,2)); print(WT[1][0],mk['marks'][:2])
