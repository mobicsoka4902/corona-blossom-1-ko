# v1.1 빌드 공통: 경로, 원본 읽기(복호), 기증 해시 암호화, xp3 쓰기
#
# 필요한 것 (환경 변수로 바꿀 수 있음)
#   CB1_GAME : 게임 폴더 (data.xp3, patch.xp3 … 가 있는 곳)
#   CB1_V1   : v1.0.0 patch3.xp3 (예: git show coronablossom1:patch/patch3.xp3 > v1_patch3.xp3)
#              v1.0.0에서 한국어로 만든 pimg·PNG·글꼴을 그대로 가져다 _ko 이름으로 씀
#   CB1_KEYS : donors.json(기증 해시 키), ui_keys.json(pimg 키)가 있는 폴더. tools/scripts의 분석 스크립트로 만듦
import sys, os, json, struct
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools', 'scripts'))
import extract, krcrypt, kstext, xp3write, xp3

G = os.environ.get('CB1_GAME', r'C:/Program Files (x86)/Steam/steamapps/common/Corona Blossom Vol.1 Gift From the Galaxy')
V1 = os.environ.get('CB1_V1', os.path.join(REPO, 'v1_patch3.xp3'))
KEYS = os.environ.get('CB1_KEYS', os.path.join(REPO, 'keys'))
TR = os.path.join(REPO, 'translation', 'ui')
IMG = os.path.join(REPO, 'images', 'v11')
ARCS = ['data.xp3', 'patch.xp3', 'patch2.xp3', 'steam.xp3']

_donors = None
def donors():
    global _donors
    if _donors is None: _donors = json.load(open(os.path.join(KEYS, 'donors.json'), encoding='utf-8'))
    return _donors

_arc = {}
def arc(a):
    if a not in _arc: _arc[a] = extract.open_arc(os.path.join(G, a))
    return _arc[a]
def find(name, arcs=ARCS):
    """name(경로 마지막 부분)이 들어 있는 가장 나중 아카이브 -> (raw, hash, arcname)"""
    hit = None
    for a in arcs:
        f, ents, names = arc(a)
        for e in ents:
            if (names.get(e.get('adler')) or '').split('/')[-1] == name: hit = (extract.rawdata(f, e), e['adler'], a)
    if not hit: raise KeyError(name)
    return hit

def m1_decode(raw, h):
    """FE FE 01 FF FE (UTF-16 비트 교환) 텍스트. 뒤 구역 키는 ASCII가 가장 많이 나오는 값으로 고름"""
    L = krcrypt.boundary(h); kh = raw[0] ^ 0xfe
    def dec(kb):
        d = krcrypt.apply(raw, h, kh, kb)[5:]
        cs = struct.unpack('<%dH' % (len(d) // 2), d[:len(d) // 2 * 2])
        return ''.join(chr(((c & 0xaaaa) >> 1) | ((c & 0x5555) << 1)) for c in cs)
    if len(raw) <= L: return dec(kh)
    def score(s):
        seg = s[(L - 5) // 2 + 1:(L - 5) // 2 + 6000]
        return sum(2 if (32 <= ord(c) < 127 or c in '\t\r\n') else (1 if 0x3000 <= ord(c) <= 0x30ff else 0) for c in seg)
    return dec(max(range(256), key=lambda k: score(dec(k))))
def text(name):
    raw, h, a = find(name)
    if raw[0] ^ raw[1] == 0 and raw[0] ^ 0xfe == raw[2] ^ 0x01: return m1_decode(raw, h)
    t, info = kstext.decrypt_text(raw, h); assert t is not None, (name, info); return t

# 특수 XOR(위치를 모르는 1바이트 XOR) 때문에 복호 결과에 깨진 글자가 남는 곳.
# 게임 엔진으로 같은 파일을 읽어 저장한 결과와 비교해서 찾음(tools/v11/test 참고). 고친 뒤에는 엔진 결과와 똑같음.
FIX = {
    'multilang.tjs': [('mu\uef6ctiLang', 'multiLang'), ('PreRenderFon\x7fInfo', 'PreRenderFontInfo')],
    'backlog.func': [('ui,max#up/off', 'ui,max_up/off')],
    'information.func': [('officialsite/on/EnTlish', 'officialsite/on/English')],
    'extra.func': [('mitem:bgm13on\u160d', 'mitem:bgm13on')],
    'syslangtext_cn.ini': [('#####\x0f', '######')],
}
def ctext(name):
    t = text(name)
    for a, b in FIX.get(name, []):
        assert t.count(a) == 1, (name, a); t = t.replace(a, b)
    odd = [(i, repr(c)) for i, c in enumerate(t) if (ord(c) < 32 and c not in '\t\r\n') or 0x7f <= ord(c) < 0xa0
           or 0xd800 <= ord(c) < 0xf900 or ord(c) in (0xfffd, 0xfeff, 0xfffe)]
    assert not odd, (name, odd[:5])
    return t

def u16(t): return b'\xff\xfe' + t.encode('utf-16-le')
def enc_donor(data, i):
    _, h, kh, kb, _, _ = donors()[i]; return krcrypt.apply(data, h, kh, kb), h
def write(out, files):
    xp3write.write(out, [dict(name=n, data=d, hash=h, compress=True) for n, d, h in files])

def v1_raw():
    """v1.0.0 patch3.xp3: 실제 이름 -> (저장된 암호문, 해시)"""
    f, ents, names = extract.open_arc(V1)
    idx = xp3.read_index(V1); p = 0; hn = []
    while p < len(idx):
        tag = idx[p:p + 4]; sz, = struct.unpack('<Q', idx[p + 4:p + 12]); body = idx[p + 12:p + 12 + sz]; p += 12 + sz
        if tag == b'hnfn': h, nl = struct.unpack('<IH', body[:6]); hn.append(body[6:6 + nl * 2].decode('utf-16le'))
    md5map = {xp3write.md5name(n): n for n in hn}
    return {md5map[e['name']]: (extract.rawdata(f, e), e['adler']) for e in ents}
