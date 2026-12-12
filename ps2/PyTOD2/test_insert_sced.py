"""PyTOD2 Pack SCED must never touch program code, only text references.

A byte F8 inside another instruction's operand looks like a text reference to
Unpack SCED. Writing a text offset there froze the blacksmith (06353: the jump
F2 F8 17 at 0x1841 became F2 F8 7A). No game files needed.

python -m unittest discover -s ps2/PyTOD2 -p test_insert_sced.py
"""
import json
import os
import struct
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'psp', 'tools'))
import build_ps2  # noqa: E402
import psp_sced  # noqa: E402

NAME = '06353_17.sced'
DIVIDER = '-----------------------\n'


def blacksmith():
    """Text reference, jump F2 F8 xx whose bytes read as F8 <offset>, text
    reference. The fake offset lands right after a NUL, as in the retail file."""
    texts = [b'A' * 4, b'B' * 0x140, b'C' * 4]
    offsets, text = [], b'\0'
    for t in texts:
        offsets.append(len(text))
        text += t + b'\0'
    fake = offsets[2]                           # 0x0147: the bytes 47 01
    code = (b'\xF8' + struct.pack('<H', offsets[0]) + b'\xC0'
            + b'\xF2\xF8' + struct.pack('<H', fake)[:1]     # jump, operand F8 47
            + struct.pack('<H', fake)[1:] + b'\x20'         # next instruction: 01 20
            + b'\xF8' + struct.pack('<H', offsets[1]) + b'\xC0')
    start = 0x1C
    head = b'SCED' + struct.pack('<LL', start, start + len(code))
    return head.ljust(start, b'\0') + code + text


class PackSced(unittest.TestCase):
    def setUp(self):
        self.tod = build_ps2.load_pytod2()
        self.back = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        os.mkdir('SCED')
        with open('SCED/' + NAME, 'wb') as f:
            f.write(blacksmith())
        with open('TBL.json', 'w') as f:
            json.dump({}, f)
        self.tod.extract_sced_skit()
        with open('SCED.json') as f:
            self.fields = json.load(f)[NAME]

    def tearDown(self):
        os.chdir(self.back)
        self.tmp.cleanup()

    def pack(self, records):
        with open('TXT_EN/' + NAME + '.txt', 'w', encoding='utf-8') as f:
            f.write(''.join(r + '\n' + DIVIDER for r in records))
        self.tod.insert_sced()
        with open('SCED_NEW/' + NAME, 'rb') as f:
            return f.read()

    def test_a_jump_that_looks_like_a_text_reference_is_kept(self):
        original = blacksmith()
        self.assertEqual(len(self.fields), 3)   # the fake one keeps its record in the text file
        rebuilt = self.pack(['First', 'Copy seen through the jump', 'Last line'])
        psp_sced.validate_code_changes(original, rebuilt)
        start, text = psp_sced.regions(rebuilt)
        self.assertEqual(rebuilt[start + 4:start + 9], original[start + 4:start + 9])
        shown = []
        for at in sorted(psp_sced.text_operands(rebuilt)):
            p = text + struct.unpack_from('<H', rebuilt, at)[0]
            shown.append(rebuilt[p:rebuilt.index(b'\0', p)])
        self.assertEqual(shown, [b'First', b'Last line'])


if __name__ == '__main__':
    unittest.main()
