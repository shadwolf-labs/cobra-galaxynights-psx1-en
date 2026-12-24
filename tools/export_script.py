"""Whole script -> script/GalaxyNights_script.xlsx (not in git).  python tools/export_script.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import balloons, paths
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
S = os.path.join(paths.ROOT, "script")
JA = json.load(open(os.path.join(S, "ja", "menus.json"), encoding="utf8")); MENU_JA = JA["menus"]; MOVIE_JA = JA["movies"]   # Japanese: not in git
def sheet(ws, head, rows, widths):
    ws.append(head)
    for r in rows: ws.append(r)
    for c, w in zip("ABCDEFG", widths): ws.column_dimensions[c].width = w
    for c in ws[1]: c.font = Font(bold=True)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
def main():
    wb = Workbook(); ws = wb.active; ws.title = "Balloons"; B = balloons.all_balloons()
    rd = lambda *p: [l.rstrip("\n").split("\t") for l in open(os.path.join(S, *p), encoding="utf8") if l.strip()]
    ja = dict(rd("ja", "balloons.tsv")); rows = [(k, ja[k], e) for k, e in rd("balloons.tsv")]; assert len(rows) == 670, len(rows)
    sheet(ws, ["No.", "Japanese", "English", "Where used (chapter-page, panel)"], [[int(a), j, e, ", ".join(sorted({f"{u[1]}, {u[2] + 1}" for u in B[int(a)]["uses"]}))] for a, j, e in rows], (6, 55, 65, 34))
    M = json.load(open(os.path.join(S, "menus.json"), encoding="utf8")); en = lambda k: " ".join(x.strip() for x in M[k])
    R = [["Opening card", JA["card"], " ".join(c[0] for c in M["card"])], ["Title", "", M["credit"][0]]]
    R += [["Memory card window", j, en(k) + (" Yes / No" if k in ("52", "64") else "")] for k, j in MENU_JA.items()]
    sheet(wb.create_sheet("Menus"), ["Where used", "Japanese", "English"], R, (24, 70, 60))
    J = json.load(open(os.path.join(S, "movies.json"), encoding="utf8")); V = []
    for m, w in (("RET", "RET1-3 (page 07-29)"), ("CLOCK", "CLOCK (page 05-01)"), ("GIZARA", "GIZARA (page 03-10)")):
        for (a, b, *_, L), j in zip(J[m]["text"], MOVIE_JA[m], strict=True): V.append([w, round(a / 15, 1), "end" if b == 999 else round(b / 15, 1), j, " ".join(L)])
    sheet(wb.create_sheet("Movies"), ["Movie", "From (s)", "To (s)", "Japanese", "English"], V, (24, 9, 9, 60, 60))
    wb.save(os.path.join(S, "GalaxyNights_script.xlsx")); print(len(rows), "balloons,", len(R), "menu texts,", len(V), "movie texts")
if __name__ == "__main__": main()
