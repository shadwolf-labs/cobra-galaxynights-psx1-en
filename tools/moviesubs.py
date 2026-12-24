r"""English in the game's movies. The movie files are untouched: the game draws the English over them.

The movie player is in GAME.EXE. It decodes the picture in strips 16 pixels wide; the strip callback 0x80064AE0 sends each one
to the screen with `jal LoadImage` (0x80020630) at 0x80064D48: a0 = rectangle, a1 = pixels. HOOK replaces that call: it writes
into the strip's pixels in memory just before they are sent. ENTRY replaces the call that starts a movie (0x800640A8, a0 = file
name) and notes which movie it is. Frame number: 0x6F8(gp), read from the movie data, so the text keeps time at any CD speed.
  RET1/2/3 (16-bit, the same flashback): the Japanese captions under the picture -> black band, white English
  CLOCK, GIZARA (24-bit): the balloon in the picture. CLOCK_F, GIZARA_F are the same without balloon (option BALLOON OFF): alone.
Code, letters and texts sit in functions of GAME.EXE that nothing calls (work/dead.py); the file keeps its size.
script/movies.json: movie -> rectangles to clear [x0, y0, x1, y1], captions [first frame, last frame, centre x or null, left x, top y, [lines]]
  apply(bytes of GAME.EXE) -> bytes;   python -X utf8 tools/moviesubs.py  -> captures/movie/preview.png (drawn here, not by the game)"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from mipsasm import assemble
BASE = 0x80010000
CODE, FONT1, FONT2, TEXT = (0x80025350, 744), (0x8003B45C, 732), (0x8003E518, 696), [(0x8007648C, 552), (0x800390A4, 480)]
ROWS, GB, SPLIT = 10, 31, 23         # a letter: width, then 10 rows of 12 dots, 2 bits a dot; 23 letters in the first piece
RET = (0, 0x4210, 0x6318, 0x7FFF); PAPER = (0xC0C0, 0x8484, 0x4444, 0x0A0A)
ASM = """
ENTRY:
    lbu t0, 14(a0)
    la t1, REC_R
    addiu t2, zero, 0x52        # R(ET1..3)
    beq t0, t2, SET
    lbu t3, 19(a0)
    la t1, REC_C
    addiu t2, zero, 0x43        # C(LOCK)
    beq t0, t2, DOT
    nop
    lbu t3, 20(a0)
    la t1, REC_G
    addiu t2, zero, 0x47        # G(IZARA)
    bne t0, t2, NONE
    nop
DOT:
    addiu t2, zero, 0x2e        # a full stop there: not the _F file
    beq t3, t2, SET
    nop
NONE:
    move t1, zero
SET:
    la t2, STATE
    j 0x80064100
    sw t1, 0(t2)
STATE:
    .word 0
HOOK:
    la t9, STATE
    lw t9, 0(t9)
    lh t0, 0(a0)
    beq t9, zero, GO
    lhu v1, 0(t9)               # bytes a dot
    addiu t1, zero, 2
    beq v1, t1, HAVEX
    addiu t1, zero, 24
    divu t0, t1
    mflo t0
    sll t0, t0, 4
HAVEX:
    move a2, t0                 # first dot of the strip
    addiu v0, t9, 10
RECT:
    lhu t2, 2(v0)
    lhu t1, 0(v0)
    beq t2, zero, TEXT
    subu t1, t1, a2
    bgez t1, L1
    subu t2, t2, a2
    move t1, zero
L1:
    slti t0, t2, 17
    bne t0, zero, L2
    slt t0, t1, t2
    addiu t2, zero, 16
    slt t0, t1, t2
L2:
    beq t0, zero, RNX
    lhu t3, 4(v0)
    lhu t4, 6(v0)
    lhu a3, 2(t9)
    multu t3, v1
    mflo t5
    sll t5, t5, 4
    addu t5, t5, a1
    srl t8, a3, 8
FROW:
    multu t1, v1
    move t7, t1
    mflo t6
    addu t6, t6, t5
FPX:
    sb a3, 0(t6)
    sb t8, 1(t6)
    addiu t0, zero, 2
    beq v1, t0, FN
    addiu t7, t7, 1
    sb a3, 2(t6)
