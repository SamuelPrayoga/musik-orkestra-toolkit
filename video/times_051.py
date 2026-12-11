import json,re
RAW={1:"Tole puji ma Tuhanta, tu Ibana ma rohanta / Asa girgir parendenta, ale dongan Kristen i.",
2:"Dosa dohot hamatean, bolis dohot hamagoan / Talu ala naung diboan, Jesus hangoluan i.",
3:"Sai tandai ma denggan basa, ni Jahowa Debatanta / Dibasahon do AnakNa, baen hangoluanta i.",
4:"I ma holong ni rohaNa, jolma do dibaen donganNa / Dohot tu harajaonNa, hita diarahon do.",
5:"Nunga binsar panondangi, haholomon disondangi / Na masihol i didaoni, dipangolu do sude.",
6:"Ale Jesus haholongan, boan ma tu hasonangan / Hami na di parjalangan na manghalungunhon Ho.",
7:"Asa di joloM ma hami, mangendehon endenami / Raphon angka dongannami, angka pardisurgo i."}
LY={}
for n,r in RAW.items():
    a,b=r.split(' / ')
    a1,a2=[x.strip() for x in a.split(',',1)]
    if n==6: b1,b2="Hami na di parjalangan","na manghalungunhon Ho."
    else: b1,b2=[x.strip() for x in b.split(',',1)]
    lc=lambda x: x if x.split()[0] in('Jesus','Jahowa') else x[0].lower()+x[1:]
    LY[n]=[a1+',',lc(a2)+('.' if n!=3 else ','),b1+(',' if n!=6 else ''),lc(b2) if not b2.endswith('.') else lc(b2)]
    if not LY[n][3].endswith('.'): LY[n][3]+='.'
SN={int(k):v for k,v in json.load(open('../tp_snotes.json')).items()}
mk=json.load(open('../tp_meta.json'))
def syl(w): return max(1,len(re.findall(r'[aeiou]+',w.lower())))
BOUNDS=[0,12,24,36,99]; PRE=2.0; WT={}
for n in LY:
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]; pj=-1
        for k,s in enumerate(ss):
            j=round(c*len(ns)/tot); j=max(j,pj+1); j=min(j,len(ns)-(len(ss)-k)); pj=j; ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']
json.dump({'LY':LY,'WT':WT,'inter':inter,'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
for n in LY: print(LY[n])
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(4)], round(mk['end']+2,2))
