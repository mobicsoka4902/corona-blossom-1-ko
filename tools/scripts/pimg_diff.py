import json,sys,numpy as np
from PIL import Image
def load(d): return json.load(open(f'ui_dump/{d}/layers.json'))['layers']
def diff(cn,en):
    A=load(cn); B=load(en)
    print(cn,len(A),en,len(B))
    # match by name+left+top+w+h first, fallback name order
    used=set(); out=[]
    keyB={}
    for i,l in enumerate(B): keyB.setdefault((l.get('name'),l.get('left'),l.get('top')),[]).append(i)
    for l in A:
        if 'png' not in l: continue
        k=(l.get('name'),l.get('left'),l.get('top'))
        cand=[i for i in keyB.get(k,[]) if i not in used]
        status='nomatch'
        if cand:
            j=cand[0]; used.add(j); m=B[j]
            if 'png' in m:
                a=np.array(Image.open(f"ui_dump/{cn}/{l['png']}").convert('RGBA')).astype(int)
                b=np.array(Image.open(f"ui_dump/{en}/{m['png']}").convert('RGBA')).astype(int)
                if a.shape!=b.shape: status='size'
                else:
                    dd=np.abs(a-b).max(-1); frac=(dd>40).mean()
                    status='same' if frac<0.002 else 'diff'
        out.append((l['layer_id'],l.get('name'),status))
    return out
if __name__=='__main__':
    r=diff(sys.argv[1],sys.argv[2])
    import collections; print(collections.Counter(s for _,_,s in r))
    json.dump(r,open(f'ui_dump/{sys.argv[1]}/diff.json','w'),ensure_ascii=False)
