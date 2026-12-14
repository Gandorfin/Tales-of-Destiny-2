#!/usr/bin/env python3
"""English subtitles for the spoken battle lines (PS2).

    python ps2/menu/battle_subs.py build <FPB folder>            # patch 00017.pak3
    python ps2/menu/battle_subs.py build <FPB folder> --dry-run
    python ps2/menu/battle_subs.py check                         # table only

How the game plays a battle voice: every battle actor is a 0x2A8 byte
record in one array, four party slots first (used or not), then the
enemies (pointer to the party at 0x2FA160, to the first enemy at
0x2FA164 = party + 4 x 0x2A8; party size byte at 0x2FA195, enemy count
at 0x2FA196, all in the battle module 08055). While an actor speaks, the halfword at +0x13E
holds the voice id and drops back to 0 when the line ends; the voice
routines 0x2ED158 / 0x2ED248 / 0x2ED7B0 put it there for arte shouts,
spells, victory quotes and the leader lines alike. Voice id N is FILE.FPB
member 7253 + N for the party (ids 4..515, SLPS function 0x133F30 has the
whole map), and the table below is keyed by that id.

What this step adds:

* a hook in the battle module (member 0 of 00017.pak3, loaded at
  0x2AEA80): the call of the battle frame function at 0x2AEC18 (jal
  0x2B40B8) goes to a 7 instruction trampoline at 0x2EE564. Those 28
  bytes are the padding between the module's code (ends 0x2EE564) and
  its data (starts 0x2EE580); nothing refers to them. The module keeps
  its size: everything after its end at 0x30210C belongs to the boss
  overlays (FPB members 8933..8948 = .battle_b001..b016 of the SLPS
  section table, loaded at 0x302180 by 0x2EC410 as member 8932 + the
  byte at 0x2FB111) and to battle variables up to 0x3031xx. The first
  version (PS2 1.3.2) appended its code at 0x302110, and every boss
  fight with such an overlay froze at its start.
* the subtitle member: a fourth member of 00017.pak3, stored
  uncompressed (comptoe header type 0). The game loads the whole
  container at boot into a heap block of its file size (pointer at
  0x234600) and keeps it for the whole session; it reads its three
  modules by index, so an extra member costs nothing and changes
  nothing else. It holds the hook code (about 520 bytes) and the text.
  The trampoline finds it through the container's own offset table
  (pak + [pak + 0x10] + 12 + 32) and jumps there with the return
  address of the original call. The code calls the frame function,
  then looks at each party actor: if +0x13E holds an id that has lines
  in the table, it draws them with the module's own text helper
  0x2E6DA0 (the one that draws "ENEMY DATA"), white, centred, just
  above the HP bars, at x scale 0x80 / y scale 0x135 (8 pixels per character, 1.3.8 had 11). The
  speaker's name and colon are then drawn over the gap left for them
  through the SLPS text calls with an RGB colour (0x11AE98): #82D7C3
  for the party, #CEB1F2 for enemies. The enemies are checked the same way after the
  party, from their own pointer (boss lines). Two speakers at once
  stack upwards. The code is position independent (relative branches,
  absolute calls into the module only). The battle module is unpacked
  by the CPU, so the game writes back the data cache and clears the
  instruction cache after loading it, before the first frame runs.

Running it again replaces the earlier code and text, so the table can be
edited and the step repeated on the same folder. A container that was
never patched is recognised by the original call at 0x2AEC18, one
patched by the 1.3.2 version by the code appended after the module
(removed again).

Table: battle_subtitles.csv next to this script (voice_id, member,
owner, speaker, seconds, japanese, english), one row per battle voice
file. Rows with an empty english column draw nothing. Speaker '*' lets
the game supply the name of the character whose voice plays (actor +0x149,
never for enemies), a name is written in front of the text, an empty
speaker shows the text alone. owner is for people reading the table. The battle font has no glyphs for [ ] _ @ ^ and maps # $ to
other symbols, so the text may only use letters, digits, space and
! ? . , ' " - : ; ( ) / & ~ * % + =. A line holds at most LINE_CHARS
characters; longer text is wrapped at spaces into up to MAX_LINES lines,
and '|' starts a new line (used for the exchanges with several speakers).
"""
import argparse
import csv
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lzss  # noqa: E402
import pak3  # noqa: E402

