import pefile, struct, sys
from Crypto.Cipher import AES
path=sys.argv[1]; out=sys.argv[2]
pe=pefile.PE(path); raw=bytearray(open(path,'rb').read())
ep=pe.OPTIONAL_HEADER.AddressOfEntryPoint; epoff=pe.get_offset_from_rva(ep)
for hsize in (0xF0, 0xD0, 0xB0):
    h=bytearray(raw[epoff-hsize:epoff])
    key=struct.unpack_from('<I',h,0)[0]
    for x in range(4,hsize,4):
        v=struct.unpack_from('<I',h,x)[0]; struct.pack_into('<I',h,x,v^key); key=v
    sig=struct.unpack_from('<I',h,4)[0]
    print('hsize',hex(hsize),'sig',hex(sig))
    if sig==0xC0DEC0DF: break

OEP=struct.unpack_from('<Q',h,0x20)[0]
aeskey=bytes(h[0x58:0x78]); iv=bytes(h[0x78:0x88]); stolen=bytes(h[0x88:0x98])
print('OEP',hex(OEP),'appid',struct.unpack_from('<I',h,0x38)[0])
text=[s for s in pe.sections if s.Name.startswith(b'.text')][0]
code=stolen+bytes(raw[text.PointerToRawData:text.PointerToRawData+text.SizeOfRawData])
realiv=AES.new(aeskey,AES.MODE_ECB).decrypt(iv)
n=len(code)//16*16
dec=AES.new(aeskey,AES.MODE_CBC,realiv).decrypt(code[:n])+code[n:]
raw[text.PointerToRawData:text.PointerToRawData+text.SizeOfRawData]=dec[:text.SizeOfRawData]
pe2=pefile.PE(data=bytes(raw)); pe2.OPTIONAL_HEADER.AddressOfEntryPoint=OEP
open(out,'wb').write(pe2.write())
import math,collections
c=collections.Counter(dec[:text.SizeOfRawData]); N=text.SizeOfRawData
print('text entropy after', round(-sum(v/N*math.log2(v/N) for v in c.values()),3))
