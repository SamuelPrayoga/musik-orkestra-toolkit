import json,re
RAW={1:"Sonang ni bornginna i uju ro Jesus i|Sonang modom do halak sude holan dua na dungo dope|Mangingani AnakNa Jesus Tuhantai",
2:"Denggan ni bornginna i uju ro Jesus i.|Tu parmahan di Betlehem i, dipaboa na di surgo i|Nunga ro Sipangolu Jesus Tuhanta i",
3:"Godang ni tua disi di na ro Jesus i|Tung malua pardosa muse, sian hamagoanna sude|Ala ro Sipangolu Jesus Tuhanta i."}
LY={k:v.split('|') for k,v in RAW.items()}
ONE={'ai','au','ao','oi','ui'}; SPEC={'tuhantai':4}
def syl(w): w=re.sub(r'[^a-z]','',w.lower()); return SPEC.get(w) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
OFS=[[0,1,1.333,2,4,5,5.333,8,9.333,10,12,13.333,14],
 [16,17.333,18,19,19.333,20,21,21.333,22,24,25.333,26,27,27.333,28,29,29.333,30],
 [32,33.333,34,35,35.333,36,38,40,41,41.333,42,43,44]]
SN={int(k):dict((round(o,3),t) for o,t in v) for k,v in json.load(open('/root/work/orch/sn_snotes.json')).items()}; mk=json.load(open('/root/work/orch/sn_meta.json')); PRE=2.0; WT={}; bad=0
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
