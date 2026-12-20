import json,re
RAW={1:"Nunga jumpang muse ari Pesta i|Hatutubu ni Tuhanta Jesus i|Tuat do Ibana sian surgo i, mebat tu hita on|Hasangapon di Debata, dame, dame ma di jolma.|Las ni roha ni Debata hajolmaon muse.",
2:"Beta, ale dongan tu Betlehem i|Itasomba ma Dakdanak na disi|Na tinongos ni Parasiroha i, Debata Ama i|Hasangapon di Debata, dame, dame ma di jolma.|Las ni roha ni Debata Hajolmaon muse",
3:"Sombanami ma di Ho na tubu on|Ho siboan dame tu portibion|Sai pasaorhon ma tu rohanami on dameMi o Jesus.|Hasangapon di Debata, dame, dame ma di jolma.|Las ni roha ni Debata hajolmaon muse."}
LY={k:v.split('|') for k,v in RAW.items()}
ONE={'ai','au','ao','oi','ui'}; SPEC={'hajolmaon':4}
def syl(w): w=re.sub(r'[^a-z]','',w.lower()); return SPEC.get(w) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
SKIP=[]
BOUNDS=[0,8,16,32,48,64]
SN={int(k):v for k,v in json.load(open('/root/work/orch/nj_snotes.json')).items()}; mk=json.load(open('/root/work/orch/nj_meta.json')); PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-3 for k in SKIP)]; ss=[syl(w) for w in l.split(' ')]; c=0; ts=[]
        if sum(ss)!=len(ns): print('mismatch',n,i,sum(ss),len(ns),l,ss); bad+=1
        for s in ss: ts.append(round(ns[min(c,len(ns)-1)]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| akhir',round(mk['end']+PRE,2),'frame',int((mk['end']+PRE)*30)); print(WT[1][0],mk['marks'][:2])
