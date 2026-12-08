# adler 검사 무시하고 PNG 픽셀 복원 (특수 XOR로 몇 바이트 틀린 그림 보기용)
import struct,zlib,numpy as np
from PIL import Image
def load(fn):
    d=open(fn,'rb').read(); p=8; idat=b''; ihdr=None
    while p+8<=len(d):
        ln=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]
        if t==b'IHDR': ihdr=d[p+8:p+8+ln]
        if t==b'IDAT': idat+=d[p+8:p+8+ln]
        if t==b'IEND': break
        p+=12+ln
    w,h,bd,ct=struct.unpack('>IIBB',ihdr[:10])
    o=zlib.decompressobj(-15); raw=o.decompress(idat[2:])
    ch={2:3,6:4}[ct]; stride=w*ch
    need=(stride+1)*h
    raw=raw[:need].ljust(need,b'\0')
    out=np.zeros((h,stride),np.uint8); prev=np.zeros(stride,np.int32)
    for y in range(h):
        ft=raw[y*(stride+1)]; line=np.frombuffer(raw[y*(stride+1)+1:(y+1)*(stride+1)],np.uint8).astype(np.int32)
        cur=np.zeros(stride,np.int32)
        if ft==0: cur=line
        elif ft==2: cur=(line+prev)&255
        elif ft in (1,3,4):
            for x in range(stride):
                a=cur[x-ch] if x>=ch else 0; b=prev[x]; c=prev[x-ch] if x>=ch else 0
                if ft==1: pr=a
                elif ft==3: pr=(a+b)//2
                else:
                    pa=abs(b-c); pb=abs(a-c); pc=abs(a+b-2*c)
                    pr=a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
                cur[x]=(line[x]+pr)&255
        out[y]=cur; prev=cur
    return Image.fromarray(out.reshape(h,w,ch),'RGB' if ch==3 else 'RGBA')
