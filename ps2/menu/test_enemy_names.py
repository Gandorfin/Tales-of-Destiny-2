"""Run: python3 -B -m unittest discover -s ps2/menu -p 'test_enemy_names.py'

Synthetic enemy packs only, no game files needed."""
import os, struct, sys, unittest, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enemy_text as E
import lzss
import md1patch as P

def param_block(jp, tail=0x37):
    """A 24-byte enemy name field: TBL name, NUL padding, one data byte."""
    enc = P.encode(jp)
    return enc + b'\0' * (E.NAME_FIELD - 1 - len(enc)) + bytes([tail])

def end_member(*fields):
    body = b'ENd\0' + struct.pack('<IIII', 100, 2, 252, 1) + b'\x0a\x05' + b'\x00' * 30
    for f in fields:
        body += b'\x11\x00\x00\x00' + f + struct.pack('<I', 782)
    return lzss.pack(body, 3)

def literal_member(text, signature=b'ENd', encoding='table'):
    body = signature + b'\0' + struct.pack('<IIII', 100, 2, 252, 1)
    encoded = text.encode('shift_jis') if encoding == 'shift_jis' else P.encode(text)
    body += b'\x0a\x05' + encoded + b'\0' + b'\x11' * 20
    return lzss.pack(body, 3)

def pack(*members):
    return E.build_pak1(list(members))

class NameFields(unittest.TestCase):
    def setUp(self):
        self.names = {'オウルベア': 'Owlbear', 'デス': 'Death', 'デスナイト': 'Death Knight',
                      'ロックバブーン': 'Rock Baboon', 'ロック': 'Roc'}

    def test_finds_only_whole_fields(self):
        data = lzss.unpack(end_member(param_block('デスナイト'), param_block('ロックバブーン')))
        hits = E.find_name_fields(data, self.names)
        self.assertEqual([jp for _, jp in hits], ['デスナイト', 'ロックバブーン'])

    def test_patch_pack_writes_english_and_keeps_the_rest(self):
        raw = pack(b'HEAD' * 4, end_member(param_block('オウルベア', 0x08)), b'model' * 50,
                   end_member(param_block('デス', 0x33)))
        out, changed = E.patch_name_fields(raw, self.names)
        self.assertEqual(changed, 2)
        members = E.parse_pak1(out)
        self.assertEqual(members[0], b'HEAD' * 4)
        self.assertEqual(members[2], b'model' * 50)
        m1 = lzss.unpack(members[1])
        o = m1.find(b'Owlbear')
        self.assertGreater(o, 0)
        self.assertEqual(m1[o:o + E.NAME_FIELD], b'Owlbear' + b'\0' * 16 + b'\x08')   # data byte kept
        self.assertEqual(struct.unpack_from('<I', m1, o + E.NAME_FIELD)[0], 782)      # HP kept
        m3 = lzss.unpack(members[3])
        self.assertIn(b'Death' + b'\0' * 18 + b'\x33', m3)

    def test_idempotent_and_untouched_when_nothing_matches(self):
        raw = pack(b'x', end_member(param_block('オウルベア')))
        once, c1 = E.patch_name_fields(raw, self.names)
        twice, c2 = E.patch_name_fields(once, self.names)
        self.assertEqual((c1, c2), (1, 0))
        self.assertEqual(once, twice)
        other = pack(b'x', end_member(param_block('ゴーレム')))
        self.assertEqual(E.patch_name_fields(other, self.names), (other, 0))

    def test_too_long_english_is_rejected(self):
        raw = pack(b'x', end_member(param_block('オウルベア')))
        with self.assertRaises(ValueError):
            E.patch_name_fields(raw, {'オウルベア': 'A' * (E.NAME_FIELD - 1)})

    def test_rimul_migration_keeps_adjacent_battle_parameters(self):
        for previous in ('リムル', 'Limule', 'Limura', 'Rhym', 'Rimuru'):
            raw = pack(b'HEAD', end_member(param_block(previous, 0x63)))
            out, changed = E.patch_name_fields(raw, E.name_translations())
            self.assertEqual(changed, 1, previous)
            data = lzss.unpack(E.parse_pak1(out)[1])
            at = data.index(b'Rimul')
            self.assertEqual(data[at:at + E.NAME_FIELD], b'Rimul' + b'\0' * 18 + b'\x63')
            self.assertEqual(struct.unpack_from('<I', data, at + E.NAME_FIELD)[0], 782)
            self.assertEqual(E.patch_name_fields(out, E.name_translations()), (out, 0))

    def test_forneus_tail_member_only(self):
        """08186 holds Forneus (member 1) and its tail (member 4), both
        "Forneus" since 2008; only the tail member is renamed, once."""
        boss = end_member(param_block('Forneus', 0x1E))
        raw = pack(b'HEAD', boss, b'TM2', b'anp', end_member(param_block('Forneus', 0x1E)))
        fixes = E.PACK_NAME_FIXES['08186.pak1']
        out, changed = E.patch_name_fields(raw, E.name_translations(), fixes)
        self.assertEqual(changed, 1)
        members = E.parse_pak1(out)
        self.assertEqual(members[1], boss)
        tail = lzss.unpack(members[4])
        at = tail.index(b'Forneus Tail')
        self.assertEqual(tail[at:at + E.NAME_FIELD], b'Forneus Tail' + b'\0' * 11 + b'\x1e')
        self.assertEqual(E.patch_name_fields(out, E.name_translations(), fixes), (out, 0))

    def test_old_bat_name_becomes_the_2008_one(self):
        raw = pack(b'HEAD', end_member(param_block('Shovsri')))
        out, changed = E.patch_name_fields(raw, E.name_translations())
        self.assertEqual(changed, 1)
        self.assertIn(b'Chauve-souris\0', lzss.unpack(E.parse_pak1(out)[1]))