TABLE = os.path.join(HERE, 'battle_subtitles.csv')
CONTAINER = '00017.pak3'

BASE = 0x2AEA80             # load address of the battle module
MODULE_END = 0x30210C       # end of the battle module; boss overlays and variables follow
HOOK = 0x2AEC18 - BASE      # jal 0x2B40B8 in the overlay's main loop
TRAMPOLINE = 0x2EE564       # 28 unused bytes between the module's code and data
TRAMPOLINE_SIZE = 28
FRAME = 0x2B40B8            # battle frame function
TEXT = 0x2E6DA0             # text helper (x, y, string, colour, xscale, yscale)
PAK_POINTER = 0x234600      # SLPS: address of the resident 00017.pak3
GLOBALS = 0x2FA000          # battle globals (actors at +0x160, party size at +0x195)
ACTOR_SIZE = 0x2A8
MAX_ACTORS = 16             # per group (party size +0x195, enemy count +0x196), capped
VOICE = 0x13E               # actor: id of the voice being played, 0 when silent
CHARACTER = 0x149          # actor: 0 Kyle, 1 Reala, 2 Loni, 3 Judas, 4 Nanaly, 5 Harold
ENEMY = 0x14C              # actor: 1 for enemies
NAMES = ('Kyle', 'Reala', 'Loni', 'Judas', 'Nanaly', 'Harold')
NAME_ROOM = 8              # 'Nanaly: '
CODE_AT = 8 + 4 * len(NAMES)   # offset of the hook code from 'BSUB'
ENTRY_SIZE = 20
MAGIC = b'BSUB'
TRAILER = b'BSUBCODE'

# entry flags
F_LIVE_NAME = 1             # the game supplies the name (speaker '*'), drawn in front
F_NAME = 2                  # the line starts with a name stored in the entry ("Barbatos: ")
F_ENEMY = 4                 # that name is an enemy: enemy name colour

COLOUR = 7                  # body text: white with the font's dark outline
# Until 1.3.8 the lines used 0xB0 (11 pixels per character); 0x80 gives 8.
XSCALE, YSCALE = 0x80, 0x135   # Scaled proportionally to 0x80 (8 pixels per character)
ADVANCE = 16 * XSCALE / 256     # pixels per character (the battle font is monospaced)

# Speaker names (with their colon) are drawn in colour through the game's
# own text calls in the SLPS, the ones the battle helper and the skit
# indicator use: 0x11AEF0 (parameter block), 0x11AE88 (scale), 0x11AE98
# (r, g, b, a; 0x80 = full, the GS multiplies the glyph by colour / 0x80),
# 0x11AE70 (x, y in GS units: origin 0x6C00 / 0x7900, 16 per pixel across,
# 8 per line), 0x118D00 (string, flags 0xFF2000).
SET_BLOCK, SET_SCALE, SET_RGBA, SET_POS, PRINT = 0x11AEF0, 0x11AE88, 0x11AE98, 0x11AE70, 0x118D00
PRINT_FLAGS = 0xFF2000
ORIGIN_X, ORIGIN_Y = 0x6C00, 0x7900
PARTY_NAME_HEX = 0x82D7C3   # wished-for screen colours
ENEMY_NAME_HEX = 0xD9BAFF


def native_rgb(hex_rgb):
    """0xRRGGBB on screen -> the r | g << 8 | b << 16 the game's colour call
    takes: the GS draws a full white texel as 255 x c >> 7, so pick the c
    that lands nearest (most channels exactly, some one step off)."""
    out = 0
    for shift in (16, 8, 0):
        want = (hex_rgb >> shift) & 0xFF
        c = min(range(0x100), key=lambda c: (abs(min(255, 255 * c >> 7) - want), c))
        out |= c << (16 - shift)
    return out


