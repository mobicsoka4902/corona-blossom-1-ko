import sys,struct,zlib,json
sys.path.insert(0,'scripts'); import xp3
fn=sys.argv[1]; f=open(fn,'rb')
ents,extra=xp3.parse(xp3.read_index(fn))
names={struct.unpack('<I',b[:4])[0]: b[6:6+struct.unpack('<H',b[4:6])[0]*2].decode('utf-16le') for t,b in extra if t==b'hnfn'}
def getdata(e):
    out=b''
    for fl,o,osz,psz in e['segs']:
        f.seek(o); d=f.read(psz); out+= zlib.decompress(d) if fl&7 else d
    return out
res=[]
for e in ents:
    n=names.get(e.get('adler'),'')
    if not n.endswith('.png') or not e['flags']&0x80000000: continue
    raw=getdata(e)
    if len(raw)<100: continue
    kh=raw[0]^0x89
    if raw[1]^kh!=ord('P'): res.append((n,e['adler'],'badhead')); continue
    kb=raw[-1]^0x82
    def dec(L): return bytes(b^kh for b in raw[:L])+bytes(b^kb for b in raw[L:])
    # walk chunks with candidate: find first chunk whose CRC fails using kh everywhere
    full_h=bytes(b^kh for b in raw); full_b=bytes(b^kb for b in raw)
    # determine L: scan chunks; chunk i spans [s,e); find chunk where kh CRC fails
    p=8; L=None; ok=True
    while p+12<=len(raw):
        # length/type bytes: decide key by trying both
        for src in (full_h,full_b):
            ln=struct.unpack('>I',src[p:p+4])[0]
            if p+12+ln<=len(raw):
                body=src[p+4:p+8+ln]; crc=struct.unpack('>I',src[p+8+ln:p+12+ln])[0]
                if zlib.crc32(body)&0xffffffff==crc: break
        else:
            # boundary inside this chunk: brute L in [p, p+12+ln_guess]
            found=None
            lnh=struct.unpack('>I',full_h[p:p+4])[0]
            for ln in {lnh, struct.unpack('>I',full_b[p:p+4])[0]}:
                if p+12+ln>len(raw): continue
                for Lc in range(p, p+12+ln+1):
                    d=dec(Lc)
                    ln2=struct.unpack('>I',d[p:p+4])[0]
                    if ln2!=ln: continue
                    if zlib.crc32(d[p+4:p+8+ln])&0xffffffff==struct.unpack('>I',d[p+8+ln:p+12+ln])[0]:
                        found=Lc; break
                if found is not None: break
            if found is None: ok=False; break
            L=found; ln=struct.unpack('>I',dec(L)[p:p+4])[0]
        if L is None and src is full_b and kh!=kb:
            L=('before',p)
        p+=12+ln
    res.append((n,e['adler'],kh,kb,L if not isinstance(L,tuple) else str(L),ok,len(raw)))
json.dump(res,open(sys.argv[2],'w'))
print(len(res))
