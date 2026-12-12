#!/usr/bin/env python3
"""Automated quality audit for the translated .sced.txt script files.

Scans the build-ready ``ps2/PyTOD2`` translation folders and reports
problems in two severity groups.  It also requires the maintained Third pass
source trees to be byte-for-byte identical to those release inputs.

CRITICAL (these can crash the game or hide text, and should never grow):
  code-mismatch        Runtime/control codes in the English do not match the
                       Japanese source (missing, extra, or duplicated codes).
                       Per "Dialogue and Script Layout Restrictions.md" the
                       source code sequence is authoritative. A halfwidth
                       kana in the source (other than the "･" ellipsis dot)
                       is an undecoded raw byte and counts as the code
                       {XX} of its cp932 value; the English may write it
                       either way ("ﾀ" or "{C0}"). A Shift-JIS kana the
                       table lacks, written {82} plus a halfwidth kana or
                       {XX} outside a tag ("{82}ｭ" = く), is a Japanese
                       letter, not a code: the English drops it.
  untranslated         A record has Japanese source lines but no English
                       lines. Includes English lines accidentally prefixed
                       with '#', which the format treats as reference data.
  misplaced-japanese   A line containing Japanese text sits in English
                       position (usually a source line that lost its '#').
                       It would compile into the game as literal text.
  interleaved-english  An English line sits between two Japanese source
                       lines inside one record (usually a leftover draft
                       fragment).
  source-drift         A maintained Third pass source file differs from its
                       build-ready TXT_EN copy, or is missing on either side.
  skit-budget          A skit line is longer than its budget, or has more
                       than one English line. The speed a line needs to
                       finish revealing before the next line starts (its
                       window, from the script's cue times) may not be
                       below 2 frames per glyph for a line that fits one
                       60 glyph row, or below 3 for a longer line (it
                       scrolls, so its reveal is the reading speed); never
                       more than 384 glyphs. See ps2/PyTOD2/skit_speed.py.

INFO (quality signals, reported but not build-breaking):
  layout-width         A rendered segment exceeds 36 visible characters
                       ({02} page breaks are respected when measuring).
  layout-lines         An ordinary dialogue record exceeds 5 English lines.
  layout-page          The first four rows of a page exceed the 126 visible
                       character budget.
  term-drift           The same short Japanese source line is translated in
                       more than one way across the corpus.
  psp-text-lag         A file of the PSP text snapshot (psp/text) differs
                       from its PS2 source, is missing or is left over: the
                       PSP build does not have that PS2 change yet. Run
                       python psp/tools/sync_text_from_ps2.py to copy it.

Usage:
  python3 scripts/audit_translation.py [ROOT]           # human summary
  python3 scripts/audit_translation.py --json out.json  # machine output
  python3 scripts/audit_translation.py --strict         # exit 1 if any
                                                        # critical findings

Layout limits only apply to the scenario corpus; skits use a different
renderer with its own timing constraints.
"""
import argparse
import importlib.util
import json
import os
import re
import sys
from collections import Counter, defaultdict

SCENARIO_DIR = os.path.join('ps2', 'PyTOD2', 'TXT_EN')
SKIT_DIR = os.path.join('ps2', 'PyTOD2', 'FILE', 'pak1', 'TXT_EN')
SOURCE_SCENARIO_DIR = 'Third pass Quality-Safe Output'
SOURCE_SKIT_DIR = 'third pass skits safe output'

DIVIDER = re.compile(r'^-{5,}\s*$')
CODE = re.compile(r'<[^<>\n]+>|\{[0-9A-Fa-f]{2}\}')
# Halfwidth katakana never occur as real text in this game. When the
# extractor meets a single byte 0xA1..0xDF it cannot decode (typically the
# second payload byte of a {16}/{18} variable tag when that byte happens to
# be 0xBC or 0xC0), it prints the byte as its cp932 halfwidth kana, e.g.
# 0xC0 -> "ﾀ". The build encodes such a kana back to that single byte, so it
# is a control byte and must be preserved. The halfwidth middle dot U+FF65
# is excluded: the corpus uses it as an ellipsis, and it is real text.
RAW_KANA = re.compile('[｡-､ｦ-ﾟ]')
# A Shift-JIS kana missing from TBL.json: lead {81}..{84} printed as a code,
# trail byte as a halfwidth kana or {XX}. Outside a {1x} tag (no code right
# before it; tag payloads such as "{16}{34}{82}{C0}" stay codes) it is a real
# Japanese letter: 00080_02 "#{82}ｭそっ！" is くそっ！ ("Damn!"), and an
# English line that kept "{82}{AD}" showed a stray く on screen (PSP 0.3.8).
SJIS_KANA = re.compile(r'(?<!\})\{8[1-4]\}(?:[｡-ﾟ]|\{[A-Da-d][0-9A-Fa-f]\})')
# The same with an ASCII trail byte: 06318_47 "#{83}oルバトス" is バルバトス
# (83 6F), and "{83}Barbatos" showed a Japanese sign in front of the name
# (DrandalZ, PS2 1.3.8). Only looked for in the Japanese line: in English the
# letter after a kept {83} is real text, so the kept code is still reported.
SJIS_KANA_ASCII = re.compile(r'(?<!\})\{8[1-4]\}(?=[@-~][ぁ-ヿ一-鿿])')
PAGE_BREAK = '{02}'
CJK = re.compile(r'[぀-ヿ一-鿿]')

