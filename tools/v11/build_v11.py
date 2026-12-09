# v1.1.0 patch3.xp3: 한국어를 네 번째 언어(ko)로 추가. 중국어(cn)는 원본 그대로.
# python -X utf8 build_v11.py [out] [--test]   (경로 설정은 common.py 참고)
#   --test: v1.0.0 patch3.xp3가 바꾼 파일을 원본으로 되돌리는 항목까지 넣음(v1.0.0 위에 patch4.xp3로 시험할 때)
#   KO_PROBE=파일.tjs : 시험용 TJS를 multilang.tjs에 끼워 넣음(test/ 참고)
import sys, os, re
from common import *

TEST = '--test' in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = args[0] if args else os.path.join(REPO, 'patch', 'patch3.xp3')

def src(n):
    """게임 원본 텍스트(복호 + FIX)"""
    t = ctext(n).replace('\r\n', '\n').replace('\n', '\r\n')
    return t.rstrip('\r\n') + '\r\n'
def rep1(t, a, b):
    assert t.count(a) == 1, (a, t.count(a)); return t.replace(a, b)
def trtext(n):
    t = open(os.path.join(TR, n), encoding='utf-8', newline='').read()
    return t.replace('\r\n', '\n').replace('\n', '\r\n')

files = []
def add_text(name, t, donor):
    d, h = enc_donor(u16(t), donor); files.append((name, d, h))

