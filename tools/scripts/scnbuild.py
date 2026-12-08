import sys,os,re,struct,zlib
sys.path.insert(0,os.path.dirname(__file__)); import psb as P, scnrefs, krcrypt
CODE=re.compile(r'%D\$vl\d+;')
def psbarr(vals):
    cnt=len(vals); n=max(1,(cnt.bit_length()+7)//8)
    mx=max(vals) if vals else 0; w=max(1,(mx.bit_length()+7)//8)
    return bytes([0x0c+n])+cnt.to_bytes(n,'little')+bytes([0x0c+w])+b''.join(v.to_bytes(w,'little') for v in vals)
def build(plain, raw, h, kh, kb, lines_ko, names_ko, log):
    """plain: decrypted original (may contain special-corrupted bytes <64KB, never touched except refs/header)
       raw: original ciphertext. lines_ko: dict (scene,ti)->ko text. names_ko: dict jp/cn display name->ko"""
    x,r,refs=scnrefs.collect(plain)
    strings=list(x.strings)
    newstr=[]  # appended
    repoint=[]  # (pos,width,newidx)
    def is_cn_only(i): return all(isinstance(a,str) and a.startswith('CN') for a in refs.get(i,()))
    assigned={}
    def put(ref, text):
        i=ref['_s']
        if is_cn_only(i) and (i not in assigned or assigned[i]==text):
            assigned[i]=text; strings[i]=text
        else:
            if is_cn_only(i): log.append(('split',i,assigned[i],text))
            ni=len(x.strings)+len(newstr)
            key=('new',text)
            # reuse appended identical
            for k,(t2) in enumerate(newstr):
                if t2==text: ni=len(x.strings)+k; break
            else: newstr.append(text)
            if ni>=1<<(8*ref['_w']): raise ValueError(f'index {ni} does not fit width {ref["_w"]} at {ref["_p"]:#x}')
            repoint.append((ref['_p'],ref['_w'],ni))
    for si,sc in enumerate(r['scenes']):
        for ti,t in enumerate(sc.get('texts') or []):
            if (si,ti) not in lines_ko: continue
            ko=lines_ko[(si,ti)]; cn=t[2][2]
            if not isinstance(cn,list): log.append(('nocn',si,ti)); continue
            if isinstance(cn[0],dict):
                nm=x.strings[cn[0]['_s']]; jpn=t[2][0][0]; jpn=x.strings[jpn['_s']] if isinstance(jpn,dict) else None
                k=names_ko.get(jpn) or names_ko.get(nm)
                if k: put(cn[0],k)
                elif nm not in ('？？？',): log.append(('noname',nm,jpn))
            put(cn[1],ko)
            for e in cn[2:]:
                if isinstance(e,dict): put(e,CODE.sub('',ko))
    allstr=strings+newstr
    data=b''; offs=[]
    for s in allstr:
        offs.append(len(data)); data+=s.encode('utf-8')+b'\0'
    o=list(struct.unpack_from('<8I',plain,8))
    o_strs=o[2]
    strsec=psbarr(offs)
    chunk_tail=plain[o[4]:]  # chunk offsets, lengths, data (copy)
    new_strdata=o_strs+len(strsec)
    body=strsec+data
    new_chunkoff=o_strs+len(body)
    delta=new_chunkoff-o[4]
    o[3]=new_strdata; o[4]+=delta; o[5]+=delta; o[6]+=delta
    newplain=bytearray(plain[:o_strs])+body+chunk_tail
    struct.pack_into('<8I',newplain,8,*o)
    struct.pack_into('<I',newplain,0x28,zlib.adler32(bytes(newplain[8:0x28])))
    for p,w,ni in repoint: newplain[p+1:p+1+w]=ni.to_bytes(w,'little')
    # encrypt: copy original ciphertext for unchanged bytes before o_strs
    L=krcrypt.boundary(h)
    enc=bytearray(len(newplain))
    for i in range(o_strs):
        if newplain[i]==plain[i]: enc[i]=raw[i]
        else: enc[i]=newplain[i]^(kh if i<L else kb)
    tail=bytes(newplain[o_strs:])
    import numpy as np
    enc[o_strs:]=(np.frombuffer(tail,dtype=np.uint8)^kb).tobytes()
    changed_head=[i for i in range(o_strs) if newplain[i]!=plain[i]]
    log.append(('changed_before_strings',len(changed_head),[hex(c) for c in changed_head[:40]]))
    return bytes(newplain), bytes(enc)
