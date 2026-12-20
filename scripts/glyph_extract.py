#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 TrueType 字体里抠出单个汉字的矢量轮廓（只依赖标准库）。"""
import struct, sys, json


def u16(b, o): return struct.unpack_from('>H', b, o)[0]
def i16(b, o): return struct.unpack_from('>h', b, o)[0]
def u32(b, o): return struct.unpack_from('>I', b, o)[0]


class Font:
    def __init__(self, path):
        self.b = open(path, 'rb').read()
        n = u16(self.b, 4)
        self.tab = {}
        for i in range(n):
            o = 12 + i * 16
            tag = self.b[o:o + 4].decode('latin1')
            off, ln = u32(self.b, o + 8), u32(self.b, o + 12)
            self.tab[tag] = (off, ln)
        bh = self.tab['head'][0]
        self.upem = u16(self.b, bh + 18)
        self.loca_long = i16(self.b, bh + 50) == 1
        self.num_glyphs = u16(self.b, self.tab['maxp'][0] + 4)
        self._cmap()

    def _cmap(self):
        base = self.tab['cmap'][0]
        n = u16(self.b, base + 2)
        self.map = {}
        for i in range(n):
            pid, eid, off = u16(self.b, base + 4 + i * 8), u16(self.b, base + 6 + i * 8), u32(self.b, base + 8 + i * 8)
            p = base + off
            fmt = u16(self.b, p)
            if fmt == 4 and pid in (3, 0) and eid in (1, 0, 10, 3):
                self._cmap4(p)
        if not self.map:  # 退而求其次：任意 format 4
            for i in range(n):
                p = base + u32(self.b, base + 8 + i * 8)
                if u16(self.b, p) == 4:
                    self._cmap4(p)
                    break

    def _cmap4(self, p):
        segx2 = u16(self.b, p + 6)
        seg = segx2 // 2
        end = p + 14
        start = end + segx2 + 2
        delta = start + segx2
        rng = delta + segx2
        for i in range(seg):
            e = u16(self.b, end + i * 2)
            s = u16(self.b, start + i * 2)
            d = i16(self.b, delta + i * 2)
            ro = u16(self.b, rng + i * 2)
            if s > e:
                continue
            for c in range(s, min(e, 0xFFFF) + 1):
                if ro == 0:
                    g = (c + d) & 0xFFFF
                else:
                    gp = rng + i * 2 + ro + (c - s) * 2
                    if gp + 2 > len(self.b):
                        continue
                    g = u16(self.b, gp)
                    if g:
                        g = (g + d) & 0xFFFF
                if g and c not in self.map:
                    self.map[c] = g

    def glyph_offset(self, gid):
        loca = self.tab['loca'][0]
        if self.loca_long:
            return u32(self.b, loca + gid * 4), u32(self.b, loca + gid * 4 + 4)
        return u16(self.b, loca + gid * 2) * 2, u16(self.b, loca + gid * 2 + 2) * 2

    def glyph_contours(self, gid, depth=0):
        """返回 [[(x,y,on), ...], ...]，坐标为字体单位（y 向上）。"""
        glyf = self.tab['glyf'][0]
        a, b = self.glyph_offset(gid)
        if a == b:
            return []
        p = glyf + a
        ncont = i16(self.b, p)
        if ncont < 0:  # 复合字形
            if depth > 5:
                return []
            out = []
            q = p + 10
            more = True
            while more:
                flags = u16(self.b, q)
                g = u16(self.b, q + 2)
                q += 4
                args = []
                if flags & 1:      # ARG_1_AND_2_ARE_WORDS
                    if flags & 2:
                        args = [i16(self.b, q), i16(self.b, q + 2)]
                    else:
                        args = [u16(self.b, q), u16(self.b, q + 2)]
                    q += 4
                else:
                    if flags & 2:
                        args = [struct.unpack_from('>b', self.b, q)[0], struct.unpack_from('>b', self.b, q + 1)[0]]
                    else:
                        args = [self.b[q], self.b[q + 1]]
                    q += 2
                dx, dy = args
                a11 = a22 = 1.0
                a12 = a21 = 0.0
                if flags & 8:
                    a11 = a22 = i16(self.b, q) / 16384.0
                    q += 2
                elif flags & 0x40:
                    a11 = i16(self.b, q) / 16384.0
                    a22 = i16(self.b, q + 2) / 16384.0
                    q += 4
                elif flags & 0x80:
                    a11 = i16(self.b, q) / 16384.0
                    a12 = i16(self.b, q + 2) / 16384.0
                    a21 = i16(self.b, q + 4) / 16384.0
                    a22 = i16(self.b, q + 6) / 16384.0
                    q += 8
                sub = self.glyph_contours(g, depth + 1)
                for c in sub:
                    out.append([(a11 * x + a12 * y + dx, a21 * x + a22 * y + dy, on) for (x, y, on) in c])
                more = bool(flags & 0x20)  # MORE_COMPONENTS
            return out
        ends = [u16(self.b, p + 10 + i * 2) for i in range(ncont)]
        npts = (ends[-1] + 1) if ends else 0
        q = p + 10 + ncont * 2
        insl = u16(self.b, q); q += 2 + insl
        flags = []
        while len(flags) < npts:
            f = self.b[q]; q += 1
            flags.append(f)
            if f & 8:
                r = self.b[q]; q += 1
                flags.extend([f] * r)
        flags = flags[:npts]
        xs, v = [], 0
        for f in flags:
            if f & 2:
                d = self.b[q]; q += 1
                v += d if (f & 16) else -d
            elif not (f & 16):
                v += i16(self.b, q); q += 2
            xs.append(v)
        ys, v = [], 0
        for f in flags:
            if f & 4:
                d = self.b[q]; q += 1
                v += d if (f & 32) else -d
            elif not (f & 32):
                v += i16(self.b, q); q += 2
            ys.append(v)
        pts = [(xs[i], ys[i], bool(flags[i] & 1)) for i in range(npts)]
        out, s = [], 0
        for e in ends:
            out.append(pts[s:e + 1]); s = e + 1
        return out


