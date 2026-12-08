# pimg(PSB) 레이어 그림 교체: 원래 암호문은 그대로 두고, 새 TLG 덩어리와 새 덩어리 위치/길이 배열을 파일 끝에 붙인 뒤
# 머리(0x18, 0x1C, 0x28 체크섬)만 바꾼다. 원래 해시·키 유지.
#  - 머리 바이트는 "원래 암호문 ^ (원래 평문 ^ 새 평문)" 으로 고쳐서 특수 XOR 위치여도 안전하게 바뀜
#    (원래 평문은 ui_src의 고친 평문 = 체크섬이 맞는 것)
#  - 붙인 부분은 원래 파일 크기(>64KB) 뒤라 특수 XOR이 없음 → kb로 암호화
#  - 레이어 폭 수정(widen)은 값 바이트를 같은 방식(차이 XOR)으로 제자리 수정
import sys, os, json, struct, zlib
sys.path.insert(0, os.path.dirname(__file__))
import psb as P, psbpos, tlg5, krcrypt
from PIL import Image
import numpy as np

def enc_arr(vals, w=4):
    n = len(vals); nb = max(1, (n.bit_length() + 7) // 8)
    return bytes([0x0C + nb]) + n.to_bytes(nb, 'little') + bytes([0x0C + w]) + b''.join(v.to_bytes(w, 'little') for v in vals)

def check_chunks(x, size):
    """덩어리 배열이 앞뒤로 이어지는지(복호 오류 없는지) 확인"""
    offs, lens = x.chunkoffs, x.chunklens
    assert len(offs) == len(lens)
    order = sorted(range(len(offs)), key=lambda i: offs[i])
    bad = []
    for a, b in zip(order, order[1:]):
        if offs[a] + lens[a] > offs[b]: bad.append((a, b))
    last = order[-1]
    if x.o_chunkdata + offs[last] + lens[last] > size: bad.append(('end', last))
    return bad

def build(raw, plain, kh, kb, h, repl, widen=None, maxlen_check=True):
    """raw: 원래 암호문, plain: 고친 원래 평문, repl: {res_idx: TLG bytes 또는 RGBA ndarray}, widen: {layer_id: new_width}
    새 TLG 덩어리는 파일 끝에 붙이고, 덩어리 위치/길이 배열은 제자리(같은 폭)에서 값만 바꿈. 머리는 그대로.
    (배열을 파일 끝으로 옮기면 게임이 시작 중 꺼짐 — 2026-11-30 시험)"""
    assert len(raw) == len(plain)
    x = P.PSB(plain)
    bad = check_chunks(x, len(plain)); assert not bad, ('chunk array 이상', bad)
    def arrinfo(p):
        nb = plain[p] - 0x0C; cnt = int.from_bytes(plain[p+1:p+1+nb], 'little'); w = plain[p+1+nb] - 0x0C
        return p + 2 + nb, w, cnt
    po, wo, co = arrinfo(x.o_chunkoff); pl, wl, cl = arrinfo(x.o_chunklen)
    newp = bytearray(plain); tail = bytearray(); base = len(plain)
    for ri in sorted(repl):
        v = repl[ri]; blob = v if isinstance(v, (bytes, bytearray)) else tlg5.encode_lz(v)
        off = base + len(tail) - x.o_chunkdata
        assert off < 256 ** wo, ('offset width', ri, off, wo)
        assert len(blob) < 256 ** wl, ('length width', ri, len(blob), wl)
        newp[po + ri*wo: po + (ri+1)*wo] = off.to_bytes(wo, 'little')
        newp[pl + ri*wl: pl + (ri+1)*wl] = len(blob).to_bytes(wl, 'little')
        tail += blob
    for lid, w in (widen or {}).items():
        p = psbpos.layer_value_pos(x, lid, 'width')
        assert newp[p] == 5 and 0 < w < 128, (lid, newp[p])
        newp[p + 1] = w
    cipher = bytearray(raw)
    changed = [i for i in range(len(plain)) if plain[i] != newp[i]]
    for i in changed: cipher[i] ^= plain[i] ^ newp[i]
    out = bytes(cipher) + krcrypt.apply(bytes(tail), h, kh, kb, offset=base)
    return out, dict(changed=changed, size=len(out), nrepl=len(repl), arr=(po, wo, pl, wl))

def load_repl(dumpdir, kodir):
    L = json.load(open(f'{dumpdir}/layers.json'))
    by = {str(l['layer_id']): l for l in L['layers']}
    repl = {}; ids = {}
    for f in sorted(os.listdir(kodir)):
        if not f.endswith('.png'): continue
        l = by[f[:-4]]; ri = l['res']
        assert ri not in repl, ('같은 res를 두 레이어가 씀', f, ri)
        repl[ri] = np.array(Image.open(f'{kodir}/{f}').convert('RGBA')); ids[ri] = int(f[:-4])
    return repl, ids
