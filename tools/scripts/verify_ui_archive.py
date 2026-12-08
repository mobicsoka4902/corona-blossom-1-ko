# build/patch3.xp3에서 UI 파일을 다시 꺼내 검증 (pimg 레이어 픽셀, PNG 바이트·CRC, 메뉴 이름 텍스트)
import sys, os, json, io
sys.path.insert(0, os.path.dirname(__file__))
import extract, krcrypt, verify_ui as V, pngfix, kstext
from PIL import Image
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
arcf = os.environ.get('OUT', 'build/patch3.xp3')
f, ents, names = extract.open_arc(arcf)
man = json.load(open('build/ui/manifest.json')); D = json.load(open('donors.json'))[3]
pngs = sorted(os.listdir('ui_ko/png')); got = {}; tot = 0; seen = set()
for e in ents:
    raw = extract.rawdata(f, e)
    if e['adler'] == D[1]:
        d = krcrypt.apply(raw, D[1], D[2], D[3])
        for fn in pngs:
            if open('ui_ko/png/' + fn, 'rb').read() == d: got[fn] = True
    for nm, m in man.items():
        if e['adler'] == m['h']:
            pr, ok, same, n = V.verify(nm, raw, quick=True); tot += len(pr); seen.add(nm)
            print(nm, '레이어 일치', ok, '/', n, pr)
    if e['adler'] in (0xb14c32eb, 0x6a850378):
        t, info = kstext.decrypt_text(raw, e['adler'])
        ls = [l.split('\t')[0] + ' -> ' + l.split('\t')[-1] for l in t.splitlines() if 'MenuItem_cn' in l]
        print(hex(e['adler']), info, ls)
        if not all(x.endswith('한국어(&C)') or x.endswith('한국어') for x in ls): tot += 1
for fn in pngs:
    d = open('ui_ko/png/' + fn, 'rb').read(); out, fx = pngfix.repair(d)
    Image.open(io.BytesIO(d)).load()
    print(fn, '아카이브에 있음' if got.get(fn) else '없음', 'CRC', 'OK' if not fx else fx)
    if not got.get(fn) or fx: tot += 1
if seen != set(man): tot += 1; print('빠진 pimg', set(man) - seen)
print('UI_TOTAL_PROBLEMS', tot)
