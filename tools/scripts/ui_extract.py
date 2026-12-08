# patch.xp3의 UI 그림(pimg/png) 꺼내기: 키 추정 후 복호화해서 ui_src/에 저장, keys.json 기록
import sys,os,json,struct
sys.path.insert(0,os.path.dirname(__file__)); import extract,krcrypt
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
targets=sys.argv[1:]
f,ents,names=extract.open_arc('v1/patch.xp3')
keys=json.load(open('ui_src/keys.json')) if os.path.exists('ui_src/keys.json') else {}
for e in ents:
    n=names.get(e['adler'])
    if n not in targets: continue
    raw=extract.rawdata(f,e); h=e['adler']; L=krcrypt.boundary(h)
    if n.endswith('.png'):
        kh=raw[0]^0x89; kb=raw[-1]^0x82
    else:
        kh=raw[0]^ord('P')
        hdr=bytes(b^kh for b in raw[:0x28])
        o_cd=struct.unpack_from('<I',hdr,0x20)[0]
        kb=None
        for c in range(256):
            if o_cd< L: break
            b=bytes(x^c for x in raw[o_cd:o_cd+4])
            if b in (b'\x89PNG',b'TLG5',b'TLG6',b'TLG0'): kb=c;break
        if kb is None: kb=kh
    d=bytes(krcrypt.apply(raw,h,kh,kb))
    open('ui_src/'+n,'wb').write(d)
    keys[n]=dict(h=h,kh=kh,kb=kb,L=L,size=len(raw))
    print(n,hex(h),kh,kb,d[:4])
json.dump(keys,open('ui_src/keys.json','w'),ensure_ascii=False,indent=1)
