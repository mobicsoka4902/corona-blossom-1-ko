# 특수 XOR로 몇 바이트 깨진 PNG를 CRC로 찾아 고침 (덩어리당 1바이트 오류 가정)
import struct, zlib, sys, numpy as np

POLY = 0xEDB88320
def _step_zero(reg):  # 0 바이트 하나 처리 (reflected CRC, 레지스터 벡터)
    for _ in range(8):
        reg = np.where(reg & 1, (reg >> 1) ^ POLY, reg >> 1)
    return reg

def find_single(data, stored):
    """data: chunk type+payload. crc32(data) != stored 일 때 1바이트 오류 위치·값 찾기"""
    n = len(data)
    D = zlib.crc32(data) ^ stored
    # e 메시지(위치 p에 v, 나머지 0)의 crc 차이 = raw register of v followed by (n-1-p) zero bytes
    reg = np.arange(256, dtype=np.uint64)
    reg = _step_zero(reg)          # v 바이트 처리 (reg = v xor 0 → 8 shifts)
    # 위 처리: raw crc of single byte v with init 0 = table[v]
    for k in range(n):             # k = 뒤따르는 0 바이트 수
        hit = np.nonzero(reg == D)[0]
        if len(hit):
            p = n - 1 - k; v = int(hit[0])
            return p, v
        reg = _step_zero(reg)
    return None

def repair(png):
    d = bytearray(png); p = 8; fixes = []
    while p + 12 <= len(d):
        ln = struct.unpack('>I', d[p:p + 4])[0]
        if p + 12 + ln > len(d): return None, fixes + ['badlen@%d' % p]
        body = bytes(d[p + 4:p + 8 + ln]); stored = struct.unpack('>I', d[p + 8 + ln:p + 12 + ln])[0]
        if zlib.crc32(body) != stored:
            r = find_single(body, stored)
            if r is None: return None, fixes + ['unfixable@%d' % p]
            q, v = r; d[p + 4 + q] ^= v; fixes.append((p + 4 + q, v))
        if body[:4] == b'IEND': break
        p += 12 + ln
    return bytes(d), fixes

if __name__ == '__main__':
    for fn in sys.argv[1:]:
        b = open(fn, 'rb').read(); out, fx = repair(b); print(fn, fx)
        if out: open(fn, 'wb').write(out)
