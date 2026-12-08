import sys,os,collections,zlib,struct
sys.path.insert(0,os.path.dirname(__file__)); import krcrypt
def decrypt_text(raw,h):
    """returns (text, info) or (None,reason). Handles FE FE mode FF FE scrambled, FF FE utf16, EF BB BF utf8"""
    L=krcrypt.boundary(h)
    kh=raw[0]^0xfe
    hdr=bytes(b^kh for b in raw[:5])
    if hdr[:2]==b'\xfe\xfe' and hdr[3:5]==b'\xff\xfe':
        mode=hdr[2]
        tail=raw[L:]
        if len(raw)>L:
            odd=[tail[i] for i in range(len(tail)) if (L+i)%2==1]
            kb=collections.Counter(odd).most_common(1)[0][0] if mode!=2 else None
        else: kb=kh
        if mode==2:
            # compressed: try kb candidates making zlib work
            for kb in range(256):
                d=krcrypt.apply(raw,h,kh,kb)
                try:
                    comp,unc=struct.unpack_from('<QQ',d,5); t=zlib.decompress(d[21:21+comp]); return t.decode('utf-16-le'),('m2',kh,kb)
                except Exception: pass
            return None,'m2fail'
        def dec_with(kb):
            d=krcrypt.apply(raw,h,kh,kb)[5:]
            chars=struct.unpack('<%dH'%(len(d)//2), d[:len(d)//2*2])
            out=[]
            for c in chars:
                if mode==1: c=((c&0xaaaa)>>1)|((c&0x5555)<<1)
                elif mode==0:
                    if c>=0x20: c=c^(((c&0xfe)<<8)^1)
                out.append(c)
            return out
        def score(out):
            seg=out[(L-5)//2+2:(L-5)//2+4000]
            return sum(1 for c in seg if 32<=c<127 or c in (9,10,13) or 0x3000<=c<=0x30ff or 0x4e00<=c<=0x9fff or 0xff00<=c<=0xffef)
        if len(raw)>L:
            best=max(range(256),key=lambda k: score(dec_with(k)) if True else 0)
            kb=best
        out=dec_with(kb)
        return ''.join(map(chr,out)),('m%d'%mode,kh,kb)
    kh=raw[0]^0xff
    if raw[1]^kh==0xfe:
        tail=raw[L:]; odd=[tail[i] for i in range(len(tail)) if (L+i)%2==1]
        kb=collections.Counter(odd).most_common(1)[0][0] if odd else kh
        return krcrypt.apply(raw,h,kh,kb)[2:].decode('utf-16-le','replace'),('u16',kh,kb)
    kh=raw[0]^0xef
    if raw[1]^kh==0xbb and raw[2]^kh==0xbf:
        tail=raw[L:]
        kb=max(range(256),key=lambda k: sum(1 for b in tail[:20000] if 32<=(b^k)<127 or (b^k) in (9,10,13))) if tail else kh
        return krcrypt.apply(raw,h,kh,kb)[3:].decode('utf-8','replace'),('u8',kh,kb)
    return None,'unknown'
