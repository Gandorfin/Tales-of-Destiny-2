"""Field messages in SLPS_251.72 that no other step translates.

Step 6 of patch_slps_titles.py. The strings below are built by code (lui /
addiu pairs, no pointer in the data), so they can only change in place,
within the Japanese byte length; the control codes are kept byte for byte.

* 0xCFCCE: the Info box after a skit that gives a title, for example
  "Kyleは / 称号「Swordian Master」を得ました" (reported on 1.3.5 after
  the skit "Disposing of Dymlos 1"). 0x15 30 1C C0 prints the character
  name, 0x16 A0 00 08 30 18 CA C0 the title name; 0x01 is the line break.
* 0xCFCF0: the same box when the whole party gets titles
  ("<name>たちは称号を得ました").
* 0xCFBF3: the choice when a chest holds more Lens than fit ("N枚のレンズが
  ありましたが / 全部は持てません": take some, or leave the chest).

The chest messages are a small SCED script inside the executable (file
0xCFA40, text section at +0x7D), so their F8 operands can be redirected. The
2008 patch forgot two of them (POINTERS below):

* 0xCFA8C: a chest with Gald still showed "Nガルドを / 手に入れました"
  (DrandalZ and Popolocrois, the cave after the Draconis fell into the sea);
  its "Obtained N Gald." was already there, unused, at 0xCFB2C.
* 0xCFA9E: the Lens choice above pointed into leftover Japanese.

Two item descriptions had pointers into the middle of another text, with
their own English unused next to them: Plate Mail ("t not fit a smaller
head.") and Tuna ("The offspring of chickens.").

apply() accepts the Japanese or the English bytes at each offset (re-running
is safe) and refuses anything else.
"""

NAME = bytes.fromhex('15301cc0')
COUNT, TAKE, LEAVE = (bytes.fromhex(h) for h in ('14301cc0', '143018c0', '143014c0'))
DIGITS, NORMAL = b'\x0b\1\0\0\0', b'\x0b\0\0\0\0'     # full-width number mode on, off
CHOICE = b'\3\0\0\0\0'
TITLE = bytes.fromhex('16a0000830 18cac0'.replace(' ', ''))

ENTRIES = [
    # (offset, Japanese bytes with the terminator, English without it)
    (0xCFCCE,
     bytes.fromhex('15301cc099a1019dc59bc499c216a000083018cac099c399c49d5499b09989999100'),
     NAME + b' got\x01the title "' + TITLE + b'"'),
    (0xCFCF0,
     bytes.fromhex('15301cc09991999399a19dc59bc499c49d5499b09989999100'),
     NAME + b"'s party got titles"),
    # no words in number mode (it draws them as wide capitals); the codes and
    # the four lines of the Japanese stay
    (0xCFBF3,
     bytes.fromhex('0b0100000014301cc00b000000009bfc99a09a559a5d99df997d997399bc99b099899991'
                   '997d019cc99bbf99a19ace999899b0998d99c501030000000099400b01000000143018c0'
                   '9bfc9c9399bc9a85143014c09bfc99a19dfb999899bd0b0000000099400199409bbe9ca4'
                   '999d9b94998b994000'),
     b'Found ' + DIGITS + COUNT + NORMAL + b" Lens,\1but you can't carry them all.\1" + CHOICE
     + DIGITS + NORMAL + b'Take ' + TAKE + b', discard ' + LEAVE + b'\1Return to the chest'),
]

POINTERS = [
    # (offset, old bytes, new bytes, text the new pointer must find, its file offset)
    (0xCFA8C, b'\xF8\x49\x00', b'\xF8\x6F\x00', b'Obtained ' + DIGITS + COUNT + NORMAL + b' Gald.', 0xCFB2C),
    (0xCFA9E, b'\xF8\xE3\x00', b'\xF8\x36\x01', b'Found ' + DIGITS, 0xCFBF3),
    (0xC1FE8, bytes.fromhex('fb4e2000'), bytes.fromhex('0f5c2000'), b'Armor that protects the entire body.', 0x106C0F),
    (0xC0B58, bytes.fromhex('758f2000'), bytes.fromhex('75942000'), b'A delicious, high-quality fish.', 0x10A475),
]


class MessageError(Exception):
    pass


def english(old, new):
    """New text padded with zeros to the old length (terminator included)."""
    if len(new) + 1 > len(old):
        raise MessageError('English longer than the Japanese slot')
    return new + bytes(len(old) - len(new))


def apply(src):
    """-> (bytes, number of messages changed)."""
    d = bytearray(src)
    changed = 0
    for off, old, new in ENTRIES:
        want = english(old, new)
        got = bytes(d[off:off + len(old)])
        if got == want:
            continue
        if got != old:
            raise MessageError('unexpected bytes at file 0x%X: %s' % (off, got.hex()))
        d[off:off + len(old)] = want
        changed += 1
    for off, old, new, text, at in POINTERS:
        got = bytes(d[off:off + len(old)])
        if got == new:
            continue
        if got != old or d[at - 1] or d[at:at + len(text)] != text:
            raise MessageError('unexpected bytes at file 0x%X: %s' % (off, got.hex()))
        d[off:off + len(old)] = new
        changed += 1
    return bytes(d), changed