FN:
    slt t0, t7, t2
    bne t0, zero, FPX
    addu t6, t6, v1
    sll t0, v1, 4
    addiu t4, t4, -1
    bne t4, zero, FROW
    addu t5, t5, t0
RNX:
    b RECT
    addiu v0, v0, 8
TEXT:
    lw t0, 0x6f8(gp)
    addiu t1, v0, 4
FIND:
    lhu t2, 0(t1)
    lhu t3, 2(t1)
    beq t2, zero, GO
    slt t2, t0, t2
    bne t2, zero, NEXT
    slt t3, t3, t0
    beq t3, zero, SHOW
    lhu t4, 4(t1)
NEXT:
    b FIND
    addiu t1, t1, 6
SHOW:
    nop
    addu t4, t4, t9
LINE:
    lbu t3, 0(t4)
    addiu t0, zero, 255
    beq t3, t0, GO
    lbu t5, 1(t4)
    addiu t4, t4, 2
    multu t5, v1
    subu t3, t3, a2             # x inside the strip
    mflo t5
    sll t5, t5, 4
    addu t5, t5, a1
CHAR:
    lbu t6, 0(t4)
    addiu t4, t4, 1
    beq t6, zero, LINE
    addiu t6, t6, -1
    la t1, FONT1
    slti t0, t6, %d
    bne t0, zero, F1
    nop
    la t1, FONT2
    addiu t6, t6, -%d
F1:
    sll t0, t6, 5
    subu t0, t0, t6
    addu t6, t0, t1
    lbu t2, 0(t6)               # width
    slti t0, t3, 16
    beq t0, zero, CNEXT
    slti t0, t3, -11
    bne t0, zero, CNEXT
    addiu t8, zero, %d
    move t7, t5
ROW:
    lbu v0, 1(t6)
    lbu t0, 2(t6)
    lbu t1, 3(t6)
    sll v0, v0, 16
    sll t0, t0, 8
    or v0, v0, t0
    or v0, v0, t1
    move a3, t3
BIT:
    beq v0, zero, RNEXT
    srl t0, v0, 22
    beq t0, zero, BNEXT
    sltiu t1, a3, 16
    beq t1, zero, BNEXT
    sll t0, t0, 1
    addu t0, t0, t9
    lhu t0, 2(t0)               # colour
    multu a3, v1
    mflo t1
    addu t1, t1, t7
    sb t0, 0(t1)
    srl t0, t0, 8
    sb t0, 1(t1)
    andi t0, v1, 1
    beq t0, zero, BNEXT
    nop
    sb t0, 2(t1)
    lbu t0, 0(t1)
    nop
    sb t0, 2(t1)
BNEXT:
    sll v0, v0, 10
    srl v0, v0, 8
    b BIT
    addiu a3, a3, 1
RNEXT:
    sll t0, v1, 4
    addiu t8, t8, -1
    addiu t6, t6, 3
    bne t8, zero, ROW
    addu t7, t7, t0
CNEXT:
    b CHAR
    addu t3, t3, t2
GO:
    j 0x80020630
    nop
