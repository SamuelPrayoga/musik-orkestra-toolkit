import json,re
LY={1:["Sai ro ma tu bara di Betlehem on,","hamu na porsea hatop ma tu son!","Marnida halasan ni rohanta i,","tinongos ni Ama na di surgo i."],
2:["O ida hamu ma di bara inon,","Dakdanak na tubu disi borngin on.","Uli do rupaNa, mataNa tiur,","o bereng Ibana, ho gabe tiur."],
3:["Las roha Maria nang Josep disi,","marnida na metmet na sorang tusi.","Marsomba tu patna do parmahan i,","di ginjang marende pardisurgo i."],
4:["Pasinggang ma totmu hamuna sude,","maniru parmahan marsomba muse.","Marende hamu na marlas roha i,","maniru suruan na di ginjang i."],
5:["Sai dok ma o Anak ni Debata i,","ho ro sian ginjang dibaen asiMi.","Di hami sudena na mardosa on,","mambaen haluaon di hami tongtong."],
6:["Tung aha ulaning denggan di rohaM?","Silehononnami baen las ni rohaM?","Nang sere nang perak ndang pinangidoM,","ai roha na ias sambing do lomoM."],
7:["Antong rohanami ma peleanMi,","o Jesus hasian sai jalo ma i.","Ias jala sonang ma baen angka i,","tongtong gabe domu ma tu rohaMi."]}
SN={int(k):v for k,v in json.load(open('../sr_snotes.json')).items()}
mk=json.load(open('../sr_meta.json')); marks=dict(mk['marks'])
MUS={1:1,**{n:n+1 for n in range(2,8)}}          # musical stanza 2 = music only (before the drums)
def syl(w): return max(1,len(re.findall(r'[aeiou]+',w.lower())))
BOUNDS=[0,8,16,24,99]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[MUS[n]] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        for k,s in enumerate(ss):
            j=round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
inter=sorted([t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']+[marks['v2']+PRE])
json.dump({'LY':LY,'WT':WT,'inter':inter,'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(4)], WT[1][0][:3], marks['v1']+PRE, mk['end'])
