import sys,json,os
from PIL import Image,ImageDraw,ImageFont
fnt=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothic.ttf',12)
def sheet(dirn,out,filt=None,cell=(260,110),cols=5):
    info=json.load(open(f'{dirn}/layers.json'))
    Ls=[l for l in info['layers'] if 'png' in l and (filt is None or filt(l))]
    rows=(len(Ls)+cols-1)//cols
    S=Image.new('RGB',(cols*cell[0],rows*cell[1]),(60,60,60)); dr=ImageDraw.Draw(S)
    for i,l in enumerate(Ls):
        im=Image.open(f"{dirn}/{l['png']}").convert('RGBA'); im.thumbnail((cell[0]-6,cell[1]-20))
        bg=Image.new('RGBA',im.size,(120,120,140,255)); bg.alpha_composite(im)
        x=(i%cols)*cell[0]; y=(i//cols)*cell[1]
        S.paste(bg.convert('RGB'),(x+3,y+16))
        dr.text((x+3,y+2),f"{l['layer_id']} {l.get('name','')[:28]}",font=fnt,fill=(255,255,0))
    S.save(out); return len(Ls)
if __name__=='__main__':
    print(sheet(sys.argv[1],sys.argv[2]))