# 1) multilang.tjs (+ ko_core.tjs)
t = ctext('multilang.tjs')
core = open(os.path.join(HERE, 'ko_core.tjs'), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
t = rep1(t, 'KAGLoadScript("syslangtext.tjs");', core + '\r\nKAGLoadScript("syslangtext.tjs");')
if os.environ.get('KO_PROBE'):
    probe = open(os.environ['KO_PROBE'], encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    t = t.replace('// 多言語対応ヘルパ', '// 多言語対応ヘルパ\r\n' + probe, 1)
add_text('multilang.tjs', t, 1)

# 2) 대사
# translation/ko_text.txt: 파일 \t 번호 \t 화자 \t 본문 \t 검색용 \t 읽기용 (번호 = 대사 순서 + 1)
kt = open(os.path.join(REPO, 'translation', 'ko_text.txt'), encoding='utf-8').read().replace('\r\n', '\n').rstrip('\n')
add_text('ko_text.txt', '\r\n'.join(kt.split('\n')) + '\r\n', 2)

# 3) 시스템 문구
ko = trtext('syslangtext_cn.ini')
for a, b in [('textLanguageMenuItem_en\t\t영어(&E)', 'textLanguageMenuItem_en\t\t&English'),
             ('textLanguageMenuItem_cn\t\t한국어(&C)', 'textLanguageMenuItem_cn\t\t중국어 간체(&C)\r\ntextLanguageMenuItem_ko\t\t한국어(&K)'),
             ('subLanguageMenuItem_en\t\t영어', 'subLanguageMenuItem_en\t\tEnglish'),
             ('subLanguageMenuItem_cn\t\t한국어', 'subLanguageMenuItem_cn\t\t중국어 간체\r\nsubLanguageMenuItem_ko\t\t한국어'),
             ('FontFace_思源黑体B\t\t나눔고딕 (한국어)', 'FontFace_思源黑体B\t\t思源黑体 Bold\r\nFontFace_나눔고딕\t\t나눔고딕'),
             ('ttsdata_PrimLangID\t4', 'ttsdata_PrimLangID\t12')]:
    ko = rep1(ko, a, b)
add_text('syslangtext_ko.ini', ko, 0)
for n, extra in [('syslangtext_jp.ini', ''), ('syslangtext_en.ini', ''), ('syslangtext_cn.ini', '')]:
    t = src(n)
    t = re.sub(r'(textLanguageMenuItem_cn[^\r\n]*\r\n)', lambda m: m.group(1) + 'textLanguageMenuItem_ko\t\t한국어(&K)\r\n', t, count=1)
    t = re.sub(r'(subLanguageMenuItem_cn[^\r\n]*\r\n)', lambda m: m.group(1) + 'subLanguageMenuItem_ko\t\t한국어\r\n', t, count=1)
    assert t.count('MenuItem_ko') == 2, n
    if n == 'syslangtext_en.ini':
        t = re.sub(r'(FontFace_思源宋体H[^\r\n]*\r\n)', lambda m: m.group(1) + 'FontFace_나눔고딕\t\tNanumGothic\r\n', t, count=1); assert 'FontFace_나눔고딕' in t
    if n == 'syslangtext_cn.ini':
        t = re.sub(r'(FontUnuse_源柔ゴシックX-H[^\r\n]*\r\n)', lambda m: m.group(1) + 'FontUnuse_나눔고딕\t\t-\r\n', t, count=1); assert 'FontUnuse_나눔고딕' in t
    add_text(n, t, 0)
for n in ('help_conf', 'help_file', 'help_voice'):
    add_text(n + '_ko.txt', trtext(n + '_cn.txt'), 2)

# 4) 글꼴
emb = src('embfontlist.tjs')
i = emb.rindex(']'); j = emb.rindex(']', 0, i)   # 마지막 그룹의 닫는 ] 뒤에 새 그룹
emb = emb[:j + 1] + ',\r\n\r\n\t// [비공식 한국어 패치] 나눔고딕\r\n\t"NanumGothic-OFL.txt", (const)[\r\n\t\t(const)%[ "name"=>"나눔고딕", "file"=>"NanumGothic.ttf", "face"=>"NanumGothic" ]\r\n\t\t]' + emb[j + 1:]
add_text('embfontlist.tjs', emb, 1)
ofl = open(os.path.join(HERE, 'NanumGothic-OFL.txt'), encoding='utf-8').read()
add_text('NanumGothic-OFL.txt', ofl.replace('\r\n', '\n').replace('\n', '\r\n'), 2)
V = v1_raw()
raw, h = V['NanumGothic.ttf']; files.append(('NanumGothic.ttf', raw, h))

# 5) 그림 이름 바꾸기 표, 언어 고르기 팝업
im = src('imagenamemap.txt')
add = []
for l in im.split('\r\n'):
    m = re.match(r'([^\t]+)\t(\S+)_cn\t(CurrentLanguage(?:UI)?Tag)=="cn"$', l)
    if m:
        add.append(f'{m.group(1)}\t{m.group(2)}_ko\t{m.group(3)}=="ko"')
assert len(add) == 15, add
im = im.rstrip('\r\n') + '\r\n# [비공식 한국어 패치]\r\n' + '\r\n'.join(add) + '\r\n'
add_text('imagenamemap.txt', im, 2)
pop = src('langsel_popup.csv')
pop = rep1(pop, 'file,item,langsel_popup@item%button;ov__cn,12,10,117,22,ov_cn\r\n', 'file,item,langsel_popup@item%button;ov__cn,12,10,117,22,ov_cn\r\nfile,item,langsel_popup@item%button;ov__ko,12,10,117,22,ov_ko\r\n')
pop = rep1(pop, 'file,item,langsel_popup@item%button;nm__cn,12,10,117,22,nm_cn\r\n', 'file,item,langsel_popup@item%button;nm__cn,12,10,117,22,nm_cn\r\nfile,item,langsel_popup@item%button;nm__ko,12,10,117,22,nm_ko\r\n')
add_text('langsel_popup.csv', pop, 2)
for n in ['ec_logo', 'ecs_logo', 'ecs100', 'ecs101', 'ecs102', 'ecs103', 'ecs104', 'warning2', 'langsel_popup@item%button;nm_', 'langsel_popup@item%button;ov_']:
    cn = n + '_cn.png'; raw, h = V[cn]; files.append((cn.replace('_cn.png', '_ko.png'), raw, h))

# 6) UI 화면 정의(.func)
def dup_cn(t):
    """LangSel("cn") 줄 묶음 뒤에 같은 줄을 LangSel("ko")로 하나 더"""
    lines = t.split('\r\n'); out = []; i = 0; n = 0
    while i < len(lines):
        if 'LangSel("cn")' in lines[i]:
            blk = []
            while i < len(lines) and 'LangSel("cn")' in lines[i]: blk.append(lines[i]); i += 1
            out += blk + [l.replace('LangSel("cn")', 'LangSel("ko")') for l in blk]; n += len(blk)
        else: out.append(lines[i]); i += 1
    assert n > 0
    return '\r\n'.join(out)
for n in ('backlog', 'extra', 'information'):
    t = src(n + '.func')
    t = rep1(t, f'psd,{n}\r\n', f'psd,&GetUIFile("{n}.pimg")\r\n')
    add_text(n + '.func', dup_cn(t), 0)
t = src('title.func')
t = rep1(t, 'psd,title.pimg,false', 'psd,&GetUIFile("title.pimg"),false')
t = rep1(t, 'CurrentLanguageUITag != "cn"', 'CurrentLanguageUITag != "cn" && CurrentLanguageUITag != "ko"')
t = rep1(t, '@subtitle/layer,\tCurrentLanguageUITag == "cn"', '@subtitle/layer,\tCurrentLanguageUITag == "cn" || CurrentLanguageUITag == "ko"')
t = rep1(t, '@title/layer,\tCurrentLanguageUITag == "cn"', '@title/layer,\tCurrentLanguageUITag == "cn" || CurrentLanguageUITag == "ko"')
add_text('title.func', t, 0)
# 언어 이름표: lang_ko 상태를 추가(같은 "中文" 레이어). 실제 그림은 ko_core.tjs의 훅이 kolabel_*.func에서 골라 씀
t = src('langselect.func')
a = 'ui,表示言語/Sub/text_check/中文,\t@language:lang_cn\r\n'
t = rep1(t, a, a + a.replace('lang_cn', 'lang_ko'))
add_text('langselect.func', t, 0)
t = src('conf_1display.func')
a = 'ui,tabs/画面表示/表示言語/Sub/text_check/中文,\t\t@language:lang_cn\r\n'
t = rep1(t, a, a + a.replace('lang_cn', 'lang_ko'))
add_text('conf_1display.func', t, 0)
add_text('kolabel_conf.func', 'psd,&KoLabelPsd("config")\r\nui,tabs/画面表示/表示言語/Sub/text_check/中文,\t\t@language:lang_alt\r\n', 0)
add_text('kolabel_ls.func', 'psd,langselect_ko\r\nui,表示言語/Sub/text_check/中文,\t@language:lang_alt\r\n', 0)


def extra_ko(raw, h):
    """EXTRA 머리글의 "エクストラ" → "엑스트라" (중국어 그룹 title 레이어, extra_ko.pimg에서만 씀)"""
    import json, tempfile
    import pimg_build as B, pimg_dump, tlg5
    import numpy as np
    from PIL import Image
    k = json.load(open(os.path.join(KEYS, 'ui_keys.json'), encoding='utf-8'))['extra.pimg']; assert k['h'] == h
    plain = krcrypt.apply(raw, h, k['kh'], k['kb'])
    d = tempfile.mkdtemp(); p = os.path.join(d, 'x.pimg'); open(p, 'wb').write(plain)
    pimg_dump.dump(p, os.path.join(d, 'dump'))
    L = json.load(open(os.path.join(d, 'dump', 'layers.json'), encoding='utf-8'))
    ri = [l for l in L['layers'] if l.get('layer_id') == 11882][0]['res']
    img = np.array(Image.open(os.path.join(IMG, 'extra_title_ko.png')).convert('RGBA'))
    out, info = B.build(raw, plain, k['kh'], k['kb'], h, {ri: tlg5.encode(img)})
    return out

# 7) 그림 UI(pimg): v1.0.0에서 한국어로 만든 pimg를 _ko 이름으로 (원래 해시 그대로)
for new, old in [('config_ko.pimg', 'config_cn.pimg'), ('dialog_ko.pimg', 'dialog_cn.pimg'),
                 ('file_common_ko.pimg', 'file_common_cn.pimg'), ('file_edit_ko.pimg', 'file_edit_cn.pimg'),
                 ('backlog_ko.pimg', 'backlog.pimg'), ('extra_ko.pimg', 'extra.pimg'), ('information_ko.pimg', 'information.pimg'),
                 ('title_ko.pimg', 'title.pimg'), ('langselect_ko.pimg', 'langselect.pimg'),
                 ('config_kolabel_jp.pimg', 'config_jp.pimg'), ('config_kolabel_en.pimg', 'config.pimg')]:
    raw, h = V[old]
    if new == 'extra_ko.pimg': raw = extra_ko(raw, h)
    files.append((new, raw, h))


# 8) SD 이벤트 그림: 효과음 겹침 그림 2장 + 글자가 박힌 CG 5장(images/v11, draw_images.py / draw_cg.py)
SD = IMG
for fn in ('sd103あるねc漫符1_ko.png', 'sd104アルネd漫符2_ko.png', 'sd103b2_ko.png', 'sd103c_ko.png',
           'sd104d_ko.png', 'sd104e_ko.png', 'sd104背景e_ko.png'):
    fp = os.path.join(SD, fn)
    # 원본 CG 거의 그대로인 그림 5장은 저장소에 넣지 않음: draw_cg.py로 게임 원본에서 만들어 둘 것
    assert os.path.exists(fp), fn + ' 없음: python -X utf8 tools/v11/draw_cg.py <원본 그림 폴더> 먼저 실행'
    d, h = enc_donor(open(fp, 'rb').read(), 3); files.append((fn, d, h))

# 시험용: v1.0.0이 바꾼 원본 파일을 patch4에서 원래대로
if TEST:
    have = {f[0] for f in files}
    for n in V:
        if n in have: continue
        try: raw, h, a = find(n)
        except KeyError: continue  # v1.0.0이 새로 만든 파일(원본 없음)은 그대로 둬도 v1.1에서 안 씀
        files.append((n, raw, h))

names = [f[0] for f in files]; assert len(names) == len(set(names))
write(OUT, files)
print('built', OUT, os.path.getsize(OUT), len(files), 'files')
