import json,re
RAW={1:"O Jesuski hupuji Ho dibaen naung gabe jolma Ho|Ditopot Ho do hami on, na dangol di portibi on",
2:"Peak di panggagatan i do Anak ni Jahowa i|Partohap di sibukta on do na pangolu hita on",
3:"Sigomgom parluhutan i do na peak di bara i|Porsuk paniahapan ni na marmuduhon sasude",
4:"Ibana na tiur hian na sangap sian nahinan|Do patiurhon tano on lao manondangi hita on",
5:"DiriNa dirumari do sangapNa ditinggalhon do|Manogu hajolmaon i tu Debata AmaNa i.",
6:"Na pogos ma Tuhanta i, manaon sude na porsuk i|Mamora hita baenon ni, saleleng ni lelengna i.",
7:"I ma binaen ni Jesus i, pataridahon holong ni,|RohaNa na tongtong basa, i pe tapuji Debata."}
LY={k:v.split('|') for k,v in RAW.items()}
ONE={'ai','au','ao','oi','ui','ae'}; SPEC={'hajolmaon':4}
def syl(w): w=re.sub(r'[^a-z]','',w.lower()); return SPEC.get(w) or max(1,sum(1 if g in ONE else len(g) for g in re.findall(r'[aeiou]+',w)))
OFS=[[0,2,3,4,5,6,8,10,12,14,15,16,17,18,20,22],[24,26,27,28,29,30,32,34,36,38,40,42,43,44,46,48]]
SN={int(k):dict((round(o,3),t) for o,t in v) for k,v in json.load(open('/root/work/orch/oj_snotes.json')).items()}; mk=json.load(open('/root/work/orch/oj_meta.json')); PRE=2.0; WT={}; bad=0
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ss=[syl(w) for w in l.split(' ')]
        if sum(ss)!=len(OFS[i]): print('mismatch',n,i,sum(ss),l,ss); bad+=1
        c=0; ts=[]
        for s in ss: ts.append(round(SN[n][OFS[i][min(c,len(OFS[i])-1)]]+PRE,3)); c+=s
        WT[n].append(ts)
json.dump({'LY':LY,'WT':WT,'inter':[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro'],'fin':mk['fin'][0]+PRE,'music':PRE,'end':mk['end']+PRE},open('times.json','w'),ensure_ascii=False)
print('tidak cocok:',bad,'| frame',int((mk['end']+PRE)*30))
