# extract & decrypt (key3-only model) selected files from xp3; later archives override
import sys,struct,zlib,os,json
sys.path.insert(0,os.path.dirname(__file__)); import xp3, krcrypt
MAGIC={'.png':(b'\x89PNG',None),'.scn':(b'PSB\x00',None)}
def open_arc(fn):
    f=open(fn,'rb'); ents,extra=xp3.parse(xp3.read_index(fn))
    names={struct.unpack('<I',b[:4])[0]: b[6:6+struct.unpack('<H',b[4:6])[0]*2].decode('utf-16le') for t,b in extra if t==b'hnfn'}
    return f,ents,names
def rawdata(f,e):
    out=b''
    for fl,o,osz,psz in e['segs']:
        f.seek(o); d=f.read(psz); out+= zlib.decompress(d) if fl&7 else d
    return out
