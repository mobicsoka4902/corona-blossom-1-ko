def boundary(h): return 0x55e + (h & 0x24a)
def apply(data, h, kh, kb, offset=0):
    L=boundary(h); out=bytearray(data)
    tk=bytes([kh])*256; tb=bytes([kb])*256
    a=max(0,min(len(out),L-offset))
    if a: out[:a]=bytes(x^kh for x in out[:a])
    if a<len(out):
        import numpy as np
        arr=np.frombuffer(bytes(out[a:]),dtype=np.uint8)^kb
        out[a:]=arr.tobytes()
    return bytes(out)
