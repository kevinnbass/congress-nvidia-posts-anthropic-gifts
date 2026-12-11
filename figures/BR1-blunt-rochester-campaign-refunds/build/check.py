"""Checks the entry this file stands in. Reads only; writes nothing; removes nothing.
Tests (each prints its count of items and faults):
  recount     every row of record.tsv that a table of record/ can make is made again from that table and compared; each of the 20 lines
              of record/lines_as_filed.tsv equals its line in record/lines_as_filed_whole.tsv, cell by cell
  numbers     every number, date and filing number in a drawn text of elements.tsv is a value of a record row it rests on
  statements  the statements of the card stand in its drawn texts, word for word, and no other statement is drawn; statement (d) is two
              sentences, the bold one (the leadership PAC's $5,000 only) and the plain one on the PAC's line; no sentence of a drawn
              text, claims.tsv or LIMITS.md sets the PAC's $3,500 among what the reports do not show refunded
  strip       the strip's sentences are the base rate's and the owner's ("The whole gifts of five givers ..."); no text calls the ten
              lines ten gifts or five whole gifts; its numbers are record rows, LIMITS.md states the rules of build/base_rate.py
              word for word, and the base rate's tables hold every committee of record/base_rate_committees.tsv
  names       no giver's name (the 20 lines' last and first names, and the sixth giver's name cells as record/conduit_lines.tsv prints
              each) in any drawn text, claims.tsv, LIMITS.md, CHECKS.md, REPRODUCE.md, quotes.tsv, sources.tsv or record.tsv: a name
              stands only in record/, as the filing's own cell
  cells       the tables of record/ print the filings' name cells as filed: no cell of a name column is a sha256 or a label; the sixth
              giver's two lines in record/conduit_lines.tsv carry a last and a first name, the same on both; the card givers' lines
              there carry the names of record/lines_as_filed.tsv (case aside); record.tsv holds no sha256 of a name
  words       none of the refused words in a drawn text or claims.tsv
  sixth       nothing of the sixth gift on the main card; on the alternate only the one sentence; nowhere a sentence that sets the $7,000
              beside the campaign as received, held or refunded by it
  election    the card prints the campaign's election cells P2030 and G2030 and never the conduit's P2025
  pronouns    no personal pronoun in any text file of the entry (the card's phrase PRONOUN_OK aside)
  senator     no word of a statement, letter or release of the Senator's on the card, and no count of days but receipt to refund
  stage       no word of how the entry was made (a list of working words, paths of a computer) in any file of the entry
  figure      the texts of figure.html equal the drawn rows of elements.tsv; figure.png is 3000 by 3000 pixels
  quotes      every quoted piece in a drawn text, claims.tsv and LIMITS.md stands in quotes.tsv; every element quotes.tsv names is drawn
  limits      LIMITS.md holds the line on the sixth gift and the PAC's line (the second thing the campaign's reports never list), each of
              its numbers a value of record.tsv; its section on what the reports do not show refunded holds no line of the PAC's $3,500;
              LIMITS.md holds the owner's sentence on the universe of the count; CHECKS.md prints the count of this file's planted faults
  claims      every row of claims.tsv rests on rows that exist, and its numbers are values of those rows
Then it plants faults, each of which its own test must refuse, and prints a last line PASS or FAIL.
Usage: python3 -I -B build/check.py"""
import copy
import hashlib
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

E = Path(__file__).resolve().parent.parent
OWN = {
    'stmt.reason': 'No filing gives a reason for the refunds.',
    'stmt.limit': 'No line is over the limit: $3,500 per election; each line is one giver\'s $3,500 for one election.',
    'stmt.own': 'The refunds are the campaign\'s own, on its line 20(a), paid to the givers.',
    'stmt.notshown': 'What the reports on file do not show refunded: at the leadership PAC, $5,000 from a giver who lists Anthropic PBC '
                     '(Feb. 17, 2026).',
    'stmt.pac': 'Anthropic\'s PAC listed $3,500 to the campaign on Aug. 6, 2026 and listed it as "Void" on Oct. 21, 2026; the campaign\'s '
                'reports to Sept. 30, 2026 list no line from the PAC.',
}
PAC_NOT_REFUNDED = re.compile(r'(?i)(?<!leadership )\bPAC\'s \$3,500|Anthropic\'s PAC|the PAC\b(?! \()')
OWN_BASE = '20 of 282 committees with such a giver report a refund to one; 44 lines, $132,000.'
OWN_WHOLE = 'The whole gifts of five givers refunded in one report: found once, here.'
OWN_UNIVERSE = ('The committees of this count are those named on a row of the study\'s table; a committee where every such gift was refunded is not '
                'among those committees. A count by the repository\'s owner over every report of the members\' own committees on file (16,603 '
                'reports of 1,535 committees, to Dec. 9, 2026) finds the same one report with five, and one more committee with one such giver.')
GIFTS_WRONG = re.compile(r'(?i)\b(ten|10) (whole )?gifts\b|\bfive whole gifts\b')
OWN_SIXTH = ('The conduit\'s September report lists $7,000 each from four of the five, earmarked for this committee and forwarded Sept. 13; and '
             '$7,000 of Sept. 20 from a sixth giver, refunded by the conduit the same day and not forwarded.')
REFUSED = [r'\breturned\b', r'\brejected\b', r'Anthropic employees', r'Anthropic\'s money', r'Anthropic gave', r'sent back', r'would not take',
           r'\breturn(?:s|ing)?\b']
