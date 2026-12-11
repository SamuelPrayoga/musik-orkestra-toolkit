import json,re
L12={1:("Halalas ni roha godang, na hubaritahon on.","Nunga tubu Sipalua di hita jolma on."),
2:("Ai saborngin on do binsar bintang di na holom i.","Sumondangi hagolapon, na di rohanta i."),
3:("Tuhan Jesus hadomuan, na disuru Debata,","Na pasaehon sude dosa di dolok Golgata."),
4:("Sai sondangi ma rohangku, ale Tuhan Jesus i.","Asa dohot au maruli, di hatutubuMi."),
5:("Halalas ni roha godang sai songgopi rohangkon,","Asa dohot au ummalo mamuji goarMi.")}
L34=("Hasangapon di Debata, laos dame, dame, dame ma di jolma.","Lomo ni roha ni Debata do hita jolma on.")
LY={n:[a,b,L34[0],L34[1]] for n,(a,b) in L12.items()}
ONE={'ai','au','ao','oi','ui'}
def syl(w):
    w=re.sub(r'[^a-z]','',w.lower()); n=0
    for g in re.findall(r'[aeiou]+',w): n+= 1 if g in ONE else len(g)
    return max(1,n)
SN={int(k):v for k,v in json.load(open('/root/work/orch/hr_snotes.json')).items()}
mk=json.load(open('/root/work/orch/hr_meta.json'))
BOUNDS=[0,16,32,48,99]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        seq=tot<=len(ns)                       # one syllable per note while it fits (melismas fall at the line end)
        for k,s in enumerate(ss):
            j=c if seq else round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        if seq and i in(1,3): ts[-1]=round(ns[-1]+PRE,3)   # 'on.' / last word lands on the line's last note (melismas in bars 7 and 15)
        WT[n].append(ts)
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']
json.dump({'LY':LY,'WT':WT,'inter':inter,'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(4)],[sum(syl(w) for w in l.split()) for l in LY[1]], round(mk['end']+2,2))
