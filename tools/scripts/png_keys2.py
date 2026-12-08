import sys,struct,zlib,json
sys.path.insert(0,'scripts'); import xp3
fn=sys.argv[1]; f=open(fn,'rb'); maxn=int(sys.argv[3])
ents,extra=xp3.parse(xp3.read_index(fn))
names={struct.unpack('<I',b[:4])[0]: b[6:6+struct.unpack('<H',b[4:6])[0]*2].decode('utf-16le') for t,b in extra if t==b'hnfn'}
def getdata(e):
    out=b''
    for fl,o,osz,psz in e['segs']:
        f.seek(o); d=f.read(psz); out+= zlib.decompress(d) if fl&7 else d
    return out
res=[]
cands=[e for e in ents if names.get(e.get('adler'),'').endswith('.png') and e['flags']&0x80000000 and 3000<e['size']<150000]
for e in cands[:maxn]:
    n=names[e['adler']]; raw=getdata(e)
    kh=raw[0]^0x89; kb=raw[-1]^0x82
    H=bytes(b^kh for b in raw); B=bytes(b^kb for b in raw)
    p=8; L=None; ok=True
    while p+12<=len(raw):
        done=False
        for src,tag in ((H,'h'),(B,'b')):
            ln=struct.unpack('>I',src[p:p+4])[0]
            if p+12+ln<=len(raw) and zlib.crc32(src[p+4:p+8+ln])&0xffffffff==struct.unpack('>I',src[p+8+ln:p+12+ln])[0]:
                done=True
                if tag=='b' and L is None: L=('<=',p)
                break
        if not done:
            found=None
            for ln in {struct.unpack('>I',H[p:p+4])[0]}:
                if p+12+ln>len(raw): continue
                end=p+12+ln
                for Lc in range(p+4, end):
                    chunk=H[p+4:Lc]+B[Lc:p+8+ln]; crcb=(H[p+8+ln:end] if Lc>=p+8+ln else B[p+8+ln:end])
                    if Lc>p+8+ln: crcb=H[p+8+ln:Lc]+B[Lc:end]
                    if zlib.crc32(chunk)&0xffffffff==struct.unpack('>I',crcb)[0]: found=Lc; break
            if found is None: ok=False; break
            L=found
        p+=12+ln
    res.append((n,e['adler'],kh,kb,L if not isinstance(L,tuple) else list(L),ok,len(raw)))
    print(res[-1], flush=True)
json.dump(res,open(sys.argv[2],'w'))
