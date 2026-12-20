import json,re
LY={1:["Soara ni Tondi ni Tuhanta i","Jotjot dilaosi, ditulak ho i","Sai tanda jeamu, pauba roham","Dapothon Tuhanmu sisesa dosam."],
2:["Marunduk ni roha topoti sude","Pambaenmu na torbang jengkelmu sude","Pasahat tu Jesus sandok dirimi","Sai tong pasunggulhon panghophopNa i."],
3:["Tangihon hataNa parguru ma i","Rajumi ruasmu ginomgomNa i","Pangido Sai lehon tu au tondiMi","Pargogo mangula sandok lomoMi."],
4:["Tarsor ho mardosa manurut lomom","Tung unang datdati sai alo langkam","Dompakkon Tuhanmu, Pargogo do i","Manesa pamalum sude dosami."],
5:["Sai tiop tanganNa pangido ma on","Ramoti padungo au siseanMon","Pasada rohangku manggolom tongtong","HataMu na sintong, patogu au on."]}
ONE={'ai','au','ao','oi','ui'}; SPEC={'dilaosi':4,'pauba':3,'pambaenmu':3}
def syl(w):
    w=re.sub(r'[^a-z]','',w.lower())
    if w in SPEC: return SPEC[w]
    return max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
SKIP={5,17,29,53,65,77,89}              # not kedua yang diikat (lengkung) pada tiap unit
SN={int(k):v for k,v in json.load(open('/root/work/orch/st_snotes.json')).items()}; mk=json.load(open('/root/work/orch/st_meta.json'))
BOUNDS=[0,24,48,72,96]; PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-6 for k in SKIP)]
        ss=[syl(w) for w in l.split(' ')]; c=0; ts=[]
        if sum(ss)!=len(ns): print('mismatch',n,i,sum(ss),len(ns),l); bad+=1
        for s in ss: ts.append(round(ns[min(c,len(ns)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| akhir',round(mk['end']+PRE,2)); print(WT[1])
