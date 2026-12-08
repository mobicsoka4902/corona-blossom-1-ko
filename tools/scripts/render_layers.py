# 레이어별 한국어 그림 만들기 → ui_ko/<pimg>/<id>.png
import sys, os, json, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__)); import uitext as U

def glow_text(size_wh, text, fsize, color, glow=None, weight='bold', align='left', x=0, cy=None, lines=None):
    W, H = size_wh
    f = U.font(fsize, weight)
    tl = lines or text.split('\n')
    bb = f.getbbox('가'); gh = bb[3] - bb[1]; lh = int(gh * 1.25)
    total = lh * (len(tl) - 1) + gh
    cy = H / 2 if cy is None else cy
    txt = Image.new('L', (W, H), 0); d = ImageDraw.Draw(txt)
    for i, s in enumerate(tl):
        w = f.getbbox(s)[2] - f.getbbox(s)[0]
        xx = x - f.getbbox(s)[0] if align == 'left' else (W / 2 - w / 2 - f.getbbox(s)[0] if align == 'center' else x - w - f.getbbox(s)[0])
        d.text((xx, cy - total / 2 - bb[1] + i * lh), s, font=f, fill=255)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if glow:
        g = txt.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
        g = g.point(lambda v: int(v * 0.85))
        gl = Image.new('RGBA', (W, H), glow + (0,)); gl.putalpha(g); out.alpha_composite(gl)
    tc = Image.new('RGBA', (W, H), color + (0,)); tc.putalpha(txt); out.alpha_composite(tc)
    return out

def measure_transparent(im):
    a = np.array(im.convert('RGBA')).astype(float)
    op = a[..., 3] > 200
    ys, xs = np.nonzero(a[..., 3] > 40)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else (0, 0, im.width, im.height)
    px = a[op][:, :3]
    if len(px):
        L = U.lum(px); dark = px[L <= np.percentile(L, 12)]
        color = tuple(int(v) for v in np.median(dark, 0))
        glow = (U.lum(px) > 230).mean() > 0.15
    else: color, glow = (70, 131, 174), False
    return box, color, glow

def render_text_only(im, text, weight='bold', align=None, scale=1.0, fixed_size=None, glow_force=None, color=None):
    box, color0, glow = measure_transparent(im)
    color = color or color0
    if glow_force is not None: glow = glow_force
    h = box[3] - box[1] - (4 if glow else 0)
    n = len(text.split('\n'))
    size = fixed_size or max(9, int(round(h / n * 1.10 * scale)))
    W, Hh = im.size
    avail = W - 2
    while size > 8:
        f = U.font(size, weight)
        if max(f.getbbox(s)[2] - f.getbbox(s)[0] for s in text.split('\n')) + (4 if glow else 0) <= avail: break
        size -= 1
    al = align or 'left'
    x = box[0] + (2 if glow else 0) if al == 'left' else W / 2
    return glow_text(im.size, text, size, color, (255, 255, 255) if glow else None, weight, al, x, (box[1] + box[3]) / 2)

def region_for(name, w, h):
    if name == 'title': return (36, 5, w - 14, h - 4), 'left'
    if h in (59, 61, 63): return (8, 10, w - 8, h - 9), 'center'      # 둥근 버튼
    if h >= 34: return ((24 if w <= 120 else 30), 7, w - (24 if w <= 120 else 30), h - 7), 'center'
    return ((21 if w <= 120 else 27), 4, w - (21 if w <= 120 else 27), h - 4), 'center'