def screen_rgb(native):
    """What native_rgb() gives on screen, as 0xRRGGBB (white texel assumed)."""
    return sum(min(255, 255 * ((native >> (8 * i)) & 0xFF) >> 7) << (16 - 8 * i) for i in range(3))


PARTY_NAME_RGB = native_rgb(PARTY_NAME_HEX)
ENEMY_NAME_RGB = native_rgb(ENEMY_NAME_HEX)
SCREEN_W = 640
BOTTOM = 330                # y of the lowest line: above the HP bars and the item banner
LINE_H = 18
GAP = 4
LINE_CHARS = 54
MAX_LINES = 3
ALLOWED = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 '
              '!?.,\'"-:;()/&~*%+=')


# --- a small MIPS assembler, just what the hook needs ---------------------
REG = {n: i for i, n in enumerate(
    'zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 '
    't8 t9 k0 k1 gp sp fp ra'.split())}


def _i(op, rs, rt, imm):
    return (op << 26) | (REG[rs] << 21) | (REG[rt] << 16) | (imm & 0xFFFF)


def lui(rt, imm): return _i(15, 'zero', rt, imm)
def addiu(rt, rs, imm): return _i(9, rs, rt, imm)
def lw(rt, off, rs): return _i(35, rs, rt, off)
def lh(rt, off, rs): return _i(33, rs, rt, off)
def lhu(rt, off, rs): return _i(37, rs, rt, off)
def lb(rt, off, rs): return _i(32, rs, rt, off)
def lbu(rt, off, rs): return _i(36, rs, rt, off)
def sltiu(rt, rs, imm): return _i(11, rs, rt, imm)
def sd(rt, off, rs): return _i(63, rs, rt, off)
def ld(rt, off, rs): return _i(55, rs, rt, off)
def andi(rt, rs, imm): return _i(12, rs, rt, imm)
def ori(rt, rs, imm): return _i(13, rs, rt, imm)
def sll(rd, rt, sa): return (REG[rt] << 16) | (REG[rd] << 11) | (sa << 6)
def srl(rd, rt, sa): return (REG[rt] << 16) | (REG[rd] << 11) | (sa << 6) | 2
def addu(rd, rs, rt): return (REG[rs] << 21) | (REG[rt] << 16) | (REG[rd] << 11) | 0x21
def subu(rd, rs, rt): return (REG[rs] << 21) | (REG[rt] << 16) | (REG[rd] << 11) | 0x23
def move(rd, rs): return addu(rd, rs, 'zero')
def jal(target): return (3 << 26) | ((target >> 2) & 0x3FFFFFF)
def jr(rs): return (REG[rs] << 21) | 8
def beq(rs, rt, label): return ('b', 4, rs, rt, label)
def bne(rs, rt, label): return ('b', 5, rs, rt, label)
def blez(rs, label): return ('b', 6, rs, 'zero', label)


NOP = 0
JR_RA = 0x03E00008


def hi_lo(value):
    """(hi, lo) for lui + addiu (addiu sign extends lo)."""
    return ((value + 0x8000) >> 16) & 0xFFFF, value & 0xFFFF


def assemble(lines, origin=0):
    labels, pc = {}, origin
    for item in lines:
        if isinstance(item, str):
            labels[item] = pc
        else:
            pc += 4
    words, pc = [], origin
    for item in lines:
        if isinstance(item, str):
            continue
        if isinstance(item, tuple):
            _, op, rs, rt, label = item
            words.append(_i(op, rs, rt, (labels[label] - pc - 4) >> 2))
        else:
            words.append(item)
        pc += 4
    return struct.pack('<%dI' % len(words), *words)


