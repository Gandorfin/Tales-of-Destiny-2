# Technical reference

Formats, offsets and rules of Tales of Destiny 2 (PS2 SLPS-25172, PSP
ULJS-00097) as far as this project has worked them out. It is written so a
person or an AI model with no history in the project can pick up any part of
the work. Every statement here is what the current tools rely on; where
something is unproven, it says so.

The player and build instructions are in [README.md](README.md). Deeper notes
per area live next to the tools: `ps2/menu/README.md` (PS2 menus, executable,
Quiz Book, enemy text, font), `ps2/movies/README.md` (PS2 movies),
`psp/tools/README.md` (PSP tools), `audio/README.md` (audio),
`Dialogue and Script Layout Restrictions.md` (text box limits).

## Contents

* [Text encoding (both versions)](#text-encoding-both-versions)
* [Scripts: SCPK and SCED](#scripts-scpk-and-sced)
* [Skits and the skit text speed](#skits-and-the-skit-text-speed)
* [PS2: FILE.FPB](#ps2-filefpb)
* [PS2: the executable SLPS_251.72](#ps2-the-executable-slps_25172)
* [PS2: menus, Quiz Book, enemy text](#ps2-menus-quiz-book-enemy-text)
* [PS2: battle voices and battle subtitles](#ps2-battle-voices-and-battle-subtitles)
* [PS2: movies](#ps2-movies)
* [PS2: building the image, releases](#ps2-building-the-image-releases)
* [PSP: the executable BOOT.BIN](#psp-the-executable-bootbin)
* [PSP: file.fpb](#psp-filefpb)
* [PSP: fonts and lowercase](#psp-fonts-and-lowercase)
* [PSP: menus and the string pool](#psp-menus-and-the-string-pool)
* [PSP: enemy names, movies, title](#psp-enemy-names-movies-title)
* [PSP: battle voices and battle subtitles](#psp-battle-voices-and-battle-subtitles)
* [Skit indicator: how SELECT finds a skit](#skit-indicator-how-select-finds-a-skit)
* [Rules learned the hard way](#rules-learned-the-hard-way)

## Text encoding (both versions)

* Two-byte glyph codes with lead bytes `0x99..0x9F` and `0xE0..0xE4`. The
  table is `ps2/PyTOD2/TBL.json` (code as decimal string to character);
  `psp/tools/TBL_PSP.json` adds codes the PS2 table never listed (decode
  only). The game's text is **not** Shift JIS.
* Single bytes `0x20..0x7E` are ASCII; `0xA1..0xDF` are half-width kana.
* `0x01` is a newline. A NUL ends the string.
* `0x03..0x0B` start a tag followed by a u32 argument: `0x04` colour,
  `0x05` size, `0x06` number, `0x07` party member name (1 Kyle, 2 Reala,
  3 Loni, 4 Judas, 5 Nanaly, 6 Harold), `0x08` item, `0x09` button. `0x03`
  marks a choice record, `0x0B` switches number mode: between `<0B:1>` and
  `<0B:0>` the game draws full-width capitals, so only digits and
  punctuation belong inside.
* `0x12`, `0x14..0x18` start a variable sequence that runs to the next
  `0xBC` or `0xC0` byte.
* The text tools write tags as `<color:00000002>`, `<Kyle>`, `<button:00000035>`
  and unknown bytes as `{XX}`; `scripts/HexToJpn.py`, `scripts/JpnToHex.py`
  and the website's converter pages do the same by hand.
* `TBL.json` is still missing codes. A string with an unknown code is
  invisible to every extractor, and a fragment of it can be written back
  over the real string. Codes added so far: `0x9FF3`, `0x9FC8`, `0xE27A`,
  `0xE28E`. After any table addition, rerun the extractors and diff their
  CSV output.

## Scripts: SCPK and SCED

* A scenario package (`SCPK`) holds a background, sprites, animations and,
  last, the `SCED` script. Header: magic, then at 8 a u32 member count, at
  16 one u32 size per member, then the members back to back.
* `SCED`: magic, u32 start of the code section, u32 start of the text
  section. The code is a bytecode whose instruction widths are known
  (`psp/tools/psp_sced.py`, taken from the retail interpreter). Opcode
  `0xF8` references text: its u16 operand is the string's offset inside the
  text section. Only real `0xF8` instructions count; an `0xF8` byte inside
  another instruction's operand is not one (scanning raw bytes once
  damaged a branch and froze a scene).
  On PS2 this hit 16 scripts up to 1.3.8: PyTOD2's Unpack SCED still
  collects every `F8` byte (the text files keep their extra record), and
  Pack SCED wrote a text offset into each. In the blacksmith's script
  (`06353`) the jump `F2 F8 17` at `0x1841` became `F2 F8 7A`, so a
  blacksmith without a rank (the first visit) sent the interpreter out of
  the script. Pack SCED now writes only real text references and stops if
  anything else in the code section differs from the original.
* Variables (opcodes below `0x80`): bits 4 to 6 are the type (0 s8, 1 u8,
  2 s16, 3 s32, 4 pointer), the low three bits are the high part of the
  offset, the next byte the low part. PS2 block `0x1CEE08`; `31 28` is the
  story progress at `+0x128`. Pushes `0x90` to `0xBF` keep their low bits
  in the opcode: `A2 44 23` is `0x22344` = 140100.
* A text box page holds 126 visible characters in four rows. A longer page
  loses its end and the letters that do not fit overwrite the first ones
  ("egalithic ruins"), which is why the audit treats it as critical.
* The SLPS has a SCED of its own at file `0xCFA40` (code `+0x1C`, text
  `+0x7D`): the chest messages. `slps_messages.py` patches it.
* Text is inserted by appending the changed records to the text section
  and redirecting only the validated `0xF8` operands. The operand is 16 bits,
  so a file whose text would pass 64 KB rebuilds its text section instead.
* Record format in the project's text files: one record per block, blocks
  separated by `-----------------------`, Japanese lines prefixed with `#`,
  English below. Control codes in the English must match the Japanese
  exactly (count, order, values).

## Skits and the skit text speed

* Skits are PAK files (see below) containing a `SCED`. PS2 skit files are
  in `FILE/pak1`; PSP skit member n is PS2 skit n - 159. The Skit Hut
  number is (file - 54) / 2 ("No 001" is 00056).
* Every skit line has a speed byte (frames per glyph) right before its
  `0xF8` text instruction (found by SkyBladeCloud). A skit line renders as
  one ticker line; two rows show, a line leaves when the line after next
  starts, and about 60 glyphs fit before the start scrolls away.
* A line starts at a fixed time, not when the previous text is done. Each
  skit plays one voice track (the FILE.FPB member right after the skit,
  `00066` plays `00067`), and before each line the script waits twice,
  `FE <push T> CE C0 F3 ..` and `FE <push T+3> CF C0 F3 ..`, T in frames
  (59.94 per second) since the skit started. T+3 is the line's cue. All
  2412 timed lines have one, in rising order. Measured on dreck's 1.3.0
  and Japanese recordings (2026-10-16): line changes in both languages land
  on the cues within 3 frames; the next line's box starts moving at its
  first wait (cue - 3), a line's first glyph appears about 13 frames after
  its cue, and the skit closes 4 frames after its voice track ends. Text
  still revealing when the next line starts keeps revealing in the upper
  row while the next speaker talks (seen in the 1.3.0 recording); the last
  line has until the skit closes.
* `ps2/PyTOD2/skit_speed.py` sets each line's speed from its window, the
  frames from its first glyph to the next line's box:
  `window = max(next cue - 3 - (cue + 13), original speed * Japanese glyphs)`
  (last line: `voice track frames + 4 - (cue + 13)`), then
  `speed = window // English glyphs`, at most the original, at least 1.
  So the English ends revealing before the next line starts, or no later
  than the Japanese where the Japanese itself runs past the cue. Budget
  (audit `skit-budget`): a line that fits one 60 glyph row may need a
  speed of 2 (30 glyphs per second, the fastest the Japanese game uses,
  in `00856_02`), a longer line scrolls and needs at least 3 (20 per
  second), never more than 384 characters. Original speeds and windows are
  stored in `ps2/PyTOD2/skit_speeds.json` (`skit_speed.py table <ISO>`
  rebuilds it from the retail ISO) so repeated builds do not keep speeding
  up. `00054_02` (the opening diary) is untimed and exempt. Until
  2026-10-16 the window was `max(original speed * Japanese glyphs, PR 18
  English glyphs * 7.5 frames)`; with it 1073 of 2412 lines were still
  revealing when the next line started (802 by more than half a second).
* Glyph counting for budgets: spaces count, a name tag counts as the name's
  letters, `<button:..>` is 1, `<char:..>` is 5, other codes 0.

## PS2: FILE.FPB

* The member table is in `SLPS_251.72` from `0xDD320`, one u32 per member:
  high bits are the start offset, the low 6 bits a remainder.
* Members use the game's LZSS/RLE compressor (`comptoe`); a pure Python
  port is `ps2/menu/lzss.py`. `PyTOD2` unpacks and repacks the archive.
* PAK containers (`pak0`, `pak1`, `pak3`): a u32 count, then count pairs of
  (u32 offset, u32 size), ascending.
* Menu text lives in the `md1` overlay modules inside the archive, not in
  the executable. Three modules (`08055`, `06304`, `08996`) are also stored
  compressed inside `00017.pak3`, and that copy is the one the game loads.
* Enemy packs (`ENd` scripts, pak1 member 1, LZSS v3): text is opcode
  `0x0A`, one argument byte, then an inline NUL string, with no pointers,
  so English is pinned to the Japanese byte count. The battle banner reads a
  24-byte name field in each enemy pack.

## PS2: the executable SLPS_251.72

| Offset | What |
|---|---|
| `0x000000` | ELF start |
| `0x0C9D00` | Latin font map: one byte per ASCII code, `0xC9D00 - 0x20 + ascii` is the glyph index |
| `0x0CA328` | Latin font texture (TM2) |
| `0x0DD320` | FILE.FPB member table |
| `0x0B7000` | party arte records, 28 bytes each (pointers to menu name, reading, description) |
| `0x0FE698` | `cdrom0:\SLPS_251.72`, the return path for the Venus & Braves preview |

* The shipped Latin font is the retail texture in the executable, redrawn
  by `ps2/menu/slps_font.py` (adds `&`, `~`, `*` in cells `4B`, `4C`, `4E`
  and remaps `0x26`, `0x7E`) and, since v1.2.3, replaced by dreck's font via
  `ps2/menu/patch_font_iso.py`. Never run PyTOD2's "Insert FONT": it inserts
  the unused 2008 font and drops those glyphs.
* The font TM2 has ten 4-bit palettes of `0x40` bytes with `0x10` byte
  subheaders, then a 128 x 512 4-bit pixel matrix, low nibble first.
* The arte cut-in banner shows the string after the arte's reading
  (`ps2/menu/slps_artes.py` writes "reading + menu name" and redirects the
  reading pointer).
* **The "spare" string area `0xFAB10..0xFC530` is libcdvd's work memory**,
  written at boot at `0xFAB10` (4 bytes), `0xFBCC0` (16), `0xFC100` (4) and
  `0xFC508` (40). `ps2/menu/patch_slps_titles.py` knows these ranges (`LIVE`)
  and stops at `0xFC508`. A second free area is the zero run
  `0x115E54..0x115F60`.

## PS2: menus, Quiz Book, enemy text

* Menu tables: `ps2/menu/menu_translations.csv` (file, offset, Japanese,
  English). After any change to its English column run
  `python ps2/menu/update_former_translations.py` and commit
  `menu_former_translations.csv`, otherwise a kept FPB folder freezes whole
  files at their old wording.
* Every menu module is in the archive twice: `06798..06816` plain and
  `06817..06835` as comptoe LZSS copies of the same bytes (06817 = 06798,
  ..., 06835 = 06816). The game loads the packed copies too (the refine
  screen of 1.3.3 showed the packed 06821). `patch_menu_text.py` patches both
  (`PACKED_TWINS`); never patch bytes inside an LZSS stream (the old row
  `06822.md1,0x1CC1` did, and garbled 14 shop strings after it).
* The 2008 patch relocated many tables to English copies at the end of the
  modules, leaving the old Japanese bytes in place. Before translating a
  Japanese string in an md1, look for its English twin and check pointers,
  not bytes.
* The shop sell prompt bug ("iH*") was a 2008 pointer written over the
  string at `06803` `0x8A18` instead of into the pointer at `0x87A8`
  (`ps2/menu/shop_prompt.py` fixes it; `06803.md1` loads at `0x29BB00`).
* Quiz Book: `sfm` members, `ps2/menu/sfm_text.py` with
  `quiz_translations.csv`.
* Enemy artes and boss lines: `ps2/menu/enemy_text.py` with
  `enemy_translations.csv`; banner names `enemy_names.csv`. Text opcode
  `0A`, one argument byte, then a NUL terminated string. Two traps hid 32
  literals until October 2026: an operand `0A` right before the opcode
  ("0A 0A 07 ポイハン" in 08525) swallowed the real opcode in a plain regex
  scan, and kanji missing from `TBL.json` (三 `0xE151`, 旋 `0xE045`, ...)
  made the decoder give up. The scan now steps one byte past each `0A` and
  decodes with `TBL.json` plus `psp/tools/TBL_PSP.json`.
* Title screen credit: a 4-bit TM2 texture (PS2 `00021.pak3` member 1,
  384 x 32); `ps2/menu/title_credit.py` draws "Green Gel vX.Y.Z" (the game
  shows only the first 96 pixels).
* Cooking recipe names and a few posters are drawn into textures, not text.

## PS2: battle voices and battle subtitles

Found with PCSX2 (memory reads over PINE, call loggers) on the 1.3.1 image;
addresses are EE RAM while a battle runs.

* The battle module is `08055`, member 0 of `00017.pak3` (LZSS). The game
  loads the whole container once at boot into a heap block of its file size
  (pointer at `0x234600`) and unpacks member 0, 1 or 2 into the overlay
  buffer at `0x2AEA80` by index. `08055` ends at `0x30210C`, but the space
  behind it is NOT free: the SLPS section table lists the battle sub
  overlays `.battle_b001` .. `.battle_b016` (ends `0x3022A1` .. `0x303040`)
  and `.battle_s000/s001` (`0x303090`), and `08055` keeps variables at
  `0x3030BC`/`0x3030C4`. The boss overlays are FILE.FPB members 8933..8948
  (raw), loaded at `0x302180` by `0x2EC410` as member `8932 + [0x2FB111]`;
  that byte comes from offset 0x19 of the enemy record (`0x2E8484`), and
  the module's two 16 entry function tables at `0x2F9F6C` and `0x301F64`
  point into the overlay. Free padding inside `08055`: 28 bytes at
  `0x2EE564` between its code and its data. The caches are flushed after
  the unpack.
* Battle actors: 0x2A8 byte records in one array: four party slots (used or
  not), then the enemies. Pointer to the party at `0x2FA160`, to the first
  enemy at `0x2FA164` (party + 4 x 0x2A8), party size byte at `0x2FA195`,
  enemy count at `0x2FA196` (globals block `0x2FA000`). The halfword at actor
  `+0x13E` is the id of the voice the actor is speaking, 0 when silent;
  `+0x140` is a queued voice. `+0x149` is the character (0 Kyle, 1 Reala,
  2 Loni, 3 Judas, 4 Nanaly, 5 Harold), `+0x14C` is 1 for enemies.
* Voice routines in `08055`: `0x2ED158` (looks the id up in the character's
  VCD bank, `"VCD@"`, count, (id, offset) pairs), `0x2ED248` (loads it from
  the disc through `0x2ED448`), both end in `0x2ED7B0` (a0 actor, a1 id,
  a3 type: 0 victory, 1 hit taken, 2 arte, 3 grunt, 4 other).
* Voice id to FILE.FPB member (SLPS `0x133F30`): ids 4..515 are the party
  (member 7253 + id), 516..587 member 6669 + id (long lines: special
  victory and leader lines), 588..632 member 7181 + id (enemy grunts),
  633..864 member 7190 + id (bosses).
* Victory quote: chosen around `0x2E9100` and stored at `0x2FA0B8`: the u16
  base of the character at `0x300A00` (Kyle 77, Reala 169, Loni 252, Judas
  337, Nanaly 411, Harold 505) plus 1..4 at random, or 5, 6, 7, 9 by
  condition; ids 516..523 and 557 replace it in special cases.
* Text in battle: helper `0x2E6DA0` (a0 x, a1 y, a2 ASCII string, a3 colour,
  t0 x scale, t1 y scale, 0x100 = 1.0); colour 7 is white with the font's
  dark outline. No line breaks; the font has no `[ ] _ @ ^`. One character
  is 16 x scale / 256 pixels wide (11 at 0xB0).
* The battle frame function is called once per frame from `0x2AEC18`
  (`jal 0x2B40B8`). `ps2/menu/battle_subs.py` points that call at a 7
  instruction trampoline in the padding at `0x2EE564`, which jumps into a
  fourth, uncompressed member of `00017.pak3` (comptoe header type 0,
  `BSUB` at member offset + 12, hook code at `BSUB` + 32, then the line
  table and the strings from `battle_subtitles.csv`). The hook calls the
  frame function and draws the subtitle of every speaking actor (party,
  then enemies). The 1.3.2 version appended its code at `0x302110`, where
  the boss overlays load: every fight with a boss overlay (Elraine, Rimul,
  reported by pnvnd) froze at its start. Rule: never put code or data
  behind the end of an overlay.

## PS2: movies

* The movies are in `MOVIE.FPB`, a separate archive. The ending staff roll
  is part of movie 5 (no text anywhere else).
* `ps2/movies/build_hardsubbed_movies.py` burns `ps2/movies/subtitles/*.en.srt`
  and the credits overlay (`ending_credits.ass`), `remux_ps2_movie.py` puts
  the video back into the original packs (audio byte for byte, original
  timing), `ps2/PyTOD2/Install-HardsubbedMovies.ps1` writes them into
  `MOVIE.FPB`. Details and limits: `ps2/movies/README.md`.
* Releases take `MOVIE.FPB` from the previous release, not from a rebuild:
  movies were edited after the subtitle files were last written, so a
  rebuild from `ps2/movies/subtitles` can lose changes. Compare with the
  released movies before replacing them.

## PS2: building the image, releases

* Build base: FILE.FPB and SLPS_251.72 of the ISO with the old (2008) Cless
  English menu patch (SLPS SHA-256 prefix 4833A2A0), not the Japanese ISO.
  Its FILE.FPB differs from retail in 38 md1 menu modules (06798..06835)
  and 551 battle pak1 packs; the menu tools expect those modules. Every
  other file of the Cless ISO is identical to the Japanese one, at the same
  sectors.
* `ps2/build_ps2.py` runs the whole build headless. It loads the part of
  `ps2/PyTOD2/PyTOD2.py` above the line `Graphical Interface Start` (the
  button functions) without a window; outside Windows the comptoe.exe calls
  go to `ps2/menu/lzss.py` (same stream format, not always byte identical,
  the game reads both).
* `ps2/menu/replace_iso_files.py` writes FILE.FPB, SLPS_251.72 and MOVIE.FPB
  into a copy of the Japanese ISO in place. Retail order on the disc:
  SLPS_251.72 at sector 289, MOVIE.FPB at 87440, FILE.FPB at 838649 and
  last, so only FILE.FPB may grow (into the area after it; the closing UDF
  anchor moves). Each file has one UDF short allocation descriptor whose
  length field holds the plain byte count even above 1 GB (retail does the
  same for file.FPB); the UDF names are lowercase on retail (file.FPB,
  movie.FPB). fix_disc_layout.fix then rounds the image to whole 16-sector
  blocks.
* Reproduction check (2026-10-20): the 1.3.0 commit built this way matches
  the released v1.3.0 image in 9,091 of 9,095 FILE.FPB members; the other
  four are merged fixes the release lacked.
* `verify_menu_patch.py` counts "Enemy extras" (Japanese literals in battle
  scripts with no table row): 34 in v1.3.0, 26 in v1.3.1, 0 since the
  enemy_text.py scan fix. The release gate allows 0 and is strict on
  everything else.
* Release font: `ps2/menu/font-ready_finalv2.png` (dreck, since 1.3.4;
  `font-ready_final.png` before), applied with `patch_font_iso.py` on the
  finished image.
* Quote cells: the retail map at `0xC9D00` sends `'`, `"` and `` ` `` to
  cell `0x09` (a closing single quote). `slps_font.py` copies that glyph
  into cell `0x03` (the retail middle dot, unreachable from the map) while
  0x03 still holds the dot, and points `'` at `0x03`. A custom sheet draws
  the apostrophe in `0x03` and the double quote in `0x09`; the v2 sheet
  does. A sheet that keeps the retail dot in `0x03` would turn every
  apostrophe into a dot, so the verifier reports it as "MIXED".

## PSP: the executable BOOT.BIN

* `PSP_GAME/SYSDIR/BOOT.BIN` on the UMD is already the decrypted executable
  (a plain PRX). The build writes the patched one over both `BOOT.BIN` and
  `EBOOT.BIN`.
* Segments: text and rodata at vaddr `0x0`, file offset = vaddr + `0xC0`;
  data at vaddr `0x1DCC00`, file offset = vaddr + `0x100`. Runtime module
  base is `0x08804000` (runtime = vaddr + base), which maps debugger
  addresses back to the file.
* Relocations (section type `0x700000A0`, from file `0x29FB80`, 8 bytes
  each: u32 offset, u32 info). Info = type | ofsbase << 8 | addrbase << 16;
  the patched word's address is `ph[ofsbase].vaddr + offset`, the target
  is the stored value plus `ph[addrbase].vaddr`. Types: 2 = 32-bit data
  pointer, 5/6 = HI16/LO16 address pair built in code (`lui`/`addiu`),
  4 = jump target.
* A string can be reached through a data pointer, through a code address
  pair, or both. Rewriting only the data pointer leaves the screens that
  use the code path in Japanese (example: 防御回数 at file `0x1AB0D4`,
  data pointer redirected to "Block Count", `lui`/`addiu` at `0xFAE9C`
  still builds the old address).

## PSP: file.fpb

* The member table is in BOOT.BIN at `0x29531C..0x29E9AC`: high bits are
  the start (sector * `0x800`), the low 11 bits a remainder; a member ends
  `remainder` bytes before the next member's start. 9,636 members.
* Compressed members: byte `0x04`, u32 packed length, u32 unpacked length,
  raw deflate. Nested deflate entries inside containers use the same header
  and may carry 4 to 16 bytes of alignment padding. A raw container with
  four entries also starts with `04 00 00 00`; tell them apart by the
  packed length. The game's compressor is not stock zlib, so unchanged
  members are copied byte for byte (`psp/tools/psp_fpb.py`).
* Containers: `SCPK` (scenario), PAK as on PS2 (entries padded to 16
  bytes), deflate entries inside PAKs. Other leaf types seen: `MCD`, `MFH`,
  `MDL@`, `anp2`, `ENd` (enemy scripts), `SFM_` (Quiz Book), `TM2#`/`TM2@`
  (TIM2), `MIG.` (GIM), `RIFF`/`VAGp`/`MThd` (audio).
* Member 0 is the dialogue font, member 1 lists the Shift JIS code of every
  glyph in order. Story and skit voices, battle voices and music are mapped
  in `audio/`.

## PSP: fonts and lowercase

* Two fonts. **Font 0x01** = member 0: a swizzled 4-bit texture, 256 x 4400,
  23 pixel cells, 11 per row (`slot = row * 11 + col`, `A` = slot `0x17`).
  **Font 0x02** = a 128 x 512 icon/ASCII font in the executable (12 x 16
  cells, 10 per row) that most of the UI uses; it has no free cells. Its
  button glyphs use palette indices 7 to 14, coloured only in some of its
  ten palettes.
* Two-byte codes map to glyphs as `(lead - 0x99) * 187 + (second - 0x40)`
  with two skipped second-byte values (u16 code map at file `0x27DB40`).
  Single ASCII bytes go through an 8-bit slot table at file `0x27DD40`
  where `a..z` point at the same slots as `A..Z` (the uppercasing).
* Lowercase (SkyBladeCloud's method, `psp/tools/psp_lowercase.py`): draw
  `a..z` into font 0x01's free slots `0xD9`, `0xDA`, `0xDC..0xF3` (slot `0xDB`
  is the retail apostrophe), remap them in the slot table, and force the
  three ASCII text walkers to font 0x01: dialogue `0x13EEC4`, speaker names
  `0x143444`, menu/battle `0x14A084` (an `ori` whose low nibble is the
  font). A fourth routine, `0x144248` (wrapper `0x1464BC`), draws "bold"
  menu text (party names, menu tabs, Custom menu values, arte grid, Battle
  Rank, HP/TP/LV) with the icon font's geometry hard-coded; it gets its own
  copy of the retail table. Its two-byte path (the kana of the name entry
  keyboard) maps codes to font 0x02 cells through `0x144604` (low 8 bits).
  Since October 2026 the variable width font step gives it lowercase: a copy
  of font 0x02 with `a..z` drawn over hiragana cells 49..74 lives in the
  string pool (32 KB, pre-swizzled), `a..z` in the private table point at
  those cells, and a hook at the routine's start binds the copy
  (`sceGuTexImage` at `0x59E4`) unless the string has a two-byte code that
  `0x144604` maps to cells 49..74, so the keyboard keeps its kana. Font
  0x02 itself stays retail: it has no free cells (the bottom left block is
  the stone texture of the round "next" indicator).
* `--lowercase-font off` builds without all of this (the v0.2.1 build).

## PSP: text renderers and the variable width font

Verified in PPSSPP (debugger breakpoints and memory checks), October 2026.
Runtime address = vaddr + `0x08804000`.

* **Text boxes.** `0x13EADC` lays out one line into 10-byte glyph records at
  window + `0x2CC`: `[0]` font type, `[1]` reveal alpha, `[2]` colour, `[3]`
  unused in retail, `[4]` glyph slot, `[6]` width, `[8]` height (1/16 px).
  Single-byte path `0x13EE00..0x13EE44`, two-byte path `0x13EC94..0x13ECD8`,
  tags `0x13EFD8`. The glyph loop `0x140C7C` (font-1 sprite `0x140CE4`)
  draws each sprite from x to x + width and moves x by the same width.
  Before a box opens, `0x13E340` sizes it with the measuring walker
  `0x1426B4` (single-byte width `0x14283C..0x142868`).
* **Text printer.** Walker `0x142F0C` calls put-char `0x1432C0` (labels such
  as "notice", choices, item names, side panels). Single-byte path
  `0x143380..0x1433BC`; the font select at `0x143384` is the one the notes
  used to call the speaker name walker.
* **Ticker walker** `0x149E74` (skit lines, some battle and menu text): 8-byte
  records at object + `0x1BC`, `[0]` colour index << 4 | font, `[1]` reveal
  alpha, `[2]` glyph, `[4]` width = advance, `[6]` height. Draw loop
  `0x14A238`, font-1 sprite `0x14A380..0x14A4C8`.
* **Bold routine** `0x144248` (called only by the wrapper `0x1464BC` and
  by itself for inserted names): font 0x02 sprites, cell = slot (10 per
  row, 12 x 16), fixed advance `ctx[4]` at `0x144438..0x144448`. The
  wrapper binds font 0x02 with `sceGuTexImage(0, 128, 512, 128, ptr)`; the
  texture lives in bss at vaddr `0x54C7D0` (swizzled at startup).
* The menu tabs and other widgets (`0xF16C0`, `0xF5940`, `0xF5C8C`) draw
  through the bold routine or the text printer.
* Font 1 cells are 23 px but single-byte text draws them half a cell wide
  (about 9 x 11 px on screen, 22 % narrower than tall).

The Latin letters themselves (`psp/tools/psp_latin_font.py`, since PR 126):
every printable ASCII character is drawn from one font, Fira Sans SemiBold
(SIL Open Font License, `psp/fonts/`, subset to ASCII), into font 1 and into
the bold menu font copy, on one baseline with one cap height and x-height,
in the retail style (white fill, soft dark outline). Before that the PSP
mixed retail full-width capitals with two different sets of lowercase
letters, so lines bounced up and down. `python psp/tools/psp_latin_font.py
render` (Pillow) writes `psp/fonts/latin_glyphs.json`; the build reads only
that table. Sizes (cell pixels): font 1 cap height 13, baseline row 18;
font 2 cap height 10.6, baseline 12.6; descenders are squeezed just enough
to fit the cell. On screen a font 1 cell is about 16.5 px (0.72 of the
cell) in both directions when drawn a full cell wide, so the hooks draw
single-byte sprites a full cell wide (square, like kanji; SX = 512).
* Characters that share a slot (`-~_`, `(<{`, `)>}`, `:;`, `` "` ``) get the
  first one. Slots are shared with the full-width (two-byte) Latin codes, so
  full-width Latin text would show the narrow letters in wide full cells:
  `psp_menu.fullwidth_to_ascii` turns every standalone string of only
  full-width Latin, digits and punctuation in `.rodata`/`.data` (30 labels:
  ＮＥＷ　ＧＡＭＥ, ＨＰ, ＧＲＡＤＥ　ＳＨＯＰ...) into ASCII; runs longer than 16
  characters are data (the name entry alphabet) and stay.
* Font 1 has no room for separate Latin cells: it is 256 x 4400 = 191 rows
  of 11 cells (2101 glyphs), all used except a handful.

The variable width font (`psp/tools/psp_vwf.py`) hooks all of these:

* The width tables come from `latin_glyphs.json`: (pen position in the
  cell, advance) per slot, the font's own advances plus a little tracking;
  digits share one advance. The hooks also support a y offset and a
  horizontal squeeze per slot (all 0 now; the first version used them for
  descenders and the hyphen before the glyphs were redrawn).
* Layout hooks store the glyph's advance (line width, box size and ticker
  scrolling follow it); draw hooks draw the full sprite shifted left by the
  bearing and move the pen by the advance. Single-byte sprites are drawn a
  full cell wide (twice the retail half cell, square proportions).
* Records are told apart without new fields: the text box layout marks
  single-byte records with `[3] = 1` (the two-byte and tag paths now clear
  it), the ticker compares width and height (half-width cells are 0.8 times
  the height, kanji 1.6 times), the bold routine derives the cell from the
  texture coordinates it wrote.
* **Rules for code patches** (learned here): never overwrite a word the
  loader relocates (`lui`/LO16 users, `j`, `jal`: check
  `psp_pool._relocs`); keep them in place and patch around them. One
  exception is safe: a `jal` whose relocation names the text segment
  (address base 0, at vaddr 0) may get a new target in the same module,
  the pool included, because the loader adds the load address to whatever
  target the word holds and every segment is loaded at load address +
  vaddr (`psp_battle_subs.py`, `0x1B27C`). Reach new
  code without new relocation entries: build its address from a register
  that already holds a relocated address (the slot table in `v1`/`t7`/`a0`,
  data + `0xA0DE0` in `s2`) or from `ra` after a `bal`. New code lives in
  the string pool segment (the kernel ignores segment flags; Allegrex has no
  execute protection; loadcore flushes the caches after loading).
* A call sequence must not cover a word that other code jumps to (a
  branch or jump target, or a code address in a jump table): code entering
  there runs the middle of the sequence. PSP 0.3.1 to 0.3.3 had the bold
  routine's tail `0x14444C`/`0x144450` overwritten; its control code paths
  and jump table (`0x1D7A28`) enter there, and a bold string with a control
  code (the item and arte target window) jumped into the hook with a bad
  pointer: the "use from the menu" crash. `psp_vwf.check_entries` now
  refuses such a site at build time; `KEEP_RETAIL` lists the words kept.
* Memory reads of code in PPSSPP show JIT markers (`0x68......`) instead of
  the real word; compare files, not RAM, when checking a patch.
* `psp/tools/patch_font_iso.py` exports, prepares, checks and patches PNG
  font sheets for both fonts (`psp/tools/FONT_CUSTOMIZATION.md`).

## PSP: menus and the string pool

* Menus are compiled into BOOT.BIN. `psp/tools/psp_menu.py` writes English
  that fits the Japanese slot in place (`psp_menu.tsv`). The full-width space
  must be encoded as `0x9940` (`{99}{40}`), the code retail menus use, on
  BOTH sides: the TBL encodes U+3000 as the filler `0xE499`, so until
  October 2026 every table key with a space (all shop names, scene titles)
  silently never matched (`psp_menu.encode_keys`).
* Longer strings go to a new load segment appended at the end of the file
  (`psp/tools/psp_pool.py`, vaddr `0x881000`, the program header fits the
  zero gap before `.text`); every standalone copy of the string has its
  32-bit data pointers and code address pairs rewritten.
* **The pool's program header must sit between text and data.** The PSP
  kernel (loadcore `sceKernelLoadExecutableObject`; a PS Vita in Adrenaline
  runs the same kernel) loads PT_LOAD headers only while they are
  consecutive from the first one, stops at the first other header (which
  must be the relocation header), counts at most 3 loaded segments, and
  zero-fills the bss of the last loaded segment only. PPSSPP loads every
  PT_LOAD header wherever it is. With the pool as header 3 after the
  relocation header (builds up to PSP 0.3.0) the pool was never loaded on
  hardware: blank or random pooled labels, a blank bold menu font table,
  and freezes when the game's own data reached that memory. The build's
  last step (`psp_pool.make_hardware_loadable`) reorders the headers to
  text, pool, data, relocation and renumbers the segment indices in every
  relocation entry (data 1 to 2, pool 3 to 1); `check_hardware_layout`
  refuses an image the kernel would load differently. Tools that parse
  relocations with fixed header indices must run before that step.
* Where a string starts (`psp_menu.string_start`, October 2026): after a NUL,
  unless that NUL is the end of a control code's 4-byte argument
  (`<button:00000036>` = `09 36 00 00 00`), or at any address the executable
  points at (`referenced_offsets`: data pointers and `lui`/`addiu` pairs),
  because some strings follow binary data with no NUL in front (リファイン
  after a float at `0x1C3A8C`). The menu table is applied longest key first.
  Before this, fragments inside button legends and confirmation dialogs were
  patched in place (決定 / Back), after which the whole record never matched.
* Code-built addresses (`psp_pool._code_pair_groups`): a run of HI16
  relocations and the LO16 entries after it. LO16 entries of another
  segment can sit between them (a data address finished with its own
  `lui` elsewhere); until October 2026 such an entry marked the whole run
  as mixed and dropped it, so 302 code-built string addresses (the Artes
  legend at `0x1C910C`, built at `0x128C24`/`0x128C28`, among them) were
  neither seen as string starts nor redirected to the pool. They are now
  skipped instead.
* `psp_menu.ADDRESSED` patches a few strings at one address only, where the
  same text needs other English elsewhere: the battle result fragments at
  `0x1F2390` (の, エンチャント, スキル, スペル, を習得), emptied like on the PS2
  so the enchant line reads "Loni: Increase Accuracy".
* BOOT.BIN contains one SCED script of its own at file `0x282F40`: the
  shared event for treasure chests and pickups (item obtained, inventory
  full, empty chest, Gald and Lens found, the Lens "take / put back" choice,
  game over epilogue, title earned). Its strings are reached only through
  its F8 operands, so menu tools never saw them.
  `psp/tools/psp_boot_script.py` and `psp_boot_script.tsv` rebuild its text
  area in place (588 bytes of room).
* Item and arte descriptions are two-line records `line1 0x01 line2` stored
  as one string; key them with `{01}` in the tables. Rows reused from the PS2
  SLPS dump lost that break and glued the words ("releases aflurry",
  "effective onaerial"); 26 such rows got their `{01}` back in October 2026
  from the PS2 strings (a dropped 0x01 between two letters).
* The skill cost line under an Enchant/Skill description is built from
  fragments: SJIS `SPを` (0x19BED8), %d, `、` (0x19BEF0), SJIS `TPを`
  (0x19BEE0), %d, `消費` (0x19BED0), `。` (0x19BEE8); English " SP 12, TP 5
  used." (`psp_menu.ADDRESSED`, `SJIS_ADDRESSED`, table row 消費).
* Enchant level rows are built at run time (builder vaddr `0x110700`) in a
  0x80 byte row: filled with spaces, the name copied to its start, then from
  byte 20 per level three colour tags, a space and a full-width digit
  (0x994E..0x9951), then a NUL. The rows are widgets drawn centred in a 16
  cell column (4864 units at glyph size 0x130, 304 units per cell); the
  level cursor takes its x from a fixed table, halfwords at vaddr
  `0x23D3CC` (retail 3200, 3200, 3664, 4128, 4592). Retail names are kanji,
  so every row was 16 cells wide. With the variable width font English rows
  differed, the names started at different x and the digits drifted (PSP
  0.3.8, playtest tab 15). Since November 2026 `psp/tools/psp_enchant.py`
  hooks the builder at `0x1107D0` and pads every name to 230 font pixels
  (10 cells): spaces of 8 px, the rest as one space inside
  `<size:N>..<size:100>` (N = pixels * 32; the measurer and the printer
  scale a space's advance with the size tag, checked in PPSSPP). All rows
  are then one width, the names line up on the left and the digits in four
  columns; the cursor table gets those columns (3246, 3246, 3664, 4082,
  4499).
* Enchantment names: the PSP table at BOOT `0x1A147C..0x1A2384` (name +
  description pairs, one data pointer each) is the PS2 list in the SLPS at
  `0xB8820` (8 byte records). Since November 2026 the PSP uses the PS2
  English for all 62 ("Penetrate Elemental", the 20 byte row cut "Penetrate
  Elemental Attack"; "Thievery", "Arte Extension", ...); `psp_enchant
  check_names` refuses a name wider than the row's name area.
* Custom > Menu Background: its rows (`0x1C702C..0x1C707C`, the G and B rows
  shared by all four corners) are drawn centred and lined up by padding with
  the SJIS full-width space 0x8140. The English rows are padded the same
  way as the enchant rows (label + padding = 124 font pixels, then
  `.Ｒ`/`.Ｇ`/`.Ｂ`), so the R/G/B column lines up (`psp_menu.tsv`).
* The arte grid (Enchant > character) is one list of widgets (descriptor
  and runtime object at vaddr `0x23BF3C`, glyph size 0x130 x 0x170 at
  +0x3E/+0x40, item callback `0x112490`). The upper block (artes) is drawn
  by the text printer; the lower block (flag bit 0, set by the callback at
  `0x11254C`) by the bold routine, bigger. Labels are centred in their
  column by the box measurer, which counted one fixed cell per bold letter
  while the bold hook draws proportional letters: the lower block sat left
  of the upper columns and hit the box edge (PSP 0.3.8). `psp_vwf` now
  measures font 2 single-byte letters with the bold advances (cell from the
  bold routine's private slot table), which centres every bold label as
  drawn, and `psp_enchant` redirects the callback's `j 0x1124C4` at
  `0x112550` (R_MIPS_26 against the text segment) to a hook that sets the
  lower block's glyph size to 0x108 x 0x140 and jumps back.

## PSP: enemy names, movies, title

* Mystic Arte cut-in banners are inline `0A` strings in LZSS packed `efD`
  effect scripts (PAK child 0 of members `09029..09075`, any argument byte);
  `psp_monsters` unpacks them and writes the English centred in place.
* Enemy and Monster Book names live in the battle-resource members around
  `08378..09565`, one PAK level deep and then inside a raw deflate blob, in
  the game encoding (`psp/tools/psp_monsters.py`, `psp_monsters.tsv`). The
  encounter banner at the start of a battle ("Owlbear  1") reads the TEKI
  list in member `08331` (PAK child 2, comptoe LZSS, codec
  `ps2/menu/lzss.py`): "TEKI" then 256 records of 28 bytes, a 24 byte name
  (game encoding, space padded) and 4 bytes of data; slot n = row n of
  `ps2/menu/enemy_names.csv`. `psp_monsters.patch_teki` writes English
  there (October 2026). The Monster Book screen most likely reads the same
  list; not yet seen in game.
* Movies: `/PSP_GAME/USRDIR/movie/0NN.pmf` (PSMF, H.264 + ATRAC3plus). PSP
  movie N is PS2 movie N - 1 frame for frame; PSP 012 repeats 008.
  `psp/tools/psp_movies.py` burns the PS2 subtitle tracks, `psp_pmf.py`
  rebuilds each navigation unit keeping audio and timing. The PSP staff roll
  differs from the PS2 one and has its own table (`psp_credits.tsv`).
  Retail video: H.264 Main profile, level 2.1, CABAC, one reference frame,
  no B frames and no weighted prediction (PPS weighted_pred_flag 0). x264
  enables weighted P frames by default; PSP 0.3.2 (checked) shipped movies
  with it (flag 1 in every PPS of 002 to 006, 008, 009, 011, 012). The
  encoder now passes `weightp=0` and refuses a unit whose PPS has the flag
  (October 2026), because the PSP decodes video in hardware and software
  decoders (PPSSPP) accept both.
* Title credit: 4-bit TIM2 in member `00002` entry 1 (128 x 32),
  `psp/tools/psp_title.py`.
  The game draws only the first 96 pixels of line one (as on the PS2), so
  the label is "Green Gel vX.Y.Z" and `psp_title.py` refuses wider ones;
  "Green Gel Patch v0.3.2" (117 px) showed as "Green Gel Patch v0".
* XMB background `PSP_GAME/PIC1.PNG` (480 x 272): Japanese taglines on the
  band at the bottom right and the designer credit at the bottom left.
  `psp/tools/psp_pic1.py` (Pillow) fills them from the background and draws
  English plus "Green Gel Group English Patch vX.Y.Z"; build_psp runs it
  with `--version`.
* World map text: members `09272..09276` are sizes packs (u32 count, u32
  sizes, children back to back, every size a multiple of 4), one per era
  (present, future, altered present, Great War, final present). Child 19 is
  the world map field script, an uncompressed `SCED`; the location name
  that appears over a town or dungeon, signposts, mine labels, the inn on
  the map, the box puzzle, the Draconis anchor scene and the ending
  monologue are its F8 strings. PSP twin of the PS2 `09028..09032.pak0`.
  The `クレスタの街` / `ラグナ遺跡` list in BOOT.BIN is a different list
  these labels never read. `psp/tools/psp_worldmap.py`, `psp_worldmap.tsv`.
* World map pack buffer: the game reads the pack of the current era into a
  fixed buffer of `0xFD8C0` bytes and loads member `09347` (a 2 child pack,
  133,824 bytes) right behind it, at pack + 0xFD8C0 whatever the pack size
  (RAM of the retail game and of 0.3.5 in PPSSPP, final era, 2026-10-23).
  The largest retail pack is `09276` at 0xFCE30. PSP 0.3.5 appended every
  English string and made `09276` 1,039,980 bytes, so 1,452 bytes of it
  shared memory with `09347`: Vita (Adrenaline) crash C1-2858-3 when the
  game went back to the world map after a battle or a town in the final
  era. PPSSPP always loaded `09347` second (it overwrote the tail of the
  pack, children 60 and 61) and showed nothing. Rule: a member that grows
  past the largest retail member of its kind can overflow a fixed buffer
  that the emulator never shows; prove the room in RAM. psp_worldmap now
  writes English into its Japanese slot when it fits
  (`psp_text.insert_sced_compact`) and refuses a pack whose sector rounded
  size is over the buffer.

## PSP: battle voices and battle subtitles

The PSP port compiles the PS2 battle engine into BOOT.BIN (source paths
`../btl/bt_main.c` and so on in its strings), so the PS2 facts above
carry over with new addresses. Found in PPSSPP on the retail image;
vaddr (file offset = vaddr + 0xC0, runtime = vaddr + 0x08804000).

* Battle globals at `0x60DBC0` (data segment `0x1DCC00` + `0x430FC0`,
  the code builds it with `lui 0x43` / `0xFC0` under a data segment
  relocation), laid out like the PS2 block `0x2FA000`: `+0x160` party
  pointer, `+0x164` first enemy (party + 4 x 0x2B8), `+0x195` party size,
  `+0x196` enemy count.
* Actors: 0x2B8 byte records (PS2 0x2A8). The PS2 fields sit 0xC later:
  `+0x14A` voice id being spoken (0 when silent), `+0x155` character
  (0 Kyle ... 5 Harold), `+0x158` 1 for enemies. The voice ids are the PS2
  ids (seen: Kyle 4, 5, 10, Loni 179, 180, the Loni victory quote 256), so
  one table serves both versions.
* Voice files: battle voices are VAG members `7311..8323`; PS2 member + 126
  up to PS2 7995, + 143 from PS2 7996 (17 story voices `8122..8138` sit in
  between), plus 126 PSP only `BTL_xx_xx_xx` files at `8198..8323`
  (`audio/voice_pairs.csv`).
* The battle runs inside `0x1B164`; once per frame it calls the frame
  function `0x1B2F4` from `0x1B27C` (`jal`, return `0x1B284`).
* Text helper `0x544F8` (draws "ENEMY DATA"): a0 x, a1 y, a2 string, a3
  colour, t0 x scale, t1 y scale (0x100 = 1.0), the PS2 signature. It sets
  up the game's text printer (`0x14423C`, position `0x146450`, scale
  `0x146464`, colour `0x146484`, print `0x1464BC`), so the variable width
  font and lowercase apply. Coordinates are the PS2 screen space, 640 x
  448, shown at 0.75 across and about 0.61 down; at scale 0x100 a glyph
  advances 1.05 times its `latin_glyphs.json` advance. x : y = 1 : 1.25
  keeps the letters in proportion; the subtitles use 0xD0 x 0x100 (about
  80 % of the menu text), 24 units per line. The victory item banner ("Cheap Meat") sits
  at y 360..386 of that space, just above the HP bars.
* Added Arte (追加特技) banners: 14 names inside battle scripts compiled
  into BOOT.BIN, file `0x1EE4A2..0x1EEE6B`: opcode `0A`, an argument byte
  (0x00, 0x04, 0x06 or 0xFF), the name inline (4 kanji, 8 bytes), NUL, then
  more bytecode. No pointers, so the English keeps the 8 bytes, space
  padded (`psp_menu.INLINE_BANNERS`, PS2 names from the 08055 literals).
  Voice requests: `0x5B63C` (a0 actor, a1 voice id) sets `+0x14A` or queues
  the voice in `+0x14C` with a delay in `+0x150`; player `0x5BA48`; the per
  frame updater `0x5B8A8` clears `+0x14A` when the sound ends.
* `psp/tools/psp_battle_subs.py` appends a hook and the subtitle table to
  the string pool and gives the `jal` at `0x1B27C` the hook as its target;
  the hook calls the frame function and draws the lines of every speaking
  actor (party, then enemies) from `psp/text/battle_subtitles.csv`. Blocks
  stack upwards; one that would reach above `TOP_Y` (four lines above the
  bottom line) is left out.
* Story voices in battle: the last Fortuna fight plays 17 story voices
  (PSP members `8122..8138`, PS2 `5731..5747`, Fortuna, Kyle and the party
  while the Atamoni Ovum falls). They are ATRAC3plus streams, not battle
  voices, so no actor holds an id and the subtitle hook cannot see them.
  The game has one ATRAC stream channel, vaddr `0x452DC8` (runtime
  `0x08C56DC8`): `+8` the file name "file.fpb", `+0` state (nonzero while
  it streams, 6 while reading), `+0x88` the file offset of the next read
  (advances in 0x800 multiples), `+0x90` the buffer. Not subtitled yet.
* Exchanges between party members (victory lines 516..523, 557) carry
  the names in the English ("Kyle: ...|Loni: ..."); the speaker column
  holds one name only.

## Skit indicator: how SELECT finds a skit

The Lumina Tales concept (requested in the thread, 2026-11): while a skit
can be started with SELECT, the field shows "SELECT" and the skit's title.
Both versions decide it the same way; found in PPSSPP (PSP, vaddr; data
references in the code are relative to the data segment `0x1DCC00`) and
statically in the PS2 SLPS (its twin functions sit next to the same
constants 10000/20000/30000/40000 of the skit state machine).

| | PSP vaddr | PS2 |
|---|---|---|
| SELECT check | inside the field frame `0x14BC10` (`0x14C048..0x14C0B4`) | own function `0x11C230`, called from the field overlays (seen: the world map, `jal` at `0x2B4E50` and `0x2B671C`) |
| event running (no SELECT) | word `0x662A64 + 0x1548` | word `0x1CEE08 + 0x1548` |
| field accepts SELECT | `0x15638C` nonzero | `0x126DC8` nonzero |
| pad edge, SELECT bit 0x100 | `0x13BAD4(0)` | `0x10B028(0)` |
| skits locked | signed byte `0x656CA8 + 0x2AA2` negative | byte `0x1B8278 + 0x1ED6` bit 0x80 |
| mode 6 (`0x133274` / `0x100BD0`) | no skit while `0xA03C0` returns nonzero | `0x2B8440` (overlay) nonzero: forced skit 0x255 or 0x264 |
| find the skit | `0x158C98` | `0x129510` |
| found skits (halfwords, at most 8), count at +0x10 | `0x55EF30` | `0x24A878` |
| random pick | newlib `rand()` `0x18741C`, 64 bit state at reent (`0x185874`) + 0xA8 | `0x190540`, word at `[0x1FD1E4] + 0x58` |
| start the skit | `0x158EB4(number, 3)`, number at `0x662A64 + 0x1CE8` | `0x129758(number, 3)`, number at `0x1CEE08 + 0x1CE8` |
| title table (entry n = skit n) | `0x289400` (623 entries, some empty) | SLPS file `0xD7400` (vaddr `0x1D6400`) |
| a skit plays | bit 0x40 of `0x662A64 + 0x1544` | bit 0x40 of `0x1CEE08 + 0x1544` (event word `+0x1548` is 0x40 then; story scenes 2, 4, 6, 0xA) |

* The find function walks the skit lists of the current place (PSP
  `0xABE24 + 0x1DCC00`: pairs of list id and a "skip seen skits" flag), and
  checks every entry with `0x15D14C` (PSP): entry `+0` skit number, `+2`
  list id, `+4`/`+8` story progress range (word `0x485E64 + 0x128`
  relocated), `+0xC` a list of flag conditions, and the seen bit of the
  skit at `0x656CA8 + 0x3A00` (bit n). Apart from `rand()` it only writes
  its own scratch globals, so it can be asked every frame with the
  `rand()` state saved and restored.
* Skit number n is Skit Hut number n and file member 54 + 2n on PS2,
  213 + 2n on PSP (the game asks for member `0x90000 + 2n`, group 9).
* After a skit the next available one is found at once; when none is left
  the indicator is gone (the Lumina version kept the old title).
* Some lists do not skip seen skits, so the game offers a seen skit again
  (on the world map "Seeking the Hero 1" comes back after it played).
  Since PS2 1.3.7 / PSP 0.3.9 the indicator shows only skits not seen yet
  (pnvnd: after all skits were seen the last one stayed on screen): the
  shown one while it is listed and unseen, else the first listed unseen
  one, else nothing. SELECT itself is unchanged and may still replay a
  seen skit. Seen bits: PS2 byte `0x1B8278 + 0x2E30 + n / 8`, bit `n & 7`
  (tested by the checker `0x128F78` when the list's flag says so); PSP
  `0x656CA8 + 0x3A00`, same layout. When the search returns 0 the
  indicator shows nothing and the pick hook returns 0.
* Titles can hold a character name code: PS2 `07 n 00 00 00`, PSP `07 n`
  (n = 1 Kyle .. 6 Harold); 11 PS2 titles are only a name ("<Reala>").
  The print helpers do not know the code (1.3.6 drew it as a glyph), so
  the hooks copy the title into a buffer with the English names.
* PSP: `psp/tools/psp_skit_indicator.py` retargets two relocated `jal`
  words, `0x14BF74` (the last update of the field frame, `jal 0x14CC70`)
  and `0x14C08C` (`jal 0x158C98` on SELECT), to code at the end of the
  string pool. Text through the battle subtitle helper `0x544F8`, colour 6
  yellow, 7 white, scale 0x100 x 0xE0 (at 0x100 high the box cuts the
  descenders). The frame
  hook asks at the end of a frame and SELECT is read in the next one, and
  the list can change in between (on the world map 0.3.7 showed "Landmark"
  and played "Trap", reported 2026-11-15): SELECT plays the skit that was
  drawn in the last frame, without a second list check (a halfword "on
  screen" flag next to the shown skit). The helper's font cells drew on
  black boxes on the field: the field leaves an alpha test function that
  passes their transparent pixels. The hook sets `sceGuAlphaFunc(GREATER,
  0, 0xFF)` (`0x9F8C`, what the game sets almost everywhere), turns the
  alpha test and blending on (`sceGuGetStatus 0x8E68`, `sceGuEnable
  0x8D28`; states 0 and 4, the switch `0xA334` writes GE commands 0x22 /
  0x21) and restores the two enables after the text (`sceGuSetStatus
  0x8DDC`). The print `0x1464BC` sets the blend function itself
  (`0x53A4(0x44)`: add, 2 x source alpha, 1 - 2 x source alpha, PS2 style
  alpha 0x80 = opaque) and reloads the font texture and its colour table
  (`0x59E4`, `0x58A8`, cached at `0x2D6AA8`); none of those was the cause.
  0.3.8 drew the skit's title at the top while a skit played; on the world
  map the skit's own layer covered it (it showed only while the skit faded
  out, pnvnd) and the testers did not want it, so 0.3.9 dropped it.
* PS2: `ps2/menu/skit_indicator.py`. The handler is only called from the
  field overlays, so the decision sits inside it: the pad read `jal
  0x10B028` at `0x11C288` (reached once the event and field checks passed)
  and the search `jal 0x129510` at `0x11C32C` (SELECT) go to 7 word
  trampolines at the end of the second string pool (SLPS file `0x115EE0`,
  zero after the strings `slps_menu_patch.json` places there), which jump
  into a new last member of the resident `00017.pak3` (after the battle
  subtitle member, found through the container's offset table as the
  battle trampoline does). The frame entry only decides which skit to
  show and sets a "draw" halfword; it draws nothing.
* PS2, drawing (since 1.3.7): 1.3.5 and 1.3.6 drew in the field pass, so
  water reflections and other field sprites drawn later covered the text,
  dark places dimmed it to near black (Kpeshin's screenshot) and the font
  cells needed the alpha test (blue edges on the world map). Now the text
  layer `0x10DE58` draws it, which runs after the field, the portraits
  and the minimap. It has two exits: `j 0x14F218` at `0x10E130` (tail
  call that restores the full scissor, taken while a window or the skit
  ticker is up) and `jr ra` at `0x10E15C` (taken when no window is open,
  every other field frame: the byte at `[fp - 0x6E90] + 4` is 0). Both go
  to trampolines (third and fourth); the code draws when the frame entry
  asked in this frame, after setting the full scissor itself on the
  second exit (`SCISSOR_1` `((0xE000 << 30) | 0x9FC0) << 10`, the value
  the first exit uses).
* PS2 look (pnvnd's 1.3.6 sheet, Tales of Rebirth and Abyss style; the
  1.3.6 outline of four black copies looked harsh; redrawn after 1.3.8):
  GS primitives through `0x14F218` (one A+D register write per call, also
  `PRIM`, `RGBAQ`, `XYZ2`; values built with `ori`/`dsll` so bit 31 is
  not sign extended into Z). `TEST_1` alpha test on, `ALPHA_1 = 0x44`
  (the game's usual blend). A dark band (alpha 0x3C of 0x80) from x 0 at
  y 408..428 of the 448 line space with a 1 pixel border (alpha 0x5A) on
  its top and bottom row, solid to 12 pixels past the title, then a 64
  pixel Gouraud fade to alpha 0 (`TRISTRIP` with `IIP`). The SELECT
  button is a 42 x 23 sprite at x 16, y 404, drawn as `SPRITE`
  primitives, one run of pixels per call and colour (untextured colours
  are 0..0xFF); an up and a down version swap every 32 frames like the
  dialogue's circle prompt. The title in white at scale `0x80` x `0x115`
  (8 pixels per character; 12 in 1.3.6, 9 in 1.3.7) at x 66, y 409, with
  a black copy one pixel right and down at alpha 0x0D (about 10 %).
  Text through the SLPS text API (the debug coordinate display at
  `0x168F00` uses it the same way): `0x11AEF0` (current parameter
  block), `0x11AE88` (block, x scale, y scale), `0x11AE98` (block, r, g,
  b, a), `0x11AE70` (block, x, y; GS units, origin `0x6C00`/`0x7900`, 16
  per pixel across, 8 per line of the 448 line screen), `0x118D00`
  (string, `0xFF2000`; the second value limits the width, 0 draws
  nothing).
* PS2 fade in (after 1.3.8): every alpha (band, borders, button, title
  and its shadow) is a table lookup, `alpha x level^2 / 12^2` for level 0
  to 12, the squared curve of the window fade in the window drawing
  function `0x10D178`. Level = frames drawn since the indicator appeared
  (halfword at data + 4), so no multiplication is needed. The game's own
  frame counter at `0x241F14` (`0x11AC50` adds 1 each main loop pass,
  `0x11AC30` zeroes it) is stored at every draw (word at data + 8); a
  jump of more than 4 or a smaller value means frames passed without the
  indicator (event, dialogue, menu, battle, map change) and the level
  restarts. The frame entry also restarts it when it hides the indicator.
  The button sprites are drawn with `ABE` (alpha 0x80 = unchanged
  colour). The game's menu panel text (`0x15B2E0`) also fades and scales
  by a timer, but it needs the menu's 636 byte panel objects, so only the
  curve of the window fade is reused, not its code.
* PS2 1.3.6 also drew the title of a playing skit in the black bar at the
  top from the first text layer exit. Testers did not want it (it clashes
  with the theatre look, and the bar cuts the portraits anyway), so 1.3.7
  dropped it.
* Battle subtitles and the indicator share `00017.pak3`: the subtitle hook
  checks the container before it uses member 4. Up to 1.3.6 it required
  exactly four members, so from 1.3.5 on (the indicator is member 5) no
  battle line showed. It now requires at least four.

## Rules learned the hard way

* Control codes in a translated record must match the Japanese record
  exactly. Choice records (`<03>`) must also keep the Japanese line
  structure; an extra line once made the Skit Hut replay menu stick.
* A selector box (Skit Hut, 06781 file 14) measures its width once, when
  it opens, from its widest line (trailing spaces count), and keeps it
  while the inserted value changes. A later value that is wider wraps
  into a fifth line, which goes to a second page: the box stops
  redrawing and looks stuck. The D-pad legend row therefore carries 25
  trailing spaces, enough for the widest skit title (PS2 test 2026-10-20).
* PSP menu strings: the place name code `<0A:00000000>` must keep its
  retail byte position. The dungeon exit banner `<button:35> <0A:0>を出る`
  (BOOT.BIN file 0x1D57B0) hung the game at the Atamoni Ovum anchor in
  PSP 0.3.3 and 0.3.4 because the English moved the code behind "Leave";
  "<0A:0>: Exit" works. `psp_menu.load_table` refuses a row that moves it.
  Colour, name and size codes may move.
* Scenario edits go into both `Third pass Quality-Safe Output` and
  `ps2/PyTOD2/TXT_EN` (skits: `third pass skits safe output` and
  `ps2/PyTOD2/FILE/pak1/TXT_EN`); the audit fails on any difference. The PSP
  build reads the Third pass folders.
* Text box limits: 36 visible characters per line, 126 per four-row page,
  `{02}` starts a new page. About 766 records have a fifth line that shows
  alone on a second page (an open decision).
* A Japanese string found in a binary is not necessarily shown: relocated
  tables leave the old bytes behind. Check what points at it.
* Before calling something a bug, compare with the retail game: for
  example the Refine format "A1,B0/ 99" is original, and the PS2 and PSP
  staff rolls really spell 理恵子 and 恵理子 differently.
* Never commit game files, disc images or extracted game data; the
  repository holds tables, text and scripts only.
