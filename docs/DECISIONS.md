# Decisions

User decisions are in docs/PLAN.md ("Decisions made by the user"). Decisions taken while working
unattended go here, each with how to reverse it.

## 2026-12-23 (unattended)
- **Balloon look** copied from Vol. 1 (Comic Neue Bold capitals, approved by the user there 2026-12-23). When a text does not fit,
  the letters get narrower before they get smaller. Reverse: the sx list in tools/letter.py.
- **Eris and Zalu**, not Ellis / Zahl: the game's own ending credits spell them so. Reverse: search and replace in script/.
- **Director card** in the opening (総監督 寺沢武一) = "Total Direction / Buichi Terasawa", the wording of the ending credits.
  Reverse: "card" in script/menus.json.
- **Credit line** above the copyright lines of the title. Reverse: "credit" in script/menus.json.
- **Movie texts drawn by the game** over the untouched movie files (user's rule): balloons in CLOCK and GIZARA, captions in RET1-3.
  Balloon font, same places as the Japanese. Reverse: leave GAME.EXE out of work/new.
- **Ending movies and opening movie** left alone: all their lettering is already English (the opening says "to pay a dept", a slip of the
  original). The art has no Japanese signs (all pages looked at).
- **Shared folders not touched**: other sessions work in Vol. 1 and Vol. 2; only read from there.
- **36-24-36** for Monroe's 90-60-90, as an English reader knows it (87 -> 34). Reverse: script/balloons.tsv 457, 469-476.
- **Speech check on a sample**: every page voice has a balloon, so the speech models hear the movies, the XA00 voices and an even sample of
  the page voices instead of all 687. Reverse: ASR_EVERY=1 before tools/asrqueue.py (many hours).
- **Killer Bull** follows the Japanese balloon (キラーブル). Kept in v1.0.

## 2026-12-24 (release)
- **Names kept as on test disc g3** (Killer Bull, Sheba ...): the user released v1.0 without changing them. Reverse: script/, new version.
- **Japanese text split off** into script/ja/ (not in git); CLAUDE.md and the starting brief are not published either (private folder paths).
  Reverse: .gitignore.
