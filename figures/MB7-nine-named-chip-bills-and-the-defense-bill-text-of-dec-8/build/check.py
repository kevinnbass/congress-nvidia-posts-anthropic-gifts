"""The entry's own check. Tests, each printed on its own line:
 1 record: build/make_record.py run on the tables of record/ gives record.tsv cell for cell;
 2 strings: every number of every string of elements.tsv stands in the record cells the string names (a section number, a quarter, a day);
 3 counts: the counts of the headline and the sentence under it (acts 4 of 5, 2, 2, 1; bills 7, 3, 4, 2 of 9) recounted from
   record/nine_bills_on_dec_8.tsv and record/acts.tsv, and the headline's two numbers equal to them;
 4 red: the rows drawn red are the acts whose bills record/nine_bills_on_dec_8.tsv says are in the text by title or in a version, and each
   red row carries its word (By title, Without its name), so colour alone tells nothing;
 5 dec8: each row's words stand in the comparison's summary line of record/defense_bill_sections.tsv, or in the sentence under the headline;
   each row's section is the section the table gives;
 6 reports: each bill's line (its reports, filers and quarters) recounted from record/namings.tsv and record/filings.tsv;
 7 house: the status line in the foot equals the cells of record/house_status.tsv, which are the Clerk's roll call 351 as saved; the day of the
   reading drawn is the day in Washington of the saved time (the record keeps UTC), in the foot's sources line too;
 8 read_from: every table of record/ has a read-from (or source, or sha256) column with no empty cell;
 9 words: no drawn string holds a word of order, of cause or of support (the list below), a gift, a sum or a place; no file of the entry holds
   a pronoun for a person outside a held quotation.
--plant runs one planted fault per test, in memory or on a copy, each of which must be refused.
Usage: python3 -I -B build/check.py [--plant]   Reads this folder; writes only in a temporary folder that Python removes itself."""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FOLDER / 'build'))
import make_record as MR  # noqa: E402

NUM = re.compile(r'\d(?:[\d,]*\d)?')
BAN = re.compile(r"\b(caused|got|won|wrote|drafted|shaped|secured|delivered|landed|bought|in return|showed up|texts are in|lobbied for|backed|pushed|"
                 r"wanted|sought|asked for|led to|resulted|paid off|after which|dropped|left out|removed|rejected|enacted|became law|into law|"
                 r"the NDAA|all three|all nine|Anthropic's (bills|filings|lobbying)|its bills|wish list|widest|largest|biggest|strongest)\b", re.I)
MONEY = re.compile(r'\$\s?\d|\bgifts?\b|\bplace \d+ of\b', re.I)
PRON = re.compile(r'\b(' + '|'.join(w[::-1] for w in ('eh', 'ehs', 'sih', 'reh', 'mih', 'sreh', 'flesmih', 'flesreh')) + r')\b', re.I)   # the words spelled backward, so this file holds none of them


def tsv(p):
    return MR.tsv(p)


def load(F=FOLDER):
    return {'C': {r['id']: r for r in tsv(F / 'record.tsv')}, 'E': tsv(F / 'elements.tsv'), 'R': F / 'record'}


def t_record(D):
    with tempfile.TemporaryDirectory() as d:
        rd = Path(d) / 'record'
        shutil.copytree(D['R'], rd)
        if D.get('plant_record'):
            p = rd / 'house_status.tsv'
            p.write_text(p.read_text().replace('roll351.nays\t224', 'roll351.nays\t223', 1))
        made = MR.text(MR.cells(rd))
    now = (FOLDER / 'record.tsv').read_text()
    return [] if made == now else ['record.tsv differs from the table make_record.py makes from record/']