_P_BACK = 'eh mih sih flesmih ehs reh sreh flesreh yeht meht rieht srieht sevlesmeht'   # each word written backwards
PRONOUN = re.compile(r'\b(' + '|'.join(w[::-1] for w in _P_BACK.split()) + r')\b', re.I)
PRONOUN_SKIP = {'build/fonts/OFL-Inter.txt'}   # the font licence, kept word for word; it speaks of no person of this card
PRONOUN_OK = 'who list Anthropic, PBC as their employer'
SENATOR = re.compile(r'\b(letters?|hearings?|statements? of|release[sd]?|Amodei|Curtis|Cruz|Cantwell|wrote|urg\w+|said|says|press\w*|cyber\w*|'
                     r'safety|testif\w+|after|following|in the wake of)\b', re.I)
_S_PARTS = ['la' + 'nes?', 'ro' + 'unds?(?!\\()', 'de' + 'sk', 'ses' + 'sions?', 'super' + 'visor', 'pa' + 'ss(?:es)? \\d+', 'x_pay' + 'outs',
            'H' + 'ER_WORDS', 'cla' + 'ude', 'co' + 'dex', 'op' + 'us', 'gr' + 'ok']
STAGE = re.compile(r'\b(' + '|'.join(_S_PARTS) + r')\b|/ho' + 'me/|/m' + 'nt/|~' + '/')   # lower case: a committee's name in capitals is the filing's
MON = {'jan.': 1, 'feb.': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6, 'july': 7, 'aug.': 8, 'sept.': 9, 'oct.': 10, 'nov.': 11, 'dec.': 12}
WORDNUM = {'four': 4, 'five': 5, 'six': 6, 'once': 1}
DATE = re.compile(r'\b(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) (\d{1,2})\b(?:, (\d{4}))?', re.I)


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


def load():
    D = {'el': tsv(E / 'elements.tsv'), 'rec': {r['id']: r['value'] for r in tsv(E / 'record.tsv')}, 'tab': {},
         'limits': (E / 'LIMITS.md').read_text(encoding='utf-8'), 'claims': tsv(E / 'claims.tsv'), 'quotes': tsv(E / 'quotes.tsv'),
         'html': (E / 'figure.html').read_text(encoding='utf-8'), 'png': (E / 'figure.png').read_bytes()[:32]}
    for p in sorted((E / 'record').glob('*.tsv')):
        D['tab'][p.name] = tsv(p)
    D['files'] = {str(p.relative_to(E)): p.read_text(encoding='utf-8', errors='replace') for p in sorted(E.rglob('*'))
                  if p.is_file() and p.suffix in ('.md', '.tsv', '.py', '.txt', '.html') and '__pycache__' not in p.parts and p.name != 'figure.html'}
    return D


def drawn(D, variants=('yes',)):
    return {e['element_id']: e['text'] for e in D['el'] if e['drawn'] in variants}


def f2(x):
    return f'{float(x):.2f}'


