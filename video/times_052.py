import json,re
L2={1:"Mago do jolma ro ma Tuhanta",2:"Domu do hita tu Debatanta",3:"Las ma rohanta mida Tuhanta"}
LY={n:["Hatuaon do las ni roha do,","hatutubu ni Jesus i.",L2[n],"las be, las be ma rohanta i."] for n in L2}
MUS={1:1,2:2,3:4}                      # lyric stanza -> musical stanza (musical stanza 3 = music only)
SN={int(k):v for k,v in json.load(open('/root/work/orch/hd_snotes.json')).items()}
mk=json.load(open('/root/work/orch/hd_meta.json'))
def syl(w): return max(1,len(re.findall(r'[aeiou]+',w.lower().replace('ua','u-a').replace('uao','u-a-o'))))
BOUNDS=[0,16,32,48,64,80,99]; DL=[0,1,2,3,2,3]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for e in range(6):
        l=LY[n][DL[e]]
        ns=[t for o,t in SN[MUS[n]] if BOUNDS[e]-1e-6<=o<BOUNDS[e+1]-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        for k,s in enumerate(ss):
            j=round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
M=dict(mk['marks'])
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i']
json.dump({'LY':LY,'WT':WT,'DL':DL,'inter':inter,'musik':[M['v3']+PRE],'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(6)], round(mk['end']+2,2), WT[3][0])