def t_strings(D):
    bad = []
    for e in D['E']:
        ids = [x.strip() for x in e['rests_on'].split(';') if x.strip()]
        ok = set()
        for i in ids:
            if i not in D['C']:
                bad.append(f"{e['element_id']}: {i} is not a cell")
                continue
            ok |= set(NUM.findall(D['C'][i]['printed'])) | set(NUM.findall(D['C'][i]['value']))
        for n in NUM.findall(e['text']):
            if n not in ok and n.replace(',', '') not in {x.replace(',', '') for x in ok}:
                bad.append(f"{e['element_id']}: the number {n} is in none of its cells")
    return bad


def t_counts(D):
    nine = tsv(D['R'] / 'nine_bills_on_dec_8.tsv')
    acts = tsv(D['R'] / 'acts.tsv')
    C = D['C']
    by = lambda s: sum(r['in_the_dec_8_text_by'].startswith(s) for r in nine)
    want = {'B.in': len(nine) - by('not by name'), 'B.title': by('its title'), 'B.noname': by('a compared version'), 'B.not': by('not by name'),
            'D.named': len(nine), 'A.n': len(acts)}
    act_of = {b: a for a in acts for b in a['bills'].split('; ')}
    kinds = {}
    for r in nine:
        kinds.setdefault(act_of[r['bill']]['act'], set()).add(r['in_the_dec_8_text_by'].split(' ')[0])
    want['A.in'] = sum('not' not in k for k in kinds.values())
    want['A.title'] = sum(k == {'its'} for k in kinds.values())
    want['A.noname'] = sum(k == {'a'} for k in kinds.values())
    want['A.not'] = sum(k == {'not'} for k in kinds.values())
    bad = [f'{k}: record {C[k]["value"]}, recount {v}' for k, v in want.items() if C[k]['value'] != str(v)]
    h1 = next(e['text'] for e in D['E'] if e['element_id'] == 'h1')
    if NUM.findall(h1)[:2] != [str(want['A.in']), str(want['A.n'])]:
        bad.append(f'the headline counts {NUM.findall(h1)[:2]}, the recount {want["A.in"]} of {want["A.n"]}')
    return bad


def t_red(D, html=None):
    html = html if html is not None else (FOLDER / 'figure.html').read_text()
    acts = {a['act_name']: a for a in tsv(D['R'] / 'acts.tsv')}
    nine = {r['bill']: r for r in tsv(D['R'] / 'nine_bills_on_dec_8.tsv')}
    bad = []
    el = {e['element_id']: e['text'] for e in D['E']}
    for m in re.finditer(r'<div class="row( red)?" data-row="(\d+)" data-red="(yes|no)">', html):
        name = el[f'a{m.group(2)}.name']
        a = acts[name]
        want = all(not nine[b]['in_the_dec_8_text_by'].startswith('not by name') for b in a['bills'].split('; '))
        if bool(m.group(1)) != want or (m.group(3) == 'yes') != want:
            bad.append(f'{name}: drawn red {bool(m.group(1))}, the record says {want}')
        word = el[f'a{m.group(2)}.kind'].split(':')[0]
        if word not in ('By title', 'Without its name', 'Not by name') or (word == 'Not by name') == want:
            bad.append(f'{name}: the word {word!r} does not say how it is in the text')
    if len(re.findall(r'data-row="\d+"', html)) != len(acts):
        bad.append('not one row per act')
    return bad


def t_dec8(D):
    ds = {r['bill']: r for r in tsv(D['R'] / 'defense_bill_sections.tsv')}
    el = {e['element_id']: e['text'] for e in D['E']}
    bad = []
    for a in tsv(D['R'] / 'acts.tsv'):
        i = a['order']
        b0 = a['bills'].split('; ')[0]
        w = el[f'a{i}.words']
        if w not in ds[b0]['comparison_summary_words'] and w not in el['sub']:
            bad.append(f"{a['act_name']}: its words {w!r} are not the comparison's or the sentence under the headline")
        if a['kind_word'] != 'Not by name' and not el[f'a{i}.kind'].endswith(ds[b0]['where_in_the_text']):
            bad.append(f"{a['act_name']}: its section {el[f'a{i}.kind']!r} is not {ds[b0]['where_in_the_text']!r}")
    return bad