def hook_code(entries):
    """The frame hook, position independent (it runs from the heap). It
    leaves a0..a3 and t0..t3 alone until the frame function has run.
    Registers: s0 actor, s1 actors left, s2 y of the next block's bottom
    line, s3 subtitle data, s4 height of the block drawn for this actor,
    t3/t4 table walk. entries = offset of the line table from 'BSUB'.
    Stack: 0x40..0x50 table walk, 0x58 body x / name GS x, 0x60 y / name
    GS y, 0x68 name string (0 = none), 0x70 name width in GS units, 0x78..
    0x88 the enemy group, 0x90 name colour, 0xA0 the text parameter block."""
    g_hi, g_lo = hi_lo(GLOBALS)
    p_hi, p_lo = hi_lo(PAK_POINTER)
    m_hi, m_lo = hi_lo(struct.unpack('<I', MAGIC)[0])
    draw = [addiu('a3', 'zero', COLOUR), addiu('t0', 'zero', XSCALE), jal(TEXT), addiu('t1', 'zero', YSCALE)]

    def li24(rt, value):
        return [lui(rt, value >> 16), ori(rt, rt, value & 0xFFFF)]

    return assemble([
        addiu('sp', 'sp', -0xB0),
        sd('ra', 0x00, 'sp'), sd('s0', 0x10, 'sp'), sd('s1', 0x18, 'sp'),
        sd('s2', 0x20, 'sp'), sd('s3', 0x28, 'sp'), sd('s4', 0x30, 'sp'),
        jal(FRAME), NOP,
        sd('v0', 0x38, 'sp'),
        # subtitle data = pak + offset of member 4 + 12 (header 9 + pad 3)
        lui('t0', p_hi), lw('s3', p_lo, 't0'),
        beq('s3', 'zero', 'done'), NOP,
        # at least four members: the skit indicator (skit_indicator.py) adds
        # a fifth one after ours. 1.3.5 and 1.3.6 tested "exactly four"
        # here, so every battle subtitle was skipped once that member came.
        lw('t1', 0, 's3'), sltiu('t1', 't1', 4),
        bne('t1', 'zero', 'done'), NOP,
        lw('t1', 0x10, 's3'), addu('s3', 's3', 't1'), addiu('s3', 's3', 12),
        lw('t1', 0, 's3'), lui('t2', m_hi), addiu('t2', 't2', m_lo),
        bne('t1', 't2', 'done'), NOP,
        # party first (+0x160, +0x195), then the enemies (+0x164, +0x196):
        # the enemies start at party slot 4 whatever the party size
        lui('t0', g_hi), addiu('t0', 't0', g_lo),
        lw('s0', 0x160, 't0'), lbu('s1', 0x195, 't0'),
        lw('t1', 0x164, 't0'), lbu('t2', 0x196, 't0'),
        sd('t1', 0x78, 'sp'), sd('t2', 0x80, 'sp'),
        addiu('t1', 'zero', 1), sd('t1', 0x88, 'sp'),
        addiu('s2', 'zero', BOTTOM),
        'group',
        sltiu('t3', 's1', MAX_ACTORS + 1),
        bne('t3', 'zero', 'counted'), NOP,
        addiu('s1', 'zero', MAX_ACTORS),
        'counted',
        beq('s0', 'zero', 'group_end'), NOP,
        'actor',
        blez('s1', 'group_end'), NOP,
        lh('t2', VOICE, 's0'),
        beq('t2', 'zero', 'next'), move('s4', 'zero'),
        lw('t3', 4, 's3'), addiu('t4', 's3', entries),
        'search',
        blez('t3', 'found'), NOP,
        lhu('t5', 0, 't4'),
        bne('t5', 't2', 'skip'), NOP,
        # one line: x at +2, dy at +4, block height at +6, string at +8,
        # flags at +12, name width (GS units) at +14, name string at +16
        lh('a0', 2, 't4'), lh('t6', 4, 't4'), lh('s4', 6, 't4'),
        lw('a2', 8, 't4'), addu('a2', 'a2', 's3'), subu('a1', 's2', 't6'),
        sd('t2', 0x40, 'sp'), sd('t3', 0x48, 'sp'), sd('t4', 0x50, 'sp'),
        sd('zero', 0x68, 'sp'),
        lhu('t7', 12, 't4'),
        andi('t8', 't7', F_NAME),
        beq('t8', 'zero', 'live'), NOP,
        # a name stored with the line; x is already where the text after it starts
        lhu('t9', 14, 't4'), lw('t8', 16, 't4'), addu('t8', 't8', 's3'),
        sd('t8', 0x68, 'sp'), sd('t9', 0x70, 'sp'),
        andi('t8', 't7', F_ENEMY),
        ] + li24('t9', PARTY_NAME_RGB) + [
        beq('t8', 'zero', 'colour'), NOP,
        ] + li24('t9', ENEMY_NAME_RGB) + [
        'colour',
        beq('zero', 'zero', 'body'), sd('t9', 0x90, 'sp'),
        'live',
        # the speaking character's name in front ("Kyle: "), whole line centred
        andi('t8', 't7', F_LIVE_NAME),
        beq('t8', 'zero', 'body'), NOP,
        lb('t8', ENEMY, 's0'),
        bne('t8', 'zero', 'body'), NOP,
        lb('t8', CHARACTER, 's0'), sltiu('t9', 't8', len(NAMES)),
        beq('t9', 'zero', 'body'), sll('t8', 't8', 2),
        addu('t8', 't8', 's3'), lhu('t9', 8, 't8'), lhu('t8', 10, 't8'),
        beq('t9', 'zero', 'body'), NOP,
        addu('t9', 't9', 's3'), sd('t9', 0x68, 'sp'), sd('t8', 0x70, 'sp'),
        # the text moves right by half the name (GS units / 32 = pixels / 2)
        srl('t8', 't8', 5), addu('a0', 'a0', 't8'),
        ] + li24('t9', PARTY_NAME_RGB) + [
        sd('t9', 0x90, 'sp'),
        'body',
        sd('a0', 0x58, 'sp'), sd('a1', 0x60, 'sp'),
        ] + draw + [
        ld('t8', 0x68, 'sp'),
        beq('t8', 'zero', 'line_done'), NOP,
        # the name ends where the text starts: GS x = origin + 16 x - width
        ld('t9', 0x58, 'sp'), sll('t9', 't9', 4), ld('t7', 0x70, 'sp'), subu('t9', 't9', 't7'),
        addiu('t9', 't9', ORIGIN_X), sd('t9', 0x58, 'sp'),
        ld('t9', 0x60, 'sp'), sll('t9', 't9', 3), addiu('t9', 't9', ORIGIN_Y), sd('t9', 0x60, 'sp'),
        sd('zero', 0xA0, 'sp'), sd('zero', 0xA8, 'sp'),
        jal(SET_BLOCK), addiu('a0', 'sp', 0xA0),
        addiu('a0', 'sp', 0xA0), addiu('a1', 'zero', XSCALE),
        jal(SET_SCALE), addiu('a2', 'zero', YSCALE),
        ld('t9', 0x90, 'sp'), addiu('a0', 'sp', 0xA0),
        andi('a1', 't9', 0xFF), srl('a2', 't9', 8), andi('a2', 'a2', 0xFF), srl('a3', 't9', 16),
        jal(SET_RGBA), addiu('t0', 'zero', 0x80),
        addiu('a0', 'sp', 0xA0), ld('a1', 0x58, 'sp'),
        jal(SET_POS), ld('a2', 0x60, 'sp'),
        ld('a0', 0x68, 'sp'), lui('a1', PRINT_FLAGS >> 16),
        jal(PRINT), ori('a1', 'a1', PRINT_FLAGS & 0xFFFF),
        'line_done',
        ld('t2', 0x40, 'sp'), ld('t3', 0x48, 'sp'), ld('t4', 0x50, 'sp'),
        'skip',
        addiu('t3', 't3', -1),
        beq('zero', 'zero', 'search'), addiu('t4', 't4', ENTRY_SIZE),
        'found',
        subu('s2', 's2', 's4'),
        'next',
        addiu('s1', 's1', -1),
        beq('zero', 'zero', 'actor'), addiu('s0', 's0', ACTOR_SIZE),
        'group_end',
        ld('t1', 0x88, 'sp'),
        beq('t1', 'zero', 'done'), NOP,
        sd('zero', 0x88, 'sp'), ld('s0', 0x78, 'sp'), ld('s1', 0x80, 'sp'),
        beq('zero', 'zero', 'group'), NOP,
        'done',
        ld('v0', 0x38, 'sp'),
        ld('ra', 0x00, 'sp'), ld('s0', 0x10, 'sp'), ld('s1', 0x18, 'sp'),
        ld('s2', 0x20, 'sp'), ld('s3', 0x28, 'sp'), ld('s4', 0x30, 'sp'),
        JR_RA, addiu('sp', 'sp', 0xB0),
    ])


