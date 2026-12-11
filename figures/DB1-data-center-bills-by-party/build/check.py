"""The entry's own check. Counts every figure of record.tsv a second time from the input tables in record/ by code of its own (it
imports nothing from make_record.py), and tests the rules of the entry; then plants faults, each of which its own test must refuse.
Tests: inputs (each input table's sha256 against record/input_tables.tsv and sources.tsv); recount (every count of record.tsv, the
bills of each class, and record/counted_rows.tsv); withdrawn (a withdrawn cosponsor is not counted); numbers (every count drawn equals
its record row); base (every party's count drawn with its party's members in Congress); words (no word of motive or of the refused
kinds in what is drawn, claims.tsv or LIMITS.md); pronouns (no pronoun for a person in the entry's own sentences); emphasis (the red
count rests on a record row that is the largest party count of its class); manifest (each manifest lists every file but the two
manifests, neither lists the other); readfrom (every row of record.tsv and record/counted_rows.tsv names the files it was read from
by sha256); figure (figure.html prints every drawn row of elements.tsv and nothing else); limits (LIMITS.md opens with what cuts
against: the share of each party on no such bill); claims (each sentence of claims.tsv rests on rows that hold its numbers).
Also: basesize (the base in the same type as its count), sum (no number that adds two classes' members, which overlap), party (each row
has all three parties), rows (the card draws its three rows), dates (every date drawn is a record value), exact (each p-value counted
again in floating point, with a control), post (the one post the record holds, against the chip-bills table, and against the public
posts table when it is given with --posts).
And for the bill of Dec. 9, 2026 (S. 5889) and the status files read again: release (the row of record/bill_by_release.tsv against the
members table, the held text, the held status file and sources.tsv; with --own <folder of saved pages> the saved release is found by its
sha256 and size, both passages are found in it, and a search for a bill number and for a cosponsor, each with a control, finds none),
text (the held text read with pdftotext: the deciding words and the words of the exception found, the paragraphs of the exception
counted), smallline (the line on the Republican on a bill that imposes a pause is drawn, with the member and the day), billday (the day
of S. 5889 drawn is the day of its status file and of the release), readday (the day of reading drawn in the foot is the day the status
files were read), reread (each held status file against its row of reread/status_files_read_again.tsv and against the bills table of
HK1: its sha256, cosponsors added, gone and withdrawn), search (the search for bills introduced from Dec. 1, 2026, its control found;
with --bulk <folder of govinfo's eight zips of status files> the search is made again in full).
Usage: python3 -I -B build/check.py [--posts <the public posts table>] [--own <folder>] [--bulk <folder>]
(reads this folder; writes nothing; last line PASS or FAIL; needs pdftotext of Poppler for the test text)"""
import argparse
import hashlib
import html
import math
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

F = Path(__file__).resolve().parent.parent
CLS = {'pause': 'IMPOSES A PAUSE', 'bars': 'NO PAUSE: BARS OR CONDITIONS BUILDING IN ONE RESPECT',
       'protects': "PROTECTS A STATE'S OR A LOCALITY'S POWER", 'opposes': 'OPPOSES A PAUSE', 'nothing': 'SAYS NOTHING ON A PAUSE'}
PARTY_NAMES = {'D': 'Democrats', 'I': 'Independents', 'R': 'Republicans'}
MONTHS = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()
WORDS = [r'\bsilen(t|ce)\b', r'\bquiet(ly)?\b', r'\bduck(s|ing)?\b', r'\brefus(e|es|ed|ing)\b', r'\bavoid(s|ed|ing)?\b',
         r'\bwants? to stop\b', r'\banti-AI\b', r'\bnever\b', r'\bbecause\b', r'\bin order to\b', r'\bdodg(e|es|ed|ing)\b',
         r'\bhypocri', r'\bmost\b', r'\bnearly all\b', r'\btrying to\b', r'\bwants? to shut down\b', r'\bsome Republicans\b']
PRON = re.compile(r'\b(he|she|him|her|his|hers|himself|herself)\b', re.I)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def rows_of(text):
    ls = [x for x in text.split('\n') if x != '']
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


POSTS_TESTED = ['']
OWN_TESTED = ['']
BULK_TESTED = ['']
WORDS_OF = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}
PAT = re.compile(r'data[\s-]?cent(?:er|re)s?|datacent(?:er|re)|moratori', re.I)


def status_members(xml_bytes):
    """this script's own reading of a status file: (bill number, day introduced, [(member id, role, date, withdrawn date)])"""
    b = ET.fromstring(xml_bytes).find('bill')
    who = [(x.findtext('bioguideId'), 'sponsor', '', '') for x in b.findall('sponsors/item')]
    who += [(x.findtext('bioguideId'), 'cosponsor', x.findtext('sponsorshipDate') or '', x.findtext('sponsorshipWithdrawnDate') or '')
            for x in b.findall('cosponsors/item')]
    kind = {'HR': 'H.R.', 'S': 'S.', 'HRES': 'H.Res.', 'SRES': 'S.Res.', 'HJRES': 'H.J.Res.', 'SJRES': 'S.J.Res.', 'HCONRES': 'H.Con.Res.',
            'SCONRES': 'S.Con.Res.'}[b.findtext('type')]
    return f"{kind} {b.findtext('number')}", b.findtext('introducedDate'), who


def pdf_words(path):
    """the words of a bill text in PDF by pdftotext: line numbers and page heads out, a word broken at a line end joined, white space as
    one space, the double quotation marks of the print as plain ones"""
    exe = shutil.which('pdftotext')
    if not exe:
        return None, []
    out = subprocess.run([exe, '-layout', str(path), '-'], capture_output=True, text=True).stdout
    lines = []
    for ln in out.split('\n'):
        if re.search(r'S\.L\.C\.\s*$', ln) or re.fullmatch(r'\s*[0-9]+\s*', ln) or not ln.strip():
            continue
        lines.append(re.sub(r'^\s*[0-9]{1,2}\s+', '', ln).strip())
    t = ''
    for ln in lines:
        t = t[:-1] + ln if re.search(r'[a-z]-$', t) else (t + ' ' + ln if t else ln)
    t = t.replace('\u2018\u2018', '"').replace('\u2019\u2019', '"')
    return ' '.join(t.split()), lines


class T:
    def __init__(self):
        self.out, self.n = [], {}

    def test(self, name, items, faults):
        self.n[name] = (items, faults)
        return faults


