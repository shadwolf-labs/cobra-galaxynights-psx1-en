"""Menu pictures in English -> work/new/COBRA_GN/TITLELPK.LPK, CONTLPK.LPK; previews captures/menus/.   python -X utf8 tools/menus.py
Both files: table of offset/size, plain LZSS, TIM pictures. TITLELPK 0-6 opening cards and title, 7-16 = CONTLPK 0-9 (the same).
The memory-card windows are put together from strips (sprite lists in TITLEANM.APK / CONTANM.APK, which stay untouched): each English
line is drawn where the window shows it and cut back into the strips. script/menus.json: window number -> lines."""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gn, lz, paths
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
D = os.path.join(paths.ROOT, "work", "disc", "COBRA_GN"); OUT = os.path.join(paths.ROOT, "work", "new", "COBRA_GN"); CAP = os.path.join(paths.ROOT, "captures", "menus")
SANS, SERIF = "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/timesbd.ttf"
WIN = {50: 11, 51: 11, 52: 13, 53: 13, 54: 12, 55: 12, 56: 12, 57: 12, 58: 14, 59: 12, 60: 12, 61: 12, 62: 12, 63: 15}

def table(d):
    n = struct.unpack_from("<I", d)[0] // 8; return [e for e in (struct.unpack_from("<II", d, 8 * k) for k in range(n)) if e[1]]

def sprites(d, k):
    o, s = struct.unpack_from("<II", d, 8 * k); n = struct.unpack_from("<H", d, o + 16)[0]
    if s != 20 + 44 * n: return []
    return [struct.unpack_from("<hh", d, o + 20 + 44 * i) + struct.unpack_from("<HH", d, o + 36 + 44 * i) + struct.unpack_from("<BB", d, o + 42 + 44 * i) for i in range(n)]

def plain(new):
    t = lz.best_parse(new); out = bytearray()
    for i in range(0, len(t), 8):
        f = 0; b = bytearray(1)
        for k, (p, s, n) in enumerate(t[i:i + 8]):
            if s is None: f |= 1 << k; b.append(new[p])
            else: r = (0xFEE + s) & 4095; b += bytes((r & 255, (r >> 8) << 4 | n - 3))
        b[0] = f; out += b
    return bytes(out)

