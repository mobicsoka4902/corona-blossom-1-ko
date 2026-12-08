# build/ui 결과 되읽기 검증: 복호 → (알려진 특수 위치만 고침) → PSB 파싱 → 바꾼 레이어는 ui_ko와 픽셀 일치, 안 바꾼 레이어는 원본과 일치
import sys, os, json, zlib, struct
sys.path.insert(0, os.path.dirname(__file__))
import krcrypt, psb as P, psbpos, tlg5
import numpy as np
from PIL import Image
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
K = json.load(open('ui_src/keys.json')); man = json.load(open('build/ui/manifest.json'))
def verify(nm, data, quick=False):
    k = K[nm]; m = man[nm]; probs = []
    d = bytearray(krcrypt.apply(data, k['h'], k['kh'], k['kb']))
    plain = open(f'ui_src/{nm}', 'rb').read()
    for i in m['special_fixed']: d[i] = plain[i] if i not in m['changed'] else d[i]
    if zlib.adler32(bytes(d[8:0x28])) != struct.unpack_from('<I', d, 0x28)[0]: probs.append('checksum')
    # 원래 길이 안에서 바뀐 바이트가 예상한 곳뿐인지
    diff = [i for i in range(len(plain)) if d[i] != plain[i]]
    if sorted(diff) != sorted(m['changed']): probs.append(('diff', diff[:20]))
    x = P.PSB(bytes(d))
    L = json.load(open(f"ui_dump/{m['dir']}/layers.json"))['layers']
    ids = {int(r): i for r, i in m['ids'].items()}
    n_ok = n_same = 0; unreadable = []
    for l in L:
        if 'res' not in l: continue
        ri = l['res']; s = x.o_chunkdata + x.chunkoffs[ri]; blob = bytes(d[s:s + x.chunklens[ri]])
        if ri in ids:
            img = tlg5.decode(blob); ko = np.array(Image.open(f"ui_ko/{m['dir']}/{ids[ri]}.png").convert('RGBA'))
            if img.shape != ko.shape or (img != ko).any(): probs.append(('repl mismatch', ids[ri]))
            else: n_ok += 1
            try: w = x.val(psbpos.layer_value_pos(x, ids[ri], 'width')); hh = x.val(psbpos.layer_value_pos(x, ids[ri], 'height'))
            except KeyError: w, hh = l['width'], l['height']; unreadable.append(ids[ri])  # 우리 쪽 복호가 깨진 사전(엔진은 정상)
            if (w, hh) != (img.shape[1], img.shape[0]): probs.append(('size', ids[ri], w, hh, img.shape[:2]))
        elif not quick and 'png' in l:
            o = x.chunkoffs[ri]; po = P.PSB(plain)
            if o != po.chunkoffs[ri] or x.chunklens[ri] != po.chunklens[ri]: probs.append(('moved', l['layer_id']))
            else: n_same += 1
    if unreadable: print('  (레이어 사전을 우리 복호로 못 읽어 덤프 값으로 비교:', unreadable, ')')
    return probs, n_ok, n_same, len(ids)
if __name__ == '__main__':
    tot = 0
    for nm in man:
        data = open(f'build/ui/{nm}', 'rb').read()
        probs, ok, same, n = verify(nm, data)
        tot += len(probs); print(nm, 'replaced ok', ok, '/', n, 'untouched same', same, 'problems', probs)
    print('TOTAL_PROBLEMS', tot)
