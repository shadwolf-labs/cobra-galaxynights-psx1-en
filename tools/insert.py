"""English balloons into the chapter files.  python -X utf8 tools/insert.py  -> work/new/COBRA_GN/LZDATA/*.LDT
Every balloon is one TIM: only its picture bytes change, in place; the command lists (.LPC) stay as they are.
  --sheets: also before/after sheets captures/let/NN.png"""
import hashlib, os, pickle, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import balloons, gn, letter, lz, paths
import numpy as np
from concurrent.futures import ProcessPoolExecutor
OUT = os.path.join(paths.ROOT, "work", "new", "COBRA_GN", "LZDATA")

VER = open(letter.__file__, "rb").read()                # remembered lettering is redone when letter.py changes

def texts():
    r = {}
    for l in open(os.path.join(paths.ROOT, "script", "balloons.tsv"), encoding="utf8"):
        f = l.rstrip("\n").split("\t"); r[int(f[0])] = f[1]
    return r

def one(t):
    k, img, clut, uses, text = t
    l, r = 0, 9999
    for u in uses: l = max(l, 22 - u[5]); r = min(r, 618 - u[5])       # stay on the visible part of the screen
    c = os.path.join(paths.ROOT, "work", "cache", hashlib.md5(VER + img.tobytes() + clut.tobytes() + repr((img.shape, text, l, r)).encode()).hexdigest())
    if os.path.exists(c): return (k, *pickle.load(open(c, "rb")))
    os.makedirs(os.path.dirname(c), exist_ok=True)
    new, size = letter.letter(img, text.upper(), clut, vis=(l, r)); pickle.dump((new, size), open(c, "wb")); return k, new, size

def pack4(a): return (a[:, ::2] | a[:, 1::2] << 4).astype("u1").tobytes()

def lettered():
    T = texts(); B = balloons.all_balloons()
    with ProcessPoolExecutor(10) as ex: R = list(ex.map(one, [(k, B[k]["img"], B[k]["clut"], B[k]["uses"], T[k]) for k in T], chunksize=8))
    for k, new, size in R:
        if size is None: print(f"#{k} DOES NOT FIT: {T[k]}")
        elif size < 15: print(f"#{k} small ({size}): {T[k]}")
        B[k]["new"] = new
    print("letter sizes", {s: sum(r[2] == s for r in R) for s in sorted({r[2] for r in R}, key=str)}); return B, T

def main():
    B, T = lettered(); F = {}; n = 0
    for k in T:
        b = B[k]
        for u in b["uses"]:
            f, p = u[0], u[4]
            if f not in F: F[f] = bytearray(gn.load(f)[1])
            d = F[f]; z, s, off, size = struct.unpack("<HHII", p[:12]); o = bytearray(gn.blob(d, p)); j = 8 + struct.unpack_from("<I", o, 8)[0] + 12
            q = pack4(b["new"]); assert bytes(o[j:j + len(q)]) == pack4(b["img"]), k; o[j:j + len(q)] = q; n += 1
            if z:
                r = lz.repack(d, off * 2048, bytes(o), best=True); assert len(r) <= s * 1024 and lz.unpack_blocks(r, 0) == bytes(o), k
                d[off * 2048:off * 2048 + len(r)] = r
            else: d[off * 2048:off * 2048 + size] = o
    os.makedirs(OUT, exist_ok=True)
    for f, d in F.items():
        a = gn.load(f)[1]; assert len(a) == len(d); open(os.path.join(OUT, f + ".LDT"), "wb").write(d)
    print(n, "balloons written in", len(F), "files")
    if "--sheets" in sys.argv: sheets(B, T)

def sheets(B, T):
    from PIL import Image, ImageDraw
    os.makedirs("captures/let", exist_ok=True); K = sorted(T); W, H, C = 300, 300, 6
    for f in os.listdir("captures/let"): os.remove("captures/let/" + f)
    for s in range(0, len(K), 24):
        im = Image.new("RGB", (C * W, 4 * H), (90, 0, 90)); dr = ImageDraw.Draw(im)
        for i, k in enumerate(K[s:s + 24]):
            t = Image.fromarray(gn.rgb(B[k]["clut"][:16], B[k]["new"])); f = min(1.6, (W - 6) / t.width, (H - 16) / t.height / 1.8)
            t = t.resize((max(1, int(t.width * f)), max(1, int(t.height * f * 1.8))), Image.LANCZOS)
            X, Y = i % C * W, i // C * H; im.paste(t, (X + 2, Y + 13)); dr.text((X + 3, Y + 1), f"#{k}", fill=(255, 255, 0))
        im.save(f"captures/let/{s // 24:02d}.png")

if __name__ == "__main__": main()