def text(l, w, h, size, stretch, font=SANS, center=False):
    """0..1 coverage; stretch = how many dots wide a square is; made narrower if it doesn't fit"""
    S = 8; f = ImageFont.truetype(font, size * S); n = f.getlength(l) / S * stretch; k = min(1, (w - 1) / n)
    im = Image.new("L", (int(f.getlength(l)) + S, h * S)); ImageDraw.Draw(im).text((0, (h - size) * S // 2), l, 255, font=f)
    im = im.resize((max(1, round(im.width / S * stretch * k)), h), Image.BOX); a = np.zeros((h, w)); x = (w - im.width) // 2 if center else 0
    m = np.asarray(im, float)[:, :w] / 255; x = max(0, x); a[:, x:x + m.shape[1]] = m[:, :w - x]; return a

def nearest(cl, rgb, use):
    pal = gn.rgb(cl, np.array(use)[None])[0].astype(int); return np.array(use)[((rgb[:, :, None, :] - pal) ** 2).sum(-1).argmin(-1)]

def put(b, a):
    o = 8 + (struct.unpack_from("<I", b, 8)[0] if b[4] & 8 else 0) + 12; a = a.astype("u1").tobytes(); return b[:o] + a + b[o + len(a):]

def windows(T, T0, J, apk):
    """English lines cut into the text strips"""
    for k, m in WIN.items():
        L = J[str(k)]; _, _, cl, r, a0 = gn.tim(T0[m])[:5]; a = gn.tim(T[m])[4].copy(); S = [s for s in sprites(apk, k) if s[3] == 16]
        bg = np.bincount(a0[:16].ravel()).argmax(); use = [i for i in np.unique(a0[:64]) if max(gn.rgb(cl, np.array([[i]]))[0, 0]) - min(gn.rgb(cl, np.array([[i]]))[0, 0]) < 60]
        rows = sorted({s[1] for s in S})
        for y in rows:
            R = [s for s in S if s[1] == y]
            if m == 13 and y == 56:                                         # Yes / No, plain or chosen
                for dx, _, w, h, u, v in R:
                    t = text("Yes" if w == 64 else "No", w, 16, 13, 1.75, center=True); on = (k == 52) == (w == 64)
                    pen, back = ((16, 16, 40), (192, 192, 224)) if on else ((192, 192, 224), (0, 0, 0))
                    a[v:v + 16, u:u + w] = nearest(cl, np.array(back) + (np.array(pen) - back) * t[..., None], use)
                continue
            x0 = min(s[0] for s in R); x1 = max(s[0] + s[2] for s in R); l = L[rows.index(y)]
            t = text(l, x1 - x0, 16, 13, 1.75); q = nearest(cl, np.array((192, 192, 224)) * t[..., None], use); q[t < .08] = bg
            for dx, _, w, h, u, v in R: a[v:v + 16, u:u + w] = q[:, dx - x0:dx - x0 + w]
        T[m] = put(T[m], a)

def overwrite(b, J):
    _, _, cl, r, a = gn.tim(b)[:5]; a = a.copy(); use = list(np.unique(a)); navy = a[14, 8]
    for y0, yes in ((0, True), (48, False)):
        a[y0 + 7:y0 + 41, 10:212] = navy; back = gn.rgb(cl, np.array([[navy]]))[0, 0].astype(float)
        def draw(l, x, y, w, on):
            bk = np.array((192., 192, 224)) if on else back; pen = np.array((16., 16, 40)) if on else np.array((192., 192, 224))
            a[y:y + 16, x:x + w] = nearest(cl, bk + (pen - bk) * text(l, w, 16, 13, 1.75, center=True)[..., None], use)
        draw(J["64"][0], 12, y0 + 7, 196, False); draw("Yes", 32, y0 + 24, 64, yes); draw("No", 120, y0 + 24, 64, not yes)
    return put(b, a)

def card(b, lines):
    _, _, cl, r, a = gn.tim(b)[:5]; im = np.zeros(a.shape + (3,)); w = a.shape[1]; bg = np.bincount(a.ravel()).argmax()
    for l, y, size in lines: im[y:y + size + 6] += 232 * text(l, w, size + 6, size, w * 3 / (4 * 240), SERIF, True)[..., None]
    q = nearest(cl, im, list(np.unique(a))); q[im.sum(-1) < 12] = bg; return put(b, q)

def title(b, l, y):
    _, _, cl, r, a = gn.tim(b)[:5]; im = gn.rgb(cl, a).astype(float); t = np.zeros(a.shape); x, w = 136, 368
    t[y:y + 14, x:x + w] = text(l, w, 14, 11, 2, "C:/Windows/Fonts/times.ttf", True); t = np.minimum(1, t * 1.25); s = np.zeros(a.shape)
    for dy, dx, v in ((1, 1, 1), (0, 1, .8), (1, 0, .8), (0, -1, .6), (-1, 0, .6), (2, 1, .5), (1, 2, .5)): s = np.maximum(s, v * np.roll(t, (dy, dx), (0, 1)))
    im *= 1 - .9 * s[..., None]; im = im * (1 - t[..., None]) + 235 * t[..., None]; ch = (t > .02) | (s > .02); a = a.copy()
    a[ch] = nearest(cl, im[ch][None], list(np.unique(a)))[0]; return put(b, a)

def main():
    os.makedirs(CAP, exist_ok=True); os.makedirs(OUT, exist_ok=True); J = json.load(open(os.path.join(paths.ROOT, "script", "menus.json"), encoding="utf8"))
    rd = lambda f: open(os.path.join(D, f), "rb").read(); d = rd("TITLELPK.LPK"); E = table(d); c = rd("CONTLPK.LPK"); C = table(c)
    apk, apc = rd("TITLEANM.APK"), rd("CONTANM.APK"); T0 = [lz.unpack(d, o, o + s)[0] for o, s in E]; T = list(T0)
    na, nc = (struct.unpack_from("<I", x)[0] // 8 for x in (apk, apc))                           # same windows in both sprite files?
    S = {tuple(sprites(apc, k)) for k in range(nc)}; print("windows not found in CONTANM:", [k for k in list(WIN) + [64, 65] if tuple(sprites(apk, k)) not in S])
    windows(T, T0, J, apk); T[16] = overwrite(T[16], J); T[3] = card(T[3], [tuple(x) for x in J["card"]]); T[5] = title(T[5], *J["credit"])
    ch = [k for k in range(17) if T[k] != T0[k]]
    with ProcessPoolExecutor(8) as ex: P = dict(zip(ch, ex.map(plain, [T[k] for k in ch])))
    for k in ch:
        assert lz.unpack(P[k] , 0, len(P[k]))[0] == T[k], k
        _, _, cl, r, a = gn.tim(T[k])[:5]; Image.fromarray(gn.rgb(cl, a)).save(os.path.join(CAP, f"{k}.png"))
    for name, src, ent, off in (("TITLELPK.LPK", d, E, 0), ("CONTLPK.LPK", c, C, 7)):
        head = bytearray(src[:ent[0][0]]); body = bytearray()
        for i, (o, s) in enumerate(ent):
            b = P.get(i + off) or src[o:o + s]; struct.pack_into("<II", head, 8 * i, len(head) + len(body), len(b)); body += b
        new = bytes(head + body); print(name, len(src), "->", len(new)); assert len(new) <= len(src)
        open(os.path.join(OUT, name), "wb").write(new.ljust(len(src), b"\0"))
if __name__ == "__main__": main()
