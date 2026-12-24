# Progress

## 2026-12-24 - v1.0
- The user looked at g3 in DuckStation and said "looks great go ahead and release as v1.0". Released from work/new = test_g3
  (MD5 72276f0a...): https://github.com/shadwolf-labs/cobra-galaxynights-psx1-en
- Before publishing: Japanese text moved to script/ja/ (the tools read it from there), private folder paths taken out.
- work/ds now also accepts a game controller (Circle = B) beside the keyboard.
- Cleaned up (user's request): captures/, work/disc, new, cache, movie, asr, audio and the second DuckStation (ds4) deleted. Kept: test_g3,
  work/release, work/ds (the user's memory card and saved spot), the small scripts in work/. To work on the game again:
  python -X utf8 -I tools/disc.py extract "<Track 1>.bin" work/disc, then insert.py, menus.py, moviesubs.py / programs.py, build_disc.py.
- Next step: none here, except reports from players.

## 2026-12-23 (later) - the whole game is in English: test disc g3, ready for the user's review
- **Finished**: all 670 balloons lettered; balloons and captions in the movies (CLOCK, GIZARA, RET1-3); memory-card windows; director's
  card; title credit. Script in script/GalaxyNights_script.xlsx. Trial patch (2.9 MB) in work/release: applied to the original it gives
  exactly the test disc. README, .gitignore and screenshots prepared; nothing is published, no git yet.
- **Checked**: PCSX-Redux: all twelve chapters played from chapter select to the ending credits (disc g2; g3 only differs by a removed speck
  in a few balloons; its chapter 1 start was run). DuckStation: start-up, title, menus, pages, movie balloon at normal and 4x CD speed;
  memory card: no data, format, save, overwrite. BALLOON OFF: movie identical to the original. Disc = Redump.
- **Not seen in the game**: the windows "not enough free blocks", "save failed", "load failed", "Load complete", "no data for finished
  chapters" (their pictures were checked). Not tried on a real PlayStation.
- **Learned / didn't work**: see NOTES.md. AUTO-PLAY waits for a button in chapter 3 on the original too.

- **Speech check finished** (large-v2, anime-whisper, large-v3; movies, all XA00 voices, a sample of 40 page voices): what is said matches the
  balloons; the opening, ISEKI, WAR_S and RET1 movies have no speech the models agree on. No line without English text found.
  Table: work/asrcheck.txt.

### For the user to decide
1. Names marked "ask" in docs/GLOSSARY.md (Sheba, Chaos Army, Spade Knights, psychic life-form, psyche sphere, mecha-beast, Saldora, Rogg,
   Zoran, Geld, Engora, Romilla).
2. Killer Bull (the Japanese balloon) or Iron Bull.
3. GitHub address: github.com/shadwolf-labs/cobra-galaxynights-psx1-en?
### Next step
The user's review with test_g3/CobraGN_g3.cue, in the order of REVIEW_LOG.md; then fixes, v1.0, git.

## 2026-12-23 - caught up (read only: this project's notes and Vol. 1's; no work on the game yet)
- Learned from ..\Psychogun Vol 1 (its NOTES.md has the formats; whether they apply here is NOT checked, this program is newer):
  - There, balloons are stored separately from the art, pages use a simple compression (tools/lz.py), and almost nothing is voiced.
    Check all three here first: they decide how big this job is.
  - DUMMY3M.DA there is the CD audio track, not padding. Its size here (37 MB = 18,193 sectors) fits Track 2 exactly,
    so "padding" in NOTES.md is probably wrong: do not use it as free room.
  - User decision recorded there (2026-12-23): movie subtitles are drawn over the movie by the game, .STR files stay
    untouched. Treated as applying here too.
- Vol. 1 is a full English test version (b7) waiting for the user's first review; Vol. 2 is not started.
- Next step: Redump check, copy Vol. 1's tools, decode LZDATA. Lettering waits for the Vol. 1 look and names.

## 2026-12-22 - survey (done from the Claude app, before Claude Code started)
- Finished: disc layout read, where the text / voices / movies are, effort estimated. Everything found is in
  NOTES.md; the survey scripts are in tools/survey/.
- Not done yet: Redump check, full text dump, anything in an emulator.
- Next step: the first milestone in docs/PLAN.md (start with "First steps" in CLAUDE_CODE_PROMPT.md).
