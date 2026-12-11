import json,re
LY={1:["Di na saborngin i do binsar","Panondang di tondinta i.","Padaohon saluhut na simpar,","lao patiurhon sasude.","Sondangon ni Panondang on,","muse sandok portibi on."],
2:["Ianggo ho ale tondingku,","sai jangkon ma Panondang i.","Sai unang ma lea rohamu","dibaen hametmetonNa i.","Pabalionna do sude","sibolis dohot dosa pe."],
3:["Panondang on do papatarhon","na so hea niidami.","Dibahen i sai hangoluhon","sondangNa i tu tondimi.","Ai ido hasonanganmi","di na lao sego sasude."],
4:["Dibahen i sai marsinondang","ma baen haporseaonmi.","Padenggan jala sai patorang","roham ro di parangemi.","Paboa na marguna do","Panondang na ro i di ho."],
5:["Jesus Panondang na ummuli","na pasonangkon rohangki.","Togihon ma tondingku muli","tu surgo tu ingananMi.","Sai pujionku Ho disi","saleleng ni lelengna i."]}
SN={int(k):v for k,v in json.load(open('../as_snotes.json')).items()}
mk=json.load(open('../as_meta.json'))
def syl(w): return max(1,len(re.findall(r'[aeiou]+',w.lower())))
BOUNDS=[0,10,20,30,40,51,99]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        for k,s in enumerate(ss):
            j=round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
    assert all(len(set(x))==len(x) for x in WT[n]),(n,WT[n])
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']
json.dump({'LY':LY,'WT':WT,'inter':inter,'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(6)], inter, mk['end'])
