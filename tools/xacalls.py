"""Every streamed-sound call of the pages (command 0x1b, file name + channel) with the balloons of its panel.
  python -X utf8 tools/xacalls.py   -> work/xacalls.tsv, and the panels where voices and balloons do not match in number"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import balloons, gn, insert

def calls():
    """(file, page label, page no, panel, clip name, start sector field, frames, order)"""
    for f in gn.NAMES[:14]:
        for pg in gn.pages(f)[0]:
            for i, q in enumerate(pg["panels"]):
                for o, op, x, p in q["cmds"]:
                    k = p.find(b"XA\\XA"); k = p.find(b"XA2\\XA") + 1 if k < 0 and b"XA2\\XA" in p else k
                    if op == 0x1b and b".XA" in p:
                        n = p[p.index(b".XA") - 8:p.index(b".XA")].decode(); ch, fr = struct.unpack_from("<HH", p, len(p) - 12)
                        yield f, pg["label"], pg["no"], i, n, ch, fr

if __name__ == "__main__":
    B = balloons.all_balloons(); T = insert.texts(); by = {}
    for k in T:
        for u in B[k]["uses"]: by.setdefault((u[1], u[2]), []).append(k)
    C = {}; used = set()
    for f, l, no, i, n, ch, fr in calls(): C.setdefault((l, i), []).append(f"{n}_c{ch}:{fr}"); used.add((n, ch))
    open("work/xacalls.tsv", "w").write("\n".join(f"{l}\t{i}\t{' '.join(c)}\t{' '.join(map(str, by.get((l, i), [])))}" for (l, i), c in C.items()))
    v = lambda c: [x for x in c if not x.startswith("XA00")]
    print(len(C), "panels with sound,", sum(len(v(c)) for c in C.values()), "voice calls,", len(used), "clips used,", sum(len(x) for x in by.values()), "balloons")
    print("voices without enough balloons:"); [print(" ", k, v(C[k]), by.get(k, [])) for k in C if len(v(C[k])) > len(by.get(k, []))]
    print("balloons without voice:", [(k, by[k], v(C.get(k, []))) for k in by if len(v(C.get(k, []))) < len(by[k])])