CODE_SIZE = len(hook_code(0))
ENTRIES = CODE_AT + CODE_SIZE      # line table, right after the code


def trampoline_code():
    """In the module: jump to the hook code in the subtitle member. Only
    v0/v1 change (the frame function returns in them anyway); ra still
    points after the original call, so the hook returns there."""
    p_hi, p_lo = hi_lo(PAK_POINTER)
    code = assemble([
        lui('v0', p_hi), lw('v0', p_lo, 'v0'),     # resident 00017.pak3
        lw('v1', 0x10, 'v0'), addu('v0', 'v0', 'v1'),  # + offset of member 4
        addiu('v0', 'v0', 12 + CODE_AT),           # header 9 + pad 3, then 'BSUB' + CODE_AT
        jr('v0'), NOP,
    ])
    assert len(code) == TRAMPOLINE_SIZE
    return code


# voice id -> FILE.FPB member, as the SLPS function 0x133F30 maps them
MEMBER_RANGES = ((4, 515, 7253), (516, 587, 6669), (588, 632, 7181), (633, 864, 7190))


def member_for(vid):
    for lo, hi, add in MEMBER_RANGES:
        if lo <= vid <= hi:
            return vid + add
    return None


# --- the table --------------------------------------------------------------
def read_table(path=TABLE):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def speaker_from_game(row):
    return (row.get('speaker') or '').strip() == '*'


