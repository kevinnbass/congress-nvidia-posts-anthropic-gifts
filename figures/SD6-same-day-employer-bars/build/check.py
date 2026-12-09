"""Checks this folder against the repository's tables, against itself and against figures/SD1-same-day-shuffle/ beside it:
1. The real count of every row of record/employers.tsv (both cuts, 21 employers: lines, givers, members, the count of lines that share a
   member and a day with another giver of the same employer, the lines left out, the lines the column gift marks 0) is counted again from the lines build/bars.py reads,
   without any shuffle, by code of this script; and each row's ratio is its count over its shuffles' mean, rounded half up to two places.
2. record/bars.tsv is the every-gift rows of record/employers.tsv, in order of the ratio before rounding, the red ones Anthropic's and
   OpenAI's and no other.
3. The bars of figure.html, read from the page's own drawing: each starts at the axis's 0 (the tick 0), its length over the axis's unit
   (the distance from the tick 0 to the tick 1) equals its ratio in record/bars.tsv to within 0.005, the dashed rule stands at the
   tick 1, and only Anthropic's and OpenAI's bars are red.
4. elements.tsv is record/strings.tsv filled from the record, text for text.
5. The table of LIMITS.md (gifts of $1,000 or more) is the rows of record/employers.tsv with 100 or more such lines, cell for cell.
6. The given table record/second_reports.tsv (one row per conduit row of the classes LIMITS.md names) against the lines: each row
   taken out that is in the repository's lines is a row of record/lines_went.tsv, and each one that is not is neither in
   record/lines_came.tsv nor in the lines counted; each row left in is in the lines counted; the row each pairs with is in the lines
   counted and, for the rows taken out, of the same company, member, giver and amount (a 48-hour notice for the second class). Its
   counts by class and by employer are made here and are the values LIMITS.md may print; each class's list of LIMITS.md (its total and
   its counts by employer) equals the table's. Of the first class, the rows whose two employers as filed are the same when letter case
   is set aside, the same to the letter, and different by more are counted here, and LIMITS.md must print those three counts.
7. Made here from the lines and printable in LIMITS.md: the member-days of two or more givers of OpenAI and of Anthropic; Anthropic's
   rows of record/lines_went.tsv and record/lines_came.tsv; for Anthropic's rows taken out, the kept line of the same member, giver
   and amount dated 0 to 11 days later, and the count with those lines dated by the conduit's day; the largest move of a ratio between
   record/first_mend.tsv (the count on the lines of a first mend, given) and this count.
8. Every number and date written in digits in LIMITS.md and elements.tsv is a value of a record of this folder (or a rounding of one to
   one or two places, as printed), of the same-day figure's record.tsv, of points 6, 7 and 9, or one of the few named in ALLOWED with its reason.
9. record/posted_picture_strings.tsv (the picture posted on Dec. 9, 2026, an earlier card, beside this one; made by build/posted.py): its
   column as_here is this folder's elements.tsv and record/bars.tsv, value for value; its column differs says whether the two columns
   differ; its header's largest change of a ratio is the largest made here from its rows; and the opening section of LIMITS.md begins
   with the sentence OPENING and prints that change and the count of rows that differ, as made here. A sha256 and the post's address are not read as numbers.
Then planted faults, each of which must be rejected. Usage: python3 -I -B build/check.py [--folder <this folder>] [--repo <repository>] [--sd1 <the same-day figure's folder>]
Prints a last line PASS or FAIL; reads only.
"""
import argparse
import collections
import datetime
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bars as B  # noqa: E402

