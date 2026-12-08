import struct, zlib, sys
def read_index(path):
    f=open(path,'rb'); h=f.read(11); assert h==b'XP3\r\n \n\x1a\x8bg\x01', h
    off=struct.unpack('<Q',f.read(8))[0]
    if off==0x17:
        ver,=struct.unpack('<I',f.read(4)); flag=f.read(1); f.read(8); off=struct.unpack('<Q',f.read(8))[0]
    f.seek(off); t=f.read(1)[0]
    if t&7==1:
        cs,us=struct.unpack('<QQ',f.read(16)); idx=zlib.decompress(f.read(cs))
    else:
        us,=struct.unpack('<Q',f.read(8)); idx=f.read(us)
    return idx
def parse(idx):
    p=0; ents=[]; extra=[]
    while p<len(idx):
        tag=idx[p:p+4]; sz,=struct.unpack('<Q',idx[p+4:p+12]); body=idx[p+12:p+12+sz]; p+=12+sz
        if tag!=b'File': extra.append((tag,body)); continue
        q=0; e={'segs':[]}
        while q<len(body):
            ct=body[q:q+4]; cs,=struct.unpack('<Q',body[q+4:q+12]); cb=body[q+12:q+12+cs]; q+=12+cs
            if ct==b'info':
                fl,osz,psz,nl=struct.unpack('<IQQH',cb[:22]); e['name']=cb[22:22+nl*2].decode('utf-16le'); e['flags']=fl; e['size']=osz; e['psize']=psz
            elif ct==b'segm':
                for k in range(0,len(cb),28):
                    fl,o,osz,psz=struct.unpack('<IQQQ',cb[k:k+28]); e['segs'].append((fl,o,osz,psz))
            elif ct==b'adlr': e['adler'],=struct.unpack('<I',cb[:4])
            else: e.setdefault('other',[]).append((ct,cb))
        ents.append(e)
    return ents, extra
if __name__=='__main__':
    idx=read_index(sys.argv[1]); ents,extra=parse(idx)
    print("entries",len(ents),"extra chunks",[(t,len(b)) for t,b in extra])
    for e in ents[:int(sys.argv[2]) if len(sys.argv)>2 else 40]:
        print(hex(e['flags']), e['size'], e['psize'], e.get('name'), [s[0] for s in e['segs']], [c for c,_ in e.get('other',[])])