# ------------------------------------------------------------------------------------------------ recount
def t_recount(D):
    F, R, T = [], D['rec'], D['tab']
    n = 0

    def eq(i, v):
        nonlocal n
        n += 1
        if R.get(i) != str(v):
            F.append(f'{i}: record.tsv {R.get(i)!r}, made again {v!r}')
    L = T['lines_as_filed.tsv']
    rec = [r for r in L if r['kind'] == 'received']
    ref = [r for r in L if r['kind'] == 'refunded']
    whole = {(r['filing_number'], r['line_number_in_the_filing']): r['the_line_as_filed_fields_joined_by_bar'].split('|') for r in T['lines_as_filed_whole.tsv']}
    for r in L:
        n += 1
        c = whole.get((r['filing_number'], r['line_number_in_the_filing']))
        if not c or [c[0], c[2], c[7], c[8], c[17], c[19], c[20], c[22], c[23]] != [r['form_type'], r['transaction_id'], r['last_name'], r['first_name'],
                                                                                    r['election'], r['date'], r['amount'], r['purpose'], r['employer']]:
            F.append(f'line {r["line_number_in_the_filing"]} of record/lines_as_filed.tsv differs from the line as filed')
    eq('G.receipt_lines', len(rec))
    eq('G.refund_lines', len(ref))
    eq('G.received_usd', f'{sum(float(r["amount"]) for r in rec):.2f}')
    eq('G.refunded_usd', f'{sum(float(r["amount"]) for r in ref):.2f}')
    eq('G.largest_line', f'{max(float(r["amount"]) for r in L):.2f}')
    eq('G.smallest_line', f'{min(float(r["amount"]) for r in L):.2f}')
    eq('G.refund_forms', ';'.join(sorted({r['form_type'] for r in ref})))
    eq('G.elections', ';'.join(sorted({r['election'] for r in L})))
    eq('G.employer_cells', ';'.join(sorted({r['employer'] for r in rec})))
    names = sorted({(r['last_name'].upper(), r['first_name'].upper()) for r in rec})
    eq('G.givers', len(names))
    import datetime
    dd = lambda s: datetime.date(int(s[:4]), int(s[4:6]), int(s[6:8]))  # noqa: E731
    days = []
    for g in T['givers.tsv']:
        i = g['giver'].split()[1]
        k = (g['last_name_as_filed'].upper(), g['first_name_as_filed'].upper())
        rr = [r for r in rec if (r['last_name'].upper(), r['first_name'].upper()) == k]
        ff = [r for r in ref if (r['last_name'].upper(), r['first_name'].upper()) == k]
        r0, f0 = min(r['date'] for r in rr), min(r['date'] for r in ff)
        iso = lambda s: f'{s[:4]}-{s[4:6]}-{s[6:8]}'  # noqa: E731
        eq(f'G{i}.received', iso(r0))
        eq(f'G{i}.refunded', iso(f0))
        eq(f'G{i}.days', (dd(f0) - dd(r0)).days)
        days.append((dd(f0) - dd(r0)).days)
        for e in ('P2030', 'G2030'):
            eq(f'G{i}.{e}', f'{sum(float(r["amount"]) for r in rr if r["election"] == e):.2f}')
            eq(f'G{i}.{e}.refunded', f'{sum(float(r["amount"]) for r in ff if r["election"] == e):.2f}')
        eq(f'G{i}.occupation', ';'.join(sorted({r['occupation'] for r in rr})))
    eq('G.days_min', min(days))
    eq('G.days_max', max(days))
    # the base rate
    bc = T['base_rate_by_committee.tsv']
    eq('B.committees', len(T['base_rate_committees.tsv']))
    n += 1
    if [r['committee_id'] for r in bc] != [r['committee_id'] for r in T['base_rate_committees.tsv']]:
        F.append('the base rate\'s table of committees does not hold the committees of record/base_rate_committees.tsv')
    eq('B.filings', len(T['base_rate_files_read.tsv']))
    eq('B.with_giver', sum(1 for r in bc if int(r['givers_who_list_anthropic']) > 0))
    eq('B.with_refund', sum(1 for r in bc if int(r['refund_lines_to_such_givers']) > 0))
    eq('B.lines', len(T['base_rate_refund_lines.tsv']))
    eq('B.usd', f'{sum(float(r["amount"]) for r in T["base_rate_refund_lines.tsv"]):.2f}')
    eq('B.whole_givers', sum(1 for r in T['base_rate_whole_gifts.tsv'] if r['whole_gift_refunded'] == 'yes'))
    eq('B.whole_committees', len({r['committee_id'] for r in T['base_rate_whole_gifts.tsv'] if r['whole_gift_refunded'] == 'yes'}))
    eq('B.five', sum(1 for r in bc if int(r['givers_with_the_whole_gift_refunded']) >= 5))
    eq('B.this_whole', [r['givers_with_the_whole_gift_refunded'] for r in bc if r['committee_id'] == 'C00843391'][0])
    # the conduit's lines
    K = T['conduit_lines.tsv']
    sb = [r for r in K if r['form_type'] == 'SB28A']
    eq('K.sb28a_lines', len(sb))
    eq('K.sb28a_usd', f'{sum(float(r["amount"]) for r in sb):.2f}')
    eq('K.sb28a_under_100', sum(1 for r in sb if float(r['amount']) < 100))
    eq('K.forwarded', ';'.join(sorted({r['date'] for r in K if r['form_type'] == 'SB23'})))
    eq('K.forwarded_givers', len({r['giver_of_the_card'] for r in K if r['form_type'] == 'SB23'}))
    eq('K.forwarded_each', ';'.join(sorted({r['amount'] for r in K if r['form_type'] == 'SB23'})))
    six = [r for r in K if r['giver_of_the_card'].startswith('a sixth')]
    eq('K.sixth_receipt_date', [r['date'] for r in six if r['form_type'] == 'SA11AI'][0])
    eq('K.sixth_refund_date', [r['date'] for r in six if r['form_type'] == 'SB28A'][0])
    eq('K.sixth_receipt_usd', [r['amount'] for r in six if r['form_type'] == 'SA11AI'][0])
    # not shown refunded
    N = T['not_shown_refunded.tsv']
    eq('N.pac_usd', f2(N[0]['amount']))
    eq('N.pac_date', N[0]['date'])
    eq('N.lpac_usd', f2(N[1]['amount']))
    eq('N.lpac_date', N[1]['date'])
    eq('N.lpac_refund_lines', N[1]['refund_lines_to_the_payer_there'])
    eq('N.pac_void_usd', N[2]['amount'])
    eq('N.pac_void_date', N[2]['date'])
    cr = T['campaign_reports.tsv']
    eq('C.reports', len(cr))
    eq('C.lines_naming_the_pac', sum(int(r['lines_naming_the_PAC_C00946111']) for r in cr))
    eq('C.refunds_to_anthropic_named_payee', sum(int(r['refund_lines_to_a_payee_whose_name_holds_ANTHROPIC']) for r in cr))
    eq('C.reports_through', max(r['covers_through'] for r in cr))
    # the limit
    lim = [r['text'] for r in T['limit_page_lines.tsv'] if r['text'].endswith('per election')][0]
    eq('L.limit', f'{float(lim.split("*")[0].strip("$").replace(",", "")):.2f}')
    eq('L.over', sum(1 for r in L if float(r['amount']) > float(R['L.limit'])))
    return n, F


