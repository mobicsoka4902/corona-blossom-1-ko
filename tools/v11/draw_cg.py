# 효과음·포스터 글자가 그림에 박힌 이벤트 CG 한국어판 → images/v11/
#   sd103b2_ko.png, sd103c_ko.png   말풍선 "吱吱" → "찍찍" (중국어판 CG 위에 sd103あるねc漫符1_ko.png를 겹침)
#   sd104d_ko.png                   "どや!!/ふんすっ!!" → "으쓱!!/흐흥!!"
#                                   일본어·영어·중국어판 세 장은 글자 자리가 서로 달라서, 글자가 없는 판의 픽셀을 골라 그림을 되살림
#                                   세 판 글자가 모두 겹친 곳은 주변에서 채우거나 직선(상자 테두리)을 이어 그림
#   sd104e_ko.png, sd104背景e_ko.png 포스터 "メイドさんの天然黄金水…" → "메이드의 천연 황금수는 이쪽에서 방출 중!!"
#                                   글자 칸은 흰 종이로, 하트는 곡선으로 새로 그린 뒤 한국어를 씀
# 입력(게임에서 꺼낸 원본, 저장소에 넣지 않음): SRC 폴더에 각 그림의 일본어판 X.png, 영어판 X_en.png, 중국어판 X_cn.png
#   X = sd103b2, sd103c, sd104d, sd104e, sd104背景e  그리고 sd104アルネd漫符2.png(일본어 효과음 겹침 그림)
#   KiriKiri 엔진으로 읽어 저장한 것(Layer.loadImages → saveLayerImage). 글꼴: 맑은 고딕 Bold
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'images', 'v11')
FB = 'C:/Windows/Fonts/malgunbd.ttf'
BR = (62, 22, 22); PINK = (238, 74, 136)

def load(n, mode='RGB'): return np.asarray(Image.open(os.path.join(SRC, n)).convert(mode))
def three(w): return [load(w + s + '.png').astype(np.float32) for s in ('', '_en', '_cn')]
def mf(m, k, f): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(f(k))) > 0
grow = lambda m, k: mf(m, k, ImageFilter.MaxFilter)
shrink = lambda m, k: mf(m, k, ImageFilter.MinFilter)
dif = lambda a, b, th=18: np.abs(a - b).max(2) > th

def diffuse(img, mask, iters=400):
    """mask 부분을 주변 색으로 채움(단순 확산)"""
    out = img.copy(); known = (~mask).astype(np.float32); acc = out * known[..., None]
    for _ in range(iters):
        k = np.zeros_like(known); s = np.zeros_like(acc)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            k += np.roll(np.roll(known, dy, 0), dx, 1); s += np.roll(np.roll(acc, dy, 0), dx, 1)
        new = (k > 0) & (known == 0)
        if not new.any(): break
        acc[new] = s[new] / k[new][:, None]; known[new] = 1
    res = img.copy(); res[mask] = acc[mask]; return res

def save(arr, name):
    im = Image.fromarray(np.asarray(arr).clip(0, 255).astype(np.uint8)).convert('RGBA')
    im.save(os.path.join(OUT, name), optimize=True)

# ---- sd103b2 / sd103c: 말풍선만 바꿈
def bubble_cg():
    ov = Image.open(os.path.join(OUT, 'sd103あるねc漫符1_ko.png')).crop((28, 57, 28 + 1280, 57 + 720))
    for n in ('sd103b2', 'sd103c'):
        cg = Image.fromarray(load(n + '_cn.png', 'RGBA')); cg.alpha_composite(ov)
        cg.save(os.path.join(OUT, n + '_ko.png'), optimize=True)

# ---- sd104d
def sd104d():
    J, E, C = three('sd104d')
    ov = load('sd104アルネd漫符2.png', 'RGBA')[57:57 + 720, 28:28 + 1280]
    Tj = grow(ov[..., 3] > 8, 9)                       # 일본어 글자 자리
    oe = dif(E, J) & ~Tj; oc = dif(C, J) & ~Tj        # 바깥에서 확실한 영어/중국어 글자
    Te = shrink(grow(oe, 25), 25) | oe; Tc = shrink(grow(oc, 25), 25) | oc
    same = ~dif(E, C)
    p = J.copy()
    a = Tj & (same | ~Te); p[a] = E[a]
    b = Tj & ~a & ~Tc; p[b] = C[b]
    rest = Tj & ~a & ~b
    p = diffuse(p, grow(rest, 3), iters=80)
    # 배경이 평평한 곳의 남은 조각
    z = np.zeros(rest.shape, bool)
    for x0, y0, x1, y1 in [(770, 100, 862, 245), (372, 95, 428, 245), (340, 90, 380, 130)]: z[y0:y1, x0:x1] = True
    p = diffuse(p, z & grow(dif(E, C) | dif(E, J) | dif(p, J), 5), iters=200)
    r, g, bb = p[..., 0], p[..., 1], p[..., 2]
    zz = np.zeros(z.shape, bool); zz[40:370, 300:560] = True
    h = grow(zz & (r > 170) & (g > 90) & (g < 215) & (bb < 120) & (r - bb > 90), 9); h[95:135, 355:415] = True
    p = diffuse(p, h, iters=200)
    # 글자가 없는 판에서 그대로 가져옴
    p[60:105, 415:455] = C[60:105, 415:455]           # 귀 옆
    p[100:165, 280:362] = J[100:165, 280:362]         # 상자 윗변
    p[100:145, 362:398] = E[100:145, 362:398]
    p[70:105, 408:448] = J[70:105, 408:448]
    hh = np.zeros(z.shape, bool); hh[104:121, 360:377] = True
    p = diffuse(p, hh, iters=60)
    p[110:215, 755:781] = C[110:215, 755:781]         # 머리카락 끝
    p[115:165, 770:789] = J[115:165, 770:789]
    x0 = 868; s = (262 - 205) / (110 - 240)           # 상자 윗변 직선 잇기
    col = p[190:245, x0].copy()
    for x in range(826, x0):
        dy = int(round(s * (x - x0))); p[190 + dy:245 + dy, x] = col
    p[222:250, 800:827] = J[222:250, 800:827]
    gray = np.abs(p - np.array([152, 162, 188])).max(2) > 12
    hh = np.zeros(z.shape, bool); hh[112:152, 783:800] = gray[112:152, 783:800]; hh[100:112, 855:868] = gray[100:112, 855:868]
    p = diffuse(p, grow(hh, 3), iters=60)
    p[92:125, 848:885] = J[92:125, 848:885]
    gray = np.abs(p - np.array([152, 162, 188])).max(2) > 12
    hh = np.zeros(z.shape, bool)
    for x0_, y0_, x1_, y1_ in [(355, 100, 382, 124), (814, 212, 832, 229)]: hh[y0_:y1_, x0_:x1_] = gray[y0_:y1_, x0_:x1_]
    p = diffuse(p, grow(hh, 3), iters=60)
    im = Image.fromarray(p.clip(0, 255).astype(np.uint8)).convert('RGBA')
    im.alpha_composite(Image.open(os.path.join(OUT, 'sd104アルネd漫符2_ko.png')).crop((28, 57, 28 + 1280, 57 + 720)))
    im.save(os.path.join(OUT, 'sd104d_ko.png'), optimize=True)