class BuildCommand(unittest.TestCase):
    def test_patch_known_literals_covers_alternate_end_members(self):
        raw = pack(b'HEAD', literal_member('-ルーン・ウルズ-'), b'model',
                   b'anim', literal_member('-ルーン・ウルズ-'))
        out, changed, errors = E.patch_known_literals(
            raw, {'-ルーン・ウルズ-': '-Rune Uruz-'})
        self.assertEqual((changed, errors), (2, 0))
        members = E.parse_pak1(out)
        for index in (1, 4):
            data = lzss.unpack(members[index])
            self.assertNotIn(P.encode('-ルーン・ウルズ-'), data)
            self.assertIn(b'-Rune Uruz-', data)

    def test_patch_known_literals_covers_mystic_arte_efd_members(self):
        raw = pack(literal_member('裂衝蒼破塵', b'efD'),
                   literal_member('クリティカルブレード', b'efD', 'shift_jis'),
                   literal_member('斬空天翔剣', b'efD', 'shift_jis'),
                   b'model')
        out, changed, errors = E.patch_known_literals(raw, E.MYSTIC_ARTE_TRANSLATIONS)
        self.assertEqual((changed, errors), (3, 0))
        table_data = lzss.unpack(E.parse_pak1(out)[0])
        shift_jis_data = lzss.unpack(E.parse_pak1(out)[1])
        guillotine_data = lzss.unpack(E.parse_pak1(out)[2])
        self.assertNotIn(P.encode('裂衝蒼破塵'), table_data)
        self.assertIn(b'Azure Dust', table_data)
        self.assertNotIn('クリティカルブレード'.encode('shift_jis'), shift_jis_data)
        self.assertIn(b'   Critical Blade   ', shift_jis_data)
        self.assertNotIn('斬空天翔剣'.encode('shift_jis'), guillotine_data)
        self.assertIn(b'Guillotine', guillotine_data)

    def test_mystic_arte_override_decodes_cut_in_specific_glyph_page(self):
        raw_name = bytes.fromhex('e0d89ae99cd4e26c9f83')
        body = b'efD\0' + struct.pack('<IIII', 100, 2, 252, 1)
        member = lzss.pack(
            body + b'\x0a\x05' + raw_name + b'\0' + b'\x11' * 20, 3)
        raw = pack(member)
        out, changed, errors = E.patch_known_literals(
            raw, E.MYSTIC_ARTE_TRANSLATIONS)
        self.assertEqual((changed, errors), (1, 0))
        data = lzss.unpack(E.parse_pak1(out)[0])
        self.assertNotIn(raw_name, data)
        self.assertIn(b'Cleansing ', data)

    def test_hyphenated_enemy_banner_is_centered_in_its_slot(self):
        raw = pack(literal_member('-ルーン・ウルズ-'))
        out, changed, errors = E.patch_known_literals(
            raw, {'-ルーン・ウルズ-': '-Rune Uruz-'})
        self.assertEqual((changed, errors), (1, 0))
        data = lzss.unpack(E.parse_pak1(out)[0])
        self.assertIn(b'  -Rune Uruz-   ', data)

    def test_build_names_patches_folder(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, '08670.pak1'), 'wb').write(pack(b'x', end_member(param_block('オウルベア'))))
            open(os.path.join(d, '08999.pak1'), 'wb').write(pack(b'x', b'not packed'))
            class A: folder = d; dry_run = False; no_backup = True
            names = {'オウルベア': 'Owlbear'}
            files, fields, errors = E.build_names(A, names)
            self.assertEqual((files, fields, errors), (1, 1, 0))
            m = lzss.unpack(E.parse_pak1(open(os.path.join(d, '08670.pak1'), 'rb').read())[1])
            self.assertIn(b'Owlbear', m)
            self.assertEqual(E.build_names(A, names), (0, 0, 0))

class OneNamePerEnemy(unittest.TestCase):
    """The pre-battle list and the battle use the same name (1.3.9)."""
    def test_2008_battle_names_become_the_table_name(self):
        names = E.name_translations()
        for old, new in (('Elraine', 'Elrane'), ('Maurrigan', 'Morrigan'), ('Flaemis', 'Flamies'),
                         ('Element Mousse', 'Elemental Mousse')):
            out, changed = E.patch_name_fields(pack(b'x', end_member(param_block(old))), names)
            self.assertEqual(changed, 1, old)
            self.assertIn(new.encode() + b'\0', lzss.unpack(E.parse_pak1(out)[1]))
            self.assertEqual(E.patch_name_fields(out, names), (out, 0))     # safe to run again

    def test_no_former_name_is_a_current_one_or_its_ending(self):
        current = [r['english'] for r in E.load_csv(E.NAMES_CSV)]
        for former in (n for names in E.FORMER_ENEMY_NAMES.values() for n in names):
            self.assertFalse([c for c in current if c.endswith(former)], former)

    def test_literal_argument_up_to_0x19(self):
        data = b'ENd\0' + b'\x07\x0a\x19' + P.encode('メルトダウン') + b'\0'
        self.assertEqual([t for _, _, t in E.find_literals(data)], ['メルトダウン'])


if __name__ == '__main__':
    unittest.main()
