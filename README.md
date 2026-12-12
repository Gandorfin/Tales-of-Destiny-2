# Green Gel ToD2 patch

![logo](TOD2_logo.png)

The **Green Gel ToD2 patch** is an open-source English fan translation of
**Tales of Destiny 2** (テイルズ オブ デスティニー 2, Namco, PlayStation 2, 2002)
and its PSP port (2007). This is *not* Tales of Eternia (released as "Tales of
Destiny II" in North America) and not the PS1 Tales of Destiny.

* Website: https://gandorfin.github.io/Tales-of-Destiny-2/
* Downloads: https://github.com/Gandorfin/Tales-of-Destiny-2/releases
* English manual: https://gandorfin.github.io/Tales-of-Destiny-2/manual.html
  (the original PS2 manual translated with the patch's terms, also as a
  [PDF](https://gandorfin.github.io/Tales-of-Destiny-2/manual/Tales-of-Destiny-2-Manual-EN.pdf))
* Forum thread: https://retrogametalk.com/threads/release-tales-of-destiny-2-ps2-psp-english-ai-translation.26456/

## Status

| Version | Latest release | State |
|---|---|---|
| PS2 (SLPS-25172) | **QS v1.3.9** | **Complete.** The whole game is English, including subtitles for the spoken battle lines. |
| PSP (ULJS-00097) | **v0.3.9** | **Playable in emulators, on a PS Vita and, by a first report, on a real PSP.** Story, skits, movies, battle subtitles, world map and almost every menu are English; a few areas are still Japanese (listed below). |

### PS2

Everything a player reads is English:

* every story scene (459 scenario files), proofread line by line against the
  Japanese within the limits of the game's text boxes
* all 608 timed skits, retranslated at full length in v1.3.0: the build sets
  each skit line's text speed so the whole line fits its voice
* menus and UI: items, equipment, shops, Refine (with the required Lens),
  enchant, cooking, customize, status, tactics, save, name entry, grade shop,
  Monster Book, Battle Memos, battle commands, memory card messages, the Skit Hut
* character titles, party arte names and their battle cut-in banners, arte
  extension and mystic arte banners, enemy encounter names, enemy arte names
  and the lines bosses shout in battle
* world map labels, signposts, ferry and minigame text, the Quiz Book, the
  ending monologue
* the spoken lines in battle as subtitles above the HP bars, with the
  speaker's name: victory quotes, incantations, special arte and Mystic Arte
  phrases, the leader's orders, scripted fight hints and boss lines (since
  v1.3.2)
* the movies with dialogue, hard-subtitled, and an English ending staff roll
* a redrawn Latin font (by dreck, since v1.2.3; his final version since
  v1.3.4, with an apostrophe and a double quote of their own)
* a skit indicator: while a skit you have not seen yet can be started on
  the field, a SELECT button and the skit title show in the bottom left
  corner, and SELECT plays exactly that skit (since v1.3.5; the Tales of
  Rebirth style band and button since v1.3.7)

Known limits:

* Text drawn into pictures stays Japanese: cooking recipe names, a poster in
  the Katz Village and similar textures.
* The enchant level up message is cut off by the game at about 32
  characters, so it is shortened.
* About 766 dialogue records have a fifth line that the game shows alone on
  a second page. Fixing that means shortening text; not decided yet.
* PS3 playback: v1.3.0 was built without the disc layout fix, so a PS3
  showed it as a blue disc (pnvnd; it worked after burning with ImgBurn).
  Since v1.3.1 the patched disc has the retail disc structure; a PS3 test
  is still owed.

New in v1.3.9 (12 December 2026): the blacksmith in Smith's Tent no longer
freezes the game (reported by DrandalZ on a PS3, rpger900 on PCSX2 and nks).
The same hidden damage sat in 15 more field scripts (Aigrette, Frostheim,
Heidelberg, Hope Town, Dycroft, the ferry and others) and is repaired too.
Every enemy has one name now: 46 were called one thing in the list at the
start of a battle and another in the battle (Geek / Gieque, Mulligan /
Maurrigan). Chests with Gald and the choice for a Lens chest that holds too
much are English, the Aquaveil monument shows all its letters, Plate Mail
and Tuna have their own descriptions back, menus no longer mix in wide
capital letters (the Neuestadt ferry, the blacksmith), and the story lines
about Nanaly's little brother say "he".

New in v1.3.8 (28 November 2026): the Refine screen says "Lens A1 B0 Own
100" (needed for Result A, for Result B, owned), four skit titles that sat
one skit too early moved to the right skit, Forneus' tentacles are called
"Forneus Tail" in battle, and a few lines follow the last playtest notes.

New in v1.3.7 (25 November 2026): the battle subtitles are back (in
v1.3.5 and v1.3.6 none showed: the subtitle code expected exactly four
parts in a game file to which the skit indicator had added a fifth;
reported by Sono_MeDarenoMe, dreck, nks and pnvnd). The skit indicator
has a new look, after Tales of Rebirth and Tales of the Abyss: a grey
SELECT button that presses and releases, and the title in white on a
translucent dark band that fades out to the right (no more black
outline, narrower text). It is drawn over the whole field, so water
reflections no longer cover it, the world map shows no blue edge and it
stays readable in dark places; it shows only skits not seen yet, prints
character names in titles, and the title at the top during a skit is gone
again. 11 skit titles that were still Japanese (in the Skit Hut too) are
English, a stray "く" before Judas' "Damn!" in an early skit is gone, and
the victory exchange subtitle reads "Kyle/Loni: Excuse me?".

New in v1.3.6 (16 November 2026): the title of a playing skit shows in
the black bar at the top; "SELECT" and the title on the field moved a
little further in, so a CRT TV does not cut them off; the Info message
after a skit that gives a title is English ("Kyle got the title
"Swordian Master"").

New in v1.3.5 (15 November 2026): the skit indicator. While a skit is
available on the field (towns, the world map, the Skit Hut),
"SELECT" in yellow and the skit title in white show in the bottom left
corner, like the Lumina Tales concept; SELECT plays exactly that skit. It
is hidden in scenes, dialogue, battles, menus and during the skit.

New in v1.3.4 (26 October 2026): dreck's final font (clearer letters such
as s and t, a smaller asterisk), and apostrophes and double quotes now look
different (before, every double quote showed as a single quote); the last
Japanese enemy arte names (Poihan of the colosseum ghost "Death", Whirl,
Quake, Cancer Scissor) and Mystic Arte banners (the Sky Rip chain, Holy
Mercy, Penitence) are English; the game keeps a second, packed copy of
every menu file that some screens read, and those copies are now
translated too (Refine shows "Lens A:0 B:0/100"); the "Highest meadow in
the misty land" poem and the piano line no longer start with an empty line.

New in v1.3.3 (22 October 2026): fixed the freeze at the start of some
boss fights (Elrane, Rimul) that came with the battle subtitles of v1.3.2:
those bosses load extra battle code where the subtitle code sat, which now
lives in a place nothing else uses. Speaker names for the Elrane and
Fortuna lines and for the victory exchanges between two characters.

New in v1.3.2 (21 October 2026): English subtitles for the spoken battle
lines (asked for by nks in the forum thread: "the only thing missing"). The
line appears above the HP bars while it is spoken, with the speaker's name
in front ("Harold: Data collection complete!"); two speakers at once stack.
Grunts, short battle cries and shouts that only name the arte have none.
The subtitles come from a transcript of all 870 battle voice files; the boss
and scripted fights were not checked in game yet, so reports are welcome.
Also: the Skit Hut replay menu no longer gets stuck when a skit title is
long (the selector box is now wide enough for every title).

New in v1.3.1 (20 October 2026): every skit line finishes before the next
speaker starts (dreck's report on v1.3.0: the next voice began while the
text was still scrolling), with 30 lines shortened for that; the Skit Hut
replay menu no longer sticks on the "unavailable skit" entry; the Refine
screen shows the Lens counts as "A:1 B:0/ 99"; the last party cut-in lines
and Mystic Arte banner are English; and only the changed game files differ
from the original disc. v1.3.1 is the first release built with
`scripts/make_release.py` (see [Making a release](#making-a-release)).

### PSP

v0.3.9 (25 November 2026) has the full story script, all 608 timed skits at
full length with per line text speed (as PS2 v1.3.0), menus, items, artes,
titles, descriptions, the Quiz Book, battle subtitles, English subtitles in
the nine movies with dialogue and the PSP's own ending staff roll in
English. New in v0.3.9:

* the skit indicator only shows skits not seen yet, prints character
  names in titles and no longer puts the title at the top during a skit
  (on the world map the skit covered it)
* the Enchant list has left aligned names and the level digits in fixed
  columns under the cursor, with the PS2 names (Penetrate Elemental,
  Thievery, Damage SP, Damage TP and the rest); the lower block of the
  Enchant arte grid is smaller, centred and inside its box (centred bold
  labels in all menus now sit where they are drawn)
* Customize: "Menu Background" and its submenu (Upper Left, Upper Right,
  Lower Left, Lower Right) are English; the name entry cancel dialog is
  English
* a stray "く" before Judas' "Damn!" in an early skit is gone (also on
  PS2), and the victory exchange subtitle reads "Kyle/Loni: Excuse me?"

New in v0.3.8 (16 November 2026):

* the skit indicator no longer stands on black boxes, SELECT always plays
  the skit whose title is shown (on the world map v0.3.7 could play
  another one), and a playing skit shows its title at the top

New in v0.3.7 (15 November 2026):

* the skit indicator, as on PS2 v1.3.5: while a skit is available on the
  field, "SELECT" in yellow and the skit title in white show in the bottom
  left corner, and SELECT plays exactly that skit

New in v0.3.6 (26 October 2026):

* fixed the crash when the game goes back to the world map in the final
  era (DrandalZ's report on a PS Vita: black screen and error C1-2858-3
  after a battle or a town). The final era map pack had grown past the
  fixed buffer the game loads it into; it fits again.
* the enemy arte banners that were still Japanese (Regeneration,
  Barbatos' Blaze, Glare, Moonfall and Dragonfang of the enemy Judas), the
  names Death and Thanatos Knight, and correct padding of some enemy lines
* no more block of noise in front of "Proceed" and "Escape" in the Aqua
  Labyrinth choice and above the "Highest meadow in the misty land" poem;
  "Instrument belonging to Johnny."

New in v0.3.5 (22 October 2026):

* fixed the freeze when leaving the Atamoni Ovum to the world map
* the full PS2 arte and spell names with their spaces ("Flame Drive"
  instead of "FlameDrive"), English Mystic Arte banners and the 14 Added
  Arte banners, arte descriptions that keep their line break
* a space between refinement and name ("Rune Axe"), "Pickaxe", normal
  digits in dialogue, the cooking overlap setting in English
* smaller battle subtitles (at most four lines stacked) with speaker names

New in v0.3.4:

* fixed the crash when an item or an arte is used from the menu (pnvnd's
  report: Loni's Heal cast outside of battle; most likely also the "item
  selection" hang on the PS Vita). The font patch had overwritten code that
  the game's bold text routine jumps to for control codes; the window that
  picks the character draws such a string.
* English subtitles for the spoken battle lines, as on PS2 v1.3.2

New in v0.3.3 (the playtest sheet, tab 12):

* the button legends of all menus, chest and pickup messages, the shop
  confirmation, the town exit prompt ("Leave Cresta"), cooking and recipe
  dialogs, and the save screen and Memory Stick dialogs (new saves get the
  English title)
* element labels (Earth, Water, Fire, Wind, Light, Dark), weapon and monster
  classes, portion sizes; Battle Memo lines rewrapped to fit the box
* the XMB background picture (PIC1.PNG) in English with the patch version,
  and the full title screen label "Green Gel v0.3.3"
* the subtitled movies encoded like the original movies (no weighted
  prediction), for the PSP's hardware video decoder

New in v0.3.2:

* a new English font: all Latin text (dialogue, skits, menus, labels) is
  drawn in one typeface, Fira Sans SemiBold (SIL Open Font License), on one
  baseline with real descenders, and every letter has its own width (no
  more typewriter look); text boxes fit the text, and full-width labels
  such as NEW GAME or HP use the same font
* lowercase in the bold menu text: party names, menu tabs, Battle Rank and
  the Custom menu values read "Kyle", "Normal" instead of KYLE, NORMAL
* the world map in English in all five eras: the location name over a town
  or dungeon, signposts and mine labels, the box puzzle, vehicle controls,
  the Draconis anchor scene and Kyle's ending monologue
* about 100 menu strings that had English in the table but were never
  applied: all shop names, scene titles and some labels; Frostheim (not
  Snowfria) in the PSP only menus
* the enemy name banner at the start of a battle ("Owlbear 1"), the first
  time menu tip about the key help, and short "Hira" / "Kata" labels on the
  name entry screen

Where it runs (reports from the forum, October 2026): PPSSPP on PC, on
Android (a development build, v1.20.4 or newer, ran best) and on the
Switch, and the PSP emulator of a PS3 run v0.3.2 and v0.3.3. A PS Vita with
Adrenaline 8.0.2 played v0.3.3 without crashes in menus, battles, towns and
on the world map (DrandalZ); the crash when using an item or arte from the
menu is fixed in v0.3.4, the final era world map crash in v0.3.6. **Real
PSP:** MXPHunter reports that a PSP-2000 (ME firmware) and a PSP-3000 (PRO
firmware) start and play the patch, on PRO with the "Memory Stick Speedup"
option turned off for games; the white screen after the logos that the
PSP-3000 showed with v0.3.2 most likely came from that option. Reports
with the patch version are welcome; see
[Help wanted](#help-wanted-open-psp-problems).

Still Japanese on PSP (full scan of v0.3.3 and a scan of the battle files
of v0.3.6, October 2026):

* the status ailment icons in the Monster Book (衰 痺 凍 鈍 時, small icon
  slots) and two single labels with no context yet (Ｓ・Ｏ, 彼)
* saves made before v0.3.3 keep their Japanese save title, and saves made
  in the Japanese game or an older patch keep the cooking recipe names
  they had learned (both are written into the save)
* the kana keyboard of the name entry (on purpose)

See [Help wanted](#help-wanted-open-psp-problems) for the engineering side.

## Playing it

### PS2

1. Download the latest PS2 patch from the
   [releases page](https://github.com/Gandorfin/Tales-of-Destiny-2/releases)
   (`ToD2_Eng_patch_QS_vX.Y.Z.7z`, holding the `.xdelta`).
2. You need your own dump of the Japanese game (SLPS-25172). Apply the patch
   with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases)
   (Windows, Linux, macOS): original ISO in, xdelta file in, Apply. Command
   line: `xdelta3 -d -s original.iso patch.xdelta patched.iso`.
3. Play on PCSX2 or a real PS2.
4. PS3: since v1.3.1 the patched disc has the retail disc structure. With
   v1.3.0 (shown as a blue disc instead of an orange PS2 disc) install
   Python, download this repository and run
   `python ps2\menu\fix_disc_layout.py fix "your patched.iso"` from its
   folder before burning. It changes only file system descriptors.

### PSP

1. Download the PSP patch from the
   [releases page](https://github.com/Gandorfin/Tales-of-Destiny-2/releases)
   (tags `PSP_X.Y.Z`, file `PSP_Patch_VWF_vX.Y.Z.7z`). Since v0.3.2 there is
   one file (`VWF`, the variable width font). v0.3.1 and older came as `Font_Hack` (mixed case) and
   `No_Font_Hack` (capitals only, for devices where the first one crashed).
2. You need your own dump of the Japanese UMD (ULJS-00097). Apply the patch
   with Delta Patcher or `xdelta3 -d -s original.iso patch.xdelta patched.iso`.
3. Play on PPSSPP (on Android a development build, v1.20.4 or newer), a
   PS Vita with Adrenaline or a PSP with custom firmware. On PRO firmware
   turn the "Memory Stick Speedup" option off for games (see Status).

The title screen shows the patch version ("Green Gel vX.Y.Z" on PS2,
"Green Gel vX.Y.Z" on PSP since 0.3.3). Please include it in bug reports.

## How to help

Help of every kind is welcome, coding or not.

* **Report what is wrong.** Open a
  [GitHub issue](https://github.com/Gandorfin/Tales-of-Destiny-2/issues) or
  post in the forum thread with: PS2 or PSP, the patch version from the title
  screen, emulator or hardware, a screenshot, and where it happens (place,
  story point, menu). Japanese text, cut-off lines, wrong names, freezes and
  typos all count. A save state near the spot helps a lot.
* **Playtest.** A full playthrough with a sheet of screenshots and suggested
  fixes (as pnvnd did for PS2) finds what scans cannot. The PSP version needs
  this most right now.
* **Improve the text.** Corrections go into the scenario and skit sources
  (see [Contributing](#contributing)): mistranslations, wrong speaker,
  character voice (`character_voice_guide.txt`), terminology
  (`glossary.txt`).
* **Draw.** Latin fonts for both versions (PS2:
  `ps2/menu/FONT_CUSTOMIZATION.md`, PSP: `psp/tools/FONT_CUSTOMIZATION.md`;
  both tools take a PNG sheet), and English versions of the textures that
  still show Japanese.
* **Reverse engineering.** The open PSP problems are below; the formats are
  in [TECHNICAL.md](TECHNICAL.md).

### Help wanted: open PSP problems

These are engineering problems, not translation. If you know PSP reverse
engineering, `armips` or this engine, open an issue or a pull request.

* **Code-built string addresses.** Long menu strings are moved to a new
  segment and their 32-bit data pointers rewritten (`psp/tools/psp_pool.py`).
  Some screens build the same address in code with a `lui`/`addiu` pair
  (HI16/LO16 relocations). Since v0.3.3 runs of such pairs are no longer
  dropped when a LO16 of another segment sits between them (302 more
  addresses). Rewriting a pair is only safe when every LO16 that shares the
  HI16 points at a moved string; otherwise the English has to fit in place.
* **Arte grid names.** 29 arte names were shortened to fit the grid when
  every letter was a full cell wide. The grid uses the variable width
  font since v0.3.2; someone with a save that has many artes should check
  which full names fit again (`psp/tools/psp_menu.tsv`).
* **Monster Book display names.** Since v0.3.2 the patch writes English into
  the TEKI list (member 08331), which the encounter banner reads; the Monster
  Book most likely reads it too. Someone with a save that has the Library
  should check the book screen.
* **Real hardware.** Up to v0.3.0 the PSP kernel never loaded the patch's
  string pool (it loads only consecutive program headers), which explained
  the missing labels, random characters and freezes on a PSP or a Vita.
  Since v0.3.1 the kernel loads it, and the PS Vita (Adrenaline) plays the
  game. v0.3.6 fixes a Vita crash on the final era world map: that map's
  pack had grown past the fixed 0xFD8C0 byte buffer it is loaded into, and
  on hardware the next file can be read in first (PPSSPP always loads them
  in the same order, so it never showed). On a real PSP, MXPHunter reports
  a PSP-2000 (ME) and a PSP-3000 (PRO, "Memory Stick Speedup" off for
  games) starting and playing; earlier a PSP-3000 stopped on a white
  screen after the logos with v0.3.2 and a PSP-2000 crashed often with
  v0.3.1. v0.3.3 encodes the movies like the original ones (the
  re-encoded movies used x264 weighted prediction, which the retail movies
  never do and the PSP decodes in hardware); that cannot explain the white
  screen at boot. v0.3.4 removes a wild jump from the bold text routine
  (any bold string with a control code jumped through a stale register);
  whether that also caused the white screen is not known. Not the cause, checked in an emulator with the release and
  a build of the same source:
  the kernel load and relocation rules, misaligned memory access (none in
  boot, title, story, battle, town and menus), the larger executable (the
  game still runs with 2 MB less memory) and the code hooks' instructions.
  Wanted: reports from real PSPs with the patch version, the firmware and
  its options, and for a crash the crash address (an exception handler
  plugin shows it).
  Android PPSSPP showed flickering menu items with v0.3.0; with v0.3.2 and a
  development build only some text in the cooking menu flickers.

## Contributing

* Work on a branch and open a pull request. An automated audit
  (`scripts/audit_translation.py`) runs on every pull request and fails on
  crash-class problems.
* Scenario text lives in `Third pass Quality-Safe Output/` and skits in
  `third pass skits safe output/` (Japanese lines start with `#`, English
  follows). Each folder has a build copy (`ps2/PyTOD2/TXT_EN`,
  `ps2/PyTOD2/FILE/pak1/TXT_EN`) that must stay identical; edit both. The
  PSP build reads its own copy in `psp/text/`: after a PS2 text change run
  `python psp/tools/sync_text_from_ps2.py` and commit `psp/text/` with it.
  Never edit the copies in `psp/text/` by hand; a fix that only the PSP
  needs goes into `psp/text/overrides.tsv`, which wins over the synced text.
* Text rules (`Dialogue and Script Layout Restrictions.md`): 36 visible
  characters per line, 126 per four-row page, `{02}` starts a page, control
  codes must match the Japanese exactly. A skit line is one line up to its
  budget: it has to finish revealing before the next line starts, at no
  more than 30 characters per second if it fits one 60 character row and
  no more than 20 per second if it is longer, never more than 384
  characters (`python ps2/PyTOD2/skit_speed.py report <skit folder>` and
  the audit check it).
* Use the `[LOCK]` terms in `glossary.txt` and the voices in
  `character_voice_guide.txt`.
* Write pull request descriptions so someone with no context (or another AI
  model) can follow them years later: the problem as it was seen, the root
  cause with files and offsets, what changed in each file and why, how to
  use it (commands, any new build step), how it was verified and what still
  needs an in-game check.
* Never commit game files, disc images or extracted game data. The
  repository holds text, tables and scripts only.

## Building the patch from source

The commands are written for Windows 11; on Linux or macOS use `python3`.
Python 3.10 or newer.

### PS2

One command runs every step below in order, with no GUI, on Windows,
Linux or macOS:

```
python ps2/build_ps2.py --japanese-iso "Tales of Destiny 2 (Japan).iso" --cless-iso "Tales of Destiny 2 (Eng-cless patch).iso" --movie-fpb MOVIE.FPB --version 1.3.9 --out tod2_ps2_en.iso
```

* `--cless-iso` is the build base: the ISO with the old (2008) Cless
  English menu patch. Its FILE.FPB and SLPS_251.72 hold the menus the
  menu tools patch. It differs from the Japanese ISO in those two files
  only. `--base-fpb` and `--base-slps` take the two files instead.
* `--movie-fpb` is the MOVIE.FPB with the subtitled movies (take it from
  the latest release; step 5 explains how to rebuild it).
* `--japanese-iso` is the clean Japanese ISO. The three rebuilt files
  (FILE.FPB, SLPS_251.72, MOVIE.FPB) are written into a copy of it in
  place (`ps2/menu/replace_iso_files.py`), so every other file stays
  byte for byte retail and the image has the retail disc layout.
* `--font` is the Latin font PNG (default: dreck's
  `ps2/menu/font-ready_finalv2.png`, the one the releases carry since
  v1.3.4).
* The build runs the PyTOD2 steps through the same functions as its
  buttons, then the menu tools, Pack FPB, the ISO, the font,
  `verify_menu_patch.py` and the disc layout check, and stops at the
  first failure. `--work FOLDER` keeps all intermediate files there.
  Outside Windows, `ps2/menu/lzss.py` does the compressing that
  comptoe.exe does on Windows.

The manual steps (details in `ps2/menu/README.md`, "Applying it", and
`ps2/movies/README.md`):

1. Extract `FILE.FPB` and `SLPS_251.72` from the Cless ISO (old English
   menu patch, not the Japanese ISO) into
   `ps2/PyTOD2/` and run PyTOD2: Unpack FPB, Organize FPB, Unpack SCPK,
   Unpack SCED, Unpack PAK1, Move Skits OUT, Extract SKIT.
2. Build the text from the `TXT_EN` copies: Pack SCED, Pack SCPK, Insert
   SKIT, Move Skits IN, Pack PAK1. Insert SKIT also sets each skit line's
   text speed (`ps2/PyTOD2/skit_speed.py`, stored originals in
   `skit_speeds.json`).
3. Apply the menu tables, in this order, from the repository root (put the
   version you are releasing in the fourth line):
   ```
   python ps2/menu/patch_menu_text.py ps2/PyTOD2/FPB
   python ps2/menu/sfm_text.py build ps2/PyTOD2/FPB
   python ps2/menu/enemy_text.py build ps2/PyTOD2/FPB
   python ps2/menu/battle_subs.py build ps2/PyTOD2/FPB
   python ps2/menu/title_credit.py ps2/PyTOD2/FPB --version 1.3.9
   python ps2/menu/patch_slps_titles.py ps2/PyTOD2/SLPS_251.72
   python ps2/menu/skit_indicator.py build ps2/PyTOD2/FPB ps2/PyTOD2/SLPS_251.72
   ```
   `title_credit.py` draws "Green Gel v1.3.9" under the title menu; the game
   shows only 96 pixels of that line, so the tool refuses wider labels.
4. Pack FPB. It writes `FILE_NEW.FPB` and `new_SLPS_251.72`; those two
   (renamed to `FILE.FPB` and `SLPS_251.72`) go into the ISO. Do
   **not** run "Insert FONT": it replaces the game's Latin font with an
   unused 2008 font and drops the `&`, `~`, `*` and apostrophe glyphs.
5. Movies: they are in `MOVIE.FPB`, which none of the steps above touch.
   Build them with
   `python ps2/movies/build_hardsubbed_movies.py --ffmpeg C:\path\to\ffmpeg.exe`
   (FFmpeg with libass; output in `ps2/PyTOD2/hardsubbed_movies.rebuilt`),
   replace `ps2/PyTOD2/hardsubbed_movies` with that folder, run
   `ps2/PyTOD2/Install-HardsubbedMovies.ps1` (writes the eight movies into
   `ps2/PyTOD2/MOVIE.FPB`) and put that `MOVIE.FPB` into the ISO.
6. `python ps2/menu/verify_menu_patch.py your.iso` shows which parts of the
   build are English, so a Japanese screen can be traced to a skipped step.
7. A custom Latin font goes in on the finished ISO:
   `python ps2/menu/patch_font_iso.py patch your.iso font.png`
   (see `ps2/menu/FONT_CUSTOMIZATION.md`).
8. Last: `python ps2/menu/fix_disc_layout.py fix your.iso` gives the ISO the
   retail disc layout (the ISO writer leaves the UDF side unlike retail,
   which readers such as a PS3 look at first). `check` instead of `fix` only
   reports.

### PSP

One command builds the whole English ISO from a clean Japanese one:

```
python -m pip install imageio-ffmpeg
python psp/tools/build_psp.py "Tales of Destiny 2 (Japan) PSP.iso" tod2_psp_en.iso --version 0.3.9 --movies
```

* `--version` is the number drawn on the title screen as
  "Green Gel vX.Y.Z"; pass the one you are releasing.
* `--movies` burns the English subtitles into the movies. **Without it the
  movies stay Japanese.** It needs an FFmpeg with libass and libx264:
  `imageio-ffmpeg` brings one, or pass `--ffmpeg C:\path\to\ffmpeg.exe`.
  The log shows a `movie 0NN (PS2 000NN):` block for each of the nine movies.
* `--vwf off` keeps the retail fixed letter width (the font hack builds up
  to v0.3.1); `--lowercase-font off` also leaves out the lowercase font hack
  (the `No_Font_Hack` download up to v0.3.1).
* `--keep WORKDIR` keeps the extracted and rebuilt files.

The build extracts BOOT.BIN and file.fpb, applies the party names, menus
(in place or through the string pool), lowercase font, scenario and skit
text with skit speeds, enemy names, the Quiz Book, the world map scripts,
the title credit and the movies, then
repacks, verifies every rebuilt file and writes the ISO. Each step is
explained in `psp/tools/README.md`. A custom font goes in on the finished
ISO with `psp/tools/patch_font_iso.py` (`psp/tools/FONT_CUSTOMIZATION.md`).

### Making a release

One command per platform builds, checks and packs a release:

```
python -m pip install py7zr
python scripts/make_release.py ps2 --version 1.3.9
python scripts/make_release.py psp --version 0.3.9
```

It checks out upstream/main (or `--commit`) into a clean folder, runs the
translation audit and the unit tests, builds with `ps2/build_ps2.py` or
`psp/tools/build_psp.py --movies`, makes the xdelta (`xdelta3 -e -9 -S none`,
no secondary compression, which some patchers cannot read), applies it to
the clean Japanese ISO again and checks the result is the built ISO byte for
byte, runs the release checks (PS2: menus and disc layout; PSP: BOOT.BIN load
order), packs the 7z with the usual names (`ToD2_Eng_patch_QS_vX.7z`,
`PSP_Patch_VWF_vX.7z`) and drafts the notes from the merged PRs. For the
PS2 it takes MOVIE.FPB from the latest PS2 release unless `--movie-fpb` is
given. With `--upload` it creates a draft GitHub release and uploads the
7z; the draft goes public when someone clicks Publish on its page.

Local paths go in `release.local.json` in the repository root (not
committed): `japanese_iso_ps2`, `cless_iso`, `japanese_iso_psp`, `xdelta3`
(path of the xdelta3 program) and `token_file` (a file with a classic
GitHub token, scope public_repo, only needed for `--upload`).

The PS2 xdelta is around 465 MB (about 415 MB as a 7z) because the movies
with dialogue are re-encoded; the PSP one around 795 MB.

## Repository map

| Path | What |
|---|---|
| `Third pass Quality-Safe Output/`, `third pass skits safe output/` | the maintained scenario and skit text (Japanese lines start with `#`) |
| `ps2/PyTOD2/` | PS2 archive tool (unpack, insert text, repack; GUI and command line), the build copies of the text (`TXT_EN`), skit speeds, movie installer |
| `ps2/menu/` | PS2 menus, executable, Quiz Book, enemy text, title credit, font and disc layout tools with their tables (`README.md` there) |
| `ps2/movies/` | PS2 movie subtitles, ending credits overlay, movie rebuild and remux tools (`README.md` there) |
| `psp/tools/`, `psp/text/` | the PSP build (`build_psp.py`) and every tool and table it uses (`README.md` there); `psp/text/` is the PSP's own copy of the text, refreshed from the PS2 folders by `sync_text_from_ps2.py`, plus the PSP only fixes in `overrides.tsv` |
| `psp/` (rest) | older PSP extractors and Japanese scenario dumps |
| `audio/` | index of every voice, music and sound file on both discs, PS2/PSP voice pairs, WAV export (`README.md` there) |
| `scripts/` | the translation audit, text dump and hex/Japanese converters |
| `docs/` | the website (GitHub Pages), the English manual, the converter pages |
| `glossary.txt`, `character_voice_guide.txt`, `code_glossary.txt` | terminology, character voices, control codes |
| `Dialogue and Script Layout Restrictions.md` | the text box limits |
| `TECHNICAL.md` | formats, offsets and rules of both versions |
| `dictionary/`, `tm2_converter/`, `pakcomposer/` | helper data and tools (`pakcomposer` is a submodule from Lifebottle) |
| `second_pass_quality_output/`, `second_pass_quality_skits_output/`, `translated_output/`, `ps2/scenarios/`, `ps2/skits/`, `TOD2_Kimi_two_stage_pipeline_v5_1.py`, `translate_*.py` | history: earlier machine translation passes and the pipeline that produced the first draft; not used by the build |

## Resources

* [TECHNICAL.md](TECHNICAL.md): formats and offsets of both versions
* https://gbatemp.net/threads/romhacking-in-tales-of-destiny-2.373960/ (the
  original research thread)
* https://pastebin.com/fCVPLUP4 (text decoder routine)
* https://github.com/talestra/talestra/tree/master/compto (comptoe)
* https://gamefaqs.gamespot.com/ps2/561922-tales-of-destiny-2/faqs/58741
* Older research spreadsheet:
  https://docs.google.com/spreadsheets/d/1UVaEjK0o-V1-3atPHfRRw2q9QQcCzPCpr4GXJ2MLvvg

## Credits

* `Gandorff` for leading and maintaining the project, the translation, and the
  tooling
* `casino3346` for the PS2 and PSP ports, translation work, and the English
  manual
* `pnvnd` for terminology, the Lifebottle style reference, the format-aware
  PSP Japanese-string scanner, and full PS2 playtests with the feedback sheets
* `SkyBladeCloud` for the original file-format research, for
  reverse engineering the PSP font system and lowercase font-selection hack,
  and for finding the PS2 and PSP skit text speed control
* `dreck` for the redrawn PS2 Latin font, the PSP font work, and the skit
  timing analysis
* `Amarant01` for the font graphics: https://www.behance.net/deco-7105af
* `Lanyn` for permission to use the Tales of Destiny 2 English translation
  script: https://www.youtube.com/user/lanyn/videos
* The `Temple of Tales Translations` team (http://temple-tales.ru/translations.html)
  for the skit and scenario extraction tools
* `alizor` for the Python scripts to extract and repack the PS2 and PSP archives
* `flamethrower` / `flame1234` (GBAtemp) for the PSP string extractor
* `Asvel124`, `Randomggjc` and everyone in the RetroGameTalk thread
  (https://retrogametalk.com/threads/release-tales-of-destiny-2-ps2-psp-english-ai-translation.26456/)
  for testing and bug reports

Tales of Destiny 2 is a trademark of Bandai Namco. This is a non-commercial
fan project. See `LICENSE`.
