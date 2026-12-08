import json,sys,subprocess,os,numpy as np
from PIL import Image
def ocr(path):
    im=Image.open(path).convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
    g=bg.convert('L'); a=np.array(g)
    # make text dark on light: if mean dark, invert
    big=g.resize((g.width*3,g.height*3),Image.LANCZOS)
    big.save('/tmp/ocr.png')
    r=subprocess.run(['tesseract','/tmp/ocr.png','-','-l','chi_sim','--psm','7'],capture_output=True,text=True)
    t=r.stdout.strip().replace(' ','')
    if not t or len(t)<1:
        inv=Image.fromarray(255-np.array(big)); inv.save('/tmp/ocr.png')
        r=subprocess.run(['tesseract','/tmp/ocr.png','-','-l','chi_sim','--psm','7'],capture_output=True,text=True)
        t=r.stdout.strip().replace(' ','')
    return t
if __name__=='__main__':
    d=sys.argv[1]; ids=json.loads(sys.argv[2]) if len(sys.argv)>2 else [i for i,n,s in json.load(open(f'ui_dump/{d}/diff.json')) if s!='same']
    info={l['layer_id']:l for l in json.load(open(f'ui_dump/{d}/layers.json'))['layers'] if 'png' in l}
    out={}
    for i in ids:
        l=info[i]; out[i]=dict(name=l.get('name'),w=l['width'],h=l['height'],ocr=ocr(f"ui_dump/{d}/{l['png']}"))
        print(i,l.get('name'),l['width'],l['height'],out[i]['ocr'],flush=True)
    json.dump(out,open(f'ui_dump/{d}/ocr.json','w'),ensure_ascii=False,indent=0)
