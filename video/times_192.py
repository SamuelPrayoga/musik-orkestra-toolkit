import json,re
LY={1:["O Tuhan Jesus, Raja ni sudena,","tubu sian Ama i.","Haholonganhu, sisombaonhu,","sasada Ho do Tuhanhi."],
2:["Tombak denggan do, hauma pe denggan do,","na rumatarata i.","Jesus dumenggan, Jesus gumodang,","sibaen las ni rohanta i."],
3:["Bulan tiur do, bintang pe torang do,","nang mata ni ari pe.","Jesus tumiur, Jesus tumorang,","sumurung sian i sude."],
4:["Doshon halinu, do sude na uli,","martimbanghon Jesus i.","Ndang haholongan, nasa na denggan,","sobokhon Tuhan Jesus i."],
5:["Jesus Tuhanhu, Ho ma di rohangku,","hasudunganhi tongtong.","Nang au mangolu, nang pe lao mate,","sai Ho nampuna diringkon."]}
ONE={'ai','au','ao','oi','ui'}; SPEC={'sisombaonhu':5,'sibaen':2}
def syl(w):
    w=re.sub(r'[^a-z]','',w.lower())
    if w in SPEC: return SPEC[w]
    n=0
    for g in re.findall(r'[aeiou]+',w): n+= 1 if g in ONE else len(g)
    return max(1,n)
SKIP={5,13,19,23,37,45}                 # second notes of slurred pairs (melismas): bars 2, 4, 5, 6, 10, 12
SN={int(k):v for k,v in json.load(open('/root/work/orch/ot_snotes.json')).items()}
mk=json.load(open('/root/work/orch/ot_meta.json'))
BOUNDS=[0,16,32,47,99]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6 and not any(abs(o-k)<1e-6 for k in SKIP)]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        seq=tot<=len(ns)
        for k,s in enumerate(ss):
            j=c if seq else round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
        if tot!=len(ns): print('mismatch',n,i,tot,len(ns),l)
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']
json.dump({'LY':LY,'WT':WT,'inter':inter,'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print('end',round(mk['end']+2,2))
