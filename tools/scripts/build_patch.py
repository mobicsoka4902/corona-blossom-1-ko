# Corona Blossom Vol.1 한글패치 patch3.xp3 전체 빌드
# 사용: python3 scripts/build_patch.py  →  build/patch3.xp3, build/build_log.json
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__))
import extract, krcrypt, scnbuild, xp3write
os.chdir(os.path.join(os.path.dirname(__file__), '..'))

rows = json.load(open('v1_rows.json'))
meta = json.load(open('v1_final_scn.json'))
gl = json.load(open('tr/glossary.json'))
names_ko = {}
names_ko.update(gl['cn_names']); names_ko.update(gl['jp_names'])
donors = {d[0]: d for d in json.load(open('donors.json'))}  # path -> [path,h,kh,kb,size,L]
D = list(donors.values())

def enc_with(data, h, kh, kb):
    return bytes(krcrypt.apply(data, h, kh, kb))

arcs = {}
def arc(fn):
    if fn not in arcs: arcs[fn] = extract.open_arc(fn)
    return arcs[fn]
def orig_raw(fn, name):
    f, ents, names = arc(fn)
    for e in ents:
        if names.get(e.get('adler')) == name: return extract.rawdata(f, e), e['adler']
    raise KeyError(name)

files = []; log = {}
# 1) 대사 파일 16개
for name in sorted(meta):
    m = meta[name]; base = name.split('.')[0]
    ko = {}
    for ln in open(f'tr/ko/{base}.tsv', encoding='utf-8'):
        ln = ln.rstrip('\n')
        if ln: i, t = ln.split('\t', 1); ko[int(i)] = t
    def norm(s): return re.sub(r'[。．.？?！!\s]', '', s)
    lines_ko = {}
    for i, r in enumerate(rows[name]):
        k = ko[i]
        # 일본어·중국어가 같은 문장 부호만 다른 줄은 원문 유지(같은 배열을 공유하는 경우 일본어 칸까지 바뀌는 것 방지)
        if r['jp'] == r['cn'] and norm(k) == norm(r['jp']): k = r['jp']
        lines_ko[(r['s'], r['t'])] = k
    raw, h = orig_raw(m['fn'], name)
    assert h == m['h']
    plain = open(f'dec/final/{name}', 'rb').read()
    lg = []
    newplain, enc = scnbuild.build(plain, raw, h, m['kh'], m['kb'], lines_ko, names_ko, lg)
    files.append(dict(name=name, data=enc, hash=h, compress=True))
    log[name] = [x if not isinstance(x, tuple) else list(map(str, x)) for x in lg]
    open(f'build/plain_{name}', 'wb').write(newplain)
    print(name, len(enc), 'log', len(lg))

# 2) 새 파일 (깨끗한 기증 해시, 파일마다 다른 해시)
def u16(text): return b'\xff\xfe' + text.encode('utf-16-le')
emb = open('dec/txt/patch/embfontlist.tjs', encoding='utf-8', newline='').read()
emb2 = re.sub(r'"name"=>"思源黑体B", "file"=>"SourceHanSansSC-Bold\.otf",\s*"face"=>"Source Han Sans SC Bold"',
              '"name"=>"思源黑体B", "file"=>"NanumGothic.ttf",    "face"=>"NanumGothic"', emb)
assert emb2 != emb
new = [
    ('embfontlist.tjs', u16(emb2), D[1]),          # 0xcd7dd107 (시험판과 같음)
    ('NanumGothic.ttf', open('/usr/share/fonts/truetype/nanum/NanumGothic.ttf', 'rb').read(), D[4]),  # 0x2483d71e
    ('syslangtext_cn.ini', u16(open('tr/ui/syslangtext_cn.ini', encoding='utf-8', newline='').read()), D[0]),
    ('help_conf_cn.txt', u16(open('tr/ui/help_conf_cn.txt', encoding='utf-8', newline='').read()), D[int(os.environ.get('HELPDONOR','2'))]),
]
for name, data, d in new:
    _, h, kh, kb, _, _ = d
    files.append(dict(name=name, data=enc_with(data, h, kh, kb), hash=h, compress=True))
    print(name, len(data), hex(h))

