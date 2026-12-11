import json,re
LY={1:["Na sian ginjang do au ro,","barita na imbaru do.","Huhut na uli situtu,","huboan tu sude hamu."],
2:["Naung tubu do saborngin on,","Anak ni na marbaju on.","Anak na uli situtu,","na gabe las ni rohamu."],
3:["I ma Tuhanmu Kristus i,","na ro mangontok jea i.","Silehon tua di hamu,","huhut sisesa dosamu."],
4:["Diboan hangoluan i","silua ni AmaNa i.","Ai naeng tu harajaon nii","pasuangonNa jolma i."],
5:["On ma partinandaan nii","di bara dapotonmu i.","Peak di panggagatan do,","huhut na binalutan do."],
6:["Boti didok barita i,","tinongos tu parmahan i.","Tu nasa hajolmaon pe","ditongos Debata dope."],
7:["On pe rohangku tanda ma,","luhutna i patangkas ma.","Ai ise Posoposo i?","Jesus alealem do i."],
8:["Tuani ma Ho Jesus ro,","dangolhu dieahi Ho.","Ndang marsineang rohami","di au parhamagoan i."]}
SN={int(k):v for k,v in json.load(open('../ng_snotes.json')).items()}
mk=json.load(open('../ng_meta.json'))
def syl(w): return max(1,len(re.findall(r'[aeiou]+',w.lower())))
BOUNDS=[0,8,16,24,99]; PRE=2.0; WT={}
for n in range(1,9):
    WT[n]=[]
    for i,l in enumerate(LY[n]):
        ns=[t for o,t in SN[n] if BOUNDS[i]-1e-6<=o<BOUNDS[i+1]-1e-6]
        ws=l.split(' '); ss=[syl(w) for w in ws]; tot=sum(ss); c=0; ts=[]
        for s in ss:
            j=min(len(ns)-1,round(c*len(ns)/tot)); ts.append(round(ns[j]+PRE,3)); c+=s
        WT[n].append(ts)
    assert all(len(set(x))==len(x) for x in WT[n]),(n,WT[n])
inter=[t+PRE for nm,t in mk['marks'] if nm[0]=='i' and nm!='intro']
json.dump({'LY':LY,'WT':WT,'inter':inter,'fin':mk['fin'][0]+PRE,'music':PRE},open('times.json','w'),ensure_ascii=False)
print([len([t for o,t in SN[1] if BOUNDS[i]<=o<BOUNDS[i+1]]) for i in range(4)], WT[1][0], inter[:2], mk['end'])
