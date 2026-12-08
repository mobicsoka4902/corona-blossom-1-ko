import struct, json, sys
class PSB:
    def __init__(self, data):
        self.d=data
        assert data[:4]==b'PSB\x00'
        self.ver,self.enc=struct.unpack_from('<HH',data,4)
        (self.o_hdr,self.o_names,self.o_strs,self.o_strdata,self.o_chunkoff,self.o_chunklen,self.o_chunkdata,self.o_entries)=struct.unpack_from('<8I',data,8)
        p=self.o_names
        self.charset,p=self.arr(p); self.tree,p=self.arr(p); self.nidx,p=self.arr(p)
        self.names=[]
        for i in self.nidx:
            try: self.names.append(self.decode_name(i))
            except Exception: self.names.append('?')
        self.stroffs,_=self.arr(self.o_strs)
        self.strings=[]
        for o in self.stroffs:
            s=self.o_strdata+o; e=data.index(b'\0',s); self.strings.append(data[s:e].decode('utf-8'))
        self.chunkoffs,_=self.arr(self.o_chunkoff); self.chunklens,_=self.arr(self.o_chunklen)
    def arr(self,p):
        n=self.d[p]-0x0C; cnt=int.from_bytes(self.d[p+1:p+1+n],'little'); p+=1+n
        w=self.d[p]-0x0C; p+=1
        if not (1<=n<=8 and 1<=w<=8) or p+cnt*w>len(self.d): raise ValueError('bad array')
        vals=[int.from_bytes(self.d[p+i*w:p+(i+1)*w],'little') for i in range(cnt)]
        return vals, p+cnt*w
    def decode_name(self,i):
        out=[]; idx=i
        k=0
        while idx!=0:
            k+=1
            if k>200: raise ValueError('loop')
            code=self.tree[idx]; dd=self.charset[code]; out.append(idx-dd); idx=code
        return bytes(reversed(out)).rstrip(b'\0').decode('utf-8')
    def val(self,p):
        t=self.d[p]
        if t==1: return None
        if t==2: return False
        if t==3: return True
        if t==4: return 0
        if 5<=t<=0xC: n=t-4; return int.from_bytes(self.d[p+1:p+1+n],'little',signed=True)
        if 0xD<=t<=0x14:
            p2=p; vals,_=self.arr(p); return {'_array':vals}
        if 0x15<=t<=0x18:
            n=t-0x14; i=int.from_bytes(self.d[p+1:p+1+n],'little'); return {'_s':i}
        if 0x19<=t<=0x1C:
            n=t-0x18; i=int.from_bytes(self.d[p+1:p+1+n],'little'); return {'_res':i}
        if t==0x1D: return 0.0
        if t==0x1E: return struct.unpack_from('<f',self.d,p+1)[0]
        if t==0x1F: return struct.unpack_from('<d',self.d,p+1)[0]
        if t==0x20:
            offs,base=self.arr(p+1); return [self.val(base+o) for o in offs]
        if t==0x21:
            nm,q=self.arr(p+1); offs,base=self.arr(q)
            return {self.names[n]:self.val(base+o) for n,o in zip(nm,offs)}
        raise ValueError(f'type {t:#x} at {p:#x}')
    def root(self): return self.val(self.o_entries)
def resolve(v,psb):
    if isinstance(v,dict):
        if set(v)=={'_s'}: return psb.strings[v['_s']]
        return {k:resolve(x,psb) for k,x in v.items()}
    if isinstance(v,list): return [resolve(x,psb) for x in v]
    return v
if __name__=='__main__':
    psb=PSB(open(sys.argv[1],'rb').read())
    print('ver',psb.ver,'enc',psb.enc,'names',len(psb.names),'strings',len(psb.strings),'chunks',len(psb.chunkoffs))
    r=resolve(psb.root(),psb)
    json.dump(r,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(list(r.keys()) if isinstance(r,dict) else type(r))

class LenientPSB(PSB):
    BAD=object()
    def val(self,p,depth=0):
        try:
            return PSB.val(self,p)
        except Exception:
            self.errors.append(p); return LenientPSB.BAD
    # override container parsing to be lenient per child
    def lval(self,p,depth=0):
        if depth>60: return LenientPSB.BAD
        try:
            t=self.d[p]
            if t==0x20:
                offs,base=self.arr(p+1); return [self.lval(base+o,depth+1) for o in offs]
            if t==0x21:
                nm,q=self.arr(p+1); offs,base=self.arr(q)
                return {self.names[n] if n<len(self.names) else f'?{n}':self.lval(base+o,depth+1) for n,o in zip(nm,offs)}
            if 0x15<=t<=0x18:
                n=t-0x14; i=int.from_bytes(self.d[p+1:p+1+n],'little')
                if i>=len(self.strings): raise IndexError
                return {'_s':i,'_p':p,'_w':n}
            v=PSB.val(self,p)
            return v
        except Exception:
            self.errors.append(p); return LenientPSB.BAD
def lenient_root(data):
    x=LenientPSB(data); x.errors=[]
    return x, x.lval(x.o_entries)
