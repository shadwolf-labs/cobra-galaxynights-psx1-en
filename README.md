# Space Adventure Cobra - Galaxy Nights (PlayStation) — English Translation

An English fan translation of *PlayStation Comic: Space Adventure Cobra - Galaxy Nights*
(スペースアドベンチャー コブラ ギャラクシーナイツ, Sony Computer Entertainment, 1999, SCPS-19005) for the Sony PlayStation, by
**shadwolf-labs**. The game shows Buichi Terasawa's manga page by page and panel by panel, with full voice acting, music
and movies.

**Also known as:** PlayStation Comic: Cobra - Galaxy Nights. **Platform:** PlayStation (PS1 / PSX).

**Current version: 1.0.** Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![A page with English balloons](screenshots/page.png)

![Cobra on the castle wall](screenshots/page2.png)
![Cobra and Queen](screenshots/page3.png)

![A flashback movie with English captions](screenshots/flashback.png)
![The options](screenshots/option.png)

## Translated

- All 670 speech balloons of the twelve chapters, lettered in English inside the balloons like a printed manga
- The balloons and captions inside the movies, drawn by the game over the original movies
- The memory-card messages
- The director's card and the title screen (with a credit line)

The Japanese voices are untouched. Names: Cobra, Queen, Jack, King, Eris, Seven, Eight, Zalu ... as in the game's own credits.

## Patching

The game has two tracks. Apply the patch to **Track 1**; Track 2 and the `.cue` stay as they are.

| Your copy (Redump) | Patch |
|---|---|
| `PlayStation Comic - Space Adventure Cobra - Galaxy Nights (Japan) (Track 1).bin` (SCPS-19005) | the `.xdelta` file from Releases |

Use [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher. Give the patched file the
name of the original Track 1 (or edit the `.cue` to match). The patch refuses a file that is not the right dump.

| Track 1 | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| before (Redump) | 569,139,312 | 9BB97850 | d04bc13900fa4d857d5e45e5643eeb04 | 2c0a53e253b2b7ec20fb2c858033637ad04ac0b5 |
| after (English 1.0) | 569,139,312 | 99D14DE0 | 72276f0a97d63a33f19fa01652dc63ab | 25096261164fa6a7abb64baf64f804d3e5abe3e7 |

Tested in PCSX-Redux and DuckStation.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, numpy). No game
data is included in this repository. [`NOTES.md`](NOTES.md) describes the game's formats and the techniques used.

## Credits

Translation, tools and testing by shadwolf-labs. Font: Comic Neue (SIL Open Font License).

*Space Adventure Cobra* © BUICHI TERASAWA / A-GIRL. Game © 1999 Sony Computer Entertainment Inc. This is an unofficial,
non-commercial fan project; you need your own copy of the game.