def recount(bills_text, members_text, count_withdrawn=False, extra=()):
    """counts by this script's own reading of the two tables and of the rows of the bill of Dec. 9 (extra: lines of the form of the
    bills table, each with the place it was read at): {key: value as text}"""
    members = {}
    for ln in members_text.split('\n')[1:]:
        if ln.strip():
            c = ln.split('\t')
            members[c[0]] = (c[3], c[4])
    head = bills_text.split('\n')[0].split('\t')
    ix = {h: i for i, h in enumerate(head)}
    V = {'base.all': str(len(members))}
    for p in 'DIR':
        V[f'base.{p}'] = str(sum(1 for v in members.values() if v[0] == p))
        for ch in ('House', 'Senate'):
            V[f'base.{p}.{ch}'] = str(sum(1 for v in members.values() if v == (p, ch)))
    lines = [ln.split('\t') for ln in bills_text.split('\n')[1:] if ln.strip()]
    V['bills.withdrawn_rows'] = str(sum(1 for c in lines if c[ix['withdrawn']] != 'no'))
    V['bills.rows'] = str(len(lines))
    at = [f'record/hk1/bills_by_member.tsv line {n}' for n in range(2, len(lines) + 2)] + [a for _, a in extra]
    lines = lines + [c for c, _ in extra]
    out_rows = [c for c in lines if c[ix['member_id']] not in members]
    V['notserving.rows'] = str(len(out_rows))
    for k, cls in CLS.items():
        V[f'notserving.{k}'] = str(sum(1 for c in out_rows if c[ix['what_the_bill_does_about_a_pause']] == cls))
    mem, billsets, counted = {}, {}, []
    for k, cls in CLS.items():
        ms, bs = set(), {}
        for n, c in zip(at, lines):
            if c[ix['what_the_bill_does_about_a_pause']] != cls or c[ix['member_id']] not in members:
                continue
            if c[ix['withdrawn']] != 'no' and not count_withdrawn:
                continue
            ms.add(c[ix['member_id']])
            bs.setdefault(c[ix['bill']], (c[ix['introduced']], c[ix['title']], set(), set(), c[ix['status_file_sha256']]))
            bs[c[ix['bill']]][2].add(c[ix['member_id']])
            if c[ix['cosponsor_date']]:
                bs[c[ix['bill']]][3].add(c[ix['cosponsor_date']])
            if k != 'nothing':
                counted.append((k, c[ix['bill']], c[ix['member_id']], n))
        mem[k], billsets[k] = ms, bs
        V[f'{k}.members'], V[f'{k}.bills'] = str(len(ms)), str(len(bs))
        for p in 'DIR':
            n = sum(1 for m in ms if members[m][0] == p)
            base = int(V[f'base.{p}'])
            V[f'{k}.{p}'] = str(n)
            q = round(n * 1000 / base + 1e-9)
            V[f'{k}.{p}.pct'] = f'{q // 10}.{q % 10}'
            V[f'{k}.{p}.on_none'] = str(base - n)
            for ch in ('House', 'Senate'):
                V[f'{k}.{p}.{ch}'] = str(sum(1 for m in ms if members[m] == (p, ch)))
        for j, (b, (intro, title, who, dates, stat)) in enumerate(sorted(bs.items(), key=lambda kv: (kv[1][0], kv[0])), 1):
            if k == 'nothing':
                break
            V[f'{k}.bill{j}.number'], V[f'{k}.bill{j}.title'] = b, title
            V[f'{k}.bill{j}.introduced'], V[f'{k}.bill{j}.members'] = intro, str(len(who))
            V[f'{k}.bill{j}.status_file'], V[f'{k}.bill{j}.newest_cosponsor'] = stat, (max(dates) if dates else '-')
    either = mem['pause'] | mem['bars']
    V['either.members'], V['either.both'] = str(len(either)), str(len(mem['pause'] & mem['bars']))
    for p in 'DIR':
        V[f'either.{p}'] = str(sum(1 for m in either if members[m][0] == p))
    V['either.D.on_none'] = str(int(V['base.D']) - int(V['either.D']))
    q = round(int(V['either.D']) * 1000 / int(V['base.D']) + 1e-9)
    V['either.D.pct'] = f'{q // 10}.{q % 10}'
    return V, counted


def day(iso):
    y, m, d = iso.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


def strip_quotes(s):
    return re.sub(r'"[^"\n]{0,400}"', ' ', s)


