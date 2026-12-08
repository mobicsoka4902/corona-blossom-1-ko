# UI 그림 속 글자 지우고 한국어 쓰기
# - 영역(region) 위/아래 줄 색을 세로로 보간해 배경 복원(세로 줄무늬·세로 그라데이션 배경에 맞음)
# - 원래 글자 높이·색을 재서 같은 느낌으로 한국어를 그림 (본고딕 = Noto Sans CJK KR)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = {
    'bold': ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 1),
    'medium': ('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc', 1),
    'regular': ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 1),
    'black': ('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', 1),
}
def font(size, weight='bold'):
    p, i = FONTS[weight]; return ImageFont.truetype(p, size, index=i)

def lum(a): return a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114

def bg_interp(a, x0, y0, x1, y1):
    """a: float RGBA array. 영역 [y0,y1) 를 y0-1 줄과 y1 줄 사이 세로 보간으로 채움"""
    top = a[y0 - 1, x0:x1].copy(); bot = a[y1, x0:x1].copy()
    n = y1 - y0
    for k in range(n):
        t = (k + 1) / (n + 1)
        a[y0 + k, x0:x1] = top * (1 - t) + bot * t

def text_mask(a, x0, y0, x1, y1, thr=38):
    """영역 안에서 배경(위·아래 경계 보간)과 많이 다른 픽셀 = 글자"""
    b = a.copy(); bg_interp(b, x0, y0, x1, y1)
    d = np.abs(a[y0:y1, x0:x1, :3] - b[y0:y1, x0:x1, :3]).max(-1)
    m = np.zeros(a.shape[:2], bool); m[y0:y1, x0:x1] = d > thr
    return m, b

def replace(img, region, text, align='center', weight='bold', color=None, size=None,
            thr=38, pad=0, maxw=None, center_x=None, left_x=None, valign_y=None, spacing=0,
            shadow=None, stroke=0, stroke_fill=None, scale=1.0, lines=None):
    """img: PIL RGBA. region=(x0,y0,x1,y1): 글자 전체를 포함하고 위·아래 줄은 배경인 영역"""
    a = np.array(img.convert('RGBA')).astype(np.float64)
    x0, y0, x1, y1 = region
    m, b = text_mask(a, x0, y0, x1, y1, thr)
    ys, xs = np.nonzero(m)
    if len(ys):
        tx0, tx1, ty0, ty1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        if color is None:
            px = a[m][:, :3]; L = lum(px); bl = lum(b[m][:, :3]).mean()
            sel = px[L <= np.percentile(L, 30)] if L.mean() < bl else px[L >= np.percentile(L, 70)]
            color = tuple(int(v) for v in np.median(sel, 0))
    else:
        tx0, tx1, ty0, ty1 = x0, x1, y0, y1
        if color is None: color = (255, 255, 255)
    out = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGBA')
    th = ty1 - ty0
    tl = lines or text.split('\n')
    nl = len(tl)
    if size is None:
        size = max(8, int(round(th / nl * 1.12 * scale)))  # CJK 글자 실제 높이 ≈ 0.88em
    avail = (maxw if maxw else (x1 - x0) - 2 * pad)
    while True:
        f = font(size, weight)
        widths = [f.getbbox(s)[2] - f.getbbox(s)[0] + spacing * max(0, len(s) - 1) for s in tl]
        if max(widths) <= avail or size <= 8: break
        size -= 1
    d = ImageDraw.Draw(out)
    asc_box = f.getbbox('가')
    gh = asc_box[3] - asc_box[1]
    lh = int(gh * 1.25) if nl > 1 else gh
    total = lh * (nl - 1) + gh
    cy = (ty0 + ty1) / 2 if valign_y is None else valign_y
    ystart = cy - total / 2 - asc_box[1]
    for i, s in enumerate(tl):
        w = widths[i]
        if align == 'center':
            cx = ((tx0 + tx1) / 2 if center_x is None else center_x)
            x = cx - w / 2 - f.getbbox(s)[0]
        elif align == 'left':
            x = (tx0 if left_x is None else left_x) - f.getbbox(s)[0]
        else:
            x = tx1 - w - f.getbbox(s)[0]
        y = ystart + i * lh
        if shadow:
            d.text((x + shadow[0], y + shadow[1]), s, font=f, fill=shadow[2])
        if spacing:
            xx = x
            for ch in s:
                d.text((xx, y), ch, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
                xx += f.getbbox(ch)[2] - f.getbbox(ch)[0] + spacing
        else:
            d.text((x, y), s, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
    return out, dict(color=color, size=size, text_box=(int(tx0), int(ty0), int(tx1), int(ty1)))

def inpaint_text(img, region, text, cond, color, size, align='left', x=None, cy=None, stroke=0, stroke_fill=None,
                 spacing=0, weight='bold', dilate=1, radius=3, extra_mask=None):
    """cond(a) -> bool mask of text pixels (a: uint8 RGBA). region 안에서만 지우고(cv2 inpaint) 새 글자"""
    import cv2
    a = np.array(img.convert('RGBA'))
    x0, y0, x1, y1 = region
    m = np.zeros(a.shape[:2], np.uint8)
    sub = cond(a[y0:y1, x0:x1])
    m[y0:y1, x0:x1] = sub.astype(np.uint8)
    if extra_mask is not None: m |= extra_mask.astype(np.uint8)
    if dilate: m = cv2.dilate(m, np.ones((2 * dilate + 1, 2 * dilate + 1), np.uint8))
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, radius, cv2.INPAINT_TELEA)
    al = cv2.inpaint(np.ascontiguousarray(a[..., 3]), m, radius, cv2.INPAINT_TELEA)
    b = np.dstack([rgb, al])
    out = Image.fromarray(b, 'RGBA'); d = ImageDraw.Draw(out); f = font(size, weight)
    ys, xs = np.nonzero(m)
    if cy is None: cy = (ys.min() + ys.max()) / 2 if len(ys) else (y0 + y1) / 2
    bb = f.getbbox('가')
    widths = [f.getbbox(ch)[2] - f.getbbox(ch)[0] for ch in text]
    total = sum(widths) + spacing * (len(text) - 1) if spacing else f.getbbox(text)[2] - f.getbbox(text)[0]
    if x is None: x = xs.min() if len(xs) else x0
    if align == 'center': x = x - total / 2
    y = cy - (bb[1] + bb[3]) / 2
    if spacing:
        xx = x
        for ch, w in zip(text, widths):
            d.text((xx - f.getbbox(ch)[0], y), ch, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
            xx += w + spacing
    else:
        d.text((x - f.getbbox(text)[0], y), text, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
    return out
