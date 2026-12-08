# 시작 경고 화면(warning2_cn) 한국어판: 깨끗한 배경(BG01작업장_낮_l 축소 + 흰 막 0.658) 위에 글자를 새로 씀
from PIL import Image, ImageDraw, ImageFont
import numpy as np
FONT='/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf'
LINES=[(93,'본 게임은 18세 이상만 플레이할 수 있습니다.'),
       (139,'본 게임의 내용은 모두 허구입니다.'),
       (185,'작중 내용과 실존하는 인물·단체 등의 유사점은'),
       (231,'모두 우연의 일치입니다.'),
       (321,'작중에 등장하는 모든 캐릭터는 18세 이상입니다.'),
       (367,'본 게임에는 성적인 장면이 포함될 수 있습니다. 작중에 묘사된'),
       (413,'범죄가 될 수 있는 행위를 따라 하거나 재현·모방하지 마십시오.'),
       (504,'본 작품의 내용은 일본 저작권법의 보호를 받습니다.'),
       (550,'본 작품에 대해 사전 동의 없이 다음과 같은 행위 또는 이와 유사한'),
       (597,'행위를 하면 법적 책임을 질 수 있습니다:'),
       (643,'복제, 재판매, 대여, 공개 방송, 공개 상영 등.')]
def build(base='ui_src/warning_base.png', out='ui_ko/png/warning2_cn.png', size=32):
    im=Image.open(base).convert('RGB'); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(FONT,size); ft=ImageFont.truetype(FONT,50)
    # 제목: 빨강 + 검은 테
    d.text((120,24),'경고:',font=ft,fill=(236,20,20),stroke_width=4,stroke_fill=(0,0,0))
    # 제목 밑줄 (원본: 회색 2px + 흰 1px)
    d.rectangle((122,85,766,86),fill=(136,136,136)); d.rectangle((122,87,766,87),fill=(231,231,231))
    maxr=0
    for y,t in LINES:
        bb=d.textbbox((124,y),t,font=f,stroke_width=4); maxr=max(maxr,bb[2])
        d.text((124,y+2),t,font=f,fill=(255,255,255),stroke_width=4,stroke_fill=(0,0,0))
    im.save(out); return maxr
if __name__=='__main__':
    print('max right', build())
