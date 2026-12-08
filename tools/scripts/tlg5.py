# TLG5 디코더/인코더 (KiriKiri). 인코더는 압축 없이 raw 블록으로 씀(엔진이 그대로 읽음)
import struct
import numpy as np

MAGIC = b'TLG5.0\x00raw\x1a'

def _lzss(src, size, text, r):
    out = bytearray(size); o = 0; i = 0; flags = 0
    n = len(src)
    while o < size:
        flags >>= 1
        if not (flags & 0x100):
            flags = src[i] | 0xff00; i += 1
        if flags & 1:
            b0 = src[i]; b1 = src[i+1]; i += 2
            mpos = b0 | ((b1 & 0x0f) << 8); mlen = (b1 >> 4) + 3
            if mlen == 18: mlen += src[i]; i += 1
            for _ in range(mlen):
                c = text[mpos]; out[o] = c; o += 1; text[r] = c
                mpos = (mpos + 1) & 0xfff; r = (r + 1) & 0xfff
                if o >= size: break
        else:
            c = src[i]; i += 1; out[o] = c; o += 1; text[r] = c; r = (r + 1) & 0xfff
    return bytes(out), r

def decode(data):
    assert data[:11] == MAGIC, data[:11]
    colors = data[11]; w, h, bh = struct.unpack_from('<III', data, 12)
    nblk = (h + bh - 1) // bh
    p = 24 + 4 * nblk
    text = bytearray(4096); r = 0
    img = np.zeros((h, w, 4), np.uint8); img[..., 3] = 255
    prev = np.zeros((w, 4), np.uint8)
    for b in range(nblk):
        rows = min(bh, h - b * bh)
        planes = []
        for c in range(colors):
            mark = data[p]; sz = struct.unpack_from('<I', data, p + 1)[0]; p += 5
            chunk = data[p:p + sz]; p += sz
            if mark == 0: buf, r = _lzss(chunk, w * rows, text, r)
            else: buf = bytes(chunk)
            planes.append(np.frombuffer(buf, np.uint8).reshape(rows, w).astype(np.int32))
        for y in range(rows):
            g = planes[1][y]
            cb = (planes[0][y] + g) & 255; cr = (planes[2][y] + g) & 255
            ca = planes[3][y] if colors == 4 else np.zeros(w, np.int32)
            acc = np.stack([np.cumsum(cb), np.cumsum(g), np.cumsum(cr), np.cumsum(ca)], 1) & 255
            line = (prev.astype(np.int32) + acc) & 255
            if colors == 3: line[:, 3] = 255
            prev = line.astype(np.uint8)
            img[b * bh + y] = prev
    rgba = img[..., [2, 1, 0, 3]].copy()  # BGRA -> RGBA
    return rgba

import ctypes, os as _os
_lib = None
def _getlib():
    global _lib
    if _lib is None:
        _lib = ctypes.CDLL(_os.path.join(_os.path.dirname(__file__), '..', 'native', 'libtlglzss.so'))
        _lib.ctx_new.restype = ctypes.c_void_p; _lib.ctx_new.argtypes = [ctypes.c_long]
        _lib.ctx_free.argtypes = [ctypes.c_void_p]
        _lib.compress.restype = ctypes.c_int
        _lib.compress.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p]
    return _lib

def encode_lz(rgba, blockheight=4):
    """LZSS 압축 TLG5 (링은 이미지 전체에서 이어짐, 블록/채널 모두 mark=0)"""
    lib = _getlib()
    rgba = np.asarray(rgba, np.uint8); h, w = rgba.shape[:2]
    bgra = rgba[..., [2, 1, 0, 3]].astype(np.int32)
    up = np.zeros_like(bgra); up[1:] = bgra[:-1]
    D = (bgra - up) & 255
    d = D.copy(); d[:, 1:] = (D[:, 1:] - D[:, :-1]) & 255
    g = d[..., 1]
    planes = [(d[..., 0] - g) & 255, g, (d[..., 2] - g) & 255, d[..., 3]]
    nblk = (h + blockheight - 1) // blockheight
    ctx = lib.ctx_new(w * h * 4 + 16)
    blocks = []
    try:
        for b in range(nblk):
            y0 = b * blockheight; y1 = min(h, y0 + blockheight)
            bb = bytearray()
            for c in range(4):
                raw = planes[c][y0:y1].astype(np.uint8).tobytes()
                out = ctypes.create_string_buffer(len(raw) * 9 // 8 + 16)
                n = lib.compress(ctx, raw, len(raw), out)
                bb += bytes([0]) + struct.pack('<I', n) + out.raw[:n]
            blocks.append(bytes(bb))
    finally:
        lib.ctx_free(ctx)
    hdr = bytearray(MAGIC + bytes([4]) + struct.pack('<III', w, h, blockheight))
    for bb in blocks: hdr += struct.pack('<I', len(bb))
    for bb in blocks: hdr += bb
    return bytes(hdr)

def encode(rgba, blockheight=4):
    rgba = np.asarray(rgba, np.uint8); h, w = rgba.shape[:2]
    bgra = rgba[..., [2, 1, 0, 3]].astype(np.int32)
    up = np.zeros_like(bgra); up[1:] = bgra[:-1]
    D = (bgra - up) & 255
    d = D.copy(); d[:, 1:] = (D[:, 1:] - D[:, :-1]) & 255
    g = d[..., 1]
    planes = [(d[..., 0] - g) & 255, g, (d[..., 2] - g) & 255, d[..., 3]]
    nblk = (h + blockheight - 1) // blockheight
    blocks = []
    for b in range(nblk):
        y0 = b * blockheight; y1 = min(h, y0 + blockheight)
        bb = bytearray()
        for c in range(4):
            raw = planes[c][y0:y1].astype(np.uint8).tobytes()
            bb += bytes([1]) + struct.pack('<I', len(raw)) + raw
        blocks.append(bytes(bb))
    out = bytearray(MAGIC + bytes([4]) + struct.pack('<III', w, h, blockheight))
    for bb in blocks: out += struct.pack('<I', len(bb))
    for bb in blocks: out += bb
    return bytes(out)

if __name__ == '__main__':
    rng = np.random.default_rng(1)
    a = rng.integers(0, 256, (9, 7, 4), dtype=np.uint8)
    assert (decode(encode(a)) == a).all(); print('roundtrip ok')
    for shape in [(9,7,4),(65,270,4),(300,333,4)]:
        a = rng.integers(0, 4, shape, dtype=np.uint8); a[5:40, 10:60] = 200
        e = encode_lz(a); assert (decode(e) == a).all(), shape
        print('lz roundtrip ok', shape, len(e), 'raw', len(encode(a)))