NUM = re.compile(r'\$?[0-9][0-9,]*(?:\.[0-9]+)?%?')
ISO = re.compile(r'20[0-9]{2}-[0-9]{2}-[0-9]{2}')
DATE = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, 20[0-9]{2}')
ALLOWED = {
    '2025': 'a calendar year', '2026': 'a calendar year', '48': 'the name of a 48-hour notice',
    '1': 'the 1 of the folder name SD1-same-day-shuffle, and 1.0, the dashed rule', '1.0': 'the dashed rule: the average shuffle over itself',
    '2': 'about 2: the two red ratios, 1.99 and 1.97, to the nearest whole number',
    '10': 'the window of the second rule of record/second_reports.tsv, in days (a rule, not a count)',
    '11': 'the window in which a kept line of the same member, giver and amount is looked for, in days (point 7; a rule)',
    '42': 'the tests run: 21 employers, on every gift and at $1,000 or more',
    '256': 'in the name sha256', '500': 'the size under which a set carries its two counts on the picture (a rule of the picture)',
    '121000': 'the seed base of every gift (build/bars.py)', '122000': 'the seed base of gifts of $1,000 or more (build/bars.py)',
    '$0': 'the floor of a counted line', '$1,000': 'the floor of the second cut', '2025-01-01': 'the first day counted',
    'Jan. 1, 2025': 'the first day counted, in words (the sub-head)', 'Dec. 9, 2026': 'the day the earlier card was posted (point 9)', '0.05': 'the usual level of a single test (LIMITS.md)',
    '0.0024': '0.05 divided by the 21 tests, to two significant places', '100,000': 'the runs of the longer runs (record/long_runs.tsv)',
    '21': 'the employers (record/cells.tsv n_emp)', '20,000': "the runs of Anthropic's longer run (record/long_runs.tsv)",
}