def t_reports(D):
    nm = tsv(D['R'] / 'namings.tsv')
    fil = tsv(D['R'] / 'filings.tsv')
    bad = []
    for e in D['E']:
        m = re.match(r'((?:H\.R\.|S\.) \d+) \(\w+\) · (\d+) reports?: (.*)$', e['text'])
        if not (re.fullmatch(r'a\d\.b\d', e['element_id']) and m):
            continue
        b = m.group(1)
        n = sum(b in [x.strip() for x in f['bills_of_the_nine_it_names'].split(';')] for f in fil)
        if str(n) != m.group(2):
            bad.append(f'{b}: {m.group(2)} reports drawn, {n} in record/filings.tsv')
        pairs = {(r['filer_as_filed'], r['quarter']) for r in nm if r['bill'] == b}
        drawn = set()
        for part in m.group(3).split('; '):
            firm, rest = re.match(r'(.*?) (\d{4} .*)$', part).groups()
            filer = {'Anthropic (in-house)': 'ANTHROPIC', 'Aquia Group Inc.': 'AQUIA GROUP INC.', 'Fierce Government Relations': 'FIERCE GOVERNMENT RELATIONS'}[firm]
            for y, qs in re.findall(r'(\d{4}) ((?:Q\d(?:, )?)+)', rest):
                drawn |= {(filer, f'{y} {q}') for q in re.findall(r'Q\d', qs)}
        if drawn != pairs:
            bad.append(f'{b}: filers and quarters drawn {sorted(drawn)} are not those of record/namings.tsv {sorted(pairs)}')
    return bad


def t_house(D):
    H = {r['item']: r['value'] for r in tsv(D['R'] / 'house_status.tsv')}
    st = next(e['text'] for e in D['E'] if e['element_id'] == 'foot.status')
    C = D['C']
    bad = []
    for k, item in (('H.r351.roll', 'roll351.rollcall'), ('H.r351.result', 'roll351.result'), ('H.r351.yeas', 'roll351.yeas'),
                    ('H.r351.nays', 'roll351.nays'), ('H.r351.question', 'roll351.question')):
        if C[k]['value'] != H[item] or C[k]['printed'] not in st:
            bad.append(f'{k}: cell {C[k]["value"]!r}, page {H[item]!r}, drawn in the foot: {C[k]["printed"] in st}')
    if f"{H['roll351.yeas']} to {H['roll351.nays']}" not in st or 'H.R. 11244' not in st or f"read {C['H.read_washington']['printed']}" not in st:
        bad.append('the status line lacks the tally, the bill or the day of the reading')
    so = next(e['text'] for e in D['E'] if e['element_id'] == 'foot.sources')
    if MR.washington(H['roll351.read_utc']) != C['H.read_washington']['value'] or f"read {C['H.read_washington']['printed']}" not in so:
        bad.append('the day of the reading in the sources line is not the day in Washington of the saved time')
    return bad


def t_read_from(D):
    bad = []
    for p in sorted(D['R'].glob('*.tsv')):
        rs = tsv(p)
        cols = [c for c in rs[0] if re.search(r'read_from|source|sha256', c)] if rs else []
        if not cols or any(not r[cols[0]].strip() for r in rs):
            bad.append(f'{p.name}: no read-from column, or an empty read-from cell')
    return bad


