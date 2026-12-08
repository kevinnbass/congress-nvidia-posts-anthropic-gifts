"""A second route through a member card: recounts from the tables in record/ (not from record.tsv) and compares with what
the build drew (elements.tsv and figure.html in --dir); then plants faults, each in memory, and requires each to be rejected.
The same file serves the five member cards of the repository (MS1, MS2, MS3, MS4, MW3); a test whose table a card does not
carry does nothing there (REPRODUCE.md of each card says which).

Codes: PAGE (the page's texts against elements.tsv), NAME, AMOUNT, COUNT (the committee's counts and sum, where drawn), ROLE
(committee and title rows), DATE, QUOTE (a quotation row's printed cell against its value), WORD (sentences that say every,
only, none, nobody, most, largest, biggest, first, all or anyone, outside quotation marks and backticks, against the test
record/word_tests.tsv names), LIMITS (figures LIMITS.md prints against the tables of record/), REPO (record/other_tables.tsv
against the repository's tables), KIND (record/gift_lines.tsv summed by kind of committee), SHARES (record/jfc_shares/),
LINES (record/gift_lines.tsv against record/replay_lines.tsv), FEC (record/fec_delegates/), GAP (the row NO GAP), SEATS
(data/committees/MA1-all-committees/seats.tsv), STUDY (the study's tables, posts, README.md, METHODS.md and DATA.md), POST
(where the quoted words stand in the post). The tests that need the study's tables run only where this folder stands in the
repository tree (the study's data/ two folders up). It does not look at the picture's pixels.

Usage: python3 -I -B build/check.py --dir <dir>   (the folder that holds elements.tsv and figure.html)
Reads only; writes nothing.
"""
import argparse
import copy
import csv
import hashlib
import json
import re
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
STUDY = FOLDER.parent.parent
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
WORDS = ('every', 'only', 'none', 'nobody', 'most', 'largest', 'biggest', 'first', 'all', 'anyone')
WORD_RE = re.compile(r'\b(' + '|'.join(WORDS) + r')\b', re.I)
csv.field_size_limit(10 ** 9)


