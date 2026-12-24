"""Galaxy Nights chapter files: LZDATA/TDATA .LPC (command list) + .LDT (data). See NOTES.md.
Record = u8, u8 op, u8 size, u8 flag, u16 x, u16 size of the record before, payload."""
import glob, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lz, paths
import numpy as np
BASE = os.path.join(paths.DISCDIR, "COBRA_GN")
NAMES = [os.path.basename(f)[:-4] for f in sorted(glob.glob(BASE + "/LZDATA/*.LPC")) + sorted(glob.glob(BASE + "/TDATA/*.LPC"))]

def path(n, ext): return os.path.join(BASE, "TDATA" if n[0] == "T" else "LZDATA", n + ext)
def load(n): return open(path(n, ".LPC"), "rb").read(), open(path(n, ".LDT"), "rb").read()

def recs(c):
    o = 0
    while o + 8 <= len(c):
        a, op, sz, fl, x, pv = struct.unpack_from("<BBBBHH", c, o)
        yield o, op, x, c[o + 8:o + sz]; o += sz

def blob(d, p):
    """payload of 0x21 / 0x1c / 0x23: u16 compressed, u16 1 KB slots, u32 sector, u32 size"""
    z, s, off, u = struct.unpack("<HHII", p[:12]); return lz.unpack_blocks(d, off * 2048) if z else d[off * 2048:off * 2048 + u]

def pages(n):
    """-> list of dict(no, name, label, frames[(x, y, w words, h, clut, map)], pics [payload], panels [dict(no, rec, bg payload, tex [(index, payload, record offset)], cmds)])"""
    c, d = load(n); P = []
    for o, op, x, p in recs(c):
        if op == 5:
            _, off, size = struct.unpack_from("<III", p); h = d[off * 2048:off * 2048 + size]; F = []
            for k in range((size - 512) // 784):
                q = 512 + 784 * k; F.append((*struct.unpack_from("<4H", h, q), np.frombuffer(h, "<u2", 256, q + 16), h[q + 528:q + 784]))
            P.append(dict(no=x, name=p[12:28].split(b"\0")[0].decode(), label=p[32:40].split(b"\0")[0].decode(), clut=np.frombuffer(h, "<u2", 256), frames=F, pics=[], panels=[], cmds=[]))
        elif op == 0x21 and P: P[-1]["pics"].append(p)
        elif op == 0x0a and P: P[-1]["panels"].append(dict(no=len(P[-1]["panels"]), rec=o, tex=[], cmds=[], bg=None))
        elif op == 0x1c: P[-1]["panels"][-1]["bg"] = p
        elif op == 0x23: P[-1]["panels"][-1]["tex"].append((x, p, o))
        elif P: (P[-1]["panels"][-1]["cmds"] if P[-1]["panels"] else P[-1]["cmds"]).append((o, op, x, p))
    return P, d

def tim(o, p=0):
    """-> flags, clut rect, clut, image rect, index array"""
    fl = o[p + 4]; j = p + 8; cl = cr = None
    if fl & 8:
        n, x, y, w, h = struct.unpack_from("<IHHHH", o, j); cl = np.frombuffer(o, "<u2", w * h, j + 12); cr = (x, y, w, h); j += n
    n, x, y, w, h = struct.unpack_from("<IHHHH", o, j)
    a = np.frombuffer(o, "u1", w * 2 * h, j + 12).reshape(h, w * 2)
    if fl & 3 == 0: a = np.stack([a & 15, a >> 4], -1).reshape(h, w * 4)
    return fl, cr, cl, (x, y, w, h), a, j + n

def rgb(cl, a):
    r = cl[a].astype(int)
    return np.stack([(r & 31) << 3, (r >> 5 & 31) << 3, (r >> 10 & 31) << 3], -1).astype("u1")
