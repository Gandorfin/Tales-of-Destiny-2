"""Run: python3 -B -m unittest discover -s ps2/menu -p 'test_slps_messages.py'"""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slps_messages as S


def fake():
    d = bytearray(0x10B000)
    for off, old, _ in S.ENTRIES:
        d[off:off + len(old)] = old
    for off, old, _, text, at in S.POINTERS:
        d[off:off + len(old)] = old
        if not any(o == at for o, _, _ in S.ENTRIES):
            d[at:at + len(text)] = text
    return bytes(d)


class Messages(unittest.TestCase):
    def test_translated_in_place(self):
        src = fake()
        out, n = S.apply(src)
        self.assertEqual((len(out), n), (len(src), len(S.ENTRIES) + len(S.POINTERS)))
        for off, old, new in S.ENTRIES:
            got = out[off:off + len(old)]
            self.assertEqual(got[:len(new) + 1], new + b'\0')
            self.assertFalse(any(got[len(new):]))           # zero padded, nothing past the slot
        self.assertIn(S.TITLE, out[S.ENTRIES[0][0]:S.ENTRIES[0][0] + 34])
        for off, _, new in S.ENTRIES[:2]:
            self.assertEqual(new[:4], S.NAME)               # the name code stays first
        for off, _, new, text, at in S.POINTERS:
            self.assertEqual(out[off:off + len(new)], new)
            self.assertEqual(out[at:at + len(text)], text)
            if len(new) == 4:                               # item table: a vaddr
                self.assertEqual(int.from_bytes(new, 'little'), at + 0xFF000)
            else:                                           # F8 of the chest script at 0xCFA40
                self.assertEqual(int.from_bytes(new[1:], 'little'), at - 0xCFA40 - 0x7D)
        spans = [(o, len(old)) for o, old, *_ in S.ENTRIES + S.POINTERS]
        changed = [i for i in range(len(src)) if src[i] != out[i]]
        self.assertTrue(all(any(o <= i < o + n for o, n in spans) for i in changed))

    def test_rerun_and_guard(self):
        out, _ = S.apply(fake())
        self.assertEqual(S.apply(out), (out, 0))
        bad = bytearray(fake())
        bad[S.ENTRIES[1][0] + 5] ^= 0xFF
        with self.assertRaises(S.MessageError):
            S.apply(bytes(bad))
        bad = bytearray(fake())
        bad[S.POINTERS[2][4]] = ord('X')                    # the text it should point at is gone
        with self.assertRaises(S.MessageError):
            S.apply(bytes(bad))

    def test_lens_choice_keeps_every_code(self):
        _, old, new = S.ENTRIES[2]
        for code in (S.COUNT, S.TAKE, S.LEAVE, S.DIGITS, S.NORMAL, S.CHOICE):
            self.assertEqual(new.count(code), old.count(code), code)
        self.assertEqual(new.replace(S.DIGITS, b'').count(b'\1'), 3)      # four lines


if __name__ == '__main__':
    unittest.main()