def t_words(D, extra_files=None):
    bad = []
    for e in D['E']:
        if e['drawn'] == 'yes':
            if BAN.search(e['text']):
                bad.append(f"{e['element_id']}: a refused word {BAN.search(e['text']).group(0)!r}")
            if MONEY.search(e['text']):
                bad.append(f"{e['element_id']}: a gift, sum or place")
    held = sorted((r['quotation'] for r in tsv(FOLDER / 'quotes.tsv')), key=len, reverse=True) if (FOLDER / 'quotes.tsv').exists() else []
    files = [p for p in FOLDER.rglob('*') if p.is_file() and p.suffix in ('.md', '.tsv', '.txt', '.py', '.html') and p.name != 'quotes.tsv'
             and not p.name.startswith('figure.') and 'browser_home' not in p.parts]
    texts = {str(p.relative_to(FOLDER)): p.read_text(errors='replace') for p in files}
    texts.update(extra_files or {})
    for name, s in texts.items():
        for q in held:
            if len(q) > 20:
                s = s.replace(q, ' ')
        m = PRON.search(s)
        if m:
            bad.append(f'{name}: a pronoun for a person: {s[max(0, m.start() - 30):m.end() + 10]!r}')
    return bad


TESTS = [('record', t_record), ('strings', t_strings), ('counts', t_counts), ('red', t_red), ('dec8', t_dec8), ('reports', t_reports),
         ('house', t_house), ('read_from', t_read_from), ('words', t_words)]


def plants():
    def el(D, k, f):
        D['E'] = [dict(e, text=f(e['text'])) if e['element_id'] == k else e for e in D['E']]
        return D
    return [('record', lambda D: dict(D, plant_record=True), t_record),
            ('strings', lambda D: el(D, 'a1.kind', lambda s: s.replace('10306', '10307')), t_strings),
            ('counts', lambda D: el(D, 'h1', lambda s: s.replace('4 of the 5', '3 of the 5', 1)), t_counts),
            ('red', None, lambda D: t_red(D, (FOLDER / 'figure.html').read_text().replace('<div class="row" data-row="5" data-red="no">',
                                                                                           '<div class="row red" data-row="5" data-red="yes">'))),
            ('dec8', lambda D: el(D, 'a3.words', lambda s: 'wholly'), t_dec8),
            ('reports', lambda D: el(D, 'a1.b2', lambda s: s.replace('2026 Q3', '2026 Q4', 1)), t_reports),
            ('house', lambda D: el(D, 'foot.status', lambda s: s.replace('197 to 224', '197 to 223')), t_house),
            ('read_from', None, _plant_read_from),
            ('words', lambda D: el(D, 'a3.words', lambda s: s + ', secured'), lambda D: t_words(D) + t_words(load(), {'planted.md': 'Its sponsor said ' + 'hi' + 's bill'}))]


def _plant_read_from(D):
    """a copy of record/ in a temporary folder (Python removes it) with one read-from cell of acts.tsv emptied"""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for p in (FOLDER / 'record').glob('*.tsv'):
            (d / p.name).write_text(p.read_text())
        p = d / 'acts.tsv'
        lines = p.read_text().split('\n')
        i = lines[0].split('\t').index('read_from')
        v = lines[1].split('\t')
        v[i] = ' '
        lines[1] = '\t'.join(v)
        p.write_text('\n'.join(lines))
        return t_read_from(dict(D, R=d))


def main():
    if '--plant' in sys.argv:
        k = 0
        P = plants()
        for name, mk, test in P:
            D = load()
            if mk:
                D = mk(D)
            hit = test(D)
            if name == 'words':      # both halves must be refused: a refused word drawn, and a pronoun in a file
                hit = hit if any('refused word' in h for h in hit) and any('pronoun' in h for h in hit) else []
            k += bool(hit)
            print(f'check --plant: {name}: {"refused" if hit else "NOT REFUSED"}')
        print(f'check --plant: {k} of {len(P)} planted faults refused')
        sys.exit(0 if k == len(P) else 1)
    D = load()
    allbad = 0
    for name, f in TESTS:
        bad = f(D)
        allbad += len(bad)
        print(f'check {name}: {"PASS" if not bad else "FAIL"}' + ''.join(f'\n  {b}' for b in bad[:8]))
    print(f'check: {"PASS" if not allbad else "FAIL"} ({len(TESTS)} tests, {allbad} faults)')
    sys.exit(0 if not allbad else 1)


if __name__ == '__main__':
    main()