def subtitle(row):
    """The text stored for a row: 'Speaker: English', the English alone
    (empty speaker, or '*' when the game supplies the name), or '' for none."""
    english = (row.get('english') or '').strip()
    if not english:
        return ''
    speaker = (row.get('speaker') or '').strip()
    return '%s: %s' % (speaker, english) if speaker and speaker != '*' else english


def wrap_parts(text, width=LINE_CHARS):
    """(line, starts a part) pairs: lines of at most `width` characters,
    broken at spaces; '|' forces a break (one line per speaker in the
    exchanges)."""
    lines = []
    for part in text.split('|'):
        line, first = '', True
        for w in part.split():
            if line and len(line) + 1 + len(w) > width:
                lines.append((line, first))
                line, first = w, False
            else:
                line = (line + ' ' + w) if line else w
        if line:
            lines.append((line, first))
    return lines


def wrap(text, width=LINE_CHARS):
    return [line for line, _ in wrap_parts(text, width)]


def speakers(rows):
    """Every name that may open a line: the party and the speaker column."""
    out = set(NAMES)
    for row in rows:
        s = (row.get('speaker') or '').strip()
        if s and s != '*':
            out.add(s)
    return out


def name_prefix(line, known):
    """'Kyle: ' if the line opens with a known speaker ('Kyle/Loni: ' too),
    else ''. Returns (prefix, enemy)."""
    head, sep, _ = line.partition(': ')
    if not sep:
        return '', False
    names = [n.strip() for n in head.replace(' & ', '/').split('/')]
    if not names or any(n not in known for n in names):
        return '', False
    return head + ': ', any(n not in NAMES for n in names)


def centred(chars):
    return max(8, int((SCREEN_W - ADVANCE * chars) / 2))