# ---- 포스터 (sd104e는 sd104背景e를 (27,56)만큼 잘라낸 위치)
def txt(s, size, fill, sw, sc):
    f = ImageFont.truetype(FB, size); l, t, r, b = f.getbbox(s, stroke_width=sw)
    im = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), s, font=f, fill=fill, stroke_width=sw, stroke_fill=sc); return im
def put(base, im, cx, cy, ang):
    r = im.rotate(ang, resample=Image.BICUBIC, expand=True); base.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))
def poster(w, ox, oy):
    V = three(w)
    t = np.linspace(0, 2 * np.pi, 720)
    hx = 16 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 2.2
    hy = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    th = math.radians(6.4); X_ = hx * 11.0; Y_ = hy * 11.2
    px = 478 + ox + X_ * math.cos(th) + Y_ * math.sin(th); py = 228 + oy - X_ * math.sin(th) + Y_ * math.cos(th)
    S = 4; H, W = V[0].shape[:2]
    hm = Image.new('L', (W * S, H * S), 0); ImageDraw.Draw(hm).polygon([(a * S, b * S) for a, b in zip(px, py)], fill=255)
    hal = np.asarray(hm.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; h = hal > 0.5
    J = V[0].copy()
    m = np.zeros(h.shape, bool)
    for x0, y0, x1, y1 in [(300, 85, 672, 405), (495, 66, 575, 86), (285, 395, 505, 478), (505, 405, 515, 432), (585, 405, 660, 432)]:
        m[y0 + oy:y1 + oy, x0 + ox:x1 + ox] = True
    X = V[0]; r, g, b = X[..., 0], X[..., 1], X[..., 2]
    border = (r > 225) & (g > 130) & (g < 225) & (b > 165) & (b < 235) & (r - g > 25)
    rm = grow(((X.min(2) < 232) & ~border) & m, 3) & m
    d = np.zeros(h.shape, bool); d[500 + oy:605 + oy, 332 + ox:460 + ox] = True
    rm |= d & (X.min(2) < 245)
    J[rm] = 255
    al = hal[..., None]; J = J * (1 - al) + np.array(PINK, np.float32) * al
    st = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(st)
    for (x, y, L) in [(330, 250, 70), (345, 300, 50), (560, 140, 60), (600, 200, 40), (380, 180, 35), (620, 290, 55), (470, 330, 45), (420, 120, 40)]:
        x += ox; y += oy; a_ = math.radians(-28)
        dr.line((x, y, x + L * math.cos(a_), y + L * math.sin(a_)), fill=255, width=3)
    st = np.asarray(st.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)[..., None] / 255 * shrink(h, 9)[..., None]
    J = J * (1 - st) + np.array((250, 214, 228), np.float32) * st
    X = V[1]; r, g, b = X[..., 0], X[..., 1], X[..., 2]
    y_ = (r > 235) & (g > 200) & (b < 170) & shrink(h, 5); y_[330 + oy:] = False; J[y_] = X[y_]
    im = Image.fromarray(J.clip(0, 255).astype(np.uint8)).convert('RGBA')
    WH = (255, 255, 255, 255); B = BR + (255,)
    put(im, txt('메이드의', 62, B, 4, WH), 445 + ox, 165 + oy, 9)
    put(im, txt('천연 황금수는', 58, B, 4, WH), 470 + ox, 265 + oy, 9)
    put(im, txt('이쪽에서', 34, B, 3, WH), 375 + ox, 430 + oy, 9)
    put(im, txt('방출 중!!', 42, WH, 8, WH), 548 + ox, 385 + oy, 9)
    put(im, txt('방출 중!!', 42, (255, 150, 30, 255), 3, B), 548 + ox, 385 + oy, 9)
    for i, s in enumerate(['안심하십시오.', '인체에 유해한 물질은', '포함되어 있지 않습니다.']):
        put(im, txt(s, 15, (214, 40, 90, 255), 0, B), 398 + ox, 523 + oy + i * 22, 7)
    im.save(os.path.join(OUT, w + '_ko.png'), optimize=True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    bubble_cg(); sd104d(); poster('sd104e', 0, 0); poster('sd104背景e', 27, 56)
