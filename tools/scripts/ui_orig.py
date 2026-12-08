import sys,json
sys.path.insert(0,'scripts'); import extract, kstext, krcrypt
targets=['syslangtext_cn.ini','help_conf_cn.txt','help_file_cn.txt','help_voice_cn.txt','embfontlist.tjs','config_cn.func','Config.tjs']
found={}
for arc in ['v1/data.xp3','v1/patch.xp3','v1/patch2.xp3']:
    f,ents,names=extract.open_arc(arc)
    for e in ents:
        n=names.get(e.get('adler'),'')
        b=n.split('/')[-1]
        if b in targets:
            raw=extract.rawdata(f,e)
            t,info=kstext.decrypt_text(raw,e['adler'])
            bad=sum(1 for c in (t or '') if c=='�' or (0xd800<=ord(c)<0xe000) or (ord(c)<32 and c not in '\t\r\n'))
            found[b]=dict(arc=arc,path=n,h=e['adler'],size=len(raw),info=info,L=krcrypt.boundary(e['adler']),bad=bad,psize=e['psize'])
for k,v in found.items(): print(k,v)
json.dump(found,open('ui_orig.json','w'),ensure_ascii=False,indent=1)