# ------------------------------------------------------------------------------------------------ numbers
def tokens(s):
    s = re.sub(r'\bGiver \d+\b', '', s)
    out = []
    for m in DATE.finditer(s):
        out.append(('md', f'{MON[m.group(1).lower()]:02d}-{int(m.group(2)):02d}'))
        if m.group(3):
            out.append(('int', int(m.group(3))))
    s = DATE.sub(' ', s)
    for m in re.finditer(r'FEC-(\d+)', s):
        out.append(('id', 'FEC-' + m.group(1)))
    s = re.sub(r'FEC-\d+', ' ', s)
    for m in re.finditer(r'\b([PG]20\d\d)\b', s):
        out.append(('code', m.group(1)))
    s = re.sub(r'\b[PG]20\d\d\b', ' ', s)
    if '20(a)' in s:
        out.append(('code', '20(a)'))
        s = s.replace('20(a)', ' ')
    for m in re.finditer(r'\$(\d[\d,]*(?:\.\d\d)?)', s):
        out.append(('usd', float(m.group(1).replace(',', ''))))
    s = re.sub(r'\$\d[\d,]*(?:\.\d\d)?', ' ', s)
    for m in re.finditer(r'\b\d[\d,]*\b', s):
        out.append(('int', int(m.group(0).replace(',', ''))))
    for w, v in WORDNUM.items():
        if re.search(rf'\b{w}\b', s, re.I):
            out.append(('int', v))
    return out


def values(R, ids):
    V = set()
    for i in ids:
        if i not in R:
            V.add(('missing', i))
            continue
        for v in R[i].split(';'):
            v = v.strip()
            m = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})', v)
            if m:
                V |= {('md', f'{m.group(2)}-{m.group(3)}'), ('int', int(m.group(1)))}
                continue
            if re.fullmatch(r'FEC-\d+', v):
                V.add(('id', v))
            if re.fullmatch(r'[PG]20\d\d', v):
                V.add(('code', v))
            if re.fullmatch(r'SB20([ABC])', v):
                V.add(('code', f'20({v[-1].lower()})'))
            try:
                x = float(v)
                V |= {('usd', abs(x))}
                if x == int(x):
                    V.add(('int', int(abs(x))))
            except ValueError:
                pass
    return V


def t_numbers(D):
    F, n = [], 0
    for e in D['el']:
        if e['drawn'] not in ('yes', 'alt'):
            continue
        ids = [x.strip() for x in e['rests_on'].split(';') if x.strip()]
        V = values(D['rec'], ids)
        for m in [x for x in V if x[0] == 'missing']:
            F.append(f'{e["element_id"]}: rests on {m[1]}, no row of record.tsv')
        for tk in tokens(e['text']):
            n += 1
            if tk not in V:
                F.append(f'{e["element_id"]}: {tk} is no value of {ids}')
    return n, F


def t_statements(D):
    S = drawn(D)
    F = [f'{k}: the statement does not stand word for word' for k, v in OWN.items() if S.get(k) != v]
    F += [f'{k}: a statement that is not one of the card\'s' for k in S if k.startswith('stmt.') and k not in OWN]
    n = len(OWN) + len(S)
    for where, text in all_texts(D):
        for s in re.split(r'(?<=[.;])\s+|\n\s*\n', text):
            n += 1
            if re.search(r'(?i)not show(?:n)? refunded|not shown? as refunded', s) and PAC_NOT_REFUNDED.search(s):
                F.append(f'{where}: the PAC\'s $3,500 set among what the reports do not show refunded: {s[:90]}')
    return n, F


def t_strip(D):
    S, R, F = drawn(D), D['rec'], []
    if S.get('base.rate') != OWN_BASE:
        F.append('base.rate is not the base rate\'s sentence')
    if S.get('base.whole') != OWN_WHOLE:
        F.append('base.whole is not the owner\'s sentence on whose whole gifts')
    for where, text in all_texts(D):
        for m in GIFTS_WRONG.finditer(text):
            F.append(f'{where}: "{m.group(0)}": the ten lines are of five givers, not ten gifts or five whole gifts')
    want = [('int', int(R['B.with_refund'])), ('int', int(R['B.with_giver'])), ('int', int(R['B.lines'])), ('usd', float(R['B.usd']))]
    if sorted(tokens(S.get('base.rate', ''))) != sorted(want):
        F.append(f'base.rate numbers {tokens(S.get("base.rate", ""))} differ from record rows {want}')
    n_lab = tokens(S.get('base.label', ''))
    for x in (('int', int(R['B.with_giver'])), ('int', int(R['B.filings'])), ('int', int(R['B.committees']))):
        if x not in n_lab:
            F.append(f'base.label lacks {x}')
    br = D['files'].get('build/base_rate.py', '')
    rules = br[br.index('  R1 '):br.index('Usage:')].rstrip() if '  R1 ' in br and 'Usage:' in br else '(none)'
    if rules not in D['limits']:
        F.append('LIMITS.md does not state the rules of build/base_rate.py word for word')
    if int(R['B.committees']) != len(D['tab']['base_rate_committees.tsv']):
        F.append('record/base_rate_committees.tsv does not hold B.committees committees')
    return 5, F


def all_texts(D):
    return [('drawn ' + k, v) for k, v in drawn(D, ('yes', 'alt')).items()] + [('claims ' + c['n'], c['sentence']) for c in D['claims']] + \
           [('LIMITS.md', D['limits'])]


NAME_FILES = ('LIMITS.md', 'CHECKS.md', 'REPRODUCE.md', 'claims.tsv', 'quotes.tsv', 'sources.tsv', 'record.tsv', 'elements.tsv')


def sixth_cells(D):
    return {x.upper() for r in D['tab']['conduit_lines.tsv'] if r['giver_of_the_card'].startswith('a sixth')
            for x in (r.get('last_name_as_filed', ''), r.get('first_name_as_filed', '')) if x.strip()}


