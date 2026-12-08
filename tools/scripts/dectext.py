import sys,os,collections
sys.path.insert(0,os.path.dirname(__file__)); import extract as X, krcrypt
def guess(raw,h):
    L=krcrypt.boundary(h)
    for bom in (b'\xff\xfe',b'\xef\xbb\xbf'):
        kh=raw[0]^bom[0]
        if bytes(b^kh for b in raw[1:len(bom)])==bom[1:]: break
    else:
        bom=None; kh=None
        # plain ascii/utf8 guess by best printable
        best=max(range(256),key=lambda k: sum(1 for b in raw[:min(L,len(raw))] if 32<=(b^k)<127 or (b^k) in (9,10,13)))
        kh=best
    if len(raw)<=L: return kh,kh,bom
    tail=raw[L:]
    if bom==b'\xff\xfe':
        c=collections.Counter(tail[1::2] if (L%2==0) else tail[0::2]).most_common(1)[0][0]; kb=c
    else:
        kb=max(range(256),key=lambda k: sum(1 for b in tail[:20000] if 32<=(b^k)<127 or (b^k) in (9,10,13) or (b^k)>=0x80))
    return kh,kb,bom