def run(D, plant='', posts=None, own_dir=None, bulk=None):
    """every test on the folder D (with the in-memory plant named, if any): {test: (items, [faults])}"""
    t = T()
    txt = {}

    def read(rel):
        if rel not in txt:
            txt[rel] = (D / rel).read_text(encoding='utf-8')
        return txt[rel]
    rec = rows_of(read('record.tsv'))
    if plant == 'recount':
        rec = [dict(r, value='20') if r['id'] == 'pause.D' else r for r in rec]
    if plant == 'readfrom_record':
        rec = [dict(r, read_from_sha256='') if r['id'] == 'bars.D' else r for r in rec]
    R = {r['id']: r['value'] for r in rec}
    E = rows_of(read('elements.tsv'))
    if plant == 'numbers':
        E = [dict(e, text='22') if e['element_id'] == 'pause.D.n' else e for e in E]
    if plant == 'nobase':
        E = [dict(e, text=e['text'].split(' of ')[0]) if e['element_id'] == 'pause.R.n' else e for e in E]
    if plant == 'base_number':
        E = [dict(e, text=e['text'].replace('271', '217')) if e['element_id'] == 'pause.R.n' else e for e in E]
    if plant == 'party_left_out':
        E = [e for e in E if e['element_id'] != 'bars.I.n']
    if plant == 'third_row':
        last = 'protects' if R['card.rows'] == '3' else 'bars'
        E = [e for e in E if not e['element_id'].startswith((last + '.', 'bills.' + last + '.'))]
    if plant == 'date':
        E = [dict(e, text=e['text'].replace('Nov. 26, 2026', 'Nov. 27, 2026')) if e['element_id'] == 'foot.read' else e for e in E]
    if plant == 'smallline':
        E = [e for e in E if e['element_id'] != 'pause.small']
    if plant == 'billday':
        E = [dict(e, text=e['text'].replace('Dec. 9, 2026', 'Dec. 8, 2026')) if e['element_id'] == 'bills.pause.3' else e for e in E]
    if plant == 'readday':
        E = [dict(e, text=e['text'].replace(day(R['card.read']), 'Dec. 10, 2026')) if e['element_id'] == 'foot.read' else e for e in E]
    if plant == 'most':
        E = [dict(e, text=e['text'].replace('Who is on', 'Mo' + 'st of Congress is on')) if e['element_id'] == 'title' else e for e in E]
    if plant == 'emphasis':
        E = [dict(e, emphasis='-') if e['element_id'] == 'pause.D.n' else
             (dict(e, emphasis='pause.R') if e['element_id'] == 'pause.R.n' else e) for e in E]
    if plant == 'words':
        E = [dict(e, text=e['text'] + ' ' + 'qui' + 'etly') if e['element_id'] == 'foot.rule' else e for e in E]
    claims = rows_of(read('claims.tsv'))
    if plant == 'sum':
        claims = claims + [dict(claims[0], claim_id='claim.sum', sentence=f'{int(R["pause.members"]) + int(R["bars.members"])} members are on these bills.',
                                rests_on='pause.members; bars.members', values_of_the_rows='')]
    if plant == 'claims':
        claims = [dict(c, rests_on='bars.D') if i == 0 else c for i, c in enumerate(claims)]
    limits = read('LIMITS.md')
    if plant == 'limits':
        limits = re.sub(r'\n1\. .*?\n2\. ', '\n2. ', limits, count=1, flags=re.S)
    if plant == 'pronouns':
        limits = limits + '\nThe member spoke and ' + 'h' + 'is bill counts.\n'

    # inputs
    it = rows_of(read('record/input_tables.tsv'))
    src = read('sources.tsv')
    f = []
    for r in it:
        h = sha((D / r['file']).read_bytes())
        if plant == 'inputs' and r['file'].endswith('members.tsv'):
            h = h[::-1]
        if h != r['sha256']:
            f.append(f'{r["file"]}: sha256 differs from record/input_tables.tsv')
        if r['sha256'] not in src:
            f.append(f'{r["file"]}: sha256 not in sources.tsv')
    t.test('inputs', len(it), f)
    files = {Path(r['file']).name: r['file'] for r in it}
    bills_text, members_text = read(files['bills_by_member.tsv']), read(files['members.tsv'])

    # the bill of Dec. 9, by this script's own reading of its status file and of release_and_text.tsv
    rel = rows_of(read('record/release/release_and_text.tsv'))[0]
    st_bytes = (D / rel['status_file_held_here']).read_bytes()
    number, intro, who = status_members(st_bytes)
    head = bills_text.split('\n')[0].split('\t')
    extra = []
    for i, (mid, role, date, wd) in enumerate(who, 2):
        cell = {'bill': number, 'introduced': intro, 'title': rel['bill_name_as_the_release_prints_it'], 'member_id': mid, 'role': role,
                'cosponsor_date': date, 'withdrawn': 'yes' if wd else 'no', 'status_file_sha256': sha(st_bytes),
                'what_the_bill_does_about_a_pause': rel['what_the_bill_does_about_a_pause']}
        extra.append(([cell.get(h, '') for h in head], f'record/bill_by_release.tsv line {i}'))
    if plant == 'release_row':
        extra = []

    # recount
    V, counted = recount(bills_text, members_text, extra=extra)
    f = [f'{k}: record {R.get(k)!r}, recounted {v!r}' for k, v in V.items() if R.get(k) != v]
    cr = rows_of(read('record/counted_rows.tsv'))
    mine = sorted((c['class'], c['bill'], c['member_id'], c['read_at']) for c in cr)
    if mine != sorted(counted):
        f.append('record/counted_rows.tsv differs from the recount')
    for c in cr:
        if c['party'] != dict((ln.split('\t')[0], ln.split('\t')[3]) for ln in members_text.split('\n')[1:] if ln)[c['member_id']]:
            f.append(f'counted_rows: party of {c["member_id"]}')
            break
    t.test('recount', len(V) + len(cr), f)

    # withdrawn: one withdrawn cosponsor added on a pause bill must not move the count
    lines = bills_text.split('\n')
    pause_row = next(ln for ln in lines if '\tIMPOSES A PAUSE\t' in ln).split('\t')
    on = {ln.split('\t')[5] for ln in lines[1:] if '\tIMPOSES A PAUSE\t' in ln}
    other = next(ln.split('\t')[0] for ln in members_text.split('\n')[1:] if ln and ln.split('\t')[0] not in on)
    head = lines[0].split('\t')
    w = list(pause_row)
    w[head.index('member_id')], w[head.index('role')], w[head.index('withdrawn')] = other, 'cosponsor', 'yes'
    added = '\n'.join(lines[:2] + ['\t'.join(w)] + lines[2:])
    V2, _ = recount(added, members_text, count_withdrawn=(plant == 'withdrawn'), extra=extra)
    f = [] if V2['pause.members'] == R['pause.members'] else [f'a withdrawn cosponsor counted: {V2["pause.members"]} for {R["pause.members"]}']
    t.test('withdrawn', 1, f)

    # numbers: every count drawn equals its record row; the heads' counts too
    S = {e['element_id']: e for e in E}
    f = []
    for k, e in S.items():
        m = re.fullmatch(r'(\w+)\.([DIR])\.n', k)
        if m and e['text'].split(' of ')[0] != R[f'{m.group(1)}.{m.group(2)}']:
            f.append(f'{k}: draws {e["text"]}, record {R[m.group(1) + "." + m.group(2)]}')
        m = re.fullmatch(r'(\w+)\.([DR])\.pct', k)
        if m and e['text'] != R[f'{m.group(1)}.{m.group(2)}.pct'] + '%':
            f.append(f'{k}: the share drawn differs from its record row')
        if k == 'pause.neither' and e['text'] != (f'{R["pause.D.on_none"]} of the {R["base.D"]} Democrats are on none of the '
                                                  f'{WORDS_OF[int(R["pause.bills"])]}.'):
            f.append(f'{k}: differs from its record rows')
        nb = R['pause.bills']
        if k == 'pause.small' and (R['pause.R'] != '1' or e['text'] != (
                f'The Republican is {R["release.member"]}, by a bill introduced {day(R["pause.bill" + nb + ".introduced"])}: a pause of '
                f'{WORDS_OF[int(R["release.pause_years"])]} year unless {WORDS_OF[int(R["release.conditions"])]} conditions are met.')):
            f.append(f'{k}: differs from its record rows')
        m = re.fullmatch(r'(\w+)\.head', k)
        if m and e['text'].split(': ')[-1] != f'{R[m.group(1) + ".members"]} members, {R[m.group(1) + ".bills"]} bills':
            f.append(f'{k}: the head\'s counts')
        m = re.fullmatch(r'bills\.(\w+)\.([0-9]+)', k)
        if m:
            b = f'{m.group(1)}.bill{m.group(2)}'
            if e['text'] != f'{R[b + ".number"]}, {day(R[b + ".introduced"])}: {R[b + ".title"]}':
                f.append(f'{k}: the bill line differs from its record rows')
    t.test('numbers', len(S), f)

    # base: each party's count with the party's members in Congress
    f = []
    ns = [k for k in S if re.fullmatch(r'\w+\.[DIR]\.n', k)]
    for k in ns:
        c, p = k.split('.')[:2]
        b = S[k]
        if ' of ' not in b['text']:
            f.append(f'{k}: no base drawn with the count')
        elif b['text'] != f'{R[c + "." + p]} of {R["base." + p]}':
            f.append(f'{k}: the count and its base read "{b["text"]}"')
    t.test('base', len(ns), f)

    # words
    f = []
    texts = [('elements.tsv', e['element_id'], e['text']) for e in E] + [('claims.tsv', c['claim_id'], c['sentence']) for c in claims] \
        + [('LIMITS.md', str(i), s) for i, s in enumerate(strip_quotes(limits).split('\n'), 1)]
    for where, i, s in texts:
        for wd in WORDS:
            if re.search(wd, s, re.I):
                f.append(f'{where} {i}: a refused word of kind {WORDS.index(wd)}')
    t.test('words', len(texts), f)

    # pronouns
    f = []
    own = [('elements.tsv', '\n'.join(e['text'] for e in E)), ('claims.tsv', '\n'.join(c['sentence'] for c in claims)),
           ('LIMITS.md', limits), ('REPRODUCE.md', read('REPRODUCE.md')), ('CHECKS.md', read('CHECKS.md'))]
    for where, s in own:
        if PRON.search(strip_quotes(s)):
            f.append(f'{where}: a pronoun for a person')
    t.test('pronouns', len(own), f)

    # emphasis
    f = []
    em = [e for e in E if e['emphasis'] != '-']
    if len(em) != 1:
        f.append(f'{len(em)} emphasized elements, not one')
    for e in em:
        cls = e['emphasis'].split('.')[0]
        if e['emphasis'] not in R or int(R[e['emphasis']]) != max(int(R[f'{cls}.{p}']) for p in 'DIR') \
                or e['text'].split(' of ')[0] != R[e['emphasis']]:
            f.append(f'{e["element_id"]}: emphasis on {e["emphasis"]}, not the largest party count of its class')
    html_text = read('figure.html')
    reds = re.findall(r'class="t [^"]* red" data-el="([^"]+)"', html_text)
    if sorted(reds) != sorted(e['element_id'] for e in em):
        f.append(f'figure.html red on {reds}')
    t.test('emphasis', len(E), f)

    # manifest
    f = []
    allf = sorted(str(p.relative_to(D)) for p in D.rglob('*') if p.is_file())
    want = [x for x in allf if x not in ('MANIFEST.tsv', 'MANIFEST.sha256')]
    m1 = [ln.split('\t') for ln in read('MANIFEST.tsv').split('\n')[1:] if ln]
    m2 = [ln.split('  ', 1)[::-1] for ln in read('MANIFEST.sha256').split('\n') if ln]
    if plant == 'manifest':
        m1 = m1 + [['MANIFEST.sha256', sha((D / 'MANIFEST.sha256').read_bytes())]]
    for name, m in (('MANIFEST.tsv', m1), ('MANIFEST.sha256', m2)):
        if sorted(x[0] for x in m) != want:
            f.append(f'{name} does not list exactly every file but the two manifests')
        for x in m:
            if (D / x[0]).is_file() and sha((D / x[0]).read_bytes()) != x[1]:
                f.append(f'{name}: {x[0]} sha256 differs')
    if any('__pycache__' in x or x.endswith('.pyc') for x in allf):
        f.append('a cache folder or .pyc')
    t.test('manifest', len(want), f)

    # readfrom
    f = []
    held = {sha((D / x).read_bytes()) for x in allf if x.startswith('record/')}
    held |= {r['sha256'] for r in rows_of(src) if re.fullmatch(r'[0-9a-f]{64}', r['sha256']) and r['held_here'].startswith('not copied')}
    if plant == 'readfrom_counted':
        cr = [dict(c, read_from_sha256='') if i == 3 else c for i, c in enumerate(cr)]
    pr = rows_of(read('record/post_not_counted.tsv'))
    more = [(n, rows_of(read(n))) for n in ('record/bill_by_release.tsv', 'record/release/release_and_text.tsv',
                                             'record/reread/status_files_read_again.tsv', 'record/reread/search.tsv',
                                             'record/reread/bills_introduced_from_dec_1.tsv')]
    for where, rows in [('record.tsv', rec), ('record/counted_rows.tsv', cr), ('record/post_not_counted.tsv', pr)] + more:
        for r in rows:
            toks = [x for x in r.get('read_from_sha256', '').split(' | ') if x]
            if not toks or any(x not in held for x in toks):
                f.append(f'{where} {r.get("id") or r.get("member_id")}: read_from_sha256 does not name files held in record/')
    t.test('readfrom', len(rec) + len(cr) + len(pr) + sum(len(r) for _, r in more), f)

    # figure
    f = []
    drawn = {}
    for k, body in re.findall(r'data-el="([^"]+)"[^>]*>(.*?)</div>', html_text):
        drawn[k] = html.unescape(re.sub(r'<[^>]+>', '', body))
    if plant == 'figure':
        drawn['kicker'] = drawn['kicker'] + ' X'
    for e in E:
        if plant in ('numbers', 'nobase', 'base_number', 'words', 'party_left_out', 'third_row', 'date', 'most', 'sum', 'smallline',
                     'billday', 'readday'):
            continue
        if drawn.get(e['element_id']) != e['text']:
            f.append(f'{e["element_id"]}: figure.html does not print its row')
    for k in drawn:
        if k not in S and plant not in ('party_left_out', 'third_row', 'smallline'):
            f.append(f'{k}: drawn, not in elements.tsv')
    t.test('figure', len(E), f)

    # limits: opens with what cuts against, the share of each party on no such bill
    f = []
    first = limits.split('\n1. ', 1)[1].split('\n2. ', 1)[0] if '\n1. ' in limits else ''
    for k in ('pause.D.on_none', 'base.D', 'pause.D.pct', 'either.D.on_none', 'pause.R.pct'):
        if R[k] not in first:
            f.append(f'LIMITS.md point 1 lacks {k} ({R[k]})')
    if f'{R["pause.R"]} of the {R["base.R"]} Republicans, {R["pause.R.pct"]}%' not in first:
        f.append('LIMITS.md point 1 lacks the Republican share')
    second = limits.split('\n2. ', 1)[1].split('\n3. ', 1)[0] if '\n2. ' in limits else ''
    third = limits.split('\n3. ', 1)[1].split('\n4. ', 1)[0] if '\n3. ' in limits else ''
    if not any(R['pause.bill' + R['pause.bills'] + '.number'] in x and 'release' in x for x in (second, third)):
        f.append('LIMITS.md: no point of its own, second or third, on the bill of Dec. 9')
    t.test('limits', 7, f)

    # basesize: the base is drawn in the same type as its count (one string, no other size inside it)
    f = []
    css = html_text.split('<style>', 1)[1].split('</style>', 1)[0] if '<style>' in html_text else ''
    if plant == 'base_small':
        css = css + '.bs{font-size:55%}'
    css_wo_fonts = re.sub(r'@font-face\{[^}]*\}', '', css)
    for rule in re.findall(r'([^{}]*)\{([^}]*)\}', css_wo_fonts):
        if re.search(r'\.(bs|cnt)\b', rule[0]) and 'font-size' in rule[1]:
            f.append(f'a style sets the size of a count or its base apart: {rule[0].strip()}')
    for k, body in re.findall(r'data-el="([^"]+\.n)"[^>]*>(.*?)</div>', html_text):
        if re.search(r'<span[^>]*style=', body):
            f.append(f'{k}: a part of the string carries its own style')
    t.test('basesize', len(ns), f)

    # sum: no number drawn or claimed that adds two classes' members (they overlap)
    f = []
    sums = {int(R[a + '.members']) + int(R[b + '.members']) for a in ('pause', 'bars', 'protects') for b in ('pause', 'bars', 'protects') if a < b}
    vals = set(R.values())
    for where, i, s_ in [('elements.tsv', e['element_id'], e['text']) for e in E] + [('claims.tsv', c['claim_id'], c['sentence']) for c in claims]:
        for n in re.findall(r'(?<![\w.,])[0-9]+(?![\w.,%])', s_):
            if int(n) in sums and n not in vals:
                f.append(f'{where} {i}: {n} adds the members of two classes')
    t.test('sum', len(E) + len(claims), f)

    # party: every row drawn has all three parties; rows: the card draws its rows (three: the third class is on the card)
    f = []
    drawn_classes = [c for c in ('pause', 'bars', 'protects') if f'{c}.head' in S]
    for c in drawn_classes:
        for p in 'DIR':
            if f'{c}.{p}.n' not in S:
                f.append(f'{c}: no count for {PARTY_NAMES[p]}')
    t.test('party', 3 * len(drawn_classes), f)
    f = []
    if len(drawn_classes) != int(R['card.rows']) or drawn_classes != ['pause', 'bars', 'protects'][:int(R['card.rows'])]:
        f.append(f'record.tsv card.rows {R["card.rows"]}, rows drawn {drawn_classes}')
    if R['card.rows'] != '3':
        f.append('the card draws fewer than its three rows')
    t.test('rows', 1, f)

    # dates: every date drawn is a record value (or the day of one)
    f = []
    mon = '|'.join(re.escape(m) for m in MONTHS)
    dvals = set(R.values()) | {day(v) for v in R.values() if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', v)}
    nd = 0
    for e in E:
        for d_ in re.findall(rf'(?:{mon}) [0-9]{{1,2}}, [0-9]{{4}}', e['text']):
            nd += 1
            if d_ not in dvals:
                f.append(f'{e["element_id"]}: the date {d_} is not a record value')
    for k in ('card.serving', 'card.read'):
        if not any((day(R[k]) if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', R[k]) else R[k]) in e['text'] for e in E):
            f.append(f'{k} ({R[k]}) is not drawn')
    t.test('dates', nd, f)

    # exact: each p-value of record.tsv counted again (log-gamma, floating point) and a control
    f = []
    def lfisher(a, n1, c, n2):
        m = a + c
        lw = math.lgamma(n1 + n2 + 1) - math.lgamma(m + 1) - math.lgamma(n1 + n2 - m + 1)
        lp = lambda k: (math.lgamma(n1 + 1) - math.lgamma(k + 1) - math.lgamma(n1 - k + 1) + math.lgamma(n2 + 1)  # noqa: E731
                        - math.lgamma(m - k + 1) - math.lgamma(n2 - m + k + 1) - lw)
        obs = lp(a)
        return sum(math.exp(lp(k)) for k in range(max(0, m - n2), min(m, n1) + 1) if lp(k) <= obs + 1e-7 * abs(obs) + 1e-12)
    ctrl = lfisher(10, 10, 0, 10)
    if abs(ctrl - 2 / math.comb(20, 10)) > 1e-12:
        f.append(f'the control 10 of 10 beside 0 of 10 gives {ctrl}')
    recx = dict(R)
    if plant == 'exact':
        recx['pause.test_p'] = '1.19e-07'
    for c in ('pause', 'bars', 'protects'):
        p_ = lfisher(int(R[c + '.D']), int(R['base.D']), int(R[c + '.R']), int(R['base.R']))
        got = float(recx[c + '.test_p'])
        if abs(got - p_) > 0.0051 * p_:
            f.append(f'{c}.test_p: record {recx[c + ".test_p"]}, counted again {p_:.3g}')
    t.test('exact', 4, f)

    # post: the one post the card names, against the chip-bills table; and against the public posts table when it is given
    f = []
    chip_rows = rows_of(read(files['chip_bills_by_member.tsv']))
    row = next((r for r in chip_rows if r['member'] == pr[0]['member']), None)
    want_cell = f'FOR A PAUSE: 1 post(s) from {pr[0]["date"]}'
    if plant == 'post':
        row = dict(row, in_the_window_for_a_pause_or_a_limit='-')
    if not row or row['in_the_window_for_a_pause_or_a_limit'] != want_cell or row['party'] != pr[0]['party']:
        f.append('record/post_not_counted.tsv differs from the chip-bills table')
    if pr[0]['posts_table_sha256'] not in src:
        f.append('the posts table is not in sources.tsv')
    POSTS_TESTED[0] = 'not tested (the public posts table not given: --posts <its file>)'
    if posts:
        b = Path(posts).read_bytes()
        pid = pr[0]['address'].rsplit('/', 1)[1]
        line = next(('\t'.join(c) for c in __import__('csv').reader(__import__('io').StringIO(b.decode('utf-8'), newline=''), delimiter='\t') if any(pid in x for x in c)), '')  # the table's own quoting: a post's text may run over several lines of the file
        if sha(b) != pr[0]['posts_table_sha256']:
            f.append('the posts table given is not the one named')
        if not line or pr[0]['deciding_words'] not in line or pr[0]['date'] not in line:
            f.append('the post, its words or its day not found in the posts table given')
        POSTS_TESTED[0] = f'tested in the posts table given (post found: {bool(line)})'
    t.test('post', 1, f)

    # claims
    f = []
    for c in claims:
        ids = [x for x in c['rests_on'].split('; ') if x]
        vals = [R.get(i) for i in ids]
        if None in vals:
            f.append(f'{c["claim_id"]}: rests on a row not in record.tsv')
            continue
        sent = strip_quotes(c['sentence'])
        dates = re.findall(rf'(?:{"|".join(re.escape(m) for m in MONTHS)}) [0-9]{{1,2}}(?:, [0-9]{{4}})?', sent)
        for d_ in dates:
            if not any(d_ in v or (re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', v) and (day(v) == d_ or day(v).startswith(d_ + ','))) for v in vals):
                f.append(f'{c["claim_id"]}: the date {d_} is not a value of its rows')
            sent = sent.replace(d_, ' ')
        for n in re.findall(r'(?<![\w.])[0-9][0-9,]*(?:\.[0-9])?(?![\w])', sent):
            n0 = n.replace(',', '')
            if not any(n0 == v or re.search(rf'(?<![0-9.]){re.escape(n0)}(?![0-9])', v) for v in vals):
                f.append(f'{c["claim_id"]}: {n} is not a value of its rows')
        for wd, v in {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'nine': '9'}.items():
            if re.search(rf'\b{wd}\b(?! respect)', sent, re.I) and v not in vals:
                f.append(f'{c["claim_id"]}: "{wd}" is not a value of its rows')
    t.test('claims', len(claims), f)

    # release: the row of record/bill_by_release.tsv against the members table, the held text and status file, and sources.tsv
    f = []
    bbr = rows_of(read('record/bill_by_release.tsv'))
    if plant == 'release_sha':
        bbr = [dict(r, release_sha256=r['release_sha256'][::-1]) for r in bbr]
    mem = {ln.split('\t')[0]: ln.split('\t') for ln in members_text.split('\n')[1:] if ln}
    if [r['member_id'] for r in bbr] != [w[0] for w in who]:
        f.append('bill_by_release.tsv: its members are not those of the status file held')
    src_rows = rows_of(src)
    for r in bbr:
        m = mem.get(r['member_id'])
        if not m or (r['member'], r['party'], r['chamber']) != (m[2], m[3], m[4]):
            f.append(f'bill_by_release.tsv {r["member_id"]}: member, party or chamber not those of the members table')
        if not any(x['sha256'] == r['release_sha256'] and x['bytes'] == r['release_bytes'] and x['public_address'] == r['release_address']
                   for x in src_rows):
            f.append('bill_by_release.tsv: the release (address, sha256, size) is not a row of sources.tsv')
        if r['release_sha256'] != rel['release_sha256']:
            f.append('bill_by_release.tsv: the release sha256 differs from release_and_text.tsv')
        if r['text_sha256'] != sha((D / r['text_held_here']).read_bytes()) or r['status_file_sha256'] != sha(st_bytes):
            f.append('bill_by_release.tsv: the text or the status file held is not the one named')
        if (r['bill'], r['introduced'], r['cosponsors_in_the_status_file']) != (number, intro, str(sum(1 for w in who if w[1] == 'cosponsor'))):
            f.append('bill_by_release.tsv: number, day or cosponsors differ from the status file')
        if r['what_the_bill_does_about_a_pause'] != 'IMPOSES A PAUSE' or r['number_printed_in_the_release'] != 'none printed':
            f.append('bill_by_release.tsv: class or number printed')
    if R.get('pause.bill' + R['pause.bills'] + '.number') != number or R.get('release.day') != intro:
        f.append('record.tsv: the bill of Dec. 9 differs from its status file')
    OWN_TESTED[0] = 'the saved release not tested (no --own folder given)'
    if own_dir:
        page = next((q for q in Path(own_dir).rglob('*') if q.is_file() and q.stat().st_size == int(rel['release_bytes'])
                     and sha(q.read_bytes()) == rel['release_sha256']), None)
        if page is None:
            f.append('the saved release (its sha256 and size) is not in the folder given')
        else:
            body = page.read_text(encoding='utf-8')
            vis = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<script.*?</script>|<style.*?</style>', ' ', body))).split())
            for k in ('release_passage_introduced', 'release_passage_what_the_bill_does'):
                if rel[k] not in vis:
                    f.append(f'the saved release does not hold the passage {k}')
            num = re.compile(r'\b(?:S|H\. ?R|H\. ?Res|S\. ?Res|H\. ?J\. ?Res|S\. ?J\. ?Res)\. ?[0-9]{1,5}\b')
            cos = re.compile(r'(?i)\bco-?sponsor')
            ctl = vis + ' S. 5889 cosponsor'
            if num.search(vis) or cos.search(vis):
                f.append('the saved release prints a bill number or a cosponsor word')
            if not (num.search(ctl) and cos.search(ctl)):
                f.append('the searches for a number and a cosponsor could not hit (control)')
            OWN_TESTED[0] = f'the saved release found ({page.name}), both passages in it, no bill number and no cosponsor word (each search with its control)'
    t.test('release', len(bbr) + 1, f)

    # text: the held text, read with pdftotext
    f = []
    words, _ = pdf_words(D / rel['text_held_here'])
    deciding = rel['text_deciding_words'] if plant != 'text_words' else rel['text_deciding_words'].replace('1-year', '2-year')
    if words is None:
        f.append('pdftotext of Poppler not found: the text was not read')
    else:
        for w_ in (deciding, rel['text_exception_words'], rel['bill_name_as_the_release_prints_it'], rel['text_long_title']):
            if w_ not in words:
                f.append(f'the text does not hold: {w_[:60]}')
        seg = words.split('(b) EXCEPTION', 1)[1].split('(c) REQUIREMENTS', 1)[0] if '(b) EXCEPTION' in words else ''
        paras = re.findall(r'(?:if— |; |; and )\(([0-9])\)', seg)
        if paras != [str(i) for i in range(1, len(paras) + 1)] or str(len(paras)) != rel['text_conditions'] or R['release.conditions'] != str(len(paras)):
            f.append(f'the exception has paragraphs {paras}, the record {rel["text_conditions"]}')
        if f'{R["release.pause_years"]}-year period' not in deciding:
            f.append('the years of the pause differ from the deciding words')
    t.test('text', 4, f)

    # smallline, billday, readday
    f = []
    if 'pause.small' not in S or R['release.member'] not in S['pause.small']['text']:
        f.append('the line on the Republican on a bill that imposes a pause is not drawn')
    t.test('smallline', 1, f)
    f = []
    k3 = 'bills.pause.' + R['pause.bills']
    if k3 not in S or not S[k3]['text'].startswith(f'{number}, {day(intro)}:') or rel['day_the_release_gives'] != intro:
        f.append(f'{k3}: the day drawn is not the day of the status file and the release ({day(intro)})')
    t.test('billday', 1, f)
    f = []
    sr = {r['item']: r['value'] for r in rows_of(read('record/reread/search.tsv'))}
    rr = rows_of(read('record/reread/status_files_read_again.tsv'))
    rd = sr['read_utc'][:10]
    if R['card.read'] != rd or any(r['read_utc'][:10] != rd for r in rr) or R['card.newest_act'] != sr['newest_act']:
        f.append('card.read is not the day the status files were read')
    if 'foot.read' not in S or f'held them on {day(rd)}' not in S['foot.read']['text']:
        f.append('the foot does not print the day of reading')
    t.test('readday', 1, f)

    # reread: each held status file against its row and against the bills table of HK1
    f = []
    hk = {}
    hix = {h: i for i, h in enumerate(head)}
    for ln in bills_text.split('\n')[1:]:
        if ln:
            c = ln.split('\t')
            hk.setdefault(c[hix['bill']], []).append(c)
    added_t = gone_t = wd_t = same_t = 0
    for i, r in enumerate(rr):
        b = (D / r['status_file']).read_bytes()
        if plant == 'reread' and i == 0:
            b = b.replace(b'<cosponsors>', b'<cosponsors>\n      <item>\n        <bioguideId>Z999999</bioguideId>\n        '
                                           b'<sponsorshipDate>2026-12-10</sponsorshipDate>\n      </item>', 1)
        if sha(b) != r['status_file_sha256']:
            f.append(f'{r["bill"]}: the held status file is not the one its row names')
        nb_, _, w = status_members(b)
        if nb_ != r['bill']:
            f.append(f'{r["bill"]}: the file is of {nb_}')
        rows = hk.get(r['bill'], [])
        if not rows:
            if r['same_file_as_hk1'] != '-':
                f.append(f'{r["bill"]}: not in the bills table of HK1')
            continue
        before = {c[hix['member_id']]: c[hix['withdrawn']] for c in rows if c[hix['role']] == 'cosponsor'}
        now = {m: wd for m, role, _, wd in w if role == 'cosponsor'}
        same = 'yes' if sha(b) == rows[0][hix['status_file_sha256']] else 'no'
        add = ', '.join(sorted(m for m in now if m not in before)) or 'none'
        gone = ', '.join(sorted(m for m in before if m not in now)) or 'none'
        wdn = ', '.join(sorted(m for m, wd in now.items() if wd and before.get(m, 'no') == 'no')) or 'none'
        if (same, add, gone, wdn, str(len(now))) != (r['same_file_as_hk1'], r['cosponsors_added_since_hk1'], r['cosponsors_gone_since_hk1'],
                                                     r['withdrawn_since_hk1'], r['cosponsors_in_the_file']):
            f.append(f'{r["bill"]}: read again, {same} {add} {gone} {wdn}; its row says otherwise')
        same_t += same == 'yes'
        added_t += 0 if add == 'none' else len(add.split(', '))
        gone_t += 0 if gone == 'none' else len(gone.split(', '))
        wd_t += 0 if wdn == 'none' else len(wdn.split(', '))
    card_bills = {R[k] for k in R if re.fullmatch(r'(pause|bars|protects)\.bill[0-9]+\.number', k)}
    if card_bills != {r['bill'] for r in rr}:
        f.append('the status files read again are not those of the bills the card names')
    if (str(same_t), str(added_t), str(gone_t), str(wd_t), str(len(rr))) != (R['reread.same'], R['reread.added'], R['reread.gone'],
                                                                             R['reread.withdrawn'], R['reread.files']):
        f.append('record.tsv rows reread.* differ from the files read again')
    t.test('reread', len(rr), f)

    # search: bills introduced from Dec. 1, 2026 whose title or CRS summary names data centers or a moratorium
    f = []
    nbt = rows_of(read('record/reread/bills_introduced_from_dec_1.tsv'))
    if plant == 'search':
        nbt = [r for r in nbt if r['bill'] != 'H.R. 11175']
    if not any(r['bill'] == 'H.R. 11175' for r in nbt):
        f.append('the control H.R. 11175 is not among the bills found')
    for r in nbt:
        if (r['in_the_bills_table_of_hk1'] == 'yes') != (r['bill'] in hk):
            f.append(f'{r["bill"]}: in_the_bills_table_of_hk1 is wrong')
        if r['bill'] == number and r['status_file_sha256'] != sha(st_bytes):
            f.append(f'{number}: the status file found is not the one held')
    if str(len(nbt)) != sr['found'] or sr['found'] != R['search.found'] or R['search.new_bills'] != '; '.join(
            r['bill'] for r in nbt if r['in_the_bills_table_of_hk1'] == 'no') or R['search.files_read'] != sr['files_read']:
        f.append('the search rows of record.tsv differ from the tables of record/reread/')
    BULK_TESTED[0] = 'the search not made again (no --bulk folder given)'
    if bulk:
        n_files, n_new, found, top_act = 0, 0, [], ''
        zips = sorted(Path(bulk).glob('BILLSTATUS-119-*.zip'))
        for z in zips:
            with zipfile.ZipFile(z) as zf:
                for name in zf.namelist():
                    if not name.endswith('.xml'):
                        continue
                    n_files += 1
                    bl = ET.fromstring(zf.read(name)).find('bill')
                    for k_ in ('introducedDate', 'actionDate', 'sponsorshipDate', 'sponsorshipWithdrawnDate'):
                        for e_ in bl.iter(k_):
                            top_act = max(top_act, (e_.text or '')[:10])
                    if (bl.findtext('introducedDate') or '') < '2026-12-01':
                        continue
                    n_new += 1
                    titles = [e_.text or '' for e_ in bl.iter('title')]
                    sm = bl.find('summaries')
                    st = ET.tostring(sm, encoding='unicode', method='text') if sm is not None else ''
                    if any(PAT.search(x_) for x_ in titles) or PAT.search(st):
                        found.append(name)
        if (str(n_files), str(n_new), str(len(found)), top_act) != (sr['files_read'], sr['introduced_from_dec_1'], sr['found'], sr['newest_act']) or \
                sorted(found) != sorted(r['status_file'] for r in nbt):
            f.append(f'made again from {len(zips)} zips: {n_files} files, {n_new} from Dec. 1, {len(found)} found; the tables say otherwise')
        BULK_TESTED[0] = f'the search made again from {len(zips)} zips: {n_files} files, {n_new} introduced from Dec. 1, 2026, {len(found)} found, newest act {top_act}'
        lst = Path(bulk) / 'listing_BILLS_119_2_s.json'
        if lst.is_file():
            names = re.findall(r'"name"\s*:\s*"(BILLS-119s[0-9]+[a-z]+\.[a-z]+)"', lst.read_text(encoding='utf-8'))
            top = 'S. ' + str(max(int(re.match(r'BILLS-119s([0-9]+)', x).group(1)) for x in names)) if names else '-'
            hit = any(x.startswith(f'BILLS-119s{number.split()[1]}') for x in names)
            ctl = any(x.startswith('BILLS-119s' + top.split()[1]) for x in names) if names else False
            if hit != (sr['printed_text_s5889'] == 'listed') or top != sr['printed_text_newest'] or not ctl:
                f.append('the listing of texts: the search for a text of the bill differs from search.tsv, or its control failed')
            BULK_TESTED[0] += f'; the listing of Senate texts searched: a text of {number} {"listed" if hit else "none listed"} (control: {top} found: {ctl})'
    t.test('search', len(nbt), f)
    return t.n


PLANTS = {'recount': 'recount', 'readfrom_record': 'readfrom', 'readfrom_counted': 'readfrom', 'numbers': 'numbers', 'nobase': 'base',
          'base_number': 'base', 'base_small': 'basesize', 'emphasis': 'emphasis', 'words': 'words', 'most': 'words', 'sum': 'sum',
          'party_left_out': 'party', 'third_row': 'rows', 'date': 'dates', 'pronouns': 'pronouns', 'claims': 'claims',
          'limits': 'limits', 'inputs': 'inputs', 'withdrawn': 'withdrawn', 'manifest': 'manifest', 'figure': 'figure', 'exact': 'exact',
          'post': 'post', 'release_row': 'recount', 'release_sha': 'release', 'smallline': 'smallline', 'billday': 'billday',
          'readday': 'readday', 'text_words': 'text', 'reread': 'reread', 'search': 'search'}
KINDS = {'recount': 'a changed count in record.tsv', 'readfrom_record': 'an empty read_from_sha256 cell in record.tsv',
         'readfrom_counted': 'an empty read_from_sha256 cell in record/counted_rows.tsv', 'numbers': 'a changed count drawn',
         'nobase': "a party's count drawn without its party's size", 'base_number': "a changed party size beside a count",
         'base_small': 'a base drawn in smaller type than its count', 'emphasis': 'an emphasis without its record row',
         'words': 'a word of motive in what is drawn', 'most': 'a refused word of degree in the title',
         'sum': 'a sum of the members of two classes in a claim', 'party_left_out': 'a party left out of a row',
         'third_row': 'the last row dropped (on the card, the third)', 'date': 'a date changed in the foot',
         'pronouns': 'a pronoun for a person in LIMITS.md', 'claims': 'a claim on rows that do not hold its numbers',
         'limits': 'LIMITS.md without its first point', 'inputs': "an input table's changed sha256",
         'withdrawn': 'a withdrawn cosponsor counted', 'manifest': 'a manifest that lists the other', 'figure': 'a drawn text unlike elements.tsv',
         'exact': 'a changed p-value in record.tsv', 'post': 'the post row unlike the chip-bills table',
         'release_row': 'the row from the release dropped (the Republican count back to 0)', 'release_sha': "the saved release's sha256 changed",
         'smallline': 'the small line on the bill dropped', 'billday': "the bill's day changed", 'readday': "the foot's day of reading changed",
         'text_words': 'the deciding words of the text changed', 'reread': 'a cosponsor added to a status file read again',
         'search': 'the control of the search left out'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--posts', help='the public posts table named in sources.tsv, to find the one post the record holds in it')
    ap.add_argument('--own', help='a folder holding the saved release of Dec. 9, 2026 (sources.tsv gives its sha256 and size)')
    ap.add_argument('--bulk', help="a folder holding govinfo's eight zips of status files named in sources.tsv, to make the search again")
    a = ap.parse_args()
    base = run(F, posts=a.posts, own_dir=a.own, bulk=a.bulk)
    ok = True
    for k, (n, f) in base.items():
        print(f'{k}: {n} items, {len(f)} faults' + (' | ' + '; '.join(f[:4]) if f else '') + (f' ({POSTS_TESTED[0]})' if k == 'post' else '')
              + (f' ({OWN_TESTED[0]})' if k == 'release' else '') + (f' ({BULK_TESTED[0]})' if k == 'search' else ''))
        ok = ok and not f
    caught = []
    for plant, test in PLANTS.items():
        try:
            res = run(F, plant, posts=a.posts, own_dir=a.own, bulk=None)
        except Exception as e:  # a step that crashes is not a fault caught
            print(f'plant {plant}: crashed ({type(e).__name__}), not counted as caught')
            continue
        if res[test][1]:
            caught.append(plant)
        else:
            print(f'plant {plant} ({KINDS[plant]}): NOT refused by {test}')
    print('planted faults by kind: ' + '; '.join(f'{KINDS[p]}: {"refused" if p in caught else "NOT refused"}' for p in PLANTS))
    print(f'planted faults: {len(caught)} of {len(PLANTS)} refused, each by its own test')
    ok = ok and len(caught) == len(PLANTS)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
