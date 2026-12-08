# pimg 레이어를 모두 PNG로 꺼내고 레이어 정보를 json으로 저장
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__)); import psb as P, tlg5
from PIL import Image
def res(x,v):
    if isinstance(v,dict) and '_s' in v: return x.strings[v['_s']]
    if isinstance(v,dict): return {k:res(x,w) for k,w in v.items()}
    if isinstance(v,list): return [res(x,w) for w in v]
    return v
def dump(fn,outdir):
    d=open(fn,'rb').read(); x,r=P.lenient_root(d); rr=res(x,r)
    os.makedirs(outdir,exist_ok=True)
    info=[]
    for l in rr['layers']:
        lid=l.get('layer_id'); key=f'{lid}.tlg'
        e=dict(l)
        if key in rr and isinstance(rr[key],dict) and '_res' in rr[key]:
            ri=rr[key]['_res']; e['res']=ri
            s=x.o_chunkdata+x.chunkoffs[ri]; blob=d[s:s+x.chunklens[ri]]
            try:
                img=tlg5.decode(blob); Image.fromarray(img,'RGBA').save(f'{outdir}/{lid}.png'); e['png']=f'{lid}.png'
            except Exception as ex: e['err']=str(ex)
        info.append(e)
    json.dump(dict(width=rr.get('width'),height=rr.get('height'),layers=info),open(f'{outdir}/layers.json','w'),ensure_ascii=False,indent=0)
    return rr
if __name__=='__main__':
    for fn in sys.argv[1:]:
        dump('ui_src/'+fn,'ui_dump/'+fn.replace('.pimg',''))
        print(fn,'ok')
