# Technical notes - PlayStation Comic: Cobra - Galaxy Nights (PS1, SCPS-19005)

First survey 2026-12-22 (from the Claude app, scripts in tools/survey/).

## Disc
- Track 1 MODE2/2352 data, volume SCPS_19005, 260,174 sectors; Track 2 CD audio (42.8 MB). = Redump (see the end).
- \COBRA_GN\: SCPS_190.05 (397 KB program), GAME.EXE (553 KB), CONTANM.APK / CONTLPK.LPK / TITLEANM.APK /
  TITLELPK.LPK (menus/title), CO3BG99W.SEQ/VB/VH (music).
- LZDATA\: the pages - D001_038 ... D350_389 (+ D389END, D): 13 big .LDT (8-18 MB each, ~170 MB in all) with a
  .LPC index each (31-66 KB). The names suggest **389 pages** (D001-D389). .LPC records start
  00 00 08 00 ... with file names like "004.TIM" and labels "01-01" (page / panel ids).
- TDATA\T01-T12 .LDT (36-41 KB) + .LPC: 12 chapter title cards (C001.TIM ...), pictures.
- XA\ and XA2\: XA00_001 ... XA12_004 (~60 clips, ~120 MB) = voice per chapter. STR\: COBRAOP (opening),
  ENDM / ENDMS (82 MB each, ending - with/without subtitles? check), RET1-3, BODY, CLOCK(_F), GIZARA(_F),
  ISEKI, WAR_S (short scene movies). DUMMY3M.DA = the CD audio track (Track 2), not free room.

## Text
- No Japanese as text (only system/memory messages in the programs, ~500 chars). Dialogue is in the page
  pictures (balloons) and the voice. Biggest of the three PlayStation Comics (~389 pages, 12 chapters).

## Related English work
- None found.

# Findings 2026-12-23
## Pages (tools/gn.py, balloons.py, insert.py)
- .LPC = list of commands: u8, op, u8 size (with the 8-byte header), u8 flag, u16 x, u16 size of the previous one, data. Ops: 05 page
  (sector and size of its header in the .LDT; name; label "01-02"), 21 pictures of the panels, 0A a panel starts, 1C its background,
  23 textures (x = number), 06-09 sound banks, 19 wait, 1B effects: first u16 = kind (57 movie: file name, first/last frame, 24-bit flag,
  width; 63 voice: file, channel, frames), 25 name of the picture that follows a movie.
- Data block: u16 packed, u16 1 KB slots, u32 sector in the .LDT, u32 size unpacked. LZSS as in Vol. 1, but every slot begins with a new flag
  byte, copies reach back into earlier slots, and "used" = FFFF means the slot is not packed.
- Page header: palette 512 bytes, then per picture 784 bytes (x, y, w in words, h, colours at +16, map at +528). Pictures 8-bit, screen 640x240.
- Balloons: 688 different 4-bit TIM pictures in 710 places, 670 with text; placed by their own TIM x, y. Files keep their size.
## Menus (tools/menus.py)
- CONTLPK.LPK / TITLELPK.LPK: table offset/size, plain LZSS, TIMs. TITLELPK 7-16 = CONTLPK 0-9. The menu itself is in English already;
  the memory-card windows are strips put together by TITLEANM.APK / CONTANM.APK (44 bytes a strip: x, y, .., w, h, page, u, v, ...).
- The Japanese text in the two programs is debugging output, never shown.
## Movies (tools/moviesubs.py)
- Player in GAME.EXE: 80064100 (name, first, last frame, 24-bit ...), strip callback 80064AE0, LoadImage 80020630 called at 80064D48,
  frame number 6F8(gp), 24-bit flag 6D0(gp), gp = 80096B70. RET1-3 have identical pictures. *_F = without balloon (option BALLOON OFF).
- BODY.STR has no sound and 2048-byte sectors. ENDM / ENDMS: same length, credits in English.
## Voices (tools/xacalls.py)
- 635 voice calls; every panel with a voice has at least as many balloons as voices.
## Emulator
- AUTO-PLAY waits for a button on page 03-03 in the ORIGINAL too. work/play2.py plays chapters from a saved state at chapter select,
  pressing CIRCLE every 130 frames.
- DuckStation: own copy in work/ds (DS_DIR = another copy in work/). It reads the memory card file afresh when a state is loaded; its key presses
  sometimes get lost on a busy PC, so use PCSX-Redux for long menu walks (work/boff.py). SAVE DATA is only possible during the story.
- Whisper: int8 fails on this graphics card; float16 is right (tools/asr.py).
- Disc = Redump: Track 1 CRC32 9BB97850, MD5 d04bc139..., SHA-1 2c0a53e2... (Redump data in the libretro database).
