"""Every 4-bit picture shown over the art (balloons, captions, sound effects): one TIM each (tools/gn.py), drawn at the
TIM's own x,y on the 640x240 screen.   all_balloons() -> list of dict(id, img, clut, uses[(file, page, panel, tex index, payload, screen x, y)])
  python -X utf8 tools/balloons.py    reading sheets captures/bal/NN.png + work/balloons.json"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gn, paths
import numpy as np
from concurrent.futures import ProcessPoolExecutor

def scan(n):
    P, d = gn.pages(n); R = []
    for pg in P:
        for q in pg["panels"]:
            for i, p, o in q["tex"]:
                if p[:2] == b"\0\0" and d[int.from_bytes(p[4:8], "little") * 2048 + 4] & 3: continue      # 8-bit art, uncompressed
                b = gn.blob(d, p)
                if b[:4] != b"\x10\0\0\0" or b[4] & 3: continue
                fl, cr, cl, r, a, end = gn.tim(b)
                R.append((n, pg["label"], q["no"], i, p, r, np.array(a), np.array(cl), len(b) - end))
    return R

def all_balloons():
    out = {}; order = []
    with ProcessPoolExecutor(10) as ex:
        for R in ex.map(scan, [n for n in gn.NAMES if n[0] == "D"]):
            for n, lab, pan, i, p, r, a, cl, rest in R:
                h = hashlib.md5(a.tobytes() + repr(a.shape).encode() + cl.tobytes()).hexdigest()
                if h not in out: out[h] = dict(id=f"{lab}.{pan}.{i}", img=a, clut=cl, uses=[]); order.append(h)
                out[h]["uses"].append((n, lab, pan, i, p, r[0], r[1]))
    return [out[h] for h in order]

if __name__ == "__main__":
    from PIL import Image, ImageDraw
    from collections import Counter
    B = all_balloons(); os.makedirs("captures/bal", exist_ok=True)
    json.dump([dict(k=k, id=b["id"], size=b["img"].shape[::-1], uses=[(u[0], u[1], u[2], u[3], u[5], u[6]) for u in b["uses"]]) for k, b in enumerate(B)], open("work/balloons.json", "w"))
    print(len(B), "distinct,", sum(len(b["uses"]) for b in B), "placements"); print("palettes", Counter(b["clut"].tobytes().hex() for b in B).most_common(6))
    print("off-screen x", sum(b["uses"][0][5] >= 640 for b in B), "sizes max", max(b["img"].shape[::-1] for b in B), Counter(u[4][0] for b in B for u in b["uses"]))
    W, H, C = 300, 300, 6
    for f in os.listdir("captures/bal"): os.remove("captures/bal/" + f)
    for s in range(0, len(B), 24):
        im = Image.new("RGB", (C * W, 4 * H), (90, 0, 90)); dr = ImageDraw.Draw(im)
        for k, b in enumerate(B[s:s + 24]):
            t = Image.fromarray(gn.rgb(b["clut"][:16], b["img"])); f = min(1.6, (W - 6) / t.width, (H - 16) / t.height / 1.8)
            t = t.resize((max(1, int(t.width * f)), max(1, int(t.height * f * 1.8))), Image.LANCZOS)
            X, Y = k % C * W, k // C * H; im.paste(t, (X + 2, Y + 13)); dr.text((X + 3, Y + 1), f"#{s + k}  {b['id']}", fill=(255, 255, 0))
        im.save(f"captures/bal/{s // 24:02d}.png")
