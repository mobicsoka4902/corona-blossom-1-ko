import sys,json
from PIL import Image,ImageDraw,ImageFont
fnt=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothic.ttf',13)
def sheet(d,ids,out,cell=(330,80),cols=4):
    info={l['layer_id']:l for l in json.load(open(f'ui_dump/{d}/layers.json'))['layers'] if 'png' in l}
    rows=(len(ids)+cols-1)//cols
    S=Image.new('RGB',(cols*cell[0],rows*cell[1]),(50,50,50)); dr=ImageDraw.Draw(S)
    for i,lid in enumerate(ids):
        l=info[lid]; im=Image.open(f"ui_dump/{d}/{l['png']}").convert('RGBA'); im.thumbnail((cell[0]-6,cell[1]-18))
        bg=Image.new('RGBA',im.size,(110,110,130,255)); bg.alpha_composite(im)
        x=(i%cols)*cell[0]; y=(i//cols)*cell[1]; S.paste(bg.convert('RGB'),(x+3,y+16))
        dr.text((x+3,y+1),f"{lid} {l.get('name','')[:30]} {l['width']}x{l['height']}",font=fnt,fill=(255,255,0))
    S.save(out)
if __name__=='__main__':
    d=sys.argv[1]; diff=json.load(open(f'ui_dump/{d}/diff.json'))
    ids=[i for i,n,s in diff if s!='same']
    per=int(sys.argv[2]) if len(sys.argv)>2 else 48
    for k in range(0,len(ids),per):
        sheet(d,ids[k:k+per],f'/tmp/d_{d}_{k//per}.png'); print(f'/tmp/d_{d}_{k//per}.png')