def plain(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def quoted(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def money(v):
    v = Decimal(v)
    return f'${v:,.0f}' if v == v.to_integral_value() else f'${v:,.2f}'


def norm(s):
    s = s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()


def without_initials(name):
    return ' '.join(w for w in name.split() if not re.fullmatch(r'[A-Za-z]\.', w) and not w.startswith('"'))


def outside_quotes(s):
    """The text outside quotation marks and outside file and column names written between backticks."""
    return re.sub(r'`[^`]*`', ' ', re.sub(r'"[^"]*"', ' ', s))


def day_forms(iso):
    y, m, d = (int(x) for x in iso.split('-'))
    mon = MONTHS[m - 1]
    return {f'{mon} {d}', f'{mon.upper()} {d}', mon.upper(), str(d), str(y), f'{mon.upper()} {d}, {y}', f'{mon} {d}, {y}'}


class Texts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self.skip, self.inbody = [], 0, False

    def handle_starttag(self, tag, attrs):
        if tag == 'style':
            self.skip += 1
        if tag == 'body':
            self.inbody = True

    def handle_endtag(self, tag):
        if tag == 'style':
            self.skip -= 1

    def handle_data(self, data):
        if self.inbody and not self.skip and data.strip():
            self.out.append(data.strip())


def page_texts(html):
    p = Texts()
    p.feed(html)
    return p.out


def raw_lines(path):
    """A table's lines as text, without its header, each line exactly as the file has it."""
    return path.read_text(encoding='utf-8').split('\n')


def load(d):
    rec = FOLDER / 'record'
    S = {'members': plain(rec / 'members.tsv'), 'named': plain(rec / 'named.tsv'), 'fixed': plain(rec / 'fixed_rows.tsv'),
         'card': plain(rec / 'card.tsv'), 'tests': plain(rec / 'word_tests.tsv'), 'elements': quoted(d / 'elements.tsv'),
         'html': (d / 'figure.html').read_text(encoding='utf-8'), 'claims': plain(FOLDER / 'claims.tsv'),
         'limits': (FOLDER / 'LIMITS.md').read_text(encoding='utf-8').splitlines() if (FOLDER / 'LIMITS.md').exists() else [],
         'other': plain(rec / 'other_tables.tsv'),
         'diffs': plain(FOLDER / 'differences_from_the_study.tsv') if (FOLDER / 'differences_from_the_study.tsv').exists() else None,
         'fec': [], 'fec_bytes': {}, 'fec_answers': {}, 'fec2': [], 'fec2_bytes': {}, 'fec2_answers': {},
         'gift_lines': plain(rec / 'gift_lines.tsv') if (rec / 'gift_lines.tsv').exists() else None,
         'gift_raw': raw_lines(rec / 'gift_lines.tsv') if (rec / 'gift_lines.tsv').exists() else None,
         'replay_lines': plain(rec / 'replay_lines.tsv') if (rec / 'replay_lines.tsv').exists() else None,
         'replay_raw': raw_lines(rec / 'replay_lines.tsv') if (rec / 'replay_lines.tsv').exists() else None,
         'kinds': None, 'shares': {}}
    fec = rec / 'fec_delegates' / 'delegates_check.tsv'
    if fec.exists():
        S['fec'] = plain(fec)
        for r in S['fec']:
            b = (fec.parent / r['saved_answer']).read_bytes()
            S['fec_bytes'][r['saved_answer']] = b
            S['fec_answers'][r['saved_answer']] = json.loads(b)
    fec2 = rec / 'fec_delegates' / 'delegates_check_part2.tsv'
    if fec2.exists():
        S['fec2'] = plain(fec2)
        for r in S['fec2']:
            b = (fec2.parent / r['saved_answer']).read_bytes()
            S['fec2_bytes'][r['saved_answer']] = b
            S['fec2_answers'][r['saved_answer']] = json.loads(b)
    jd = rec / 'jfc_shares'
    if (jd / 'committee_kinds.tsv').exists():
        S['kinds'] = plain(jd / 'committee_kinds.tsv')
        for f in sorted(jd.glob('shares_*.tsv')):
            S['shares'][f.stem[len('shares_'):]] = plain(f)
    study = None
    if (STUDY / 'data' / 'money' / 'member_totals.tsv').exists():
        study = {'totals': {r['bioguide']: r for r in quoted(STUDY / 'data/money/member_totals.tsv')},
                 'members': {r['bioguide']: r for r in quoted(STUDY / 'data/members/members.tsv')},
                 'rosters': quoted(STUDY / 'data/members/committee_rosters.tsv'),
                 'table': {r['bioguide']: r for r in quoted(STUDY / 'expected/analysis_both/member_table.tsv')},
                 'readme': norm((STUDY / 'README.md').read_text(encoding='utf-8')),
                 'methods': norm(re.sub(r'\]\([^)]*\)', ']', (STUDY / 'METHODS.md').read_text(encoding='utf-8')).replace('[', '').replace(']', '')),
                 'data_md': norm((STUDY / 'DATA.md').read_text(encoding='utf-8')) if (STUDY / 'DATA.md').exists() else ''}
        posts = {}
        for tag, table in (('X1 ', 'data/posts/posts_all.tsv'), ('X2 ', 'data/posts/window2/posts_all.tsv')):
            urls = {re.search(r'https://\S+', f['source']).group(0) for f in S['fixed'] if f['source'].startswith(tag)}
            if urls:
                for r in quoted(STUDY / table):
                    if r['url'] in urls:
                        posts[(tag, r['url'])] = r
        study['posts'] = posts
        study['other'] = {f: plain(STUDY / f) for f in {o['file'] for o in S['other']}}
        if any(m['in_study'] != 'yes' for m in S['members']):
            study['seats'] = plain(STUDY / 'data/committees/MA1-all-committees/seats.tsv')
        if S['gift_lines'] is not None:
            study['frozen_raw'] = raw_lines(STUDY / 'data/money/frozen_employee_gifts.tsv')
        if S['replay_lines'] is not None:
            study['replay_raw'] = raw_lines(STUDY / 'data/money/employee_lines.tsv')
        if any(f['source'].startswith('S14 ') for f in S['fixed']):
            study['replay_text'] = norm((STUDY / 'data/money/employee_lines.tsv').read_text(encoding='utf-8'))
    return S, study


def recount(S):
    """Everything the card's numbers rest on, counted here from the members' table."""
    by = {m['bioguide']: m for m in S['members']}
    study = [m for m in S['members'] if m['in_study'] == 'yes']
    R = {'keys': {}, 'amounts': set()}
    cols = {n['column'] for n in S['named']}
    for n in S['named']:
        m = by[n['bioguide']]
        v = Decimal(m[n['column']])
        R['keys'][n['key']] = {'name': without_initials(m['name']), 'amount': money(v), 'value': v, 'row': m, 'column': n['column']}
        R['amounts'].add(money(v))
    if len(study) > 1:
        col = cols.pop()
        vals = {m['bioguide']: Decimal(m[col]) for m in study}
        withm = [b for b, v in vals.items() if v > 0]
        without = [b for b, v in vals.items() if v <= 0]
        total = sum(vals.values(), Decimal('0'))
        R['com'] = {'COM.n_listed': str(len(S['members'])), 'COM.n_study': str(len(study)), 'COM.n_with': str(len(withm)),
                    'COM.n_without': str(len(without)), 'COM.sum': money(total), 'COM.n_outside': str(len(S['members']) - len(study))}
        if 'critical_posts' in study[0]:
            R['com']['COM.crit_with'] = str(sum(1 for b in withm if int(by[b]['critical_posts']) > 0))
            R['com']['COM.crit_without'] = str(sum(1 for b in without if int(by[b]['critical_posts']) > 0))
        R['amounts'].add(money(total))
        R['vals'], R['col'] = vals, col
        for k, info in R['keys'].items():
            b = info['row']['bioguide']
            info['place'] = 1 + sum(1 for v in vals.values() if v > vals[b])
            info['strict'] = all(v < vals[b] for o, v in vals.items() if o != b)
    return R


def compare(S, study):
    P = []
    ok = 0

    def bad(code, msg):
        P.append((code, msg))

    els = S['elements']
    texts = [e['text'] for e in els]
    page = page_texts(S['html'])
    if page != texts:
        bad('PAGE', f'figure.html texts {len(page)} differ from elements.tsv texts {len(texts)}')
    else:
        ok += 1
    R = recount(S)
    cites = lambda i: [e for e in els if i in [x.strip() for x in e['rests_on'].split(';')]]  # noqa: E731
    fixed = {f['id']: f for f in S['fixed']}
    for n in S['named']:
        k = n['key']
        info = R['keys'][k]
        if info['name'] != n['drawn_name']:
            bad('NAME', f"{k}: table's name without initials {info['name']!r} is not the drawn name {n['drawn_name']!r}")
        for e in cites(f'{k}.name'):
            if info['name'] not in e['text']:
                bad('NAME', f"{e['element_id']}: {info['name']!r} not in {e['text']!r}")
            else:
                ok += 1
        for e in cites(f'{k}.amount'):
            if info['amount'] not in e['text']:
                bad('AMOUNT', f"{e['element_id']}: {info['amount']} not in {e['text']!r}")
            else:
                ok += 1
        if f'{k}.most' in [x.strip() for e in els for x in (e['rests_on'] + ';' + e['also_rests_on']).split(';')] and not info.get('strict'):
            bad('WORD', f'{k}: drawn as the most, but another member in the study has as much or more')
    for e in els:
        for tok in re.findall(r'\$\d{1,3}(?:,\d{3})*(?:\.\d\d)?', e['text']):
            if tok not in R['amounts']:
                bad('AMOUNT', f"{e['element_id']}: {tok} is not an amount recounted here")
            else:
                ok += 1
    for cid, val in R.get('com', {}).items():
        for e in cites(cid):
            toks = re.findall(r'\$\d{1,3}(?:,\d{3})*(?:\.\d\d)?|\d+', e['text'])
            if val not in toks:
                bad('COUNT', f"{e['element_id']}: {cid} {val} not in {e['text']!r}")
            else:
                ok += 1
    for e in els:
        if e['kind'] == 'count':
            for a, b2 in re.findall(r'\b(\d+) of (?:the )?(\d+)\b', e['text']):
                pairs = {(R['com'].get('COM.n_with'), R['com'].get('COM.n_study')), (R['com'].get('COM.crit_with'), R['com'].get('COM.n_with')),
                         (R['com'].get('COM.crit_without'), R['com'].get('COM.n_without'))}
                if (a, b2) not in pairs:
                    bad('COUNT', f"{e['element_id']}: {a} of {b2} is not a pair recounted here")
                else:
                    ok += 1
    for f in S['fixed']:
        fid = f['id']
        if f['kind'] == 'committee':
            for n in S['named']:
                if R['keys'][n['key']]['row']['committee'] != f['value']:
                    bad('ROLE', f"{fid}: {n['key']} is on {R['keys'][n['key']]['row']['committee']!r} in the members' table, not {f['value']!r}")
                else:
                    ok += 1
        if f['kind'] == 'title':
            k = fid.split('.')[0]
            t = R['keys'][k]['row']['title']
            if t != f['value'] or not f['printed'].lower().startswith(t.lower()) or not t:
                bad('ROLE', f"{fid}: roster title {t!r}, drawn {f['printed']!r}")
            else:
                ok += 1
        if f['kind'] == 'date' and re.fullmatch(r'\d{4}-\d\d-\d\d', f['value']):
            if f['printed'] not in day_forms(f['value']):
                bad('DATE', f"{fid}: {f['printed']!r} is not a form of {f['value']}")
            else:
                ok += 1
        if f['kind'] in ('committee', 'title', 'date', 'quotation', 'text'):
            for e in cites(fid):
                if f['printed'] not in e['text']:
                    bad('DATE' if f['kind'] == 'date' else 'ROLE' if f['kind'] in ('committee', 'title') else 'PAGE',
                        f"{e['element_id']}: {fid} {f['printed']!r} not in {e['text']!r}")
                else:
                    ok += 1
    # QUOTE: a quotation row prints its words as its value gives them
    for f in S['fixed']:
        if f['kind'] == 'quotation':
            if f['printed'] != f['value']:
                bad('QUOTE', f"{f['id']}: printed {f['printed']!r} is not its value {f['value']!r}")
            else:
                ok += 1
    # LIMITS: the rows whose id begins L_ are words LIMITS.md quotes; each stands there as the row prints it
    if S['limits']:
        lim = norm(' '.join(S['limits']))
        for f in S['fixed']:
            if f['id'].startswith('L_'):
                if norm(f['printed']) not in lim:
                    bad('LIMITS', f"{f['id']}: {f['printed']!r} is not in LIMITS.md")
                else:
                    ok += 1
    # WORD: every sentence with one of the words, outside quotation marks, has a test, and the test holds
    tests = {}
    for t in S['tests']:
        tests.setdefault((t['where'], t['word'].lower()), []).append(t)
    places = [(f"element:{e['element_id']}", e['text']) for e in els]
    places += [(f"claim:{c['n']}", c['sentence']) for c in S['claims']]
    places += [(f'limits:{ln[:40]}', ln) for ln in S['limits'] if ln.strip() and not ln.startswith('#')]
    nwords = 0
    for where, text in places:
        for w in WORD_RE.findall(outside_quotes(text)):
            nwords += 1
            if (where, w.lower()) not in tests:
                bad('WORD', f'{where}: says {w!r} and record/word_tests.tsv names no test for it')
    for (where, w), ts in tests.items():
        for t in ts:
            res = run_word_test(t, R, S, study, fixed)
            if res is False:
                bad('WORD', f"{where}: {w!r}: test {t['test']} {t['arguments']} does not hold")
            elif res is True:
                ok += 1
    ok += compare_more(S, study, bad)
    if study is not None:
        ok += compare_study(S, study, bad)
    return P, ok, nwords


def fisher_two_sided(a, b, c, d):
    """Fisher's exact test, two-sided, on the 2 by 2 table [[a, b], [c, d]]: the sum of the probabilities, with the margins fixed,
    of every table no more likely than the one observed. Exact fractions; returns a float."""
    from fractions import Fraction
    from math import comb
    r1, c1, n = a + b, a + c, a + b + c + d
    def prob(x):
        return Fraction(comb(c1, x) * comb(n - c1, r1 - x), comb(n, r1))
    p0 = prob(a)
    return float(sum(prob(x) for x in range(max(0, r1 - (n - c1)), min(r1, c1) + 1) if prob(x) <= p0))


def half_up(x, places):
    """x to the given number of decimals, halves going up."""
    import math
    q = Decimal(10) ** places
    return (Decimal(math.floor(x * q + Decimal('0.5'))) / q).quantize(Decimal(1) / q)


def pct(k, n):
    return half_up(Decimal(100 * k) / Decimal(n), 1)


def gap_figures(S):
    """From the members' table: members in the study with and without an amount in the named column, and of each those with a post
    counted as critical; the two shares, the points between them, the odds ratio and Fisher's exact test, two-sided."""
    col = S['named'][0]['column']
    study = [m for m in S['members'] if m['in_study'] == 'yes']
    w = [m for m in study if Decimal(m[col]) > 0]
    o = [m for m in study if Decimal(m[col]) == 0]
    cw = sum(1 for m in w if int(m['critical_posts']) > 0)
    cn = sum(1 for m in o if int(m['critical_posts']) > 0)
    gap = half_up(Decimal(100 * cw) / len(w) - Decimal(100 * cn) / len(o), 1)
    return {'cw': cw, 'nw': len(w), 'cn': cn, 'nn': len(o), 'sw': pct(cw, len(w)), 'sn': pct(cn, len(o)), 'gap': gap,
            'odds': half_up(Decimal(cw * (len(o) - cn)) / Decimal((len(w) - cw) * cn), 2),
            'p': fisher_two_sided(cw, len(w) - cw, cn, len(o) - cn)}


def limits_has(S, s):
    return any(s in ln for ln in S['limits'])


def other_lookup(rows, o):
    """The cell record/other_tables.tsv names: the row whose key columns (comma-separated) hold the key; '(rows)' counts the rows."""
    if o['column'] == '(rows)':
        return str(len(rows))
    keys, vals = o['key_column'].split(','), o['key'].split(',')
    row = next((r for r in rows if all(r.get(k) == x for k, x in zip(keys, vals))), None)
    return None if row is None else row[o['column']]


def printed_ok(o):
    """The form LIMITS.md prints is the value's: dollars with cents, a day, a whole number, or words holding the value."""
    v, p = o['value'], o['printed']
    if re.fullmatch(r'-?\d+\.\d\d', v):
        return p == '$' + f'{Decimal(v):,.2f}'
    if re.fullmatch(r'\d{4}-\d\d-\d\d', v):
        return p in day_forms(v) or p == v
    if re.fullmatch(r'\d+', v):
        return p == v
    return v in p


def long_day(iso):
    y, m, d = (int(x) for x in iso[:10].split('-'))
    return f'{MONTHS[m - 1]} {d}, {y}'


def m2(v):
    return '$' + f'{Decimal(v):,.2f}'


NUMWORD = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


def compare_more(S, study, bad):
    """The figures LIMITS.md takes from other tables (record/other_tables.tsv; in the repository tree, against those tables), from
    differences_from_the_study.tsv, and the delegates' answers of the FEC's API under record/fec_delegates/."""
    ok = 0
    if not S['limits']:
        return 0
    lim = norm(' '.join(S['limits']))
    for o in S['other']:
        v = o['value']
        if not printed_ok(o):
            bad('LIMITS', f"{o['id']}: the printed form {o['printed']!r} is not a form of the value {v!r}")
        if norm(o['printed']) not in lim:
            bad('LIMITS', f"{o['id']}: {o['printed']!r} ({o['column']} of {o['file']}) is not printed in LIMITS.md")
        else:
            ok += 1
        if study is not None:
            got = other_lookup(study['other'][o['file']], o)
            if got != v:
                bad('REPO', f"{o['id']}: {o['file']} gives {got!r} for {o['key']}, not {v!r}")
            else:
                ok += 1
            named = next((n for n in S['named'] if o['id'].startswith(n['key'] + '.')), None)
            if named and o['column'] == named['column'] == 'anthropic_employee_all' and o['id'].endswith('.ma1'):
                m = next(m for m in S['members'] if m['bioguide'] == named['bioguide'])
                if Decimal(m[named['column']]) != Decimal(v):
                    bad('AMOUNT', f"{o['id']}: the card's amount {m[named['column']]} is not {v} of {o['file']}")
                else:
                    ok += 1
    if S['diffs'] is not None:
        n = len(S['diffs'])
        if not limits_has(S, f'lists {n} line'):
            bad('LIMITS', f'LIMITS.md does not say that differences_from_the_study.tsv lists {n} lines')
        else:
            ok += 1
        if S['diffs']:
            top = max(S['diffs'], key=lambda r: abs(Decimal(r['study_minus_this_figure_usd'])))
            for v in (top['this_figure_usd'], top['study_usd']):
                if not limits_has(S, '$' + f'{Decimal(v):,.2f}'):
                    bad('LIMITS', f'the largest difference ({top["member"]}): {v} is not printed in LIMITS.md')
                else:
                    ok += 1
    if S['fec']:
        out = [m for m in S['members'] if m['in_study'] != 'yes']
        for r in S['fec']:
            b = S['fec_bytes'][r['saved_answer']]
            a = S['fec_answers'][r['saved_answer']]
            res = a['answer']['results']
            amt = sum((Decimal(str(x['contribution_receipt_amount'])) for x in res), Decimal('0'))
            dates = sorted(x['contribution_receipt_date'][:10] for x in res)
            emp = all('anthropic' in (x.get('contributor_employer') or '').lower() for x in res)
            checks = [(hashlib.sha256(b).hexdigest() == r['saved_answer_sha256'], 'sha256'),
                      (a['asked'] == r['address_asked'] and a['asked_utc'] == r['asked_utc'], 'address or time asked'),
                      (a['answer']['pagination']['count'] == int(r['lines_the_api_counts']), 'lines the API counts'),
                      (len(res) == int(r['lines_in_this_answer']), 'lines in the answer'),
                      (amt == Decimal(r['usd_in_this_answer']), 'dollars in the answer'),
                      ((dates[0] if dates else '') == r['first_date'] and (dates[-1] if dates else '') == r['last_date'], 'first and last date'),
                      (emp, 'employer'),
                      (f"committee_id={r['committee_id']}&contributor_employer=anthropic" in r['address_asked']
                       and f"two_year_transaction_period={r['two_year_period']}" in r['address_asked'], 'the question asked')]
            for good, what in checks:
                if not good:
                    bad('FEC', f"{r['saved_answer']}: {what} differs from record/fec_delegates/delegates_check.tsv")
                else:
                    ok += 1
        dele = [r for r in S['fec'] if r['role_in_this_check'] == 'outside the study']
        ctrl = [r for r in S['fec'] if r['role_in_this_check'].startswith('control')]
        names = {r['name_as_the_clerk_of_the_house_prints_it'] for r in dele}
        if sum(int(r['lines_in_this_answer']) for r in dele) != 0 or sum(int(r['lines_the_api_counts']) for r in dele) != 0:
            bad('FEC', 'an answer for a delegate holds a receipt with employer Anthropic')
        elif not ctrl or sum(int(r['lines_in_this_answer']) for r in ctrl) == 0:
            bad('FEC', 'the control (a committee with such receipts) returned no line')
        elif len(names) != len(out):
            bad('FEC', f'{len(names)} delegates asked about, {len(out)} seats outside the study in record/members.tsv')
        else:
            ok += 1
        csum = sum((Decimal(r['usd_in_this_answer']) for r in ctrl), Decimal('0'))
        if not limits_has(S, '$' + f'{csum:,.2f}'):
            bad('LIMITS', f'the control\'s ${csum:,.2f} is not printed in LIMITS.md')
        else:
            ok += 1
        ca = [x for r in ctrl for x in S['fec_answers'][r['saved_answer']]['answer']['results']]
        ind = [x for x in ca if not x.get('memo_code')]
        memo = [x for x in ca if x.get('memo_code') == 'X']
        si = sum((Decimal(str(x['contribution_receipt_amount'])) for x in ind), Decimal('0'))
        sm = sum((Decimal(str(x['contribution_receipt_amount'])) for x in memo), Decimal('0'))
        if len(ind) + len(memo) != len(ca) or any(x.get('line_number_label') != 'Contributions From Individuals/Persons Other Than Political Committees' for x in ind) \
                or any(x.get('line_number_label') != 'Transfers from authorized committees' for x in memo):
            bad('FEC', "the control's answer holds a line that is neither a contribution from an individual nor a memo line of a transfer")
        else:
            ok += 1
        S['control_split'] = f'control: {len(ind)} lines of individuals {m2(si)}; {len(memo)} memo lines {m2(sm)}'
        for x in (f"{len(ind)} lines of contributions from individuals ({m2(si)})",
                  f"{len(memo)} memo lines under transfers from authorized committees ({m2(sm)})"):
            if not limits_has(S, x):
                bad('FEC', f'LIMITS.md does not print {x!r}')
            else:
                ok += 1
    if S['fec2']:
        ok += compare_fec2(S, bad)
    if any(e['text'] == 'NO GAP' for e in S['elements']):
        g = gap_figures(S)
        S['gap_line'] = (f"NO GAP row: {g['cw']} of {g['nw']} ({g['sw']}%) against {g['cn']} of {g['nn']} ({g['sn']}%), {g['gap']} points; "
                         f"odds ratio {g['odds']}; Fisher's exact test, two-sided, p = {g['p']:.3f}")
        if g['p'] <= 0.05:
            bad('GAP', f"the row NO GAP stands, but Fisher's exact test gives p = {g['p']:.3f}, 0.05 or less")
        else:
            ok += 1
        want = (f"{g['cw']} of {g['nw']} ({g['sw']}%) against {g['cn']} of {g['nn']} ({g['sn']}%) differ by {g['gap']} points",
                f"(p = {g['p']:.3f})", f"odds ratio {g['odds']}")
        for x in want:
            if not limits_has(S, x):
                bad('LIMITS', f'LIMITS.md does not print {x!r}')
            else:
                ok += 1
    out = [m for m in S['members'] if m['in_study'] != 'yes']
    if out and study is not None:
        names = {r['name_as_the_clerk_of_the_house_prints_it'] for r in S['fec']}
        seats = [x for x in study['seats'] if x['committee_code'] == 'FA00' and x['chamber'] == 'House']
        by_b = {x['bioguide_if_the_page_gives_it']: x for x in seats}
        ids_seats = sorted(x['bioguide_if_the_page_gives_it'] for x in seats)
        ids_members = sorted(m['bioguide'] for m in S['members'])
        if ids_seats != ids_members:
            bad('SEATS', f"seats.tsv lists {len(seats)} seats of the committee, record/members.tsv {len(S['members'])} rows; "
                         f"ids differ: {sorted(set(ids_seats) ^ set(ids_members))[:4]}")
        else:
            ok += 1
        for m in out:
            x = by_b.get(m['bioguide'])
            if x is None or x['seat_kind'] != 'delegate or resident commissioner' or (names and x['member_name_as_printed'] not in names):
                bad('SEATS', f"{m['bioguide']}: not a delegate by seats.tsv" + (' named in delegates_check.tsv' if names else ''))
            else:
                ok += 1
        days = {x['read_utc'][:10] for x in seats}
        if not all(limits_has(S, d) for d in days):
            bad('LIMITS', 'the day the Clerk\'s page was read (seats.tsv) is not in LIMITS.md')
        else:
            ok += 1
    ok += compare_lines(S, bad)
    return ok


def name_key(s):
    return re.sub(r'[^A-Z]', '', s.upper())


KIND_ORDER = ('campaign committee', 'joint fundraising committee', 'leadership PAC')


def kind_sums(lines):
    """Lines and dollars of record/gift_lines.tsv by its column kind, in the order campaign committee, joint fundraising
    committee, leadership PAC, then any other kind as it first appears."""
    order = list(KIND_ORDER) + [k for k in dict.fromkeys(l['kind'] for l in lines) if k not in KIND_ORDER]
    out = {}
    for k in order:
        v = [l for l in lines if l['kind'] == k]
        if v:
            out[k] = (len(v), sum((Decimal(l['usd']) for l in v), Decimal('0')))
    return out


def compare_lines(S, bad):
    """KIND: each named member's lines of the main count (record/gift_lines.tsv) summed by kind of committee, their total against
    the members' table, and the sums against LIMITS.md; lines the table marks conduit_conflict; SHARES and LINES below."""
    ok = 0
    G = S['gift_lines']
    if G is None:
        return 0
    S['kind_lines'] = []
    study_rows = [m for m in S['members'] if m['in_study'] == 'yes']
    seen = []
    for n in S['named']:
        b = n['bioguide']
        if b in seen:
            continue
        seen.append(b)
        m = next(m for m in S['members'] if m['bioguide'] == b)
        lines = [l for l in G if l['bioguide'] == b]
        total = sum((Decimal(l['usd']) for l in lines), Decimal('0'))
        if total != Decimal(m['anthropic_employee_all']):
            bad('KIND', f"{n['drawn_name']}: record/gift_lines.tsv sums to {total}, the members' table gives {m['anthropic_employee_all']}")
        else:
            ok += 1
        ks = kind_sums(lines)
        line = next((ln for ln in S['limits'] if n['drawn_name'] in ln and 'by kind of committee' in ln), None)
        want = [f'{len(lines)} lines'] + [f'{k} {m2(v)}' for k, (c, v) in ks.items()]
        if line is None or any(w not in line for w in want):
            bad('KIND', f"LIMITS.md does not give {n['drawn_name']}'s lines by kind of committee as {'; '.join(want)}")
        else:
            ok += 1
        S['kind_lines'].append(f"{n['drawn_name']}: {len(lines)} lines; " + '; '.join(f'{k} {m2(v)}' for k, (c, v) in ks.items()))
        cd = [l for l in lines if l['allocation_type'] == 'conduit_conflict']
        if cd and len(study_rows) > 1:
            cs = sum((Decimal(l['usd']) for l in cd), Decimal('0'))
            nxt = max(Decimal(o[n['column']]) for o in study_rows if o['bioguide'] != b)
            want = [m2(cs), f'{m2(total - cs)} against {m2(nxt)}']
            if total - cs <= nxt or not all(limits_has(S, w) for w in want):
                bad('KIND', f"{n['drawn_name']}: the lines marked conduit_conflict ({m2(cs)}) or the order without them is not as LIMITS.md gives it")
            else:
                ok += 1
        if S['kinds'] is not None:
            ok += compare_shares(S, n, lines, bad)
    if S['replay_lines'] is not None:
        ok += compare_replay(S, bad)
    ok += compare_extra(S, bad)
    return ok


def compare_shares(S, n, lines, bad):
    """SHARES: the gifts to the member's joint fundraising committee and the memo receipts of its shares that the member's own
    committees report (record/jfc_shares/): each share's gift is a line of record/gift_lines.tsv, each receiving committee is one
    of the member's own (committee_kinds.tsv), and the sums by receiving committee, the sum reported (each gift's shares counted up
    to the gift) and what is not reported stand in LIMITS.md."""
    from collections import Counter
    jl = [l for l in lines if l['kind'] == 'joint fundraising committee']
    if not jl:
        return 0
    ok = 0
    mk = jl[0]['member_key']
    own = {r['committee_id']: r for r in S['kinds'] if r['member_key'] == mk}
    jfc = {c for c, r in own.items() if r['kind_as_the_money_trace_lists_it'] == 'joint fundraising committee'}
    rows = S['shares'].get(mk)
    if rows is None:
        bad('SHARES', f'{mk}: no table of shares under record/jfc_shares/')
        return 0
    if any(l['committee_as_filed_id'] not in jfc for l in jl):
        bad('SHARES', f'{mk}: a line of kind joint fundraising committee is to a committee committee_kinds.tsv does not list as one')
    gifts = Counter((name_key(l['name_on_cards']), l['committee_as_filed_id'], Decimal(l['usd'])) for l in jl)
    rep, by_c = {}, {}
    for r in rows:
        key = (name_key(r['giver']), r['joint_fundraising_committee_id'], Decimal(r['gift_usd']))
        if key not in gifts:
            bad('SHARES', f"{mk}: a share of a gift that is no line of record/gift_lines.tsv: {r['giver']} {r['gift_usd']}")
        rc = r['receiving_committee_id']
        if rc:
            if rc not in own or rc in jfc:
                bad('SHARES', f'{mk}: {rc} is not one of the member\'s own committees in committee_kinds.tsv')
            by_c[rc] = by_c.get(rc, Decimal('0')) + Decimal(r['share_usd'])
        rep[key] = rep.get(key, Decimal('0')) + Decimal(r['share_usd'])
    total = sum((Decimal(l['usd']) for l in jl), Decimal('0'))
    counted = sum((min(rep.get(k, Decimal('0')), k[2] * c) for k, c in gifts.items()), Decimal('0'))
    gap = total - counted
    want = [m2(counted)] + [f'({c}) {m2(v)}' for c, v in by_c.items()]
    if gap:
        want += [m2(gap)] + [m2(k[2]) for k, c in gifts.items() if min(rep.get(k, Decimal('0')), k[2] * c) < k[2] * c]
    for w in want:
        if not limits_has(S, w):
            bad('SHARES', f"{n['drawn_name']}: LIMITS.md does not print {w}")
        else:
            ok += 1
    S['kind_lines'].append(f"{n['drawn_name']}: shares reported by the member's own committees {m2(counted)} of {m2(total)}; "
                           + '; '.join(f'{c} {m2(v)}' for c, v in by_c.items()))
    return ok


def compare_replay(S, bad):
    """LINES: the named member's lines of the main count (record/gift_lines.tsv) against those of the second count
    (record/replay_lines.tsv), both companies; the sums against the members' table and the figures against LIMITS.md."""
    from collections import Counter
    ok = 0
    b = S['named'][0]['bioguide']
    m = next(m for m in S['members'] if m['bioguide'] == b)
    G = [l for l in S['gift_lines'] if l['bioguide'] == b]
    R = S['replay_lines']
    ra = [r for r in R if r['company'] == 'anthropic' and r['channel'] == 'employees']
    rn = [r for r in R if r['company'] == 'nvidia' and r['channel'] == 'employees']
    sm = lambda xs, c: sum((Decimal(x[c]) for x in xs), Decimal('0'))  # noqa: E731
    late = [r for r in rn if r['date'] >= '2025-01-01']
    early = [r for r in rn if r['date'] < '2025-01-01']
    for got, col in ((sm(ra, 'dollars'), 'anthropic_employee_replay_all'), (sm([r for r in ra if r['date'] >= '2025-01-01'], 'dollars'), 'anthropic_employee_replay_since_2025'),
                     (sm(rn, 'dollars'), 'nvidia_employee_all'), (sm(late, 'dollars'), 'nvidia_employee_since_2025')):
        if got != Decimal(m[col]):
            bad('LINES', f'record/replay_lines.tsv sums to {got} where the members\' table gives {col} {m[col]}')
        else:
            ok += 1
    cf = Counter((l['date'], Decimal(l['usd'])) for l in G)
    cr = Counter((r['date'], Decimal(r['dollars'])) for r in ra)
    lack, extra = cf - cr, cr - cf
    if extra:
        bad('LINES', f'the second count holds lines the main count lacks: {sorted(extra)[:3]}')
    dates = sorted(l['date'] for l in G)
    want = [f"{m2(sm(G, 'usd'))} in `anthropic_employee_all`", f'its {len(G)} lines being dated {long_day(dates[0])} to {long_day(dates[-1])}',
            f"the second count has {len(ra)} of them, {m2(sm(ra, 'dollars'))}"]
    if sum(lack.values()) == 1:
        (d, v), = lack.keys()
        keys = {(r['filing'], r['line']) for r in ra}
        x = next(l for l in G if (l['date'], Decimal(l['usd'])) == (d, v) and (l['filing_file'], l['filing_line_no']) not in keys)
        same = [y for y in G if y['date'] == d and name_key(y['name_on_cards']) == name_key(x['name_on_cards'])]
        want += [f"The line it lacks is {m2(v)} dated {long_day(d)} (FEC report {x['filing_file']}, line {x['filing_line_no']})",
                 f'one of {NUMWORD[len(same)]} lines of that day from one giver']
    elif lack:
        bad('LINES', f'the main count holds {sum(lack.values())} lines the second count lacks; LIMITS.md speaks of one')
    want += [f"{len(rn)} lines, {m2(sm(rn, 'dollars'))}", f"{len(late)} of them, {m2(sm(late, 'dollars'))}, are dated Jan. 1, 2025 or later"]
    if early:
        ed = sorted(r['date'] for r in early)
        want.append(f"{len(early)}, {m2(sm(early, 'dollars'))}, are dated {long_day(ed[0])} to {long_day(ed[-1])}")
    want.append(f"the latest counted line to him is dated {long_day(max(r['date'] for r in ra))} from Anthropic's employees and "
                f"{long_day(max(r['date'] for r in rn))} from Nvidia's")
    for w in want:
        if not limits_has(S, w):
            bad('LINES', f'LIMITS.md does not print {w!r}')
        else:
            ok += 1
    S['lines_line'] = (f"lines: main count {len(G)} lines {m2(sm(G, 'usd'))}; second count, Anthropic's employees {len(ra)} lines "
                       f"{m2(sm(ra, 'dollars'))}, Nvidia's employees {len(rn)} lines {m2(sm(rn, 'dollars'))} ({len(late)} since Jan. 1, 2025, "
                       f"{m2(sm(late, 'dollars'))}); lines of the main count the second lacks {sum(lack.values())}")
    return ok


def compare_extra(S, bad):
    """LIMITS: where record/members.tsv carries the columns anthropic_pac, anthropic_lobbyist, every_handle_finished and
    accounts_collected, the counts LIMITS.md gives from them."""
    if not S['members'] or 'every_handle_finished' not in S['members'][0]:
        return 0
    ok = 0
    col = S['named'][0]['column']
    st = [m for m in S['members'] if m['in_study'] == 'yes']
    wo = [m for m in st if Decimal(m[col]) == 0]
    k = sum(1 for m in wo if Decimal(m['anthropic_pac']) > 0 or Decimal(m['anthropic_lobbyist']) > 0)
    unf = sum(1 for m in st if m['every_handle_finished'] != 'yes')
    want = [f'{k} of the {len(wo)} members without employee money have a gift from the PAC or from a lobbyist',
            f'For {unf} of the {len(st)} members'] + [f"for {m['name']} it has no account" for m in st if m['accounts_collected'] == '0']
    for w in want:
        if not limits_has(S, w):
            bad('LIMITS', f'LIMITS.md does not print {w!r}')
        else:
            ok += 1
    return ok


def fec2_gives(row, ans):
    """What a saved answer of delegates_check_part2.tsv gives, written as that table writes it."""
    res = ans['answer']['results']
    q = row['what_was_asked']
    if q.startswith('itemized receipts'):
        return f"{re.search(r'committee_id=(C\d+)', row['address_asked']).group(1)}: {len(res)} lines"
    if q == "the committee's record":
        x = res[0]
        return f'{x["committee_id"]} is "{x["name"]}", {x["designation_full"]}; candidate ids named: {", ".join(x["candidate_ids"])}'
    if q == "the candidate's record":
        x = res[0]
        return f'{x["candidate_id"]} is "{x["name"]}", {x["office_full"]}, {x["state"]}'
    return '; '.join(f'{x["committee_id"]} "{x["name"]}" ({x["designation_full"]})' for x in sorted(res, key=lambda x: x['committee_id']))


def compare_fec2(S, bad):
    """FEC, part 2: each saved answer against its line of delegates_check_part2.tsv; the two delegates' committee ids tied to them
    by the FEC's committee and candidate records; every other committee the FEC links to them or lists as sponsored by them asked
    about in the three periods, with no line; the control's lists naming Ted Lieu's campaign committee; LIMITS.md's words."""
    ok = 0
    rows = S['fec2']
    A = S['fec2_answers']
    for r in rows:
        a = A[r['saved_answer']]
        conds = [(hashlib.sha256(S['fec2_bytes'][r['saved_answer']]).hexdigest() == r['saved_answer_sha256'], 'sha256'),
                 (a['asked'] == r['address_asked'] and a['asked_utc'] == r['asked_utc'], 'address or time asked'),
                 (fec2_gives(r, a) == r['what_the_answer_gives'], 'what the answer gives')]
        if r['what_was_asked'].startswith('itemized receipts'):
            conds.append((a['answer']['pagination']['count'] == 0 and not a['answer']['results'], 'no line'))
        for good, what in conds:
            if not good:
                bad('FEC', f"{r['saved_answer']}: {what} differs from delegates_check_part2.tsv")
            else:
                ok += 1
    people = {}
    for r in rows:
        people.setdefault(r['person'], []).append(r)

    def res_of(rs, q):
        return [x for r in rs if r['what_was_asked'] == q for x in A[r['saved_answer']]['answer']['results']]
    dele = list(dict.fromkeys((r['committee_id'], r['name_as_the_clerk_of_the_house_prints_it']) for r in S['fec'] if r['role_in_this_check'] == 'outside the study'))
    for cid, name in dele:
        rs = next((v for k, v in people.items() if k.startswith(name + ' (')), [])
        crec = [x for x in res_of(rs, "the committee's record") if x['committee_id'] == cid]
        cand = res_of(rs, "the candidate's record")
        linked = res_of(rs, 'committees the FEC links to the candidate')
        spons = res_of(rs, 'committees the candidate sponsors')
        if not crec or not cand or cand[0]['candidate_id'] not in crec[0]['candidate_ids'] \
                or not any(x['committee_id'] == cid and x['designation_full'] == 'Principal campaign committee' for x in linked):
            bad('FEC', f'{cid}: the FEC\'s records saved here do not tie it to {name} as the principal campaign committee')
            continue
        ok += 1
        others = {x['committee_id'] for x in linked + spons} - {cid}
        asked = {(re.search(r'committee_id=(C\d+)', r['address_asked']).group(1), re.search(r'period=(\d+)', r['address_asked']).group(1))
                 for r in rs if r['what_was_asked'].startswith('itemized receipts')}
        if asked != {(c, y) for c in others for y in ('2022', '2024', '2026')}:
            bad('FEC', f'{name}: the committees asked about are not every other committee linked to or sponsored by the candidate')
        else:
            ok += 1
        k_auth = sum(1 for x in linked if x['committee_id'] != cid and x['designation_full'] == 'Authorized by a candidate')
        k_lp = sum(1 for x in spons if x['designation_full'] == 'Leadership PAC')
        want = [f'principal campaign committee {cid}'] + ([f'{NUMWORD[k_auth]} earlier committees'] if k_auth else []) + [f'{NUMWORD[k_lp]} leadership PAC']
        line = next((ln for ln in S['limits'] if name in ln and want[0] in ln), '')
        if not all(w in line for w in want):
            bad('FEC', f'LIMITS.md does not say for {name}: {"; ".join(want)}')
        else:
            ok += 1
    ctrl = next((r['committee_id'] for r in S['fec'] if r['role_in_this_check'].startswith('control')), None)
    crs = next((v for k, v in people.items() if k.endswith('(control)')), [])
    if ctrl and not any(x['committee_id'] == ctrl for x in res_of(crs, 'committees the FEC links to the candidate')):
        bad('FEC', 'the control\'s list of linked committees does not name its campaign committee')
    elif ctrl:
        ok += 1
    S['fec2_line'] = (f"FEC part 2: {len(rows)} saved answers; committees asked about beyond the principal ones "
                      f"{len({r['saved_answer'].split('-')[0] for r in rows if r['what_was_asked'].startswith('itemized receipts')})}; "
                      f"lines with employer Anthropic in them {sum(len(A[r['saved_answer']]['answer']['results']) for r in rows if r['what_was_asked'].startswith('itemized receipts'))}")
    return ok


def run_word_test(t, R, S, study, fixed):
    kind, args = t['test'], t['arguments'].split()
    if kind == 'notice':
        return None
    if kind == 'max_strict':
        return R['keys'][args[0]].get('strict', False)
    if kind == 'max_strict_all_columns':
        top = R['keys'][args[0]]['row']
        study_rows = [m for m in S['members'] if m['in_study'] == 'yes']
        cols = [c for c in top if c.startswith('anthropic_employee_')]
        return all(Decimal(m[c]) < Decimal(top[c]) for c in cols for m in study_rows if m['bioguide'] != top['bioguide'])
    if kind == 'sum_all':
        # every row with in_study = yes is summed: the sum over them is the amount drawn wherever the card draws COM.sum, and the
        # rows summed are as many as the members drawn wherever the card draws COM.n_study
        total = money(sum((Decimal(m[R['col']]) for m in S['members'] if m['in_study'] == 'yes'), Decimal('0')))
        n_rows = str(sum(1 for m in S['members'] if m['in_study'] == 'yes'))
        on_sum = [e for e in S['elements'] if 'COM.sum' in [x.strip() for x in e['rests_on'].split(';')]]
        on_n = [e for e in S['elements'] if 'COM.n_study' in [x.strip() for x in e['rests_on'].split(';')]]
        return bool(on_sum) and all(total in e['text'] for e in on_sum) and all(re.search(r'\b' + n_rows + r'\b', e['text']) for e in on_n)
    if kind == 'places_within':
        return all(R['keys'][k]['place'] <= int(args[-1]) for k in args[:-1])
    if kind == 'more_than_half':
        return 2 * int(R['com'][args[0]]) > int(R['com'][args[1]])
    if kind == 'zero_for_all':
        return sum(1 for v in R['vals'].values() if v == 0) == int(R['com'][args[0]])
    if kind == 'column_is':
        return all(n['column'] == args[0] for n in S['named'])
    if kind == 'element_slot':
        slots = {c['element_id']: c['slot'] for c in S['card']}
        return all(slots.get(args[i]) == args[i + 1] for i in range(0, len(args), 2))
    if kind == 'shares_whole':
        # the member's own committees report, as their shares, the whole of each gift to the member's joint fundraising committee
        lines = [l for l in S['gift_lines'] or [] if l['member_key'] == args[0] and l['kind'] == 'joint fundraising committee']
        rows = (S['shares'] or {}).get(args[0]) or []
        own = {r['committee_id'] for r in S['kinds'] or [] if r['member_key'] == args[0] and r['kind_as_the_money_trace_lists_it'] != 'joint fundraising committee'}
        if not lines or any(r['receiving_committee_id'] not in own for r in rows):
            return False
        rep = {}
        for r in rows:
            k = (name_key(r['giver']), Decimal(r['gift_usd']))
            rep[k] = rep.get(k, Decimal('0')) + Decimal(r['share_usd'])
        return all(rep.get((name_key(l['name_on_cards']), Decimal(l['usd'])), Decimal('0')) >= Decimal(l['usd']) for l in lines)
    if kind == 'largest_difference':
        if not S['diffs']:
            return False
        top = max(S['diffs'], key=lambda r: abs(Decimal(r['study_minus_this_figure_usd'])))
        return top['bioguide'] == args[0]
    if kind == 'source_words':
        if study is None:
            return None
        return norm(fixed[args[0]]['source_words']) in study['readme']
    raise SystemExit(f'check: unknown word test {kind}')


def compare_study(S, study, bad):
    ok = 0
    ros = {(r['committee'], r['bioguide']): r for r in study['rosters']}
    for m in S['members']:
        b = m['bioguide']
        r = ros.get((m['committee'], b))
        if r is None or r['title'] != m['title'] or (r['in_serving_cohort'] == 'yes') != (m['in_study'] == 'yes'):
            bad('STUDY', f'{b}: roster row differs from the study\'s committee_rosters.tsv')
            continue
        ok += 1
        if m['in_study'] != 'yes':
            continue
        sm, st = study['members'][b], study['totals'][b]
        for c in ('name', 'party', 'chamber', 'state'):
            if sm[c] != m[c]:
                bad('STUDY', f'{b}: {c} {m[c]!r} is {sm[c]!r} in the study\'s members.tsv')
            else:
                ok += 1
        for c in m:
            if c.startswith(('anthropic_', 'nvidia_')):
                if Decimal(st[c]) != Decimal(m[c]):
                    bad('STUDY', f'{b}: {c} {m[c]} is {st[c]} in the study\'s member_totals.tsv')
                else:
                    ok += 1
        if 'critical_posts' in m:
            if int(Decimal(study['table'][b]['consensus_critical_hostile'])) != int(m['critical_posts']):
                bad('STUDY', f'{b}: critical_posts differs from the study\'s member_table.tsv')
            else:
                ok += 1
        for c in ('every_handle_finished', 'accounts_collected'):
            if c in m:
                if study['table'][b][c] != m[c]:
                    bad('STUDY', f'{b}: {c} differs from the study\'s member_table.tsv')
                else:
                    ok += 1
    for f in S['fixed']:
        src = f['source']
        if src.startswith(('X1 ', 'X2 ')):
            url = re.search(r'https://\S+', src).group(0)
            p = study['posts'].get((src[:3], url))
            table = 'posts_all.tsv' if src.startswith('X1 ') else 'window2/posts_all.tsv'
            if p is None:
                bad('STUDY', f"{f['id']}: the post {url} is not in the study's {table}")
            elif f['kind'] == 'quotation' and norm(f['value']) not in norm(p['text']):
                bad('STUDY', f"{f['id']}: the quoted words are not in the post's text in the study's {table}")
            elif f['kind'] == 'date' and f['value'] != p['date']:
                bad('STUDY', f"{f['id']}: {f['value']} is not the post's date {p['date']}")
            else:
                ok += 1
        elif src.startswith(('S6 ', 'S7 ', 'S12 ', 'S14 ')):
            hay, what = {'S6 ': (study['readme'], 'README.md'), 'S7 ': (study['methods'], 'METHODS.md'),
                         'S12': (study['data_md'], 'DATA.md'), 'S14': (study.get('replay_text', ''), 'data/money/employee_lines.tsv')}[src[:3]]
            words = norm(f['source_words'].replace('[', '').replace(']', '').replace('(data/coding/CODEBOOK.md)', ''))
            if src.startswith('S14 '):
                words = norm(f['source_words'])
            if words and words not in hay:
                bad('STUDY', f"{f['id']}: its source words are not in the study's {what}")
            elif words:
                ok += 1
    # the member's lines, carried in record/, are the study's own lines, byte for byte
    for key, raw, col in (('gift_raw', 'frozen_raw', 'bioguide'), ('replay_raw', 'replay_raw', 'member_key')):
        if S.get(key) is None:
            continue
        mine = [ln for ln in S[key] if ln]
        head = study[raw][0]
        i = head.split('\t').index(col)
        want_keys = {ln.split('\t')[i] for ln in mine[1:]}
        theirs = [head] + [ln for ln in study[raw][1:] if ln and ln.split('\t')[i] in want_keys]
        if mine != theirs:
            bad('STUDY', f"record/{'gift_lines' if key == 'gift_raw' else 'replay_lines'}.tsv: its lines are not the study's lines for {sorted(want_keys)}")
        else:
            ok += 1
    ok += compare_post_shape(S, study, bad)
    return ok


def post_shape(text, words):
    """Where the quoted words stand in the post's text: the phrase LIMITS.md must use for it."""
    lines = [norm(x) for x in text.split('\n') if x.strip()]
    nt, w = norm(text), norm(words)
    i = nt.find(w)
    if i < 0:
        return None
    before, after = nt[:i].strip(), nt[i + len(w):].strip()
    link_only = re.fullmatch(r'(https://t\.co/\S+\s*)+', after) is not None
    sentences = lambda t: len([x for x in re.split(r'(?<=[.!?])\s+', t) if x.strip()])  # noqa: E731
    if not before and after:
        return 'is the opening of the post'
    if before and not after:
        for k in range(1, len(lines) + 1):
            if ' '.join(lines[-k:]) == w:
                return f"the last {NUMWORD[k]} of the post's {NUMWORD[len(lines)]} lines, joined by a space; nothing follows them"
        return 'are the end of the post'
    if before and link_only:
        return f'are its closing sentence; {NUMWORD[sentences(before)]} sentence before them and a link after them are left out'
    return f'is {len(words.split())} words from the middle of the post'


def compare_post_shape(S, study, bad):
    """POST: for the quoted words of the member's post (X1.words), where they stand in the post's text in the study's table, said
    in LIMITS.md; where they stand in the middle, the words LIMITS.md quotes as the post's opening (L_POST_OPEN) are all that
    stands before them."""
    ok = 0
    q = next((f for f in S['fixed'] if f['id'] == 'X1.words'), None)
    if q is None or not S['limits']:
        return 0
    url = re.search(r'https://\S+', q['source']).group(0)
    p = study['posts'].get(('X1 ', url))
    if p is None:
        return 0
    phrase = post_shape(p['text'], q['value'])
    if phrase is None or not limits_has(S, phrase):
        bad('POST', f'LIMITS.md does not say where the quoted words stand in the post: {phrase!r}')
    else:
        ok += 1
    op = next((f for f in S['fixed'] if f['id'] == 'L_POST_OPEN'), None)
    if op is not None:
        nt = norm(p['text'])
        if nt[:nt.find(norm(q['value']))].strip() != norm(op['value']):
            bad('POST', 'the words LIMITS.md gives as the opening of the post are not all that stands before the quotation')
        else:
            ok += 1
    S['post_line'] = f'post: {phrase}'
    return ok


def plant(S, study):
    """Each fault: (name, expected code, needs the study's tables, mutate)."""
    named = S['named'][0]
    key = named['key']
    els = S['elements']
    F = []

    def edit_drawn(S2, old, new):
        n = 0
        for e in S2['elements']:
            if old in e['text']:
                e['text'] = e['text'].replace(old, new)
                n += 1
        S2['html'] = S2['html'].replace(old, new)
        if not n:
            raise SystemExit(f'plant: {old!r} is not drawn')

    a_old = recount(S)['keys'][key]['amount']
    a_new = a_old[:-1] + str((int(a_old[-1]) + 1) % 10)
    F.append((f'{named["drawn_name"]}\'s drawn amount changed ({a_old} to {a_new}) in elements.tsv and the page', 'AMOUNT', False,
              lambda S2: edit_drawn(S2, a_old, a_new)))

    def raise_table(S2):
        m = next(m for m in S2['members'] if m['bioguide'] == named['bioguide'])
        m[named['column']] = f"{Decimal(m[named['column']]) + 1:.2f}"
    F.append((f'{named["drawn_name"]}\'s amount in the members\' table raised by $1, the drawn amount left as it is', 'AMOUNT', False, raise_table))
    surname = named['drawn_name'].split()[-1]
    s_new = surname[:-1] + ('x' if surname[-1] != 'x' else 'y')
    F.append((f'{named["drawn_name"]}\'s drawn surname changed ({surname} to {s_new}) in elements.tsv and the page', 'NAME', False,
              lambda S2: edit_drawn(S2, surname, s_new)))
    foot = next(e for e in els if e['element_id'] == 'foot2')

    def page_only(S2):
        S2['html'] = S2['html'].replace('Sources:', 'Source:', 1)
    F.append(("the page's source line changed in figure.html only (Sources: to Source:)", 'PAGE', False, page_only))
    assert foot

    def committee(S2):
        m = next(m for m in S2['members'] if m['bioguide'] == named['bioguide'])
        m['committee'] = m['committee'] + ' Subcommittee'
    F.append((f'{named["drawn_name"]}\'s committee changed in the members\' table', 'ROLE', False, committee))
    cited = {x.strip() for e in els for x in e['rests_on'].split(';')}
    day = next((f for f in S['fixed'] if f['kind'] == 'date' and f['id'].endswith('.day') and f['id'] in cited), None)
    if day:
        d_old = day['printed']
        d_new = re.sub(r'\d+$', lambda m: str(int(m.group(0)) % 28 + 1), d_old)

        def date_fault(S2):
            f = next(f for f in S2['fixed'] if f['id'] == day['id'])
            f['printed'] = d_new
            edit_drawn(S2, d_old, d_new)
        F.append((f'the drawn day of {day["id"]} changed ({d_old} to {d_new}) in its row, elements.tsv and the page', 'DATE', False, date_fault))
    if any(t['test'] == 'max_strict' for t in S['tests']):
        k = next(t for t in S['tests'] if t['test'] == 'max_strict')['arguments']
        top = next(n for n in S['named'] if n['key'] == k)

        def overtake(S2):
            other = next(m for m in S2['members'] if m['in_study'] == 'yes' and m['bioguide'] != top['bioguide'] and Decimal(m[top['column']]) > 0)
            mine = next(m for m in S2['members'] if m['bioguide'] == top['bioguide'])
            other[top['column']] = f"{Decimal(mine[top['column']]) + 1:.2f}"
        F.append((f'another member\'s amount in the members\' table set $1 above {top["drawn_name"]}\'s', 'WORD', False, overtake))
    if any(e['kind'] == 'count' for e in els):
        e0 = next(e for e in els if e['kind'] == 'count' and re.search(r'\d+ of \d+', e['text']))
        c_old = re.search(r'(\d+) of (\d+)', e0['text']).group(0)
        a, b2 = c_old.split(' of ')
        c_new = f'{int(a) + 1} of {b2}'
        F.append((f'a drawn count changed ({c_old} to {c_new}) in elements.tsv and the page', 'COUNT', False,
                  lambda S2: edit_drawn(S2, c_old, c_new)))
    if S['tests']:
        t0 = next((t for t in S['tests'] if t['test'] != 'notice'), S['tests'][0])

        def drop_test(S2):
            S2['tests'] = [t for t in S2['tests'] if t is not t0 and not (t['where'] == t0['where'] and t['word'] == t0['word'])]
        F.append((f"the word test for {t0['word']!r} at {t0['where']} taken out of record/word_tests.tsv", 'WORD', False, drop_test))
    title = next((f for f in S['fixed'] if f['kind'] == 'title'), None)
    if title:
        k = title['id'].split('.')[0]
        bg = next(n['bioguide'] for n in S['named'] if n['key'] == k)

        def title_fault(S2):
            m = next(m for m in S2['members'] if m['bioguide'] == bg)
            m['title'] = 'Ranking Member'
        F.append((f"{k.title()}'s title in the members' table changed (Chair to Ranking Member)", 'ROLE', False, title_fault))

    def party(S2):
        m = next(m for m in S2['members'] if m['bioguide'] == named['bioguide'])
        m['party'] = 'D' if m['party'] == 'R' else 'R'
    F.append((f'{named["drawn_name"]}\'s party letter changed in the members\' table', 'STUDY', True, party))
    q = next((f for f in S['fixed'] if f['id'] == 'X1.words'), None) or next(f for f in S['fixed'] if f['id'] == 'Q_CAUTION')
    w_old = q['value'].split()[1]
    w_new = w_old + 's'

    def quote_fault(S2):
        f = next(f for f in S2['fixed'] if f['id'] == q['id'])
        f['value'] = f['value'].replace(w_old, w_new, 1)
        f['source_words'] = f['source_words'].replace(w_old, w_new, 1)
    F.append((f'a word of the quotation {q["id"]} changed ({w_old} to {w_new}) in record/fixed_rows.tsv', 'STUDY', True, quote_fault))
    if any(e['text'] == 'NO GAP' for e in S['elements']):
        def move_posts(S2):
            col = S2['named'][0]['column']
            for m in S2['members']:
                if m['in_study'] == 'yes' and Decimal(m[col]) == 0 and int(m['critical_posts']) > 0:
                    m['critical_posts'] = '0'
                    if gap_figures(S2)['p'] <= 0.05:
                        break
        F.append(("posts counted as critical taken from members without an amount, one at a time, until Fisher's p is 0.05 or less, "
                  "in the members' table", 'GAP', False, move_posts))
    if S['limits'] and S['other']:
        o0 = S['other'][0]

        def other_fault(S2):
            o = next(o for o in S2['other'] if o['id'] == o0['id'])
            o['value'] = str(Decimal(o['value']) + 1) if re.fullmatch(r'[\d.]+', o['value']) else o['value']
        F.append((f"{o0['id']}: its value in record/other_tables.tsv raised by $1 ({o0['value']})", 'REPO', True, other_fault))
        v0 = '$' + f"{Decimal(o0['value']):,.2f}"

        def limits_fault(S2):
            S2['limits'] = [ln.replace(v0, '$' + f"{Decimal(o0['value']) + 1:,.2f}") for ln in S2['limits']]
        F.append((f'the amount {v0} changed in LIMITS.md', 'LIMITS', False, limits_fault))
    if S['limits'] and S['diffs']:
        def diff_fault(S2):
            S2['diffs'] = S2['diffs'][:-1]
        F.append(('one line taken out of differences_from_the_study.tsv', 'LIMITS', False, diff_fault))
    if S['fec']:
        c = next(r for r in S['fec'] if r['role_in_this_check'].startswith('control') and int(r['lines_in_this_answer']))
        dl = next(r for r in S['fec'] if r['role_in_this_check'] == 'outside the study')

        def fec_amount(S2):
            a = S2['fec_answers'][c['saved_answer']]['answer']['results'][0]
            a['contribution_receipt_amount'] = a['contribution_receipt_amount'] + 1
        F.append((f"one receipt raised by $1 in the control's saved answer {c['saved_answer']}", 'FEC', False, fec_amount))

        def fec_delegate(S2):
            r = next(r for r in S2['fec'] if r['saved_answer'] == dl['saved_answer'])
            r['lines_in_this_answer'] = '1'
            ctrl = S2['fec_answers'][c['saved_answer']]['answer']['results'][0]
            S2['fec_answers'][dl['saved_answer']]['answer']['results'].append(copy.deepcopy(ctrl))
            r['usd_in_this_answer'] = str(ctrl['contribution_receipt_amount'])
            r['first_date'] = r['last_date'] = ctrl['contribution_receipt_date'][:10]
        F.append((f"a receipt with employer Anthropic put into the delegate's answer {dl['saved_answer']} and its line", 'FEC', False, fec_delegate))
    qr = next((f for f in S['fixed'] if f['kind'] == 'quotation' and f['id'] == 'X1.words'), None) or next(f for f in S['fixed'] if f['kind'] == 'quotation')

    def printed_fault(S2):
        f = next(f for f in S2['fixed'] if f['id'] == qr['id'])
        f['printed'] = f['printed'] + ' more'
    F.append((f"the printed cell of the quotation row {qr['id']} given one more word in record/fixed_rows.tsv, its value left as it is", 'QUOTE', False, printed_fault))
    lq = next((f for f in S['fixed'] if f['id'].startswith('L_')), None)
    if lq and S['limits']:
        w0 = norm(lq['printed']).split()[0]

        def l_fault(S2):
            f = next(f for f in S2['fixed'] if f['id'] == lq['id'])
            f['printed'] = f['printed'].replace(w0, w0 + 'x', 1)
        F.append((f"a word of the row {lq['id']} changed ({w0} to {w0}x) in record/fixed_rows.tsv, LIMITS.md left as it is", 'LIMITS', False, l_fault))
    if S['gift_lines']:
        g0 = next(l for l in S['gift_lines'] if l['bioguide'] == named['bioguide'])
        k_new = 'leadership PAC' if g0['kind'] != 'leadership PAC' else 'campaign committee'

        def kind_fault(S2):
            l = next(l for l in S2['gift_lines'] if l['bioguide'] == named['bioguide'])
            l['kind'] = k_new
        F.append((f"the kind of one of {named['drawn_name']}'s lines changed ({g0['kind']} to {k_new}) in record/gift_lines.tsv", 'KIND', False, kind_fault))
    if S['shares']:
        mk0 = sorted(S['shares'])[0]

        def share_fault(S2):
            r = S2['shares'][mk0][0]
            r['share_usd'] = f"{Decimal(r['share_usd']) + 1:.2f}"
        F.append((f'one share raised by $1 in record/jfc_shares/shares_{mk0}.tsv', 'SHARES', False, share_fault))
    if S['replay_lines']:
        def replay_fault(S2):
            i = next(i for i, r in enumerate(S2['replay_lines']) if r['company'] == 'anthropic')
            del S2['replay_lines'][i]
        F.append(("one line of Anthropic's employees taken out of record/replay_lines.tsv", 'LINES', False, replay_fault))
    if S['fec'] and any(x.get('memo_code') == 'X' for r in S['fec'] for x in S['fec_answers'][r['saved_answer']]['answer']['results']):
        cm = next(r for r in S['fec'] if any(x.get('memo_code') == 'X' for x in S['fec_answers'][r['saved_answer']]['answer']['results']))

        def memo_fault(S2):
            x = next(x for x in S2['fec_answers'][cm['saved_answer']]['answer']['results'] if x.get('memo_code') == 'X')
            x['memo_code'] = None
            x['line_number_label'] = 'Contributions From Individuals/Persons Other Than Political Committees'
        F.append((f"one memo line of the control's answer {cm['saved_answer']} made a contribution from an individual", 'FEC', False, memo_fault))
    if S['fec2']:
        cr = next(r for r in S['fec2'] if r['what_was_asked'] == "the committee's record")

        def fec2_fault(S2):
            S2['fec2_answers'][cr['saved_answer']]['answer']['results'][0]['candidate_ids'] = ['H0XX00000']
        F.append((f"the candidate id in the saved committee record {cr['saved_answer']} changed", 'FEC', False, fec2_fault))
    if S['members'] and 'every_handle_finished' in S['members'][0]:
        col0 = named['column']

        def extra_fault(S2):
            m = next(m for m in S2['members'] if m['in_study'] == 'yes' and Decimal(m[col0]) == 0 and Decimal(m['anthropic_pac']) == 0
                     and Decimal(m['anthropic_lobbyist']) == 0)
            m['anthropic_pac'] = '1000.00'
        F.append(("a gift from Anthropic's PAC given to a member without one in the members' table", 'LIMITS', False, extra_fault))
    if any(t['test'] == 'sum_all' for t in S['tests']):
        e_sum = next(e for e in els if 'COM.sum' in [x.strip() for x in e['rests_on'].split(';')])
        s_old = re.search(r'\$[\d,]+', e_sum['text']).group(0)
        s_new = s_old[:-1] + str((int(s_old[-1]) + 1) % 10)
        F.append((f'the drawn sum changed ({s_old} to {s_new}) in elements.tsv and the page', 'WORD', False, lambda S2: edit_drawn(S2, s_old, s_new)))
    if any(f['id'] == 'X1.words' for f in S['fixed']):
        def post_fault(S2):
            for p in S2['_study']['posts'].values():
                p['text'] = 'A line put first.\n' + p['text']
        F.append(("a line put before the post's text in the study's posts table", 'POST', True, post_fault))
    if any(m['in_study'] != 'yes' for m in S['members']):
        def seat_fault(S2):
            st2 = S2['_study']
            st2['seats'] = [x for x in st2['seats'] if not (x['committee_code'] == 'FA00' and x['bioguide_if_the_page_gives_it'] == named['bioguide'])]
        F.append((f"{named['drawn_name']}'s seat taken out of the study's seats.tsv", 'SEATS', True, seat_fault))
    return F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    a = ap.parse_args()
    S, study = load(Path(a.dir))
    P, ok, nwords = compare(S, study)
    for code, msg in P:
        print(f'PROBLEM {code}: {msg}')
    not_compared = [e['element_id'] for e in S['elements'] if not e['rests_on'].strip()]
    print(f'compared: {ok} comparisons ok; drawn strings resting on record rows {len(S["elements"]) - len(not_compared)} of '
          f'{len(S["elements"])}; fixed words compared with no table: {", ".join(not_compared)}')
    print(f'words every/only/none/nobody/most/largest/biggest/first/all/anyone outside quotation marks and backticks: {nwords}, each with its test in record/word_tests.tsv')
    if S.get('gap_line'):
        print(S['gap_line'] + (' (more than 0.05: the row stands)' if not any(c == 'GAP' for c, _ in P) else ''))
    for ln in S.get('kind_lines', []):
        print('by kind of committee: ' + ln)
    for k in ('lines_line', 'control_split', 'fec2_line', 'post_line'):
        if S.get(k):
            print(S[k])
    caught = 0
    faults = [f for f in plant(S, study) if study is not None or not f[2]]
    for name, code, _need, fn in faults:
        S2 = copy.deepcopy(S)
        S2['_study'] = copy.deepcopy(study)
        try:
            fn(S2)
            st2 = S2.pop('_study')
            P2, _, _ = compare(S2, st2)
            hit = any(c == code for c, _ in P2)
        except Exception as e:  # noqa: BLE001  a crash is not a fault caught
            print(f'planted: {name}: the script stopped ({type(e).__name__}); counted as not caught')
            hit = False
        print(f'planted: {name} (must be rejected as {code}): {"rejected" if hit else "NOT REJECTED"}')
        caught += hit
    skipped = len(plant(S, study)) - len(faults)
    tail = f"the study's tables compared: {'yes' if study is not None else f'no (not in the repository tree; {skipped} planted faults that need them not run)'}"
    status = 'PASS' if not P and caught == len(faults) else 'FAIL'
    print(f'check: {status} (real-run problems {len(P)}; planted faults rejected {caught} of {len(faults)}; {tail})')
    raise SystemExit(0 if status == 'PASS' else 1)


if __name__ == '__main__':
    main()
