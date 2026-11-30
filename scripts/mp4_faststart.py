"""Move an MP4's 'moov' box in front of 'mdat' (like ffmpeg -movflags +faststart / qt-faststart).
The audio/video data is copied byte for byte; only the box order changes and the chunk offsets
(stco/co64) are shifted. Usage: python3 scripts/mp4_faststart.py in.mp4 out.mp4"""
import struct, sys

def boxes(buf, start, end):
    i = start
    while i < end:
        size, typ = struct.unpack('>I4s', buf[i:i + 8]); hdr = 8
        if size == 1: size = struct.unpack('>Q', buf[i + 8:i + 16])[0]; hdr = 16
        elif size == 0: size = end - i
        yield typ.decode('latin1'), i, size, hdr
        i += size

CONTAINERS = {'moov', 'trak', 'mdia', 'minf', 'stbl', 'edts', 'dinf', 'udta'}

def shift(moov, delta):
    m = bytearray(moov)
    def walk(start, end):
        for typ, i, size, hdr in boxes(m, start, end):
            if typ in CONTAINERS:
                walk(i + hdr, i + size)
            elif typ == 'stco':
                n = struct.unpack('>I', m[i + hdr + 4:i + hdr + 8])[0]
                for k in range(n):
                    p = i + hdr + 8 + 4 * k
                    v = struct.unpack('>I', m[p:p + 4])[0] + delta
                    if v > 0xFFFFFFFF: raise SystemExit('offset overflow; needs co64')
                    m[p:p + 4] = struct.pack('>I', v)
            elif typ == 'co64':
                n = struct.unpack('>I', m[i + hdr + 4:i + hdr + 8])[0]
                for k in range(n):
                    p = i + hdr + 8 + 8 * k
                    m[p:p + 8] = struct.pack('>Q', struct.unpack('>Q', m[p:p + 8])[0] + delta)
    walk(0, len(m))  # moov itself is not a header here; walk its children
    return bytes(m)

def main(src, dst):
    buf = open(src, 'rb').read()
    top = list(boxes(buf, 0, len(buf)))
    names = [t for t, *_ in top]
    if 'moov' not in names or 'mdat' not in names: raise SystemExit('not a plain mp4')
    if names.index('moov') < names.index('mdat'):
        open(dst, 'wb').write(buf); print('already faststart'); return
    moov = next(b for b in top if b[0] == 'moov')
    t, i, size, hdr = moov
    body = shift(buf[i + hdr:i + size], size)  # everything after moov's new place moves by len(moov)
    new_moov = buf[i:i + hdr] + body
    out = bytearray()
    for typ, j, sz, h in top:
        if typ == 'moov': continue
        if typ == 'mdat': out += new_moov
        out += buf[j:j + sz]
    assert len(out) == len(buf)
    open(dst, 'wb').write(out)
    print('moved moov', size, 'bytes to the front')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
