"""Checks the entry from its own files; with the owner's tables at hand it also checks the record against them.
  C1 elements.tsv is what build/make_elements.py writes from record/ (every text and mark bound to the record);
  C2 every number printed on the card is a value of record/card_rows.tsv or record/card_totals.tsv, or a date of the dates sentence;
  C3 the rows add up to the total to the cent; the bar parts of each row add up to its dollars; the red parts are the earlier card's
     $286,074.12, the members row and the candidate's lines, equal to the donor's counted dollars in record/owner_row_donor_totals.tsv;
     the rows equal the owner's rows of record/owner_rows_by_category_and_basis.tsv, leads left out;
  C4 (with --owner, --catmap, --lines) every copied row equal, byte for byte, to the row at the owner's table, and every sha256 of
     record/inputs.tsv equal to the table read now;
  C5 none of the banned words in the card's texts, figure.html, the entry's documents or the texts given with --texts;
  C6 MANIFEST.tsv and MANIFEST.sha256 verify (every file of the entry listed, none more);
  C7 no machine path or tool name in the entry, this file included: the patterns are held in parts below, so that no file of the
     entry spells them, not even in a pattern list.
--plant <number|sum|owner|banned|manifest|path|path_in_check> plants a fault in memory; the check it belongs to must then fail.
Usage: python3 -I -B build/check.py <entry> [--owner <dir> --catmap <file> --lines <dir> --ruling <file> --published-before <card_rows.tsv>
       --lines-as-filed <tl2_wahls_lines_as_filed.tsv>] [--texts <dir>] [--plant <name>]
(C4 also reads the owner's section19_cents.tsv and section20_kind_at_gift_date.tsv where the record copied rows of them, and the rows as
published before)
Exit 0 when every check passes, 1 when one fails."""
import argparse
import hashlib
import re
import subprocess
import sys
from decimal import Decimal as D, ROUND_HALF_UP
from html.parser import HTMLParser
from pathlib import Path

BANNED = re.compile(r"Anthropic gave|Anthropic's money|on its behalf|\bto buy\b|\bto influence\b|funnel|\brouted\b|coordinat|\bsteer|\barranged\b|"
                    r"\bdecided\b|\bthe most\b|\b(?:he|his|him|she|her|hers|himself|herself)\b|\bKevin\b|[\u2018\u2019\u201c\u201d]", re.I)
SL = chr(47)   # the slash, so that this file spells no machine path
_P = [SL + 'ho' + 'me' + SL, SL + 'm' + 'nt' + SL, '~' + SL, r'\.' + 'cla' + 'ude', r'\bR' + '-3[0-9]{2}' + r'\b',
      r'\b' + 'Co' + 'dex' + r'\b', r'\b' + 'head' + 'less' + r'\b', r'\b' + 'super' + 'visor' + r'\b', r'\b' + 'de' + 'sk' + r'\b',
      r'\b' + 'ses' + 'sion' + r'\b']