def problems(rows):
    out, seen = [], set()
    for k, row in enumerate(rows, 2):
        try:
            vid = int(row['voice_id'])
        except (KeyError, ValueError):
            out.append('row %d: bad voice_id %r' % (k, row.get('voice_id')))
            continue
        if vid in seen:
            out.append('row %d: voice %d twice' % (k, vid))
        seen.add(vid)
        if member_for(vid) is None:
            out.append('row %d: voice %d is not a battle voice id' % (k, vid))
        elif (row.get('member') or '').strip() and int(row['member']) != member_for(vid):
            out.append('row %d: voice %d is member %d, not %s' % (k, vid, member_for(vid), row['member']))
        text = subtitle(row)
        bad = sorted(set(text) - ALLOWED - {'|'})
        if bad:
            out.append('row %d (voice %d): characters the battle font cannot draw: %s' % (k, vid, ' '.join(bad)))
        lines = wrap(text, LINE_CHARS - (NAME_ROOM if speaker_from_game(row) else 0))
        if len(lines) > MAX_LINES:
            out.append('row %d (voice %d): %d lines, at most %d fit' % (k, vid, len(lines), MAX_LINES))
        if any(len(line) > LINE_CHARS for line in lines):
            out.append('row %d (voice %d): a word longer than %d characters' % (k, vid, LINE_CHARS))
    return out


def build_data(rows):
    """Member 4 of 00017.pak3: header type 0, 3 pad bytes, then 'BSUB',
    count, the six character names as (u16 offset, u16 width in GS units),
    the hook code (at CODE_AT), count x (u16 id, s16 x, s16 dy, s16 block
    height, u32 string offset, u16 flags, u16 name width in GS units, u32
    name string offset) at ENTRIES, strings. Offsets count from 'BSUB'.
    A line that opens with a speaker ('Barbatos: ', 'Loni: ' in the
    exchanges) keeps the name apart, so the hook can colour it; x is then
    where the text after the name starts."""
    known = speakers(rows)
    entries = []
    for row in rows:
        live = speaker_from_game(row)
        parts = wrap_parts(subtitle(row), LINE_CHARS - (NAME_ROOM if live else 0))
        if not parts:
            continue
        height = len(parts) * LINE_H + GAP
        for i, (line, first) in enumerate(parts):
            dy = (len(parts) - 1 - i) * LINE_H
            prefix, enemy = name_prefix(line, known) if first and not (live and i == 0) else ('', False)
            if prefix:
                x = centred(len(line)) + int(ADVANCE * len(prefix) + 0.5)
                flags = F_NAME | (F_ENEMY if enemy else 0)
                entries.append((int(row['voice_id']), x, dy, height, line[len(prefix):], flags,
                                XSCALE * len(prefix), prefix))
            else:
                entries.append((int(row['voice_id']), centred(len(line)), dy, height, line,
                                F_LIVE_NAME if live and i == 0 else 0, 0, None))
    head = ENTRIES + ENTRY_SIZE * len(entries)
    strings, names, table, pool = b'', b'', b'', {}

    def place(text):
        nonlocal strings
        if text not in pool:
            pool[text] = head + len(strings)
            strings += text.encode('ascii') + b'\0'
        return pool[text]

    for name in NAMES:
        text = name + ': '
        names += struct.pack('<HH', place(text), XSCALE * len(text))
    for vid, x, dy, height, line, flags, name_w, prefix in entries:
        name_at = place(prefix) if prefix else 0
        table += struct.pack('<HhhhIHHI', vid, x, dy, height, head + len(strings), flags, name_w, name_at)
        strings += line.encode('ascii') + b'\0'
    payload = b'\0\0\0' + MAGIC + struct.pack('<I', len(entries)) + names + hook_code(ENTRIES) + table + strings
    payload += b'\0' * (-len(payload) % 4)
    return bytes([0]) + struct.pack('<II', len(payload), len(payload)) + payload, len(entries)


