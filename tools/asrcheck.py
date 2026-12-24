"""What the speech models heard beside the panel's balloons -> work/asrcheck.txt.  python -X utf8 -I tools/asrcheck.py"""
import csv, difflib, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
W = os.path.join(paths.ROOT, "work"); M = ("large-v2", "anime", "large-v3")
rd = lambda *p: dict(l.rstrip("\n").split("\t") for l in open(os.path.join(paths.ROOT, "script", *p), encoding="utf8") if l.strip())
en = rd("balloons.tsv"); ja = {int(k): (j, en[k]) for k, j in rd("ja", "balloons.tsv").items()}   # Japanese: not in git
clean = lambda s: re.sub(r"[^\w]|[ーっッ]", "", s)
def heard(m, c):
    f = os.path.join(W, "asr", m, c + ".srt")
    return "".join(l.strip() for l in open(f, encoding="utf8") if l.strip() and "-->" not in l and not l.strip().isdigit()) if os.path.exists(f) else ""
out = []
for l in open(os.path.join(W, "xacalls.tsv"), encoding="utf8"):
    page, pan, calls, b = l.rstrip("\n").split("\t")
    for c in calls.split():
        n = re.match(r"(XA\d+_\d+)_c(\d+)", c); clip = f"{n[1]}_f1c{n[2]}"; H = [heard(m, clip) for m in M]
        if not any(H): continue
        B = [(int(x), ja.get(int(x), ("", ""))) for x in b.split()]
        s = max((difflib.SequenceMatcher(None, clean(h), clean(t[0])).ratio() for h in H for _, t in B), default=0)
        out.append((s, f"{s:.2f} {page}.{pan} {clip}\n" + "".join(f"   {m:9}{h[:90]}\n" for m, h in zip(M, H)) + "".join(f"   #{i} {t[0]} = {t[1]}\n" for i, t in B)))
out.sort(key=lambda x: x[0]); open(os.path.join(W, "asrcheck.txt"), "w", encoding="utf8").write("".join(x[1] for x in out))
print(len(out), "clips;", sum(x[0] < .5 for x in out), "below 0.5")