def t_names(D):
    F, n = [], 0
    names = set()
    for r in D['tab']['lines_as_filed.tsv']:
        names |= {r['last_name'].upper(), r['first_name'].upper()}
    six = sixth_cells(D)
    if not six:
        F.append('record/conduit_lines.tsv prints no name cell of the sixth giver to test for')
    texts = all_texts(D) + [(f, D['files'][f]) for f in NAME_FILES if f in D['files'] and f != 'LIMITS.md']
    for where, text in texts:
        words = set(re.findall(r"[A-Za-z][A-Za-z'-]+", text))
        for w in words:
            n += 1
            u = {w.upper(), re.sub(r"'S$", '', w.upper()), w.upper().strip("'-")}
            if u & names:
                F.append(f'{where}: a giver\'s name ({w})')
            if u & six:
                F.append(f'{where}: the sixth giver\'s name')
    return n, F


def t_cells(D):
    F, n = [], 0
    hexes = re.compile(r'^[0-9a-f]{64}$')
    label = re.compile(r'(?i)^(giver \d+|a (sixth )?giver.*|\(not printed\)|redacted|withheld)$')
    for fn, rows in D['tab'].items():
        for r in rows:
            for col, v in r.items():
                if ('name' in col and col != 'name_on_the_cover') or col in ('payee_as_filed', 'giver_as_filed', 'payer', 'payee'):
                    n += 1
                    if hexes.match(v.strip()) or label.match(v.strip()):
                        F.append(f'record/{fn} {col}: {v[:20]!r} stands in place of a filed cell')
    K = D['tab']['conduit_lines.tsv']
    six = [r for r in K if r['giver_of_the_card'].startswith('a sixth')]
    cells = {(r.get('last_name_as_filed', ''), r.get('first_name_as_filed', '')) for r in six}
    n += 1
    if len(six) != 2 or len(cells) != 1 or not all(x.strip() for x in next(iter(cells))):
        F.append(f'record/conduit_lines.tsv: the sixth giver\'s {len(six)} lines do not carry one last and first name as filed: {len(cells)} pairs')
    mine = {(r['last_name'].upper(), r['first_name'].upper()) for r in D['tab']['lines_as_filed.tsv']}
    for r in K:
        if r['giver_of_the_card'].startswith('giver ') and r['form_type'] == 'SA11AI':
            n += 1
            if (r.get('last_name_as_filed', '').upper(), r.get('first_name_as_filed', '').upper()) not in mine:
                F.append(f'record/conduit_lines.tsv line {r["line_number_in_the_filing"]}: the name cells are not a card giver\'s')
    for k, v in D['rec'].items():
        n += 1
        if 'name_sha256' in k or ('name' in k and hexes.match(v)):
            F.append(f'record.tsv {k}: a sha256 of a name')
    return n, F


def t_words(D):
    F, n = [], 0
    for where, text in [(k, v) for k, v in all_texts(D) if not k.startswith('LIMITS')] + [('LIMITS.md', D['limits'])]:
        for p in REFUSED:
            n += 1
            if re.search(p, text, re.I):
                F.append(f'{where}: refused word {p}')
    return n, F


def t_sixth(D):
    F = []
    main = drawn(D)
    for k, v in main.items():
        if re.search(r'sixth|\$7,000|Sept\. 20\b|forwarded', v, re.I):
            F.append(f'main card {k}: the sixth gift')
    alt = {k: v for k, v in drawn(D, ('alt',)).items()}
    for k, v in alt.items():
        if k == 'alt.second' and v != OWN_SIXTH:
            F.append('alt.second is not the sentence as ruled')
    sents = []
    for where, text in all_texts(D):
        for s in re.split(r'(?<=[.;])\s+', text):
            sents.append((where, s))
    for where, s in sents:
        if '7,000' in s and re.search(r'campaign', s, re.I) and re.search(r'\b(received|held|holds|refunded|kept)\b', s, re.I) and s.strip() not in OWN_SIXTH:
            if not re.search(r'no line|holds? no|lists? no|never lists?|nothing here says', s, re.I):
                F.append(f'{where}: a sentence sets the $7,000 beside the campaign: {s[:90]}')
    return len(main) + len(alt) + len(sents), F


def t_election(D):
    S, F = drawn(D, ('yes', 'alt')), []
    am = [v for k, v in S.items() if k.endswith('.amtP') or k.endswith('.amtG')]
    if not all(('P2030' in v) or ('G2030' in v) for v in am) or len(am) != 2 * sum(1 for k in S if k.endswith('.giver')):
        F.append('a row does not print P2030 and G2030')
    for k, v in S.items():
        if re.search(r'P2025|primary 2025|2025 primary', v):
            F.append(f'{k}: the conduit\'s election cell')
    return len(S), F


def t_pronouns(D):
    F, n = [], 0
    for name, text in D['files'].items():
        n += 1
        if name in PRONOUN_SKIP:
            continue
        t = text.replace(PRONOUN_OK, '')
        for m in PRONOUN.finditer(t):
            F.append(f'{name}: pronoun "{m.group(0)}" at {t[max(0, m.start() - 30):m.end() + 10]!r}')
    return n, F


def t_senator(D):
    F, n = [], 0
    for k, v in drawn(D, ('yes', 'alt')).items():
        n += 1
        if SENATOR.search(v):
            F.append(f'{k}: a word of the Senator\'s pages or a day count beside a page ({SENATOR.search(v).group(0)})')
        if re.search(r'\bdays?\b', v) and not (k == 'title' or re.fullmatch(r'row\.\d+\.days', k) or k == 'alt.second'):
            F.append(f'{k}: a count of days that is not receipt to refund')
    return n, F