""" % (SPLIT, SPLIT, ROWS)

def script(): return json.load(open(os.path.join(paths.ROOT, "script", "movies.json"), encoding="utf8"))

def font():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    J = script(); chars = " " + "".join(sorted({c for m in J.values() for e in m["text"] for l in e[5] for c in l} - {" "})); S = 8
    f = ImageFont.truetype(os.path.join(paths.ROOT, "tools", "fonts", "comicneue_ComicNeue-Bold.ttf"), 12 * S); top = f.getbbox("H")[1]
    out = {}
    for c in chars:
        w = max(2, round(f.getlength(c) / S)) + (c == "."); im = Image.new("L", (12 * S, ROWS * S)); ImageDraw.Draw(im).text(((w * S - f.getlength(c)) / 2, -top), c, 255, font=f)
        a = np.asarray(im, float).reshape(ROWS, S, 12, S).mean((1, 3)) / 255; q = np.clip(np.round(a * 3.6), 0, 3).astype(int)
        out[c] = (w, q)
    assert len(out) <= SPLIT + FONT2[1] // GB, len(out)
    return out

def record(m, F, codes):
    e = script()[m]; ret = m == "RET"
    head = struct.pack("<5H", 2 if ret else 3, *(RET if ret else PAPER)) + b"".join(struct.pack("<4H", x0, x1, y0, y1 - y0) for x0, y0, x1, y1 in e["clear"]) + bytes(4)
    caps = b""; text = b""; base = len(head) + 6 * len(e["text"]) + 2
    for a, b, cx, lx, y, L in e["text"]:
        caps += struct.pack("<HHH", a, b, base + len(text))
        for i, l in enumerate(L):
            w = sum(F[c][0] for c in l); x = lx if cx is None else cx - w // 2; assert x + w <= 304, (l, x + w)
            text += bytes((x, y + i * e["pitch"])) + bytes(codes[c] for c in l) + b"\0"
        text += b"\xff"
    return head + caps + b"\0\0" + text

def build():
    F = font(); codes = {c: i + 1 for i, c in enumerate(F)}
    fb = b"".join(bytes([w]) + b"".join(int("".join(f"{v:02b}" for v in r), 2).to_bytes(3, "big") for r in q) for w, q in F.values())
    return F, fb[:SPLIT * GB], fb[SPLIT * GB:], [record(m, F, codes) for m in ("RET", "CLOCK", "GIZARA")]

def apply(exe):
    d = bytearray(exe); _, f1, f2, R = build(); off = lambda a: a - BASE
    pad = lambda b: b + b"\0" * (-len(b) % 4)
    rc = TEXT[1][0]; rg = rc + len(pad(R[1])); code, lab = assemble(ASM, origin=CODE[0], extern=dict(FONT1=FONT1[0], FONT2=FONT2[0], REC_R=TEXT[0][0], REC_C=rc, REC_G=rg))
    for (a, room), b in ((CODE, code), (FONT1, f1), (FONT2, f2), (TEXT[0], R[0]), (TEXT[1], pad(R[1]) + R[2])):
        assert len(b) <= room, (hex(a), len(b), room); d[off(a):off(a) + len(b)] = b
    jal = lambda t: 0x0C000000 | t >> 2 & 0x3FFFFFF
    for a, old, new in ((0x80064D48, 0x80020630, lab["HOOK"]), (0x800640A8, 0x80064100, lab["ENTRY"])):
        assert struct.unpack_from("<I", d, off(a))[0] == jal(old), hex(a); struct.pack_into("<I", d, off(a), jal(new))
    print("movies: code", len(code), "letters", (len(f1) + len(f2)) // GB, "texts", [len(r) for r in R]); return bytes(d)

def preview():
    import numpy as np
    from PIL import Image
    F = font(); J = script(); out = []
    for m, frames in (("RET", (30, 100, 200, 300, 345, 400, 450)), ("CLOCK", (80,)), ("GIZARA", (60,))):
        e = J[m]
        ramp = [(0, 0, 0), (132,) * 3, (198,) * 3, (255,) * 3] if m == "RET" else [(p & 255,) * 3 for p in PAPER]
        for k in frames:
            a = np.array(Image.open(os.path.join(paths.ROOT, "work", "movie", "RET1" if m == "RET" else m, f"{k:04d}.png")).convert("RGB")); 
            for x0, y0, x1, y1 in e["clear"]: a[y0:y1, x0:x1] = ramp[0]
            for f0, f1, cx, lx, y, L in e["text"]:
                if f0 <= k <= f1:
                    for i, l in enumerate(L):
                        x = lx if cx is None else cx - sum(F[c][0] for c in l) // 2
                        for c in l:
                            w, q = F[c]
                            for v in 1, 2, 3:
                                yy, xx = np.where(q == v); a[yy + y + i * e["pitch"], xx + x] = ramp[v]
                            x += w
            out.append(Image.fromarray(a).resize((640, 480), 0))
    s = Image.new("RGB", (1920, 1440)); [s.paste(im, (i % 3 * 640, i // 3 * 480)) for i, im in enumerate(out)]; s.save(os.path.join(paths.ROOT, "captures", "movie", "preview.png"))

if __name__ == "__main__": apply(open(os.path.join(paths.ROOT, "work", "disc", "COBRA_GN", "GAME.EXE"), "rb").read()); preview()