def contours_to_path(contours, scale=1.0, ox=0.0, oy=0.0, upem=1000, box=None):
    """把轮廓变成 SVG path（y 翻转，可缩放并居中到 box=[w,h,x,y]）。"""
    xs = [x for c in contours for (x, y, _) in c]
    ys = [y for c in contours for (x, y, _) in c]
    if not xs:
        return ''
    if box:
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        k = min(box[0] / max(1e-6, x1 - x0), box[1] / max(1e-6, y1 - y0))
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        tx, ty = box[2] + box[0] / 2.0, box[3] + box[1] / 2.0
        T = lambda x, y: (tx + (x - cx) * k, ty - (y - cy) * k)
    else:
        T = lambda x, y: (ox + x * scale, oy - y * scale)
    out = []
    for c in contours:
        if len(c) < 2:
            continue
        n = len(c)
        # 起点：优先取第一个 on-curve 点；若全为 off，则用两点的中点作起点
        idx = next((i for i, q in enumerate(c) if q[2]), None)
        if idx is None:
            a, b = c[0], c[1]
            start = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            ctrl = None
            seq = [c[0], c[1]] + c[2:]
        else:
            start = (c[idx][0], c[idx][1])
            ctrl = None
            seq = [c[(idx + t) % n] for t in range(1, n)]
        out.append('M %.2f %.2f' % T(*start))
        for q in seq:
            x, y, on = q
            if on:
                if ctrl is not None:
                    out.append('Q %.2f %.2f %.2f %.2f' % (T(*ctrl) + T(x, y)))
                    ctrl = None
                else:
                    out.append('L %.2f %.2f' % T(x, y))
            else:
                if ctrl is not None:
                    mid = ((ctrl[0] + x) / 2.0, (ctrl[1] + y) / 2.0)
                    out.append('Q %.2f %.2f %.2f %.2f' % (T(*ctrl) + T(*mid)))
                ctrl = (x, y)
        if ctrl is not None:
            out.append('Q %.2f %.2f %.2f %.2f' % (T(*ctrl) + T(*start)))
        out.append('Z')
    return ' '.join(out)


if __name__ == '__main__':
    font_path, text, out = sys.argv[1], sys.argv[2], sys.argv[3]
    box = (float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])) if len(sys.argv) > 7 else None
    f = Font(font_path)
    cp = ord(text[0])
    gid = f.map.get(cp)
    if not gid:
        sys.exit('glyph not found for U+%04X' % cp)
    cs = f.glyph_contours(gid)
    d = contours_to_path(cs, upem=f.upem, box=box)
    print('glyph id', gid, 'contours', len(cs), 'path chars', len(d), 'upem', f.upem, file=sys.stderr)
    open(out, 'w', encoding='utf-8').write(d)
