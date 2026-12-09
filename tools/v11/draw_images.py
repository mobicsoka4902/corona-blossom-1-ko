# v1.1 한국어 그림 만들기 → images/v11/
#   sd103あるねc漫符1_ko.png  말풍선 "吱吱/CHUU" → "찍찍"   (원본: 중국어판 말풍선의 안쪽만 지우고 다시 씀)
#   sd104アルネd漫符2_ko.png  효과음 "どや!!/ふんすっ!!" → "으쓱!!/흐흥!!" (투명 겹침 그림, 새로 그림)
#   extra_title_ko.png       EXTRA 머리글 "エクストラ" → "엑스트라" (영어판 title 레이어 위에 씀)
# 입력 원본 그림은 게임에서 꺼낸 것(저장소에 넣지 않음): SRC 폴더에
#   sd103あるねc漫符1_cn.png, sd104アルネd漫符2.png (evimage.xp3 / patch.xp3), extra_en_title.png (extra.pimg 레이어 11690)
# 글꼴: 맑은 고딕 Bold (Windows)
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'images', 'v11')
FB = 'C:/Windows/Fonts/malgunbd.ttf'
BROWN = (60, 20, 20, 255)

def text_img(txt, size, fill, stroke, sw):
    f = ImageFont.truetype(FB, size)
    l, t, r, b = f.getbbox(txt, stroke_width=sw)
    im = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im
def vtext_img(chars, size, fill, stroke, sw, gap=0.92):
    parts = [text_img(c, size if c != '!!' else int(size * 0.8), fill, stroke, sw) for c in chars]
    W = max(p.width for p in parts); H = int(sum(p.height for p in parts) * gap) + 10
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = 0
    for p in parts:
        im.alpha_composite(p, ((W - p.width) // 2, y)); y += int(p.height * gap)
    return im
def paste_rot(base, im, cx, cy, angle):
    r = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))

def bubble():
    im = Image.open(os.path.join(SRC, 'sd103あるねc漫符1_cn.png')).convert('RGBA')
    a = np.asarray(im.getchannel('A'))
    inner = np.asarray(Image.fromarray(((a > 200) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 0
    arr = np.asarray(im).copy(); arr[inner] = (255, 255, 255, 255)
    out = Image.fromarray(arr)
    paste_rot(out, text_img('찍찍', 34, BROWN, None, 0), 700, 517, 28)
    out.save(os.path.join(OUT, 'sd103あるねc漫符1_ko.png'))

def manpu2():
    size = Image.open(os.path.join(SRC, 'sd104アルネd漫符2.png')).size
    out = Image.new('RGBA', size, (0, 0, 0, 0))
    paste_rot(out, vtext_img(['으', '쓱', '!!'], 88, (255, 255, 255, 255), BROWN, 6), 478, 246, 18)
    paste_rot(out, vtext_img(['흐', '흥', '!!'], 36, (255, 255, 255, 255), BROWN, 4), 822, 250, 22)
    out.save(os.path.join(OUT, 'sd104アルネd漫符2_ko.png'))

def extra_title():
    base = Image.open(os.path.join(SRC, 'extra_en_title.png')).convert('RGBA')   # 184x87
    S = 4; big = Image.new('RGBA', (base.width * S, base.height * S), (0, 0, 0, 0))
    f = ImageFont.truetype(FB, 16 * S); t = '엑스트라'
    l, tp, r, b = f.getbbox(t)
    cx = (41 + 109) / 2 * S; cy = (43 + 55) / 2 * S + 2     # 원래 "エクストラ" 자리 가운데
    ImageDraw.Draw(big).text((cx - (r - l) / 2 - l, cy - (b - tp) / 2 - tp), t, font=f, fill=(112, 196, 229, 255))
    base.alpha_composite(big.resize(base.size, Image.LANCZOS))
    base.save(os.path.join(OUT, 'extra_title_ko.png'))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    bubble(); manpu2(); extra_title()