MAX_WIDTH = 36
MAX_LINES = 5
MAX_PAGE = 126

CRITICAL = ('code-mismatch', 'untranslated', 'misplaced-japanese',
            'interleaved-english', 'source-drift', 'skit-budget', 'layout-page')
# layout-page is critical since 2026-12: the game's box holds 126 characters;
# a longer page loses its end AND its first letter ("egalithic ruins", 06617).
INFO = ('layout-width', 'layout-lines', 'term-drift', 'psp-text-lag')


def raw_bytes_as_codes(text):
    """Rewrite undecoded raw bytes (see RAW_KANA) as {XX} codes."""
    return RAW_KANA.sub(
        lambda m: '{%02X}' % m.group(0).encode('cp932')[0], text)


def visible_len(text):
    return len(CODE.sub('', raw_bytes_as_codes(text)))


def codes_of(text):
    return Counter(CODE.findall(raw_bytes_as_codes(SJIS_KANA.sub('', text))))


def parse_blocks(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    blocks, cur, start = [], [], 1
    for i, ln in enumerate(lines, 1):
        if DIVIDER.match(ln):
            if cur and any(s.strip() for s in cur):
                blocks.append((start, cur))
            cur, start = [], i + 1
        else:
            cur.append(ln)
    if cur and any(s.strip() for s in cur):
        blocks.append((start, cur))
    return blocks


def check_layout(en_lines, rec, findings):
    """Width / line-count / page-budget checks, respecting {02} breaks."""
    text = '\n'.join(en_lines)
    for page in text.split(PAGE_BREAK):
        rows = [r for r in page.split('\n') if r.strip()]
        wide = [r for r in rows if visible_len(r) > MAX_WIDTH]
        if wide:
            findings['layout-width'].append(
                {**rec, 'worst': max(visible_len(r) for r in rows),
                 'text': wide[0][:60]})
        if sum(visible_len(r) for r in rows[:4]) > MAX_PAGE:
            findings['layout-page'].append(
                {**rec, 'page_chars': sum(visible_len(r) for r in rows[:4])})
    if len(en_lines) > MAX_LINES:
        findings['layout-lines'].append({**rec, 'lines': len(en_lines)})


def audit_file(path, is_scenario, findings, term_map):
    for lineno, block in parse_blocks(path):
        jp_idx = [i for i, l in enumerate(block) if l.startswith('#')]
        en_idx = [i for i, l in enumerate(block)
                  if not l.startswith('#') and l.strip()]
        jp = [block[i][1:] for i in jp_idx]
        en = [block[i] for i in en_idx]
        rec = {'file': os.path.basename(path), 'line': lineno}

        # English-position line containing Japanese text
        for i in en_idx:
            if CJK.search(block[i]):
                findings['misplaced-japanese'].append(
                    {**rec, 'text': block[i][:60]})

        if not jp:
            continue  # command-only or bare speaker-tag block

        # English fragment wedged between Japanese source lines
        if jp_idx and en_idx:
            first_jp, last_jp = jp_idx[0], jp_idx[-1]
            for i in en_idx:
                if first_jp < i < last_jp:
                    findings['interleaved-english'].append(
                        {**rec, 'text': block[i][:60]})

        if not en:
            findings['untranslated'].append(
                {**rec, 'jp': ' / '.join(jp)[:60]})
            continue

        cj, ce = codes_of(SJIS_KANA_ASCII.sub('', '\n'.join(jp))), codes_of('\n'.join(en))
        if cj != ce:
            findings['code-mismatch'].append(
                {**rec,
                 'missing_in_en': list((cj - ce).elements()),
                 'extra_in_en': list((ce - cj).elements()),
                 'en': en[0][:60]})

        if is_scenario:
            check_layout(en, rec, findings)

        jp_flat = ''.join(jp).strip()
        if len(jp) == 1 and 0 < len(CODE.sub('', jp_flat)) <= 14:
            term_map[jp_flat][' '.join(en).strip()] += 1


def load_skit_speed():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        '..', 'ps2', 'PyTOD2', 'skit_speed.py')
    spec = importlib.util.spec_from_file_location('skit_speed', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_skit_budget(root, findings):
    table_path = os.path.join(root, 'ps2', 'PyTOD2', 'skit_speeds.json')
    skit_dir = os.path.join(root, SKIT_DIR)
    if not os.path.exists(table_path) or not os.path.isdir(skit_dir):
        return
    K = load_skit_speed()
    table = K.load_table(table_path)
    for name, rows in sorted(table.items()):
        path = os.path.join(skit_dir, name + '.txt')
        if not os.path.exists(path):
            continue
        for line, message in K.problems(name, rows, K.records(path)):
            findings['skit-budget'].append(
                {'file': name + '.txt', 'record': line, 'problem': message})


def check_psp_text_lag(root, findings):
    path = os.path.join(root, 'psp', 'tools', 'sync_text_from_ps2.py')
    if not os.path.exists(path):
        return
    spec = importlib.util.spec_from_file_location('sync_text_from_ps2', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        lag = module.differences(os.path.abspath(root))
    except FileNotFoundError:
        return
    for name, file, state, records, choices in lag:
        findings['psp-text-lag'].append(
            {'folder': name, 'file': file, 'problem': state, 'records': records,
             'choice_records': choices})


def run_audit(root):
    findings = defaultdict(list)
    term_map = defaultdict(Counter)
    counts = {}
    for folder, is_scen in ((SCENARIO_DIR, True), (SKIT_DIR, False)):
        fdir = os.path.join(root, folder)
        if not os.path.isdir(fdir):
            continue
        names = sorted(f for f in os.listdir(fdir) if f.endswith('.txt'))
        counts[folder] = len(names)
        for name in names:
            audit_file(os.path.join(fdir, name), is_scen, findings, term_map)

    for source_folder, build_folder in (
            (SOURCE_SCENARIO_DIR, SCENARIO_DIR),
            (SOURCE_SKIT_DIR, SKIT_DIR)):
        source_dir = os.path.join(root, source_folder)
        build_dir = os.path.join(root, build_folder)
        if not os.path.isdir(source_dir) or not os.path.isdir(build_dir):
            findings['source-drift'].append({
                'source': source_folder,
                'build': build_folder,
                'problem': 'missing directory',
            })
            continue
        source_names = {n for n in os.listdir(source_dir) if n.endswith('.txt')}
        build_names = {n for n in os.listdir(build_dir) if n.endswith('.txt')}
        for name in sorted(source_names | build_names):
            source_path = os.path.join(source_dir, name)
            build_path = os.path.join(build_dir, name)
            if name not in source_names or name not in build_names:
                problem = 'missing from source' if name not in source_names else 'missing from build'
            else:
                with open(source_path, 'rb') as source_file, open(build_path, 'rb') as build_file:
                    if source_file.read() == build_file.read():
                        continue
                problem = 'content differs'
            findings['source-drift'].append({
                'file': name,
                'source': source_folder,
                'build': build_folder,
                'problem': problem,
            })

    check_skit_budget(root, findings)
    check_psp_text_lag(root, findings)

    drift = {jp: dict(ens) for jp, ens in term_map.items()
             if len(ens) > 1 and sum(ens.values()) >= 3}
    findings['term-drift'] = [
        {'jp': jp, 'variants': ens} for jp, ens in sorted(drift.items())]

    return {
        'files': counts,
        'critical': {k: len(findings[k]) for k in CRITICAL},
        'info': {k: len(findings[k]) for k in INFO},
        'findings': {k: v for k, v in findings.items() if v},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('root', nargs='?', default='.',
                    help='repository root to scan (default: current dir)')
    ap.add_argument('--json', metavar='PATH',
                    help='also write full results as JSON')
    ap.add_argument('--strict', action='store_true',
                    help='exit with status 1 if any critical findings exist')
    args = ap.parse_args()

    result = run_audit(args.root)

    print('Files scanned:', json.dumps(result['files']))
    print('Critical findings:')
    for k in CRITICAL:
        print(f'  {k:22s} {result["critical"][k]}')
    print('Info findings:')
    for k in INFO:
        print(f'  {k:22s} {result["info"][k]}')
    if result['info']['psp-text-lag']:
        print('  psp/text lags behind the PS2 text; the list: '
              'python psp/tools/sync_text_from_ps2.py --check')

    shown = 0
    for k in CRITICAL:
        for item in result['findings'].get(k, []):
            if shown >= 25:
                break
            print(f'  [{k}] {json.dumps(item, ensure_ascii=False)[:160]}')
            shown += 1

    if args.json:
        with open(args.json, 'w', encoding='utf-8') as fh:
            json.dump(result, fh, ensure_ascii=False, indent=1)

    total_critical = sum(result['critical'].values())
    if args.strict and total_critical:
        print(f'STRICT MODE: {total_critical} critical finding(s).')
        sys.exit(1)


if __name__ == '__main__':
    main()