def tsv_text(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def tsv(p):
    return tsv_text(Path(p).read_text())


def q(x, pl):
    return str(Decimal(str(x)).quantize(Decimal(pl), rounding=ROUND_HALF_UP))


def recount(F, repo):
    """The real counts again, from the same lines, by code of this script (no shuffle)."""
    own = set()
    head = None
    for ln in (repo / 'data' / 'money' / 'frozen_employee_gifts.tsv').read_text(encoding='utf-8').split('\n'):
        f = ln.split('\t')
        if head is None:
            head = f.index('name_on_cards')
            continue
        if len(f) > head:
            own.add(f[head].strip().strip('"').upper())
    rows, _, _ = B.lines_of(repo, 'mended')
    out = {}
    for cut, least in (('all', 0.0), ('big', 1000.0)):
        cells = collections.defaultdict(lambda: collections.defaultdict(set))
        per = collections.defaultdict(list)
        left = collections.Counter()
        notg = collections.Counter()
        for r in rows:
            if r['channel'] != 'employees' or not ISO.fullmatch(r['date']) or r['date'] < '2025-01-01':
                continue
            try:
                usd = float(r['dollars'])
            except ValueError:
                continue
            if usd <= 0 or usd < least:
                continue
            if r['gift'] != '1':
                notg[r['company']] += 1
                continue
            g = r['giver_id'].strip().upper()
            if r['company'] != 'anthropic' and g in own:
                left[r['company']] += 1
                continue
            per[r['company']].append((g, r['member_key'], r['date']))
            cells[r['company']][(r['member_key'], r['date'])].add(g)
        for co, ls in per.items():
            out[(cut, co)] = dict(lines=len(ls), givers=len({a for a, b, c in ls}), members=len({b for a, b, c in ls}),
                                  same_day=sum(1 for a, b, c in ls if len(cells[co][(b, c)]) > 1), left_out_lines=left.get(co, 0),
                                  left_out_not_gift=notg.get(co, 0))
    return out


def given(F, repo, sr_text=None):
    """Points 6 and 7: the given table against the lines, and the values made here. Returns (faults, values)."""
    e, vals = [], set()
    rows, _, _ = B.lines_of(repo, 'mended')
    pub, _, _ = B.lines_of(repo, 'published')
    own = set()
    t = (repo / 'data' / 'money' / 'frozen_employee_gifts.tsv').read_text(encoding='utf-8').split('\n')
    hi = t[0].split('\t').index('name_on_cards')
    own = {x.split('\t')[hi].strip().strip('"').upper() for x in t[1:] if len(x.split('\t')) > hi}

    def counted(r):
        try:
            usd = float(r['dollars'])
        except ValueError:
            return False
        return (r['channel'] == 'employees' and ISO.fullmatch(r['date']) is not None and r['date'] >= '2025-01-01' and usd > 0
                and r['gift'] == '1' and (r['company'] == 'anthropic' or r['giver_id'].strip().upper() not in own))

    def key(r, fl='filing_line'):
        return (r['company'], r[fl] if fl in r else f"{r['filing']}:{r['line']}", r['member_key'], r['giver_id'], r['dollars'], r['date'])
    C = [r for r in rows if counted(r)]
    ck = collections.Counter(key(r) for r in C)
    ckfl = collections.defaultdict(list)
    for r in C:
        ckfl[f"{r['filing']}:{r['line']}"].append(r)
    pk = collections.Counter(key(r) for r in pub)
    W = tsv(F / 'record' / 'lines_went.tsv')
    Cm = tsv(F / 'record' / 'lines_came.tsv')
    wk = collections.Counter(key(r) for r in W)
    cmk = collections.Counter(key(r) for r in Cm)
    sr = tsv_text(sr_text if sr_text is not None else (F / 'record' / 'second_reports.tsv').read_text())
    for r in sr:
        k = key(r)
        if r['class'].startswith('taken out'):
            if r['in_published_lines'] == 'yes' and not (wk[k] and pk[k]):
                e.append(f"second_reports.tsv: {r['filing_line']} is said to be in the repository's lines and taken out, but is not so")
            if r['in_published_lines'] == 'no' and (pk[k] or cmk[k] or ck[k]):
                e.append(f"second_reports.tsv: {r['filing_line']} is said not to be in the repository's lines, yet is there, put in or counted")
            tw = [x for x in ckfl.get(r['paired_filing_line'], []) if x['company'] == r['company'] and x['member_key'] == r['member_key']
                  and x['giver_id'] == r['giver_id'] and float(x['dollars']) == float(r['dollars']) and x['date'] == r['paired_date']]
            if not tw:
                e.append(f"second_reports.tsv: the row {r['filing_line']} pairs with is not a counted line of the same company, member, giver and amount")
            elif 'notice' in r['class'] and not tw[0]['basis'].startswith('48-hour notice'):
                e.append(f"second_reports.tsv: {r['filing_line']} pairs with a line that is no 48-hour notice")
        elif not ck[k] and r['counted'] == 'yes':
            e.append(f"second_reports.tsv: {r['filing_line']} is said to stay in and be counted, but is not counted")
    by = collections.Counter(r['class'] for r in sr)
    vals |= {str(v) for v in by.values()}
    for c in by:
        vals |= {str(v) for v in collections.Counter(r['company'] for r in sr if r['class'] == c).values()}
        vals.add(str(sum(1 for r in sr if r['class'] == c and r['in_published_lines'] == 'yes')))
        vals.add(str(sum(1 for r in sr if r['class'] == c and r['in_published_lines'] == 'no')))
        vals.add(str(sum(1 for r in sr if r['class'] == c and r['employer_as_filed'].lower() == r['paired_employer_as_filed'].lower())))
        vals.add(str(sum(1 for r in sr if r['class'] == c and r['employer_as_filed'] == r['paired_employer_as_filed'])))
        vals.add(str(sum(1 for r in sr if r['class'] == c and r['employer_as_filed'].lower() != r['paired_employer_as_filed'].lower())))
        vals.add(str(sum(1 for r in sr if r['class'] == c and r['counted'] == 'yes' and r['paired_counted'] == 'yes')))
        vals.add(str(sum(1 for r in sr if r['class'] == c and {'anthropic', 'openai'} & {r['company'], r['paired_company']})))
    vals.add(str(sum(v for c, v in by.items() if c.startswith('left in: a committee report row follows'))))
    vals.add(str(sum(v for c, v in by.items() if c.startswith('taken out'))))
    # point 7
    md = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in C:
        md[r['company']][(r['member_key'], r['date'])].add(r['giver_id'].strip().upper())
    for co in ('openai', 'anthropic'):
        days = [v for v in md[co].values() if len(v) > 1]
        vals |= {str(len(days)), str(max(len(v) for v in days)), str(min(len(v) for v in days))}
    for T in (W, Cm):
        vals |= {str(v) for v in collections.Counter(r['company'] for r in T).values()}
    A = [r for r in C if r['company'] == 'anthropic']
    idx = collections.defaultdict(list)
    for i, r in enumerate(A):
        idx[(r['member_key'], r['giver_id'].strip().upper(), float(r['dollars']))].append(i)
    moved, nd = {}, []
    for w in W:
        if w['company'] != 'anthropic' or not counted(w):
            continue
        d0 = datetime.date.fromisoformat(w['date'])
        best = None
        for i in idx[(w['member_key'], w['giver_id'].strip().upper(), float(w['dollars']))]:
            dd = (datetime.date.fromisoformat(A[i]['date']) - d0).days
            if 0 <= dd <= 11 and i not in moved and (best is None or dd < best[1]):
                best = (i, dd)
        if best:
            moved[best[0]] = w['date']
            nd.append(best[1])

    def same(ls):
        cell = collections.defaultdict(set)
        for g, m, d in ls:
            cell[(m, d)].add(g)
        return sum(1 for g, m, d in ls if len(cell[(m, d)]) > 1)
    base = [(r['giver_id'].strip().upper(), r['member_key'], r['date']) for r in A]
    later = [x for x in nd if x > 0]
    vals |= {str(len(nd)), str(len(later)), str(min(later)), str(max(later)), str(same([(g, m, moved.get(i, d)) for i, (g, m, d) in enumerate(base)]))}
    # the move between the first mend's count and this one
    fm = {(r['cut'], r['employer']): r for r in tsv(F / 'record' / 'first_mend.tsv')}
    emp = tsv(F / 'record' / 'employers.tsv')
    for cut, least in (('all', 0), ('big', 100)):
        vals.add(str(max(abs(Decimal(fm[(r['cut'], r['employer'])]['ratio']) - Decimal(r['ratio'])) for r in emp
                         if r['cut'] == cut and int(r['lines']) >= least and r['ratio'] != 'none')))
    return e, vals


def geometry(html, bars):
    e = []
    rects = re.findall(r'<rect data-bar="([a-z_.]+)" data-ratio="([0-9.]+)" x="([0-9.]+)" y="([0-9.]+)" width="([0-9.]+)" height="([0-9.]+)" fill="(#[0-9a-f]+)"', html)
    ticks = {t: float(x) for t, x in re.findall(r'<line data-tick="([0-9])" x1="([0-9.]+)"', html)}
    rule = re.search(r'<line data-rule="1" x1="([0-9.]+)"', html)
    if len(rects) != len(bars) or '0' not in ticks or '1' not in ticks or not rule:
        return [f'figure.html: {len(rects)} bars drawn for {len(bars)} in the record, or the ticks 0 and 1 or the rule not found']
    unit = ticks['1'] - ticks['0']
    R = {b['bar']: b for b in bars}
    for bid, ratio, x, y, w, h, fill in rects:
        if bid not in R:
            e.append(f'figure.html: a bar {bid} that the record does not hold')
            continue
        if abs(float(x) - ticks['0']) > 0.01:
            e.append(f'figure.html: the bar {bid} does not start at 0')
        if abs(float(w) / unit - float(R[bid]['ratio'])) > 0.005:
            e.append(f'figure.html: the bar {bid} is {float(w) / unit:.3f} long, the record\'s ratio is {R[bid]["ratio"]}')
        if (fill == B_RED) != (R[bid]['red'] == 'yes'):
            e.append(f'figure.html: the bar {bid} is {"red" if fill == B_RED else "not red"}')
    if abs(float(rule.group(1)) - ticks['1']) > 0.01:
        e.append('figure.html: the dashed rule does not stand at 1')
    return e


B_RED = '#c8321f'


def printed_forms(values):
    out = set()
    for v in values:
        out.add(v)
        if re.fullmatch(r'[0-9]+', v):
            out.add(f'{int(v):,}')
        elif re.fullmatch(r'[0-9]+\.[0-9]+', v):
            out |= {q(v, '0.1'), q(v, '0.01'), q(v, '0.001'), q(v, '0.0001')}
    return out


def number_faults(text, printed, where):
    e = []
    t = DATE.sub(lambda m: '' if m.group(0) in printed or m.group(0) in ALLOWED else f' BADDATE[{m.group(0)}] ', text)
    e += [f'{where}: the date {m} is not a row of a record' for m in re.findall(r'BADDATE\[([^]]+)\]', t)]
    t = re.sub(r'BADDATE\[[^]]+\]', '', t)
    t = ISO.sub(lambda m: '' if m.group(0) in printed or m.group(0) in ALLOWED else f' {m.group(0)} ', t)
    e += [f'{where}: the date {m} is not a row of a record' for m in ISO.findall(t)]
    t = ISO.sub('', t)
    t = re.sub(r'SD[0-9]-', '', t)
    t = re.sub(r'\b[0-9a-f]{64}\b|https://x\.com/kevinnbass/status/[0-9]+', '', t)
    for m in NUM.finditer(t):
        tok = m.group(0).rstrip('.,')
        if tok in printed or tok.rstrip('%') in printed or tok.lstrip('$') in printed or tok in ALLOWED:
            continue
        e.append(f'{where}: {tok!r} is not printed by a row of a record')
    return e


OPENING = "A card of the same comparison was posted on Dec. 9, 2026; it is in another repository (github.com/kevinnbass/nvidia-doj-letter-network, figures/employer-same-day-bars) and is not this entry's picture."
COUNTS = re.compile(r'^(?:([0-9,]+) of )?([0-9,]+) gifts(?:; the average shuffle ([0-9.,]+))?$')


def posted(F, els, bars, lim, text=None):
    """Point 9. Returns the faults and the values the opening section of LIMITS.md may print."""
    e = []
    lines = (text if text is not None else (F / 'record' / 'posted_picture_strings.tsv').read_text()).rstrip('\n').split('\n')
    head = [ln for ln in lines if ln.startswith('#')]
    rows = tsv_text('\n'.join(ln for ln in lines if not ln.startswith('#')))
    R = {r['element']: r for r in rows}
    el = {r['element_id']: r['text'] for r in els}
    place = {b['employer']: b['place'] for b in bars}
    for b in bars:
        c = b['employer']
        m = COUNTS.match(el.get(f'all.{c}.counts', ''))
        want = {'place': place[c], 'name': el.get(f'all.{c}.name'), 'ratio': el.get(f'all.{c}.val'), 'same_day_gifts': (m.group(1) or '') if m else None,
                'gifts': m.group(2) if m else None, 'average_shuffle': (m.group(3) or '') if m else None, 'shuffles_that_reached': el.get(f'all.{c}.test')}
        for k, v in want.items():
            r = R.get(f'{c}.{k}')
            if r is None or r['as_here'] != v:
                e.append(f'posted_picture_strings.tsv {c}.{k}: as_here is not this picture\'s')
    for k, i in (('headline', 'h1'), ('sub-head', 'sub')):
        if R.get(k, {}).get('as_here') != el[i]:
            e.append(f'posted_picture_strings.tsv {k}: as_here is not this picture\'s')
    for r in rows:
        d = '' if not r['as_posted'] or not r['as_here'] else ('no' if r['as_posted'] == r['as_here'] else 'yes')
        if not r['element'].startswith('headline.sentence') and r['differs'] != d:
            e.append(f'posted_picture_strings.tsv {r["element"]}: differs is not what its two columns say')
    big = max(abs(Decimal(r['as_posted']) - Decimal(r['as_here'])) for r in rows if r['element'].endswith('.ratio'))
    nd = sum(r['differs'] == 'yes' for r in rows)
    nb = sum(r['differs'] in ('yes', 'no') for r in rows)
    if not any(f'the largest change of a ratio: {big} (' in h for h in head):
        e.append('posted_picture_strings.tsv: the header\'s largest change of a ratio is not made from its rows')
    sec = lim.split('\n## ')[1] if '\n## ' in lim else ''
    if not sec.startswith('The picture posted on Dec. 9, 2026') or not sec.split('\n')[1].startswith(OPENING):
        e.append('LIMITS.md: does not open with the picture posted')
    if f'The largest change of a ratio is {big} (' not in sec or f'{nd} of its {nb} rows' not in sec:
        e.append('LIMITS.md: the opening section\'s largest change or count of rows that differ is not the table\'s')
    vals = {str(big), str(nd), str(nb), str(sum(r['element'].endswith('.ratio') and r['differs'] == 'no' for r in rows))}
    for r in rows:
        vals |= {r['as_posted'], r['as_here']}
    return e, vals


def checks(F, other, again, emp_text=None, bars_text=None, html=None, limits=None, elements=None, made=frozenset(), posted_text=None):
    e = []
    emp = tsv_text(emp_text if emp_text is not None else (F / 'record' / 'employers.tsv').read_text())
    for r in emp:
        k = (r['cut'], r['employer'])
        if k not in again:
            e.append(f'employers.tsv {k}: not counted again')
            continue
        for c, v in again[k].items():
            if str(v) != r[c]:
                e.append(f'employers.tsv {k} {c} is {r[c]}, counted again {v}')
        if r['ratio'] != 'none' and r['ratio'] != q(Decimal(r['same_day']) / Decimal(r['shuffle_mean']), '0.01'):
            e.append(f'employers.tsv {k}: the ratio is not the count over the mean')
    bars = tsv_text(bars_text if bars_text is not None else (F / 'record' / 'bars.tsv').read_text())
    first = sorted((r for r in emp if r['cut'] == 'all'), key=lambda r: (-Decimal(r['same_day']) / Decimal(r['shuffle_mean']), r['name']))
    if [b['employer'] for b in bars] != [r['employer'] for r in first]:
        e.append('bars.tsv: not the every-gift rows in order of the ratio before rounding')
    for b, r in zip(bars, first):
        if b['ratio'] != r['ratio'] or b['same_day'] != r['same_day'] or b['lines'] != r['lines'] or b['at_or_above'] != r['runs_at_or_above'] \
                or b['shuffle_mean'] != q(r['shuffle_mean'], '0.1'):
            e.append(f'bars.tsv {b["bar"]}: not its row of employers.tsv')
        if (b['red'] == 'yes') != (b['employer'] in ('anthropic', 'openai')):
            e.append(f'bars.tsv {b["bar"]}: red is for Anthropic and OpenAI only')
    e += geometry(html if html is not None else (F / 'figure.html').read_text(), bars)
    C = {f'{b["bar"]}.{k}': v for b in bars for k, v in b.items()} | {r['id']: r['value'] for r in tsv(F / 'record' / 'cells.tsv')}
    els = tsv_text(elements if elements is not None else (F / 'elements.tsv').read_text())
    for s in tsv(F / 'record' / 'strings.tsv'):
        text = re.sub(r'\{([a-z0-9_.]+)\}', lambda m: (lambda v: f'{int(v):,}' if re.fullmatch(r'[0-9]+', v) else v)(C.get(m.group(1), '?')), s['frame'])
        if [r['text'] for r in els if r['element_id'] == s['element_id']] != [text]:
            e.append(f'elements.tsv {s["element_id"]}: not the string filled from the record')
    lim = limits if limits is not None else (F / 'LIMITS.md').read_text()
    rows = re.findall(r'^\| ([A-Za-z&. ]+) \| ([0-9.]+) \| ([0-9,]+) of ([0-9,]+) \| ([0-9.]+) \| ([0-9]+) \|$', lim, re.M)
    want = sorted((r for r in emp if r['cut'] == 'big' and int(r['lines']) >= 100), key=lambda r: (-Decimal(r['same_day']) / Decimal(r['shuffle_mean']), r['name']))
    if [(r['name'], r['ratio'], f'{int(r["same_day"]):,}', f'{int(r["lines"]):,}', q(r['shuffle_mean'], '0.1'), r['runs_at_or_above']) for r in want] != list(rows):
        e.append('LIMITS.md: the table of gifts of $1,000 or more is not the record\'s rows')
    vals = set()
    vals |= set(made)
    for p in ('record.tsv', 'record/cells.tsv', 'record/employers.tsv', 'record/published.tsv', 'record/bars.tsv', 'record/long_runs.tsv',
              'record/first_mend.tsv'):
        for r in tsv(F / p):
            vals |= set(r.values())
    for r in other.values():
        vals |= {r.get('printed', ''), r.get('value', '')}
    # the largest move of a ratio between the published and the mended lines (every gift; the table of $1,000 or more), made here
    pub = {(r['cut'], r['employer']): r for r in tsv(F / 'record' / 'published.tsv')}
    for cut, least in (('all', 0), ('big', 100)):
        vals.add(str(max(abs(Decimal(q(Decimal(pub[(r['cut'], r['employer'])]['same_day']) / Decimal(pub[(r['cut'], r['employer'])]['shuffle_mean']), '0.01'))
                             - Decimal(r['ratio'])) for r in emp if r['cut'] == cut and int(r['lines']) >= least and r['ratio'] != 'none')))
    # the four classes of LIMITS.md, each bullet's total and its counts by employer, against record/second_reports.tsv
    sr = tsv(F / 'record' / 'second_reports.tsv')
    names = {r['employer']: r['name'] for r in emp}
    bullets = re.findall(r'^- (?:Taken out|Left in), ([0-9]+): .*?: ((?:[A-Za-z&. ]+ [0-9]+, )*[A-Za-z&. ]+ [0-9]+)\.$', lim, re.M)
    classes = ('taken out: its basis names the committee row', 'taken out: a 48-hour notice follows', 'left in: a committee report row follows',
               "left in: the committee row it names is another company's")
    if len(bullets) != len(classes):
        e.append(f'LIMITS.md: {len(bullets)} lists of the classes of record/second_reports.tsv, not {len(classes)}')
    for (total, lst), c in zip(bullets, classes):
        want = collections.Counter(names[r['company']] for r in sr if r['class'] == c)
        got = {m.group(1): int(m.group(2)) for m in re.finditer(r'([A-Za-z&. ]+?) ([0-9]+)(?:, |$)', lst)}
        if int(total) != sum(want.values()) or got != dict(want):
            e.append(f'LIMITS.md: the class "{c}" is not record/second_reports.tsv by employer')
    # the employer as filed of the 61: the same when letter case is set aside, the same to the letter, and differing by more
    t1 = [r for r in sr if r['class'] == classes[0]]
    case = sum(r['employer_as_filed'].lower() == r['paired_employer_as_filed'].lower() for r in t1)
    exact = sum(r['employer_as_filed'] == r['paired_employer_as_filed'] for r in t1)
    if (f"in {case} the two rows' employer as filed is the same when letter case is set aside (to the letter in {exact}); "
            f"in the other {len(t1) - case} it differs by a word or a mark") not in lim:
        e.append('LIMITS.md: the employer as filed of the rows taken out (the same when letter case is set aside, to the letter, by more) is not as made here')
    pe, pv = posted(F, els, bars, lim, posted_text)
    e += pe
    vals |= pv
    printed = printed_forms(vals)
    e += number_faults(lim, printed, 'LIMITS.md')
    for r in els:
        e += number_faults(r['text'], printed, f'elements.tsv {r["element_id"]}')
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument('--repo')
    ap.add_argument('--sd1')
    a = ap.parse_args()
    F = Path(a.folder)
    repo = Path(a.repo) if a.repo else F.parent.parent
    o = (Path(a.sd1) if a.sd1 else F.parent / 'SD1-same-day-shuffle') / 'record.tsv'
    if not o.exists():
        print('check: the same-day figure\'s record.tsv is not beside this folder (SD1-same-day-shuffle/record.tsv)')
        print('check: FAIL')
        sys.exit(1)
    if not (repo / 'data' / 'controls' / 'employee_lines').is_dir():
        print('check: the repository\'s data/controls/employee_lines is not found')
        print('check: FAIL')
        sys.exit(1)
    other = {r['id']: r for r in tsv(o)}
    again = recount(F, repo)
    ge, made = given(F, repo)
    e = ge + checks(F, other, again, made=made)
    sr_rows = len(tsv(F / 'record' / 'second_reports.tsv'))
    print(f'check: {len(again)} real counts counted again, {sr_rows} given rows of record/second_reports.tsv against the lines, the bars '
          f'against the record and the page\'s drawing, elements.tsv against the strings, the table and the numbers of LIMITS.md and '
          f'elements.tsv: {len(e)} faults')
    for x in e:
        print('  FAULT', x)
    et, bt, html, lim, el, pt = ((F / n).read_text() for n in ('record/employers.tsv', 'record/bars.tsv', 'figure.html', 'LIMITS.md', 'elements.tsv',
                                                               'record/posted_picture_strings.tsv'))
    plants = [
        ('a real count of employers.tsv changed', dict(emp_text=et.replace('\tanthropic\tAnthropic\t1339\t96\t215\t465\t', '\tanthropic\tAnthropic\t1339\t96\t215\t466\t', 1))),
        ('two bars of bars.tsv swapped in order', dict(bars_text=re.sub(r'^(all\.openai\t.*)\n(all\.anthropic\t.*)$', r'\2\n\1', bt, count=1, flags=re.M))),
        ('a bar drawn longer', dict(html=re.sub(r'(data-bar="all\.meta"[^>]*width=")([0-9.]+)', lambda m: m.group(1) + f'{float(m.group(2)) + 12:.2f}', html, count=1))),
        ('a grey bar drawn red', dict(html=re.sub(r'(data-bar="all\.qualcomm"[^>]*fill=")#[0-9a-f]+', r'\1' + B_RED, html, count=1))),
        ('the dashed rule moved off 1', dict(html=re.sub(r'(<line data-rule="1" x1=")([0-9.]+)', lambda m: m.group(1) + f'{float(m.group(2)) + 9:.2f}', html, count=1))),
        ('a number of LIMITS.md changed', dict(limits=lim.replace('stands 14.9 standard deviations', 'stands 15.0 standard deviations', 1))),
        ('a count by employer of LIMITS.md changed', dict(limits=lim.replace('Walmart 22,', 'Walmart 23,', 1))),
        ('the count to the letter of the rows taken out changed in LIMITS.md', dict(limits=lim.replace('(to the letter in 3)', '(to the letter in 4)', 1))),
        ('a row of the LIMITS.md table changed', dict(limits=lim.replace('| Meta | 3.10 | 24 of 157 |', '| Meta | 3.10 | 25 of 157 |', 1))),
        ('a number of a longer run changed in LIMITS.md', dict(limits=lim.replace('they stand at 1.975', 'they stand at 1.985', 1))),
        ('a drawn string changed', dict(elements=el.replace('19 of 236 gifts', '18 of 236 gifts', 1))),
        ('a value as here of the posted table changed', dict(posted_text=pt.replace('anthropic.ratio\t1.95\t1.97\tyes', 'anthropic.ratio\t1.95\t1.96\tyes', 1))),
        ('the first sentence of the opening of LIMITS.md taken out', dict(limits=lim.replace(OPENING + ' ', '', 1))),
        ('the largest change of a ratio in the opening of LIMITS.md changed', dict(limits=lim.replace('The largest change of a ratio is 0.02 (', 'The largest change of a ratio is 0.03 (', 1))),
    ]
    caught = 0
    for label, kw in plants:
        if list(kw.values())[0] in (et, bt, html, lim, el, pt):
            sys.exit(f'planted fault cannot be placed: {label}')
        if checks(F, other, again, made=made, **kw):
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    srt = (F / 'record' / 'second_reports.tsv').read_text()
    sr_plants = [('a row taken out said to be in the repository\'s lines when it is not',
                  re.sub(r'^(taken out: its basis names the committee row(?:\t[^\t\n]*){6}\t)no\t', r'\1yes\t', srt, count=1, flags=re.M)),
                 ('a row left in whose line is changed', re.sub(r'^(left in: a committee report row follows\t(?:[^\t\n]*\t){5})([0-9]+):', r'\g<1>9\2:', srt, count=1, flags=re.M))]
    for label, text in sr_plants:
        if text == srt:
            sys.exit(f'planted fault cannot be placed: {label}')
        if given(F, repo, sr_text=text)[0]:
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    n_pl = len(plants) + len(sr_plants)
    print(f'planted faults: {caught} of {n_pl} rejected')
    ok = not e and caught == n_pl
    print('check:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
