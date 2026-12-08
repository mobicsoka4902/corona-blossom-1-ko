import sys,json,re,os
R=json.load(open('v1_rows.json'))
CODE=re.compile(r'%D\$vl\d+;')
tot=done=0
for n,rows in sorted(R.items()):
    b=n.replace('.ks.scn','')
    p=f'tr/ko/{b}.tsv'; tot+=len(rows)
    if not os.path.exists(p): continue
    ko={}
    for ln in open(p,encoding='utf-8'):
        ln=ln.rstrip('\n')
        if not ln: continue
        i,t=ln.split('\t',1); ko[int(i)]=t
    miss=[i for i in range(len(rows)) if i not in ko or not ko[i].strip()]
    codes=[i for i in ko if i<len(rows) and len(CODE.findall(ko[i]))!=len(CODE.findall(rows[i].get('jp') or ''))]
    kana=[i for i,t in ko.items() if re.search(r'[\u3041-\u3096\u30a1-\u30fa]',t.replace('源ノ角ゴシックB',''))]
    done+=len(rows)-len(miss)
    print(b, len(rows), 'missing',miss[:10], 'codecount',codes[:10], 'kana',kana[:10])
print('progress',done,'/',tot)