PATHS = re.compile('|'.join(_P), re.I)


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def usd(x):
    return '$' + f'{D(x).quantize(D(1), rounding=ROUND_HALF_UP):,}'


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], False

    def handle_starttag(self, tag, attrs):
        self.skip = tag in ('style', 'script')

    def handle_endtag(self, tag):
        self.skip = False

    def handle_data(self, d):
        if not self.skip:
            self.parts.append(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('entry')
    ap.add_argument('--owner')
    ap.add_argument('--catmap')
    ap.add_argument('--lines')
    ap.add_argument('--texts')
    ap.add_argument('--ruling')
    ap.add_argument('--late', action='append', default=[])
    ap.add_argument('--published-before', default='', help='card_rows.tsv of this entry as published before')
    ap.add_argument('--lines-as-filed', action='append', default=[], help='the owner\'s table of lines as filed that the record copied')
    ap.add_argument('--plant', default='')
    a = ap.parse_args()
    E, P = Path(a.entry), a.plant
    F = []
    res = {}
    # C1
    made = subprocess.run([sys.executable, '-I', '-B', str(E / 'build' / 'make_elements.py'), str(E), '--print'], capture_output=True, text=True)
    have = (E / 'elements.tsv').read_text(encoding='utf-8')
    if P == 'number':
        have = re.sub(r'(r01\.usd\ttext\t\$[0-9,]*)([0-9])', lambda m: m.group(1) + ('1' if m.group(2) != '1' else '2'), have, count=1)
    if made.returncode or made.stdout != have:
        F.append('C1 elements.tsv is not what make_elements.py writes from record/')
    res['C1'] = not F
    # C2
    R = tsv(E / 'record' / 'card_rows.tsv')
    T = {r['field']: r['value'] for r in tsv(E / 'record' / 'card_totals.tsv')}
    els = [e for e in (ln.split('\t') for ln in have.rstrip('\n').split('\n')[1:])]
    # the dates sentence (record/dates.tsv, the owner's words) and the start of the period give the other numbers
    ok_usd, ok_int = set(), set(re.findall(r'[0-9]+', T['dates_words'])) | {T['period_start_year'], '1'}
    for r in R:
        for k in ('usd', 'usd_names_anthropic', 'usd_matched_by_name_and_zip', 'usd_in_earlier_card', 'usd_scott_wiener'):
            ok_usd.add(usd(r[k]))
        ok_int |= {r['lines'], r['recipients']}
    for k in ('all_federal_usd', 'names_anthropic_usd', 'matched_by_name_and_zip_usd', 'earlier_card_usd', 'leads_usd', 'members_and_other_lines_usd'):
        ok_usd.add(usd(T[k]))
    ok_int.add(T['members_and_other_lines_members'])
    ok_int.add(T['members_added_by_other_lines'])   # row 2's "more members" (record/members_of_the_title.tsv)
    for d in (T['first_date'], T['last_date']):
        y, m, dd = d.split('-')
        ok_int |= {y, str(int(dd))}
    n0 = len(F)
    for e in els:
        if e[1] != 'text':
            continue
        s = e[2]
        for m in re.finditer(r'\$[0-9][0-9,]*', s):
            if m.group(0) not in ok_usd:
                F.append(f'C2 {e[0]}: {m.group(0)} is no value of the record')
        for m in re.finditer(r'(?<![$0-9,])[0-9]+(?![0-9,])', re.sub(r'\$[0-9][0-9,]*', '', s)):
            if m.group(0) not in ok_int:
                F.append(f'C2 {e[0]}: {m.group(0)} is no count or date of the record')
    res['C2'] = len(F) == n0
    # C3
    n0 = len(F)
    rows_usd = [D(r['usd']) for r in R]
    if P == 'sum':
        rows_usd[2] += 1
    if sum(rows_usd) != D(T['all_federal_usd']):
        F.append(f'C3 the rows add to {sum(rows_usd)}, the total is {T["all_federal_usd"]}')
    for r in R:
        if D(r['usd_names_anthropic']) + D(r['usd_matched_by_name_and_zip']) != D(r['usd']):
            F.append(f'C3 {r["category"]}: the two bases do not add to the row')
    bars = {}
    for e in els:
        if e[1] == 'bar':
            bars.setdefault(e[0].split('.')[0], []).append(D(e[2].split(' ')[1]))
    for r in R:
        p = f"r{int(r['order']):02d}"
        if sum(bars.get(p, [])) != D(r['usd']):
            F.append(f'C3 {p}: the bar parts add to {sum(bars.get(p, []))}, the row is {r["usd"]}')
    red = sum((D(e[2].split(' ')[1]) for e in els if e[1] == 'bar' and e[2].startswith('red ')), D(0))
    donor = tsv(E / 'record' / 'owner_row_donor_totals.tsv')[0]
    if not (red == D(T['earlier_card_usd']) == D(donor['counted_usd'])):
        F.append(f'C3 the red parts {red}, the earlier card {T["earlier_card_usd"]} and the counted dollars {donor["counted_usd"]} are not one figure')
    ob = tsv(E / 'record' / 'owner_rows_by_category_and_basis.tsv')
    for r in R:
        o = sum((D(x['usd']) for x in ob if x['category'] == r['category'] and not x['basis'].startswith('lead') and x['period'].endswith(' on')), D(0))
        if o != D(r['usd']):
            F.append(f'C3 {r["category"]}: {r["usd"]} against the owner\'s {o}')
    lead = sum((D(x['usd']) for x in ob if x['basis'].startswith('lead')), D(0))
    if lead != D(T['leads_usd']):
        F.append('C3 the leads differ from the owner\'s rows')
    res['C3'] = len(F) == n0
    # C4
    n0 = len(F)
    if a.owner:
        own, lns = Path(a.owner), Path(a.lines)
        src = {'owner_rows_by_category_and_basis.tsv': (own / 'wide_final_by_donor.tsv', 0),
               'owner_rows_refunds_taken_out.tsv': (own / 'refunds_taken_out.tsv', None)}
        if (E / 'record' / 'owner_rows_conduit_lines.tsv').exists():
            src['owner_rows_conduit_lines.tsv'] = (own / 'conduit_pac_lines.tsv', 0)
        who = R and tsv(E / 'record' / 'owner_rows_by_category_and_basis.tsv')[0]['person_key']
        for name, (path, col) in src.items():
            at = path.read_text(encoding='utf-8').split('\n')
            if col is None:
                col = at[0].split('\t').index('giver')
            want = [at[0]] + [ln for ln in at[1:] if ln and len(ln.split('\t')) > col and ln.split('\t')[col] == who]
            got = (E / 'record' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')
            if P == 'owner' and name.startswith('owner_rows_by'):
                got[1] = got[1][:-1] + ('1' if got[1][-1] != '1' else '2')
            if got != want:
                F.append(f'C4 record/{name} differs from the rows of {path.name} read now')
        if (E / 'record' / 'owner_rows_cents_of_filed_amounts.tsv').exists():
            src2 = {'owner_rows_cents_of_filed_amounts.tsv': own / 'section19_cents.tsv', 'owner_rows_kind_at_gift_date.tsv': own / 'section20_kind_at_gift_date.tsv'}
            for name, path in src2.items():
                if not (E / 'record' / name).exists():
                    continue
                at = path.read_text(encoding='utf-8').split('\n')
                got = (E / 'record' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')
                if got[0] != at[0] or any(g not in at[1:] for g in got[1:]):
                    F.append(f'C4 record/{name} differs from the rows of {path.name} read now')
        if a.published_before and (E / 'record' / 'card_rows_as_published_before.tsv').read_bytes() != Path(a.published_before).read_bytes():
            F.append('C4 record/card_rows_as_published_before.tsv differs from the rows as published')
        mc = E / 'record' / 'lines_member_committees_not_counted.csv'
        if mc.exists():
            import csv
            at = (lns / 'db_csv' / 'member_lines_not_counted.csv').read_text(encoding='utf-8').split('\n')
            got = mc.read_text(encoding='utf-8').rstrip('\n').split('\n')
            if got[0] != at[0] or any(g not in at for g in got[1:]) or any(next(csv.reader([g]))[1] != who for g in got[1:]):
                F.append('C4 record/lines_member_committees_not_counted.csv differs from the rows of member_lines_not_counted.csv read now')
        # the donor row: the columns copied, equal to the row of donors_full.tsv read now
        got = tsv(E / 'record' / 'owner_row_donor_totals.tsv')
        full = [r for r in tsv(lns / 'donors_full.tsv') if r.get('person_key') == who]
        if not got or [{k: r[k] for k in got[0]} for r in full] != got:
            F.append('C4 record/owner_row_donor_totals.tsv differs from the row of donors_full.tsv read now')
        if (E / 'record' / 'category_map.tsv').read_bytes() != Path(a.catmap).read_bytes():
            F.append('C4 record/category_map.tsv differs from the owner\'s file')
        where = {'wide_final_by_donor.tsv': own, 'late_lines_kept.tsv': own, 'wide_all_lines_outside.tsv': own, 'person_alias.tsv': own, 'conduit_pac_lines.tsv': own,
                 'outside_alias.tsv': own, 'late_destinations_read.tsv': own, 'member_lines_not_counted.csv': lns / 'db_csv',
                 'donors_full.tsv': lns, 'donor_gifts.tsv': lns,
                 'donor_other_federal.tsv': lns, 'CATEGORY_MAP.tsv': Path(a.catmap).parent, 'refunds_taken_out.tsv': own,
                 'section19_cents.tsv': own, 'section20_kind_at_gift_date.tsv': own}
        if a.ruling:
            where['RULING.md'] = Path(a.ruling).parent
        for p in a.lines_as_filed:
            where[Path(p).name] = Path(p).parent
            if (E / 'record' / Path(p).name).read_bytes() != Path(p).read_bytes():
                F.append(f'C4 record/{Path(p).name} differs from the owner\'s file')
        for p in a.late:
            where[Path(p).name] = Path(p).parent
        for r in tsv(E / 'record' / 'inputs.tsv'):
            if r['table_read'] == 'card_rows.tsv (as published before)':
                if not a.published_before or hashlib.sha256(Path(a.published_before).read_bytes()).hexdigest() != r['sha256']:
                    F.append('C4 the rows as published before: not given to the check (--published-before), or changed')
                continue
            if r['table_read'] not in where:
                F.append(f'C4 {r["table_read"]}: not given to the check (--ruling, --late)')
            elif hashlib.sha256((where[r['table_read']] / r['table_read']).read_bytes()).hexdigest() != r['sha256']:
                F.append(f'C4 {r["table_read"]} has changed since the record was made')
        res['C4'] = len(F) == n0
    else:
        res['C4'] = 'not run (no owner tables given)'
    # C5
    n0 = len(F)
    texts = {f'elements.tsv {e[0]}': e[2] for e in els if e[1] == 'text'}
    hp = Text()
    hp.feed((E / 'figure.html').read_text(encoding='utf-8'))
    texts['figure.html'] = ' '.join(hp.parts)
    for p in sorted(E.glob('*.md')) + sorted(E.glob('*.tsv')):
        if p.name not in ('MANIFEST.tsv', 'elements.tsv', 'layout.tsv'):
            texts[p.name] = p.read_text(encoding='utf-8')
    if a.texts:
        for p in sorted(Path(a.texts).glob('*.txt')):
            texts['texts/' + p.name] = p.read_text(encoding='utf-8')
    if P == 'banned':
        texts['planted'] = 'Anthropic gave this.'
    for k, s in texts.items():
        for m in BANNED.finditer(s):
            F.append(f'C5 banned word "{m.group(0)}" in {k}')
    res['C5'] = len(F) == n0
    # C6
    n0 = len(F)
    man = tsv(E / 'MANIFEST.tsv')
    listed = {r['path'] for r in man}
    files = {str(p.relative_to(E)) for p in E.rglob('*') if p.is_file() and p.name not in ('MANIFEST.tsv', 'MANIFEST.sha256') and '__pycache__' not in p.parts}
    if listed != files:
        F.append(f'C6 the manifest lists {sorted(listed ^ files)[:5]} differently from the files')
    for r in man:
        p = E / r['path']
        if not p.exists():
            continue
        b = p.read_bytes()
        if P == 'manifest' and r['path'] == 'figure.png':
            b = b + b'\0'
        if hashlib.sha256(b).hexdigest() != r['sha256'] or len(b) != int(r['bytes']):
            F.append(f'C6 {r["path"]} does not match the manifest')
    sha_lines = {ln.split('  ', 1)[1]: ln.split('  ', 1)[0] for ln in (E / 'MANIFEST.sha256').read_text(encoding='utf-8').strip().split('\n')}
    if sha_lines != {r['path']: r['sha256'] for r in man}:
        F.append('C6 MANIFEST.sha256 and MANIFEST.tsv differ')
    res['C6'] = len(F) == n0
    # C7
    n0 = len(F)
    for p in sorted(E.rglob('*')):
        if p.is_file() and p.suffix in ('.md', '.tsv', '.py', '.txt', '.html', '.sha256', '.csv') and '__pycache__' not in p.parts:
            s = p.read_text(encoding='utf-8')
            if P == 'path' and p.name == 'README.md':
                s += '\n' + SL + 'ho' + 'me' + SL + 'someone' + SL + 'x'
            if P == 'path_in_check' and p.name == 'check.py':
                s += '\n# ' + SL + 'm' + 'nt' + SL + 'x'
            for m in PATHS.finditer(s):
                F.append(f'C7 "{m.group(0)}" in {p.relative_to(E)}')
    res['C7'] = len(F) == n0
    for f in F:
        print('FAULT', f)
    for k, v in res.items():
        print(k, 'PASS' if v is True else ('FAIL' if v is False else v))
    print('check:', 'PASS' if not F else 'FAIL')
    sys.exit(1 if F else 0)


if __name__ == '__main__':
    main()