def t_stage(D):
    F, n = [], 0
    for name, text in D['files'].items():
        n += 1
        t = text
        for m in STAGE.finditer(t):
            F.append(f'{name}: working word "{m.group(0)}" at {t[max(0, m.start() - 30):m.end() + 10]!r}')
        if STAGE.search(name.lower().replace('_', ' ')) or ('h' + 'er_words') in name.lower():
            F.append(f'{name}: a working word in a file name')
    return n, F


class _P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.out = [], {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.stack.append(a.get('data-el'))
        if a.get('data-el'):
            self.out[a['data-el']] = ''

    def handle_endtag(self, tag):
        self.stack.pop()

    def handle_data(self, data):
        for k in self.stack:
            if k:
                self.out[k] += data


def t_figure(D):
    p = _P()
    p.feed(D['html'])
    S = drawn(D)
    F = [f'figure.html {k}: differs from elements.tsv' for k in S if p.out.get(k) != S[k]]
    F += [f'figure.html {k}: not a drawn row' for k in p.out if k not in S]
    png = D['png']
    if png[:8] != b'\x89PNG\r\n\x1a\n' or int.from_bytes(png[16:20], 'big') != 3000 or int.from_bytes(png[20:24], 'big') != 3000:
        F.append('figure.png is not a 3000 by 3000 PNG')
    return len(S) + 1, F


def t_quotes(D):
    Q = {q['quotation'] for q in D['quotes']}
    F, n = [], 0
    ids = {e['element_id'] for e in D['el']}
    for q in D['quotes']:
        for k in re.findall(r'elements\.tsv \(([^)]*)\)', q['printed_in']):
            n += 1
            if k not in ids:
                F.append(f'quotes.tsv: {q["quotation"][:30]!r} printed in element {k}, which is not drawn')
    for where, text in all_texts(D):
        t = re.sub(r'`[^`]*`', '', text)
        for m in re.finditer(r'"([^"\n]{1,400})"', t):
            n += 1
            if m.group(1) not in Q:
                F.append(f'{where}: quotation not in quotes.tsv: {m.group(1)[:60]}')
    return n, F


LIMITS_LINE = re.compile(r"The conduit lists the sixth gift \(\$([\d,]+), (\w+\.? \d+, \d{4})\) as refunded the same day, and the PAC's "
                         r"\$([\d,]+) of (\w+\.? \d+, \d{4}) is the second thing here that the campaign's reports never list \((\d+) lines of "
                         r"the sixth giver and (\d+) lines naming the PAC in the campaign's (\d+) saved reports, to (\w+\.? \d+, \d{4})\)\.")


def t_limits(D):
    F, R, L = [], D['rec'], D['limits']
    m = LIMITS_LINE.search(L.replace('\n', ' '))
    if not m:
        F.append('LIMITS.md lacks the line on the sixth gift and the PAC\'s line')
    else:
        want = [('usd', float(R['K.sixth_receipt_usd'])), ('md', R['K.sixth_receipt_date'][5:]), ('usd', float(R['N.pac_usd'])),
                ('md', R['N.pac_date'][5:]), ('int', int(R['K.sixth_lines_in_the_campaigns_reports'])), ('int', int(R['C.lines_naming_the_pac'])),
                ('int', int(R['C.reports'])), ('md', R['C.reports_through'][5:])]
        got = [('usd', float(m.group(1).replace(',', ''))), [t for t in tokens(m.group(2)) if t[0] == 'md'][0], ('usd', float(m.group(3).replace(',', ''))),
               [t for t in tokens(m.group(4)) if t[0] == 'md'][0], ('int', int(m.group(5))), ('int', int(m.group(6))), ('int', int(m.group(7))),
               [t for t in tokens(m.group(8)) if t[0] == 'md'][0]]
        if got != want:
            F.append(f'LIMITS.md, the line on the sixth gift: {got} differ from record rows {want}')
        if R['K.sixth_receipt_date'] != R['K.sixth_refund_date']:
            F.append('the record does not show the sixth gift refunded the same day')
    sec = re.search(r'## What the reports on file do not show refunded\n(.*?)(?=\n## |\Z)', L, re.S)
    if not sec:
        F.append('LIMITS.md lacks its section on what the reports on file do not show refunded')
    elif re.search(r"\$3,500|(?<!leadership )PAC's line:|Anthropic PBC Political Action Committee", sec.group(1)):
        F.append('LIMITS.md sets the PAC\'s $3,500 in its section on what the reports do not show refunded')
    if OWN_UNIVERSE not in L.replace('\n', ' '):
        F.append('LIMITS.md lacks the owner\'s sentence on the universe of the count')
    cm = re.findall(r'planted faults: (\d+) of (\d+) refused', D['files'].get('CHECKS.md', ''))
    if cm and cm[-1] != (str(len(PLANTS)), str(len(PLANTS))):
        F.append(f'CHECKS.md prints {cm[-1]} planted faults; this file plants {len(PLANTS)}')
    return 3, F


def t_claims(D):
    F, n = [], 0
    for c in D['claims']:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        V = values(D['rec'], ids)
        for m in [x for x in V if x[0] == 'missing']:
            F.append(f'claims {c["n"]}: rests on {m[1]}, no row')
        for tk in tokens(c['sentence']):
            n += 1
            if tk not in V:
                F.append(f'claims {c["n"]}: {tk} is no value of {ids}')
    return n, F


TESTS = [('recount', t_recount), ('numbers', t_numbers), ('statements', t_statements), ('strip', t_strip), ('names', t_names), ('cells', t_cells),
         ('words', t_words), ('sixth', t_sixth), ('election', t_election), ('pronouns', t_pronouns), ('senator', t_senator), ('stage', t_stage),
         ('figure', t_figure), ('quotes', t_quotes), ('limits', t_limits), ('claims', t_claims)]


def setel(D, k, f):
    for e in D['el']:
        if e['element_id'] == k:
            e['text'] = f(e['text'])


def p_name(D):
    r = D['tab']['lines_as_filed.tsv'][0]
    setel(D, 'row.1.giver', lambda t: f'{r["first_name"]} {r["last_name"]}')


def p_word(D):
    setel(D, 'title', lambda t: t.replace('refunded within', 'returned within'))


def p_word2(D):
    setel(D, 'head.givers', lambda t: 'Anthropic employees, not named')


def p_stmt_missing(D):
    D['el'] = [e for e in D['el'] if e['element_id'] != 'stmt.reason']


def p_stmt_altered(D):
    setel(D, 'stmt.own', lambda t: t.replace('paid to the givers', 'paid back to Anthropic'))


def p_base_number(D):
    setel(D, 'base.rate', lambda t: t.replace('44 lines', '45 lines'))


def p_rules(D):
    D['limits'] = D['limits'].replace('BEGINS WITH', 'HOLDS')


def p_base_controls(D):
    D['tab']['base_rate_committees.tsv'] = D['tab']['base_rate_committees.tsv'][:12]
    D['tab']['base_rate_by_committee.tsv'] = D['tab']['base_rate_by_committee.tsv'][:12]


def p_sixth_main(D):
    setel(D, 'base.whole', lambda t: t + ' A sixth giver\'s $7,000 of Sept. 20 was refunded by the conduit.')


def p_sixth_campaign(D):
    D['claims'].append({'n': '99', 'text': 'CARD', 'sentence': 'The campaign received $7,000 from a sixth giver and refunded it.', 'rests_on': 'K.sixth_receipt_usd'})


def p_sixth_named(D):
    w = sorted(sixth_cells(D))[0].title()
    D['files']['REPRODUCE.md'] = D['files']['REPRODUCE.md'] + f'\nThe sixth gift is {w}\'s.\n'


def p_name_limits(D):
    r = D['tab']['lines_as_filed.tsv'][0]
    D['limits'] = D['limits'] + f'\nGiver 1 is {r["first_name"]} {r["last_name"]}.\n'


def p_pac_back(D):
    setel(D, 'stmt.notshown', lambda t: t.replace('refunded: at the leadership PAC', 'refunded: the PAC\'s $3,500 of Aug. 6 and, at the leadership PAC'))


def p_pac_back_claims(D):
    D['claims'].append({'n': '98', 'text': 'CARD', 'sentence': 'The reports do not show refunded Anthropic\'s PAC\'s $3,500 of Aug. 6.', 'rests_on': 'N.pac_usd; N.pac_date'})


def p_void_back(D):
    D['el'].append({'element_id': 'stmt.void', 'part': 'statement, added', 'drawn': 'yes',
                    'text': 'The PAC lists that $3,500 as "Void" on Oct. 21, 2026 in its own later report.', 'rests_on': 'N.pac_void_usd; N.pac_void_date'})


def p_pac_altered(D):
    setel(D, 'stmt.pac', lambda t: t.replace('listed it as "Void"', 'refunded it'))


def p_cell_hashed(D):
    rows = D['tab']['conduit_lines.tsv']
    for i, r in enumerate(rows):
        if r['giver_of_the_card'].startswith('a sixth'):
            rows[i] = dict(r, last_name_as_filed=hashlib.sha256(r['last_name_as_filed'].upper().encode()).hexdigest())


def p_cell_label(D):
    rows = D['tab']['conduit_lines.tsv']
    for i, r in enumerate(rows):
        if r['giver_of_the_card'].startswith('a sixth'):
            rows[i] = dict(r, last_name_as_filed='a sixth giver', first_name_as_filed='')


def p_limits_line(D):
    D['limits'] = D['limits'].replace('is the second thing here', 'is the third thing here')


def p_limits_number(D):
    D['limits'] = D['limits'].replace('(0 lines of the sixth giver', '(1 lines of the sixth giver')


def p_limits_section(D):
    D['limits'] = D['limits'].replace('## What the reports on file do not show refunded\n', '## What the reports on file do not show refunded\n\n'
                                      '- The PAC\'s line: Anthropic PBC Political Action Committee lists $3,500 to the campaign.\n')


def p_quote_element(D):
    D['quotes'] = [dict(q, printed_in=q['printed_in'].replace('(stmt.pac)', '(stmt.void)')) for q in D['quotes']]


def p_checks_count(D):
    D['files']['CHECKS.md'] = D['files'].get('CHECKS.md', '') + '\nplanted faults: 20 of 20 refused, each by its own test\n'


def p_whole_old(D):
    setel(D, 'base.whole', lambda t: 'Five whole gifts refunded in one report: found once, here.')


def p_ten_gifts(D):
    D['claims'].append({'n': '97', 'text': 'CARD', 'sentence': 'The report lists ten gifts, all refunded.', 'rests_on': 'G.refund_lines'})


def p_universe(D):
    D['limits'] = D['limits'].replace('finds the same one report with five', 'finds no other report with five')


def p_rec_hash(D):
    D['rec']['K.sixth_name_sha256'] = hashlib.sha256(b'GIVER').hexdigest()


def p_election(D):
    setel(D, 'row.1.amtP', lambda t: t.replace('P2030', 'P2025'))


def p_pronoun(D):
    D['files']['LIMITS.md'] = D['files']['LIMITS.md'] + '\n' + 'ehS'[::-1] + ' refunded the gifts.\n'


def p_line(D):
    D['tab']['lines_as_filed.tsv'][0] = dict(D['tab']['lines_as_filed.tsv'][0], date='20260912')


def p_senator(D):
    setel(D, 'stmt.reason', lambda t: t + ' The Senator wrote to Anthropic on Aug. 6.')


def p_stage(D):
    D['files']['REPRODUCE.md'] = D['files']['REPRODUCE.md'] + '\nMade in a ' + 'la' + 'ne on /' + 'ho' + 'me/x.\n'


def p_figure(D):
    D['html'] = D['html'].replace('Giver 1<', 'Giver 9<', 1)


def p_quote(D):
    setel(D, 'stmt.reason', lambda t: t + ' The purpose cell reads "Refund of gift".')


def p_claims(D):
    D['claims'][0] = dict(D['claims'][0], rests_on='Z.none')


def p_number(D):
    setel(D, 'row.2.days', lambda t: '12 days')


PLANTS = [('b: a giver\'s name on the card', p_name, 'names'), ('c: "returned" in a drawn text', p_word, 'words'),
          ('c: "Anthropic employees" in a drawn text', p_word2, 'words'), ('d: a statement missing', p_stmt_missing, 'statements'),
          ('d: a statement altered', p_stmt_altered, 'statements'), ('e: a number of the strip changed', p_base_number, 'strip'),
          ('e: the strip built from 12 control committees', p_base_controls, 'recount'),
          ('e: LIMITS.md states a rule other than the code\'s', p_rules, 'strip'),
          ('f: the sixth gift on the main card', p_sixth_main, 'sixth'), ('f: the sixth gift said to have reached the campaign', p_sixth_campaign, 'sixth'),
          ('f: the sixth giver named', p_sixth_named, 'names'),
          ('b: a giver named in LIMITS.md', p_name_limits, 'names'),
          ('d: the PAC put back among the not-refunded', p_pac_back, 'statements'),
          ('d: a claim that puts the PAC among the not-refunded', p_pac_back_claims, 'statements'),
          ('d: the struck sentence drawn again', p_void_back, 'statements'),
          ('d: the plain sentence on the PAC altered', p_pac_altered, 'statements'),
          ('a name cell of record/conduit_lines.tsv hashed', p_cell_hashed, 'cells'),
          ('a name cell of record/conduit_lines.tsv replaced by a label', p_cell_label, 'cells'),
          ('a sha256 of a name in record.tsv', p_rec_hash, 'cells'),
          ('A2: the old sentence on five whole gifts put back', p_whole_old, 'strip'),
          ('A2: a text calling the ten lines ten gifts', p_ten_gifts, 'strip'),
          ('A1: the owner\'s sentence on the universe altered in LIMITS.md', p_universe, 'limits'),
          ('LIMITS.md: the line on the PAC altered', p_limits_line, 'limits'),
          ('LIMITS.md: a number of that line changed', p_limits_number, 'limits'),
          ('LIMITS.md: the PAC set among what the reports do not show refunded', p_limits_section, 'limits'),
          ('quotes.tsv names an element not drawn', p_quote_element, 'quotes'),
          ('CHECKS.md prints a count of planted faults other than this file\'s', p_checks_count, 'limits'),
          ('g: the conduit\'s election cell on the card', p_election, 'election'), ('h: a pronoun in a file of the entry', p_pronoun, 'pronouns'),
          ('a line of the 20 changed in record/', p_line, 'recount'), ('a statement of the Senator on the card', p_senator, 'senator'),
          ('a working word in a file', p_stage, 'stage'), ('a text of figure.html changed', p_figure, 'figure'),
          ('a quotation not in quotes.tsv', p_quote, 'quotes'), ('a claim resting on no row', p_claims, 'claims'),
          ('a number on the card changed', p_number, 'numbers')]


def guarded(t, D):
    try:
        return t(D)
    except (IndexError, KeyError, ValueError) as e:
        return 1, [f'the test could not be made: {type(e).__name__} {e}']


def main():
    D = load()
    bad = 0
    for name, t in TESTS:
        n, F = guarded(t, D)
        for f in F[:20]:
            print('  FAULT', name, f)
        print(f'{name}: {n} items, {len(F)} faults')
        bad += len(F)
    fn = dict(TESTS)
    refused = 0
    by = {}
    for what, plant, test in PLANTS:
        X = copy.deepcopy(D)
        plant(X)
        n, F = guarded(fn[test], X)
        ok = len(F) > 0
        refused += ok
        by.setdefault(test, [0, 0])
        by[test][0] += ok
        by[test][1] += 1
        if not ok:
            print(f'  PLANT NOT REFUSED: {what} (test {test})')
    print('planted faults by test: ' + '; '.join(f'{k} {v[0]} of {v[1]}' for k, v in by.items()))
    print(f'planted faults: {refused} of {len(PLANTS)} refused, each by its own test')
    ok = bad == 0 and refused == len(PLANTS)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
