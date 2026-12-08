import struct,zlib,hashlib
def md5name(path): return hashlib.md5(path.lower().encode('utf-16le')).hexdigest()
def write(out, files):
    """files: list of dict(name=real path, data=encrypted bytes (uncompressed), hash=int, compress=bool)"""
    f=open(out,'wb')
    f.write(b'XP3\r\n \n\x1a\x8bg\x01'+struct.pack('<Q',0x17)+struct.pack('<I',1)+b'\x80'+struct.pack('<QQ',0,0))
    hn=b''; fl=b''
    for e in files:
        d=e['data']; comp=e.get('compress',True)
        stored=zlib.compress(d,9) if comp else d
        off=f.tell(); f.write(stored)
        nm=md5name(e['name']).encode('utf-16le'); nlen=len(nm)//2
        hn+=b'hnfn'+struct.pack('<Q',4+2+len(e['name'].encode('utf-16le')))+struct.pack('<IH',e['hash'],len(e['name']))+e['name'].encode('utf-16le')
        adlr=b'adlr'+struct.pack('<Q',4)+struct.pack('<I',e['hash'])
        segm=b'segm'+struct.pack('<Q',28)+struct.pack('<IQQQ',1 if comp else 0,off,len(d),len(stored))
        info_body=struct.pack('<IQQH',0x80000000,len(d),len(stored),nlen)+nm
        info=b'info'+struct.pack('<Q',len(info_body))+info_body
        body=adlr+segm+info
        fl+=b'File'+struct.pack('<Q',len(body))+body
    idx=hn+fl
    ioff=f.tell(); c=zlib.compress(idx,9)
    f.write(b'\x01'+struct.pack('<QQ',len(c),len(idx))+c)
    f.seek(0x20); f.write(struct.pack('<Q',ioff)); f.close()