def render(pimg, T, overrides=None):
    overrides = overrides or {}
    info = {l['layer_id']: l for l in json.load(open(f'ui_dump/{pimg}/layers.json'))['layers'] if 'png' in l}
    os.makedirs(f'ui_ko/{pimg}', exist_ok=True)
    logs = {}
    for lid, text in T.items():
        l = info[lid]; im = Image.open(f"ui_dump/{pimg}/{l['png']}").convert('RGBA')
        name = l.get('name', ''); w, h = im.size
        o = overrides.get(lid, {})
        if o.get('widen'):
            big = Image.new('RGBA', (o['widen'], h), (0, 0, 0, 0)); big.alpha_composite(im); im = big; w = o['widen']
        a = np.array(im)
        transparent = (a[..., 3] < 10).mean() > 0.35 and o.get('mode') != 'region'
        if o.get('mode') == 'text' or (transparent and o.get('mode') != 'chk' and not re.match(r'(un)?chk', name)):
            out = render_text_only(im, text, align=o.get('align'), scale=o.get('scale', 1.0), fixed_size=o.get('size'), color=o.get('color'))
            logs[lid] = 'text'
        elif o.get('mode') == 'chk' or (re.match(r'(un)?chk', name) and transparent):
            # 체크박스(또는 동그라미) + 글자 (배경 투명)
            arr = a.copy()
            colalpha = (a[..., 3] > 30).sum(0)
            x0 = o.get('x0')
            if x0 is None:
                x0 = 8
                while x0 < w and colalpha[x0] > 0: x0 += 1   # 체크박스 끝
                while x0 < w and colalpha[x0] == 0: x0 += 1  # 빈칸 끝 = 글자 시작
                x0 = max(1, x0 - 3)
            sub = Image.fromarray(arr[:, x0:]);
            txt = render_text_only(sub, text, scale=o.get('scale', 0.92), color=o.get('color', (70, 131, 174)))
            arr[:, x0:] = 0
            base = Image.fromarray(arr); base.alpha_composite(txt, (x0, 0)); out = base
            logs[lid] = 'chk'
        elif o.get('mode') == 'round' or h in (59, 61, 63):
            wm = (a[..., :3].min(-1) > 225) & (a[..., 3] > 200)
            cx0, cx1 = int(w * 0.18), int(w * 0.82)
            rows = np.nonzero(wm[:, cx0:cx1].sum(1) > 0)[0]
            rows = rows[(rows > 4) & (rows < h - 3)]
            cols = np.nonzero(wm[rows.min():rows.max() + 1].sum(0) > 0)[0]
            reg = (max(2, cols.min() - 2), rows.min() - 2, min(w - 2, cols.max() + 3), rows.max() + 3)
            out, inf = U.replace(im, reg, text, align='center', thr=o.get('thr', 30), size=o.get('size', 15 if '\n' in text else 15),
                                 center_x=w / 2, color=(255, 255, 255), maxw=int(w * 0.74))
            logs[lid] = inf
        else:
            reg, al = region_for(name, w, h)
            if 'region' in o: reg = o['region']
            al = o.get('align', al)
            out, inf = U.replace(im, reg, text, align=al, thr=o.get('thr', 38), scale=o.get('scale', 1.0),
                                 size=o.get('size'), center_x=(reg[0] + reg[2]) / 2 if al == 'center' else None)
            logs[lid] = inf
        for extra in o.get('extra', []):
            out, _ = U.replace(out, extra['region'], extra['text'], align=extra.get('align', 'left'), thr=extra.get('thr', 38), size=extra.get('size'), weight=extra.get('weight', 'bold'))
        out.save(f'ui_ko/{pimg}/{lid}.png')
    return logs

def review(pimg, ids, path, cols=3, cellw=440):
    from PIL import ImageFont
    fnt = U.font(12, 'regular')
    info = {l['layer_id']: l for l in json.load(open(f'ui_dump/{pimg}/layers.json'))['layers'] if 'png' in l}
    rows = []
    for lid in ids:
        a = Image.open(f"ui_dump/{pimg}/{info[lid]['png']}").convert('RGBA'); b = Image.open(f'ui_ko/{pimg}/{lid}.png').convert('RGBA')
        sc = min(2.0, (cellw / 2 - 8) / a.width)
        a = a.resize((int(a.width * sc), int(a.height * sc))); b = b.resize((int(b.width * sc), int(b.height * sc)))
        rows.append((lid, a, b))
    ch = max(r[1].height for r in rows) + 18
    n = len(rows); R = (n + cols - 1) // cols
    S = Image.new('RGBA', (cols * cellw, R * ch), (70, 70, 85, 255)); d = ImageDraw.Draw(S)
    for k, (lid, a, b) in enumerate(rows):
        x = (k % cols) * cellw; y = (k // cols) * ch
        bg = Image.new('RGBA', a.size, (150, 170, 190, 255))
        A = bg.copy(); A.alpha_composite(a); B = bg.copy(); B.alpha_composite(b)
        S.alpha_composite(A, (x + 2, y + 16)); S.alpha_composite(B, (x + cellw // 2, y + 16))
        d.text((x + 2, y + 1), str(lid), font=fnt, fill=(255, 255, 0))
    S.convert('RGB').save(path)