# --- the container ----------------------------------------------------------
def strip_code(module):
    """Battle module bytes without an earlier hook: (bytes, was_patched)."""
    module = bytearray(module)
    patched = False
    if module[-12:-4] == TRAILER:
        # 1.3.2: code appended after the module, where the boss overlays load
        original = struct.unpack_from('<I', module, len(module) - 4)[0]
        module = module[:original]
        module[HOOK:HOOK + 4] = struct.pack('<I', jal(FRAME))
        patched = True
    t = TRAMPOLINE - BASE
    if struct.unpack_from('<I', module, HOOK)[0] == jal(TRAMPOLINE):
        module[HOOK:HOOK + 4] = struct.pack('<I', jal(FRAME))
        module[t:t + TRAMPOLINE_SIZE] = bytes(TRAMPOLINE_SIZE)
        patched = True
    if struct.unpack_from('<I', module, HOOK)[0] != jal(FRAME):
        raise ValueError('battle module: unexpected code at 0x%X (expected jal 0x%X)' % (BASE + HOOK, FRAME))
    if BASE + len(module) != MODULE_END:
        raise ValueError('battle module: ends at 0x%X, expected 0x%X' % (BASE + len(module), MODULE_END))
    if any(module[t:t + TRAMPOLINE_SIZE]):
        raise ValueError('battle module: 0x%X..0x%X is not the empty padding it should be'
                         % (TRAMPOLINE, TRAMPOLINE + TRAMPOLINE_SIZE - 1))
    return bytes(module), patched


def add_code(module):
    module, _ = strip_code(module)
    out = bytearray(module)
    t = TRAMPOLINE - BASE
    out[t:t + TRAMPOLINE_SIZE] = trampoline_code()
    out[HOOK:HOOK + 4] = struct.pack('<I', jal(TRAMPOLINE))
    assert len(out) == len(module)
    return bytes(out), TRAMPOLINE, TRAMPOLINE_SIZE


def is_data(blob):
    return len(blob) >= 16 and blob[0] == 0 and blob[12:16] == MAGIC


def patch_container(data, rows):
    members = [blob for _, blob in pak3.parse(data)]
    extra = []
    if len(members) >= 4 and is_data(members[3]):
        # members after this one (skit_indicator.py) keep their place: their
        # trampolines in the SLPS address them by index
        members, extra = members[:3], members[4:]
    elif len(members) > 3 and lzss.is_packed(members[0]):
        raise ValueError('%s: %d members but no subtitle member; run battle_subs.py before '
                         'skit_indicator.py' % (CONTAINER, len(members)))
    if len(members) != 3 or not lzss.is_packed(members[0]):
        raise ValueError('%s: expected three compressed modules' % CONTAINER)
    module = lzss.unpack(members[0])
    patched, where, size = add_code(module)
    blob, count = build_data(rows)
    members[0] = lzss.pack(patched, members[0][0])
    out = pak3.build(members + [blob] + extra)
    # prove it reads back
    again = [b for _, b in pak3.parse(out)]
    assert lzss.unpack(again[0]) == patched and again[3] == blob and again[4:] == extra
    return out, {'trampoline_at': where, 'trampoline_bytes': size, 'code_bytes': CODE_SIZE,
                 'lines': count, 'module_end': BASE + len(patched)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build', help='patch 00017.pak3 in an extracted FPB folder')
    b.add_argument('folder')
    b.add_argument('--table', default=TABLE)
    b.add_argument('--dry-run', action='store_true')
    c = sub.add_parser('check', help='check the table only')
    c.add_argument('--table', default=TABLE)
    a = ap.parse_args(argv)
    rows = read_table(a.table)
    errs = problems(rows)
    for e in errs:
        print('  ' + e)
    if errs:
        print('battle_subtitles.csv: %d problem(s), nothing written' % len(errs))
        return 1
    with_text = sum(1 for r in rows if subtitle(r))
    if a.cmd == 'check':
        print('battle_subtitles.csv: %d rows, %d with English' % (len(rows), with_text))
        return 0
    path = os.path.join(a.folder, CONTAINER)
    data = open(path, 'rb').read()
    out, info = patch_container(data, rows)
    if not a.dry_run:
        open(path, 'wb').write(out)
    print('%s %s (%d -> %d bytes): %d subtitles, %d lines, trampoline at 0x%X, hook code %d bytes in the '
          'subtitle member, module still ends at 0x%X'
          % ('would rebuild' if a.dry_run else 'rebuilt', CONTAINER, len(data), len(out), with_text,
             info['lines'], info['trampoline_at'], info['code_bytes'], info['module_end']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