# 3) 작은 도움말 2개: 원래 해시 재사용(파일 전체가 앞 구역 안, 원본보다 작게)
uo = json.load(open('ui_orig.json'))
for name in ('help_file_cn.txt', 'help_voice_cn.txt'):
    o = uo[name]; h = o['h']; kh = o['info'][1]
    data = b'\xef\xbb\xbf' + open(f'tr/ui/{name}', encoding='utf-8', newline='').read().encode('utf-8')
    assert len(data) <= o['size'] and len(data) <= krcrypt.boundary(h), (name, len(data))
    files.append(dict(name=name, data=enc_with(data, h, kh, kh), hash=h, compress=True))
    print(name, len(data), '<=', o['size'], hex(h))

# 4) 그림 UI: pimg는 build_ui.py 결과(원래 해시, 끝에 덧붙이기), PNG는 기증 해시 D[3]으로 통째 암호화
#    (같은 해시를 여러 파일이 써도 엔진이 정상으로 읽는 것 확인함: help_conf_cn 시험)
if not os.environ.get('NOUI'):
    import build_ui
    build_ui.run()
    man = json.load(open('build/ui/manifest.json'))
    for nm, m in man.items():
        if os.environ.get('NOPIMG') or (os.environ.get('ONLYPIMG') and nm not in os.environ['ONLYPIMG'].split(',')): continue
        files.append(dict(name=nm, data=open(f'build/ui/{nm}', 'rb').read(), hash=m['h'], compress=True))
    _, h, kh, kb, _, _ = D[3]
    for fn in sorted(os.listdir('ui_ko/png')):
        if os.environ.get('NOPNG'): continue
        data = open(f'ui_ko/png/{fn}', 'rb').read()
        files.append(dict(name=fn, data=enc_with(data, h, kh, kb), hash=h, compress=True))
        print(fn, len(data), hex(h))

# 5) 일본어·영어 메뉴바의 중국어 항목 이름 → 한국어 (원래 해시·같은 글자 수로 제자리 교체)
#    파일은 KiriKiri 텍스트 스크램블(FE FE 01, UTF-16 비트 교환). 글자 수를 맞추려고 키와 값 사이 탭을 늘림(원본도 탭 1~3개를 섞어 씀)
#    바뀐 바이트만 "원래 암호문 ^ 원래 평문 ^ 새 평문" → 특수 XOR 영향 없음
import kstext, struct as _st
def _m1(text):  # 모드1 인코딩 (머리 5바이트 제외)
    return b''.join(_st.pack('<H', ((ord(c) & 0xaaaa) >> 1) | ((ord(c) & 0x5555) << 1)) for c in text)
LBL = {'syslangtext_jp.ini': [('\t\t簡体中文(&C)', '한국어(&C)'), ('\t\t簡体中文\r', '한국어\r')],
       'syslangtext_en.ini': [('\t\tSimplified &Chinese', '한국어(&C)'), ('\tSimplified Chinese\r', '한국어\r')]}
for name, reps in (LBL.items() if not os.environ.get('NOINI') else []):
    raw, h = orig_raw('v1/patch.xp3', name)
    t, info = kstext.decrypt_text(raw, h); assert info[0] == 'm1' and '\ufffd' not in t
    t2 = t
    for a, b in reps:
        assert t2.count(a) == 1, (name, a)
        b2 = '\t' * (len(a) - len(b)) + b; assert len(b2) == len(a) and b2.startswith('\t')
        t2 = t2.replace(a, b2)
    p1, p2 = _m1(t), _m1(t2); assert len(p1) == len(p2) == len(raw) - 5
    cipher = bytearray(raw); ch = 0
    for i in range(len(p1)):
        if p1[i] != p2[i]: cipher[5 + i] ^= p1[i] ^ p2[i]; ch += 1
    t3, _ = kstext.decrypt_text(bytes(cipher), h); assert t3 == t2
    files.append(dict(name=name, data=bytes(cipher), hash=h, compress=True))
    print(name, 'changed bytes', ch, hex(h), [l for l in t3.splitlines() if 'MenuItem_cn' in l])

hs = [f['hash'] for f in files]
dup = len(hs) - len(set(hs)); print('같은 해시 공유 파일 수', dup)
xp3write.write(os.environ.get('OUT','build/patch3.xp3'), files)
json.dump(log, open('build/build_log.json', 'w'), ensure_ascii=False, indent=1)
print('OK', os.path.getsize(os.environ.get('OUT','build/patch3.xp3')))
