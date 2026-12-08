"""Replace files inside an existing (protected) map MPQ without repacking it.

New file data is appended after the existing blocks; the hash table and block
table are rewritten after it and the header is updated. Everything else in the
archive is copied byte for byte.
"""
import struct, zlib
from mpq import MPQ, h, dec

def enc(data, key):
    n = len(data) // 4
    v = struct.unpack('<%dI' % n, data[:n * 4]); s2 = 0xEEEEEEEE; out = []
    from mpq import CT
    for x in v:
        s2 = (s2 + CT[0x400 + (key & 0xFF)]) & 0xFFFFFFFF
        y = (x ^ (key + s2)) & 0xFFFFFFFF; out.append(y)
        key = ((((~key) << 0x15) + 0x11111111) | (key >> 0x0B)) & 0xFFFFFFFF
        s2 = (x + s2 + (s2 << 5) + 3) & 0xFFFFFFFF
    return struct.pack('<%dI' % n, *out) + data[n * 4:]

def patch(src, dst, files, header=None):
    """header: optional (old, new) bytes replaced in the 512-byte map header (same length)."""
    m = MPQ(src)
    off = m.o
    hdr = list(struct.unpack_from('<4sIIHHIIII', m.d, off))
    end = max(b[0] + b[1] for b in m.blk)          # end of last data block (relative)
    body = bytearray(m.d[off:off + end])
    blk = [list(b) for b in m.blk]
    for name, data in files.items():
        bi = m.find(name)
        assert bi is not None, name
        pos, csize, fsize, fl = blk[bi]
        assert fl & 0x10000 and not fl & 0x20000 and fl & 0x200 and not fl & 0x1000000, (name, hex(fl))
        assert len(data) <= m.ss, 'file larger than one sector'
        key = h(name.replace('/', '\\').split('\\')[-1], 3)
        comp = b'\x02' + zlib.compress(data, 9)
        if len(comp) >= len(data):
            comp = data
        sot = struct.pack('<II', 8, 8 + len(comp))
        blob = enc(sot, (key - 1) & 0xFFFFFFFF) + enc(comp, key)
        newpos = len(body)
        body += blob
        blk[bi] = [newpos, len(blob), len(data), fl]
    hash_pos = len(body)
    ht = b''.join(struct.pack('<IIHHI', *e) for e in m.hash)
    body += enc(ht, h('(hash table)', 3))
    blk_pos = len(body)
    bt = b''.join(struct.pack('<IIII', *b) for b in blk)
    body += enc(bt, h('(block table)', 3))
    hdr[2] = len(body); hdr[5] = hash_pos; hdr[6] = blk_pos; hdr[8] = len(blk)
    struct.pack_into('<4sIIHHIIII', body, 0, *hdr)
    pre = m.d[:off]
    if header:
        old, new = header
        assert len(old) == len(new) and pre.count(old) == 1, 'header name'
        pre = pre.replace(old, new)
    out = pre + bytes(body)
    open(dst, 'wb').write(out)
    # verify round trip
    v = MPQ(dst)
    for name, data in files.items():
        assert v.read(name) == data, name
    return len(out)
