# png_kk 후보 해시를 실제 PNG CRC 전체 검사로 검증 (64KB 넘는 파일이면 특수 XOR 영향 없음 = 깨끗)
import sys,struct,zlib,json
sys.path.insert(0,'scripts'); import extract, krcrypt
cands=json.load(open('png_kk.json'))
want={c[0]:c for c in cands}
out=[]
for arc in ['v1/data.xp3','v1/patch.xp3','v1/patch2.xp3']:
    f,ents,names=extract.open_arc(arc)
    for e in ents:
        h=e.get('adler')
        if h not in want or len(out)>=12: continue
        _,kh,kb,sz=want[h]
        raw=extract.rawdata(f,e)
        if len(raw)<70000: continue
        d=krcrypt.apply(raw,h,kh,kb)
        d=bytes(d)
        if d[:8]!=b'\x89PNG\r\n\x1a\n': continue
        p=8; ok=True
        while p<len(d):
            ln=struct.unpack('>I',d[p:p+4])[0]
            if p+12+ln>len(d) or zlib.crc32(d[p+4:p+8+ln])&0xffffffff!=struct.unpack('>I',d[p+8+ln:p+12+ln])[0]: ok=False;break
            if d[p+4:p+8]==b'IEND': p+=12+ln; break
            p+=12+ln
        if ok and p==len(d):
            out.append([names.get(h),h,kh,kb,len(d),krcrypt.boundary(h)]); print(out[-1],flush=True)
json.dump(out,open('donors_extra.json','w'),ensure_ascii=False)
