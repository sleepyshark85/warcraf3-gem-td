"""Lossless read/write of WC3 object files (w3u/w3a format v2)."""
import struct


class Obj:
    def __init__(self, orig, new, mods):
        self.orig, self.new, self.mods = orig, new, mods  # mods: list of [fid, type, lvl, data, value, end]

    @property
    def id(self):
        return self.new if self.new != '\0\0\0\0' else self.orig

    def get(self, fid, lvl=0, default=None):
        for m in self.mods:
            if m[0] == fid and m[2] == lvl:
                return m[4]
        return default

    def set(self, fid, value, lvl=0, typ=None, data=0):
        for m in self.mods:
            if m[0] == fid and m[2] == lvl:
                m[4] = value
                return
        if typ is None:
            typ = 0 if isinstance(value, int) else 1 if isinstance(value, float) else 3
        self.mods.append([fid, typ, lvl, data, value, b'\0\0\0\0'])


class ObjFile:
    def __init__(self, data, has_levels):
        self.lv = has_levels
        p = 0

        def I():
            nonlocal p
            v = struct.unpack_from('<i', data, p)[0]; p += 4; return v

        def R(n):
            nonlocal p
            v = data[p:p + n]; p += n; return v

        self.ver = I()
        assert self.ver == 2, self.ver
        self.tables = []
        for _ in range(2):
            objs = []
            for _ in range(I()):
                orig = R(4).decode('latin1'); new = R(4).decode('latin1')
                mods = []
                for _ in range(I()):
                    fid = R(4).decode('latin1'); t = I()
                    lvl = data_ = 0
                    if has_levels:
                        lvl = I(); data_ = I()
                    if t == 0:
                        v = I()
                    elif t in (1, 2):
                        v = struct.unpack_from('<f', data, p)[0]; p += 4
                    else:
                        e = data.index(b'\0', p); v = data[p:e].decode('utf-8'); p = e + 1
                    mods.append([fid, t, lvl, data_, v, R(4)])
                objs.append(Obj(orig, new, mods))
            self.tables.append(objs)
        assert p == len(data), (p, len(data))

    def all(self):
        return self.tables[0] + self.tables[1]

    def by_id(self):
        return {o.id: o for o in self.all()}

    def dump(self):
        out = [struct.pack('<i', self.ver)]
        for objs in self.tables:
            out.append(struct.pack('<i', len(objs)))
            for o in objs:
                out.append(o.orig.encode('latin1') + o.new.encode('latin1') + struct.pack('<i', len(o.mods)))
                for fid, t, lvl, d, v, end in o.mods:
                    out.append(fid.encode('latin1') + struct.pack('<i', t))
                    if self.lv:
                        out.append(struct.pack('<ii', lvl, d))
                    if t == 0:
                        out.append(struct.pack('<i', int(v)))
                    elif t in (1, 2):
                        out.append(struct.pack('<f', float(v)))
                    else:
                        out.append(v.encode('utf-8') + b'\0')
                    out.append(end)
        return b''.join(out)
