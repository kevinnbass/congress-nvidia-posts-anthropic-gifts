"""Checks the entry this file stands in. Reads only; writes nothing; removes nothing.
Tests (each prints its count of items and faults):
  inputs     every file of record/cut/ has the sha256 that record/input_tables.tsv and the input tables' own manifest give it
  recount    every sum and count of record.tsv and record/card_rows.tsv made again from the line tables of record/cut/ and from
             record/cut/all_members_flags.tsv, and compared
  spoke      who spoke made again from the held captions and roster with build/hearing.py and compared with record/who_spoke.tsv;
             the name search for the member with no label finds 0, the same search finds the chair; the 23 equal the input tables'
             second group
  numbers    every number of a drawn text of elements.tsv is a value of a record row it rests on
  base       the big count carries its base (of the 23 who spoke; of the 24 members) and the head gives the other senators' count; the
             comparison of the 23 with the senators not on the committee is drawn on both measures; no word of degree for the
             committee without the rate
  lines      the three lines are named in their fixed wording, each with its own sum; no sentence sets the three added under the
             company's name
  words      none of the refused words about people and money, and no word of order or cause, in a drawn text, claims.tsv or LIMITS.md
  none       the senators with no gift on any line are drawn by name, all of them, as record.tsv lists them
  emphasis   in figure.html every red row is a member who spoke with a gift (record rows M<k>.spoke and M<k>.any), and every such
             member is red; the rows stand in the order of record/who_spoke.tsv; the big number is a record row
  small      every sum in a member's row prints its record row exactly; "none" stands only where the row is 0
  pronouns   no he, she, him, her, his, hers, himself or herself in a text file of the entry outside the held records
  manifest   MANIFEST.tsv and MANIFEST.sha256 each list every file but the two manifests, with its sha256; neither lists the other
  dates      the foot prints the two dates of record.tsv (filings on file; refunds and voids read through)
  limits     LIMITS.md opens, before its first section, on the two gifts this card leaves out: both lines, the filings that take them
             back, and both pairs of sums, each a value of record.tsv
  figure     the texts of figure.html equal the drawn rows of elements.tsv; figure.png is 3000 by 3000 pixels
  quotes     every quoted piece in a drawn text, claims.tsv and LIMITS.md stands in quotes.tsv
  claims     every row of claims.tsv rests on rows that exist, and every number of its sentence is a value of those rows
  exact      the two p-values of record.tsv (T.p_any, T.p_emp) counted again by this file's own code (log-gamma in floating point,
             over the cell of the other senators, tables as probable as the observed one within a relative 1e-7), from
             record/cut/all_members_flags.tsv and record/who_spoke.tsv, each within 5e-7 of its row; the control the owner names,
             23 of 23 beside 10 of 76, comes out below 1e-10; the card's line of the test stands directly under the four bars in
             figure.html, in type no smaller than the bars' labels, plain words first, its two p-values the record rows rounded half up
  readfrom   every row of record.tsv and record/card_rows.tsv names in read_from_sha256 the files it was read from: no empty cell,
             every sha256 that of a file held under record/cut/ or record/hearing/, the p-values on all_members_flags.tsv, each
             member's sum on its own line table
  pages      with --pages <folder of saved outside pages>: from one page, the files of the entry hold at most 14 words (every word of
             a quotation quotes.tsv marks as taken from it, and every run of seven or more words shared with it); without --pages
             it prints that it did not test them
Then it plants faults, each of which its own test must refuse, and prints a last line PASS or FAIL.
Usage: python3 -I -B build/check.py [--pages <folder>]"""
import copy
import hashlib
import math
import html as htmlmod
import re
import struct
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(E / 'build'))
import hearing  # noqa: E402

LINE_WORDS = {'emp': 'From people who list Anthropic, PBC as their employer',
              'pac': 'From its PAC, Anthropic PBC Political Action Committee',
              'lob': 'From lobbyists of outside firms, in the quarters when a filing for Anthropic names them'}
WHY = 'A record of gifts shows who received them, not why anyone asked what they asked.'
REFUSED = [r'Anthropic gave', r'Anthropic\'s money', r'Anthropic employees', r'money in their campaign accounts', r'\breturned\b',
           r'\brejected\b', r'sent back']
ORDER = [r'(?i)\bafter\b(?! two corrections)', r'(?i)\bfollowing\b', r'(?i)\bahead of\b', r'(?i)\bin exchange\b', r'(?i)which is why',
         r'(?i)\bbecause\b', r'(?i)\bbought\b', r'(?i)\bpaid for\b', r'(?i)\btook money\b', r'(?i)\bbefore\b(?! 2025)',
         r'(?i)\bso\b(?! do\b)', r'(?i)\bin return\b', r'(?i)\bthen\b']
DEGREE = [r'(?i)\bmost\b', r'(?i)nearly all', r'(?i)almost all', r'(?i)vast majority', r'(?i)\bnearly every']
PRONOUN = re.compile(r'\b(he|she|him|her|his|hers|himself|herself)\b', re.I)
HELD = ('record/cut/', 'record/hearing/')
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def sha(b):
    return hashlib.sha256(b).hexdigest()


def tsv_text(s):
    L = s.rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


def tsv(p):
    return tsv_text(Path(p).read_text(encoding='utf-8'))


def cents(s):
    s = s.strip()
    neg = s.startswith('-')
    w, _, f = s.lstrip('-').partition('.')
    c = int(w or '0') * 100 + int((f + '00')[:2])
    return -c if neg else c


def usd(c):
    c = int(c)
    return ('-' if c < 0 else '') + '$' + f'{abs(c) // 100:,}.{abs(c) % 100:02d}'


def day(iso):
    y, m, d = iso.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


def load():
    D = {'R': {r['id']: r['value'] for r in tsv(E / 'record.tsv')}, 'el': tsv(E / 'elements.tsv'), 'files': {}}
    for p in sorted(E.rglob('*')):
        if p.is_file() and p.suffix in ('.md', '.tsv', '.txt', '.py', '.html', '.sha256', '.json'):
            r = str(p.relative_to(E))
            if r == 'figure.html' or r.startswith('record/hearing/'):
                continue
            D['files'][r] = p.read_text(encoding='utf-8')
    D['html'] = (E / 'figure.html').read_text(encoding='utf-8')
    D['png'] = (E / 'figure.png').read_bytes()[:32]
    D['all'] = sorted(str(p.relative_to(E)) for p in E.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    D['pages'] = None
    return D


def drawn(D):
    return {e['element_id']: e['text'] for e in D['el'] if e['drawn'] == 'yes'}


def values(R, ids):
    out = set()
    for i in [x.strip() for x in ids.split(';') if x.strip()]:
        v = R.get(i)
        if v is None:
            continue
        out.add(v)
        if i.endswith('cents') or '_cents' in i:
            out.add(usd(v))
        if re.fullmatch(r'\d{4}-\d\d-\d\d', v):
            out.add(day(v))
            out.update(re.findall(r'\d+', day(v)))
        out.update(re.findall(r'\$[0-9][0-9,]*\.[0-9]{2}|[0-9][0-9.,]*', v))
        if i == 'H.date':
            out.update(re.findall(r'\d+', v))
        if i.startswith('T.p_'):
            out.add(p2(v))
    return {x.rstrip('.,') for x in out}


def p2(v):
    """a p-value of six decimals to two, rounded half up (integer arithmetic on its digits)"""
    w, _, f = v.partition('.')
    n = int(w) * 10 ** 6 + int((f + '000000')[:6])
    q = (n + 5000) // 10000
    return f'{q // 100}.{q % 100:02d}'


def fisher_check(a, n1, c, n2):
    """Fisher's exact test, two-sided, written apart from build/money.py: log-gamma in floating point, the tables enumerated over x,
    the count of the second group with the mark; a table counts when its probability is at most the observed one's times 1 + 1e-7"""
    m, N = a + c, n1 + n2

    def lch(n, k):
        return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)

    def lp(x):
        return lch(n1, m - x) + lch(n2, x) - lch(N, m)
    obs = lp(c)
    return min(1.0, sum(math.exp(lp(x)) for x in range(max(0, m - n1), min(m, n2) + 1) if lp(x) <= obs + 1e-7))


EXACT_CONTROL = {}


def tokens(s):
    """the numbers of a text; a form's or a filing's name (LD-203, FEC-2055736) is a name, not a number"""
    s = re.sub(r'\b(?:LD|FEC)-[0-9]+', ' ', s)
    return [t.rstrip('.,') for t in re.findall(r'\$[0-9][0-9,]*\.[0-9]{2}|[0-9][0-9.,]*%?', s) if t.rstrip('.,%')]


def card_order(D):
    k, out = 1, []
    while f'M{k}.name' in D['R']:
        out.append(k)
        k += 1
    return out


# ---------------------------------------------------------------- tests
def t_inputs(D):
    F = []
    it = tsv_text(D['files']['record/input_tables.tsv'])
    man = {}
    for line in D['files']['record/cut/cut_manifest.sha256'].splitlines():
        h, _, n = line.partition('  ')
        man[n] = h
    for r in it:
        b = (E / r['file_in_the_entry']).read_bytes()
        if sha(b) != r['sha256']:
            F.append(f'{r["file_in_the_entry"]}: sha256 differs from record/input_tables.tsv')
        if r['file_in_the_cut'] != 'MANIFEST.sha256' and man.get(r['file_in_the_cut']) != r['sha256']:
            F.append(f'{r["file_in_the_cut"]}: not in the input tables\' manifest with this sha256')
    held = {x for x in D['all'] if x.startswith('record/cut/')}
    if held != {r['file_in_the_entry'] for r in it}:
        F.append('record/cut/ holds other files than record/input_tables.tsv lists')
    return len(it), F


def recount(D):
    """sums and counts made again from the line tables (a planted change of a record.tsv value is refused here)"""
    C = lambda n: tsv_text(D['files']['record/cut/' + n])  # noqa: E731
    S = {r['bioguide']: r for r in C('senators.tsv')}
    s = {b: {'emp': 0, 'pac': 0, 'lob': 0, 'k': {}} for b in S}
    for r in C('employees_lines.tsv'):
        if r['bioguide'] in s:
            s[r['bioguide']]['emp'] += cents(r['usd'])
            s[r['bioguide']]['k'][r['kind']] = s[r['bioguide']]['k'].get(r['kind'], 0) + cents(r['usd'])
    for r in C('pac_lines.tsv'):
        if r['member_bioguide'] in s:
            s[r['member_bioguide']]['pac'] += cents(r['amount'])
    for r in C('lobbyists_lines.tsv'):
        if r['bioguide'] in s:
            s[r['bioguide']]['lob'] += cents(r['amount_usd'])
    return S, s


def t_recount(D):
    F, n = [], 0
    R = D['R']
    S, s = recount(D)
    ws = {w['bioguide']: w for w in tsv_text(D['files']['record/who_spoke.tsv'])}
    sp = [b for b in S if ws[b]['spoke'] == 'yes']
    rows = tsv_text(D['files']['record/card_rows.tsv'])
    for k, row in zip(card_order(D), rows):
        b = row['bioguide']
        for ln, col in (('emp', 'employees_usd'), ('pac', 'pac_usd'), ('lob', 'lobbyists_usd')):
            n += 2
            if int(R[f'M{k}.{ln}_cents']) != s[b][ln]:
                F.append(f'M{k}.{ln}_cents {R[f"M{k}.{ln}_cents"]}: the lines add to {s[b][ln]}')
            if cents(row[col]) != s[b][ln]:
                F.append(f'record/card_rows.tsv {row["name_in_the_input_tables"]} {col}')
        n += 2
        if R[f'M{k}.name'] != S[b]['senator']:
            F.append(f'M{k}.name')
        if R[f'M{k}.any'] != str(int(any(s[b][x] > 0 for x in ('emp', 'pac', 'lob')))):
            F.append(f'M{k}.any')
    anyb = lambda b: any(s[b][x] > 0 for x in ('emp', 'pac', 'lob'))  # noqa: E731
    exp = {'N.spoke': len(sp), 'N.members': len(S), 'N.any23': sum(anyb(b) for b in sp), 'N.any24': sum(anyb(b) for b in S),
           'N.none23': sum(not anyb(b) for b in sp)}
    for ln in ('emp', 'pac', 'lob'):
        exp[f'L.{ln}_cents23'] = sum(s[b][ln] for b in sp)
        exp[f'L.{ln}_cents24'] = sum(s[b][ln] for b in S)
        exp[f'L.{ln}_n23'] = sum(s[b][ln] > 0 for b in sp)
        exp[f'L.{ln}_n24'] = sum(s[b][ln] > 0 for b in S)
    for i in (1, 2, 3):
        kd = R[f'K{i}.kind']
        exp[f'K{i}.cents'] = sum(s[b]['k'].get(kd, 0) for b in sp)
        exp[f'K{i}.n'] = sum(s[b]['k'].get(kd, 0) > 0 for b in sp)
    fl = tsv_text(D['files']['record/cut/all_members_flags.tsv'])
    rest = [r for r in fl if r['chamber'] == 'Senate' and r['on_senate_banking'] == '0']
    sen = [r for r in fl if r['chamber'] == 'Senate']
    exp.update({'R.rest_n': len(rest), 'R.rest_any': sum(r['any_of_the_three_lines'] == '1' for r in rest),
                'R.rest_emp': sum(r['employees_gifts'] == '1' for r in rest), 'R.senate_n': len(sen),
                'R.senate_any': sum(r['any_of_the_three_lines'] == '1' for r in sen), 'R.senate_emp': sum(r['employees_gifts'] == '1' for r in sen)})
    pct = lambda a, b: f'{(a * 1000 + b // 2) // b / 10:.1f}'  # noqa: E731
    exp.update({'R.com_any_pct': pct(exp['N.any23'], exp['N.spoke']), 'R.com_emp_pct': pct(exp['L.emp_n23'], exp['N.spoke']),
                'R.rest_any_pct': pct(exp['R.rest_any'], exp['R.rest_n']), 'R.rest_emp_pct': pct(exp['R.rest_emp'], exp['R.rest_n'])})
    lo = tsv_text(D['files']['record/cut/lines_left_out.tsv'])
    g = {r['line']: cents(r['amount']) for r in lo if r['what'].startswith('the gift')}
    exp['P.emp_cents'] = exp['L.emp_cents24'] + g["employees'"]
    exp['P.pac_cents'] = exp['L.pac_cents24'] + g["the PAC's"]
    names = [S[b]['senator'] for b in S if b in sp and not anyb(b)]
    exp['N.none23_names'] = '; '.join(names)
    for k, v in exp.items():
        n += 1
        if str(R.get(k)) != str(v):
            F.append(f'{k}: record.tsv {R.get(k)}, recounted {v}')
    fig = {r['key']: r['value'] for r in tsv_text(D['files']['record/cut/figures.tsv'])}
    for k, f in (('N.any23', 'F.any_23'), ('L.emp_cents23', 'F.emp_usd'), ('L.pac_cents23', 'F.pac_usd'), ('L.lob_cents23', 'F.lob_usd_23'),
                 ('R.rest_any', 'F.rest_of_senate_any')):
        n += 1
        a, b = str(exp[k]), fig[f]
        if (str(cents(b)) if '.' in b else b) != a:
            F.append(f'{k} recounted {a}; the input tables\' figures.tsv {f} {b}')
    return n, F


def t_spoke(D, captions=None):
    F = []
    held = E / 'record/hearing'
    segs = [{'segment': r['segment'], 'offset': int(r['offset']), 'bytes': int(r['bytes']), 'sha256': r['sha256']}
            for r in tsv(held / 'webcast_caption_segments.tsv')]
    joined = captions if captions is not None else (held / 'webcast_captions_text_1.vtt').read_bytes()
    if captions is None and sha(joined) != [r for r in tsv(E / 'sources.tsv') if r['source_id'] == 'S1'][0]['sha256_of_the_saved_copy_read']:
        F.append('the held captions differ from the sha256 of sources.tsv S1')
    if captions is not None:   # a planted copy: its segments are re-cut at the same offsets with the extra bytes in the last
        segs[-1] = dict(segs[-1], bytes=len(joined) - segs[-1]['offset'], sha256=sha(joined[segs[-1]['offset']:]))
    try:
        cl = hearing.cues(joined, segs)
    except SystemExit as ex:
        return 1, [str(ex)]
    mem = hearing.roster((held / 'committee_membership_page.html').read_bytes())
    ws = {w['name_on_roster']: w for w in hearing.who_spoke(mem, cl)}
    rec = tsv_text(D['files']['record/who_spoke.tsv'])
    for r in rec:
        w = ws.get(r['name_on_roster'])
        if not w or w['spoke'] != r['spoke'] or w['first_label_cue'] != r['first_label_cue'] or w['segment'] != r['segment']:
            F.append(f'{r["name_on_roster"]}: record/who_spoke.tsv differs from the captions')
    nos = [r for r in rec if r['spoke'] != 'yes']
    for r in nos:
        first = r['name_on_roster'].split()[0]
        hits = hearing.name_search(joined.decode('utf-8'), [r['name_on_roster'].split()[-1], first, r['state']])
        if sum(hits.values()):
            F.append(f'{r["name_on_roster"]}: the name search finds {hits}')
    chair = [w for w in ws.values() if w['label_as_captioned'].startswith('CHAIR')]
    if not chair or not sum(hearing.name_search(joined.decode('utf-8'), [chair[0]['surname']]).values()):
        F.append('control: the name search does not find the chair')
    S = {r['bioguide']: r for r in tsv_text(D['files']['record/cut/senators.tsv'])}
    for r in rec:
        if (r['spoke'] == 'yes') != (S[r['bioguide']]['in_the_second_group'] == '1'):
            F.append(f'{r["name_on_roster"]}: spoke {r["spoke"]}, the input tables\' second group differs')
    if str(sum(r['spoke'] == 'yes' for r in rec)) != D['R']['N.spoke']:
        F.append('N.spoke differs from record/who_spoke.tsv')
    return len(rec) + 2, F


def t_numbers(D):
    F, n = [], 0
    for e in D['el']:
        if e['drawn'] != 'yes':
            continue
        ok = values(D['R'], e['rests_on'])
        for t in tokens(e['text']):
            n += 1
            if t.rstrip('%') not in ok and t not in ok:
                F.append(f'{e["element_id"]}: {t} is no value of {e["rests_on"] or "(no row)"}')
    return n, F


def t_base(D):
    F = []
    S, R = drawn(D), D['R']
    if S.get('big.num') != f'{R["N.any23"]} of {R["N.spoke"]}':
        F.append('big.num is not the count of the 23 with its base')
    if f'{R["N.any24"]} of the committee\'s {R["N.members"]} members' not in S.get('big.label', '') or 'who spoke' not in S.get('big.label', ''):
        F.append('big.label does not give the base: who spoke, and the count of the 24')
    if f'{R["R.rest_any"]} of the other {R["R.rest_n"]}' not in S.get('title', ''):
        F.append('the head does not give the count of the other senators')
    if f'{R["N.any23"]} of the {R["N.spoke"]} senators who spoke' not in S.get('title', ''):
        F.append('the head does not give the count with its base')
    for ms, (a, b) in {'any': ('N.any23', 'R.rest_any'), 'emp': ('L.emp_n23', 'R.rest_emp')}.items():
        if not S.get(f'cmp.{ms}.com.value', '').startswith(f'{R[a]} of {R["N.spoke"]}') or \
           not S.get(f'cmp.{ms}.rest.value', '').startswith(f'{R[b]} of {R["R.rest_n"]}'):
            F.append(f'the comparison on the measure {ms} is not drawn with both groups')
        if f'data-bar="C.{ms}.com"' not in D['html'] or f'data-bar="C.{ms}.rest"' not in D['html']:
            F.append(f'figure.html: the bars of the measure {ms} are not drawn')
    for where, s in [('drawn', ' '.join(S.values())), ('claims.tsv', D['files']['claims.tsv'])]:
        for p in DEGREE:
            if re.search(p, s):
                F.append(f'{where}: a word of degree ({p})')
    return 8, F


def t_lines(D):
    F = []
    S, R = drawn(D), D['R']
    for ln, w in LINE_WORDS.items():
        if S.get(f'line.{ln}.what') != w:
            F.append(f'line.{ln}.what is not the fixed wording')
        if S.get(f'line.{ln}.sum') != usd(R[f'L.{ln}_cents23']):
            F.append(f'line.{ln}.sum is not its own sum')
    three = {usd(R['L.three_cents23']), usd(int(R['L.emp_cents24']) + int(R['L.pac_cents24']) + int(R['L.lob_cents24']))}
    texts = list(S.values()) + [D['files']['claims.tsv'], D['files']['LIMITS.md']]
    for s in texts:
        for sent in re.split(r'(?<=[.;:])\s+|\n', s):
            if any(t in sent for t in three) and ('the three lines together' not in sent or re.search(r'Anthropic(?:\'s|, PBC|\b)', sent)):
                F.append(f'a sum of the three lines outside "the three lines together", or under the company\'s name: {sent[:80]}')
    return 6, F


def t_words(D):
    F = []
    S = drawn(D)
    for where, s in [('drawn', '\n'.join(S.values())), ('claims.tsv', D['files']['claims.tsv']), ('LIMITS.md', D['files']['LIMITS.md'])]:
        for p in REFUSED + ORDER:
            for m in re.finditer(p, s):
                F.append(f'{where}: "{m.group(0)}"')
    if S.get('against.why') != WHY:
        F.append('the sentence on what a record of gifts shows is not drawn as fixed')
    return len(REFUSED) + len(ORDER), F


def t_none(D):
    F = []
    S, R = drawn(D), D['R']
    nm = R['N.none23_names'].split('; ')
    s = S.get('against.none', '')
    for x in nm:
        if x not in s:
            F.append(f'{x} is not drawn among those with no gift')
    if not s.startswith(f'{R["N.none23"]} of the {R["N.spoke"]}') or len(nm) != int(R['N.none23']):
        F.append('against.none does not give the count')
    if s.count(',') + 1 != len(nm):
        F.append('against.none names more or fewer than record.tsv')
    return len(nm), F


def t_emphasis(D):
    F, R = [], D['R']
    rows = re.findall(r'<div class="(row[^"]*)" data-row="(M\d+)">', D['html'])
    for cls, mid in rows:
        red = ' red' in cls
        want = R[f'{mid}.any'] == '1' and R[f'{mid}.spoke'] == '1'
        if red != want:
            F.append(f'{mid} ({R[mid + ".name"]}): red {red}, its record rows any {R[mid + ".any"]}, spoke {R[mid + ".spoke"]}')
    if len(rows) != len(card_order(D)):
        F.append('figure.html does not draw one row a member')
    ws = tsv_text(D['files']['record/who_spoke.tsv'])
    order = [w['name_in_the_input_tables'] for w in ws]
    if [R[f'M{k}.name'] for k in card_order(D)] != order:
        F.append('the rows are not in the order of record/who_spoke.tsv')
    if drawn(D).get('big.num', '').split(' of ')[0] != R['N.any23']:
        F.append('the big number is not the record row N.any23')
    return len(rows) + 2, F


def t_small(D):
    F, n = [], 0
    S, R = drawn(D), D['R']
    for k in card_order(D):
        for ln in ('emp', 'pac', 'lob'):
            n += 1
            c = int(R[f'M{k}.{ln}_cents'])
            want = usd(c) if c > 0 else 'none'
            if S.get(f'row.{k}.{ln}') != want:
                F.append(f'row.{k}.{ln} ({R[f"M{k}.name"]}): drawn {S.get(f"row.{k}.{ln}")}, its record row {usd(c)}')
    return n, F


def t_pronouns(D):
    F, n = [], 0
    for r, s in D['files'].items():
        if r.startswith(HELD) or r.startswith('build/fonts/'):
            continue
        n += 1
        if r.endswith('.py'):
            continue
        q = re.sub(r'"[^"\n]{0,600}"', ' ', s)
        for m in PRONOUN.finditer(q):
            F.append(f'{r}:{q.count(chr(10), 0, m.start()) + 1}')
    for e in D['el']:
        if PRONOUN.search(e['text']):
            F.append(f'elements: {e["element_id"]}')
    return n, F


def t_manifest(D):
    F = []
    want = {x for x in D['all'] if x not in ('MANIFEST.tsv', 'MANIFEST.sha256')}
    for name in ('MANIFEST.tsv', 'MANIFEST.sha256'):
        s = D['files'].get(name)
        if s is None:
            F.append(f'{name} missing')
            continue
        listed = {}
        for line in s.splitlines():
            c = line.split('\t') if name.endswith('.tsv') else line.split('  ', 1)[::-1]
            if len(c) >= 2 and re.fullmatch(r'[0-9a-f]{64}', c[1].strip()):
                listed[c[0]] = c[1].strip()
        other = {'MANIFEST.tsv', 'MANIFEST.sha256'} & set(listed)
        if other:
            F.append(f'{name} lists {sorted(other)}')
        if set(listed) - other != want:
            F.append(f'{name}: lists other files than the entry holds')
        for f in sorted(set(listed) & want):
            if sha((E / f).read_bytes()) != listed[f] and f not in D.get('changed', ()):
                F.append(f'{name}: {f} differs')
    return len(want), F


def t_dates(D):
    s, R = drawn(D).get('foot.dates', ''), D['R']
    F = [f'foot.dates lacks {day(R[k])}' for k in ('D.on_file', 'D.through') if day(R[k]) not in s]
    return 2, F


def t_limits(D):
    F, R = [], D['R']
    s = D['files']['LIMITS.md']
    body = s.split('\n## ', 1)[0]
    need = [usd(R['P.emp_cents']), usd(R['L.emp_cents24']), usd(R['P.pac_cents']), usd(R['L.pac_cents24']), f'to {R["P.pac_n"]} senators',
            f'to {R["L.pac_n24"]} here', R['X1.back_filing'], R['X2.filing'], R['X2.back_filing'], usd(R['X1.cents']), usd(R['X2.cents']),
            'figures/BR1-blunt-rochester-campaign-refunds', 'the post of Dec. 3']
    for x in need:
        if x not in body:
            F.append(f'LIMITS.md does not open on: {x}')
    for x in R['N.none23_names'].split('; ') + [R['B.lob_only_names']] + R['B.no_emp_names'].split('; ') + R['B.emp_before_2025_names'].split('; '):
        if x not in s:
            F.append(f'LIMITS.md does not name {x}')
    return len(need) + 9, F


def t_figure(D):
    F = []
    got = {}
    for k, v in re.findall(r'data-el="([^"]+)">(.*?)</div>', D['html'], flags=re.S):
        got[k] = htmlmod.unescape(re.sub(r'<[^>]*>', '', v))
    S = drawn(D)
    for k, v in S.items():
        if got.get(k) != v:
            F.append(f'figure.html {k} differs from elements.tsv')
    if set(got) - set(S):
        F.append(f'figure.html draws texts not in elements.tsv: {sorted(set(got) - set(S))[:3]}')
    if D['png'][:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', D['png'][16:24]) != (3000, 3000):
        F.append('figure.png is not a 3000 by 3000 picture')
    return len(S) + 1, F


def t_quotes(D):
    F = []
    q = [r['quotation'] for r in tsv_text(D['files']['quotes.tsv'])]
    texts = [('drawn', ' '.join(drawn(D).values())), ('claims.tsv', D['files']['claims.tsv']), ('LIMITS.md', D['files']['LIMITS.md'])]
    n = 0
    for where, s in texts:
        for m in re.finditer(r'"([^"\n]{1,300})"', s):
            n += 1
            if m.group(1) not in q:
                F.append(f'{where}: "{m.group(1)[:40]}" is not in quotes.tsv')
    return n, F


def t_claims(D):
    F, n = [], 0
    R = D['R']
    for r in tsv_text(D['files']['claims.tsv']):
        ids = [x.strip() for x in r['rests_on'].split(';') if x.strip()]
        for i in ids:
            if i not in R:
                F.append(f'claim {r["n"]}: {i} is no row')
        ok = values(R, r['rests_on'])
        for t in tokens(r['sentence']):
            n += 1
            if t.rstrip('%') not in ok and t not in ok:
                F.append(f'claim {r["n"]}: {t} is no value of its rows')
    return n, F


def words(s):
    return re.findall(r"[a-z0-9']+", htmlmod.unescape(re.sub(r'<[^>]*>', ' ', s)).lower().replace('’', "'"))


def t_pages(D):
    if not D['pages']:
        return 0, []
    F, n = [], 0
    for name, raw in D['pages'].items():
        W = words(raw)
        grams = {tuple(W[i:i + 7]) for i in range(len(W) - 6)}
        held = 0
        for r, s in D['files'].items():
            if r.startswith(HELD):
                continue
            w = words(re.sub(r'https?://\S+', ' ', s))
            run = 0
            for j in range(len(w) - 6):
                if tuple(w[j:j + 7]) in grams:
                    run = run + 1 if run else 7
                else:
                    held, run = held + run, 0
            held += run
        n += 1
        if held > 14:
            F.append(f'{name}: {held} words held')
    return n, F


def t_exact(D):
    F, R = [], D['R']
    fl = tsv_text(D['files']['record/cut/all_members_flags.tsv'])
    spoke = {w['bioguide'] for w in tsv_text(D['files']['record/who_spoke.tsv']) if w['spoke'] == 'yes'}
    g = [r for r in fl if r['chamber'] == 'Senate' and r['bioguide'] in spoke]
    o = [r for r in fl if r['chamber'] == 'Senate' and r['on_senate_banking'] == '0']
    if len(g) != len(spoke):
        F.append(f'all_members_flags.tsv holds {len(g)} of the {len(spoke)} who spoke')
    got = {}
    for key, col in (('any', 'any_of_the_three_lines'), ('emp', 'employees_gifts')):
        a, c = sum(r[col] == '1' for r in g), sum(r[col] == '1' for r in o)
        p = fisher_check(a, len(g), c, len(o))
        got[key] = p
        v = R.get(f'T.p_{key}', '')
        if not re.fullmatch(r'[01]\.[0-9]{6}', v) or abs(float(v) - p) > 5e-7:
            F.append(f'T.p_{key}: record.tsv {v or "(no row)"}, counted again {p:.6f}')
    ctl = fisher_check(23, 23, 10, 76)
    EXACT_CONTROL['p'] = ctl
    if not ctl < 1e-10:
        F.append(f'control 23 of 23 beside 10 of 76: p = {ctl:.3g}, not vanishingly small')
    el = [e for e in D['el'] if e['element_id'] == 'cmp.test' and e['drawn'] == 'yes']
    if len(el) != 1:
        F.append('the card has no line of the exact test (cmp.test) under the four bars')
        return 4, F
    t = el[0]['text']
    if not {'T.p_any', 'T.p_emp'} <= {x.strip() for x in el[0]['rests_on'].split(';')}:
        F.append('cmp.test does not rest on T.p_any and T.p_emp')
    for key in ('any', 'emp'):
        if f'p = {p2(R.get(f"T.p_{key}", "0.0"))}' not in t:
            F.append(f'cmp.test does not print T.p_{key} rounded to two decimals')
    if [x for x in re.findall(r'p = ([0-9.]+)', t)] != [p2(R.get('T.p_any', '0.0')), p2(R.get('T.p_emp', '0.0'))]:
        F.append('cmp.test: its p-values are not those of the two rows, in the order of the bars')
    if not re.match(r'[A-Z][^()0-9]*[0-9]+[^()0-9]+[0-9]+[^()0-9]+\(exact test: p = ', t):
        F.append('cmp.test: not plain words first and the test after')
    ids = re.findall(r'data-el="([^"]+)"', D['html'])
    if 'cmp.test' not in ids or ids.index('cmp.test') != ids.index('cmp.emp.rest.value') + 1:
        F.append('figure.html: the line of the exact test is not drawn directly under the four bars')
    css = {k: float(v) for k, v in re.findall(r'\.(ctest|cl|cw)\{\{?font-size:([0-9.]+)px', D['html'])}
    if 'ctest' not in css or css['ctest'] < max(css.get('cl', 99), css.get('cw', 99)):
        F.append(f'figure.html: the line of the exact test in type smaller than the bars\' labels ({css})')
    return 9, F


def t_readfrom(D):
    F, n = [], 0
    held = {sha((E / x).read_bytes()): x for x in D['all'] if x.startswith(HELD)}
    by = {v: k for k, v in held.items()}
    want = {'T.p_any': 'record/cut/all_members_flags.tsv', 'T.p_emp': 'record/cut/all_members_flags.tsv'}
    for name in ('record.tsv', 'record/card_rows.tsv'):
        rows = tsv_text(D['files'][name])
        if not rows or 'read_from_sha256' not in rows[0]:
            F.append(f'{name}: no column read_from_sha256')
            continue
        for k, r in enumerate(rows, start=2):
            n += 1
            cell = (r.get('read_from_sha256') or '').strip()
            parts = [x.strip() for x in cell.split(' | ')] if cell else []
            if not parts:
                F.append(f'{name}:{k}: an empty read_from_sha256 cell')
                continue
            for x in parts:
                if x not in held:
                    F.append(f'{name}:{k}: {x[:16]} is the sha256 of no held file')
            i = r.get('id', '')
            need = want.get(i)
            m = re.fullmatch(r'M\d+\.(emp|pac|lob)_cents', i)
            if m:
                need = 'record/cut/' + {'emp': 'employees_lines.tsv', 'pac': 'pac_lines.tsv', 'lob': 'lobbyists_lines.tsv'}[m.group(1)]
            if need and by.get(need) not in parts:
                F.append(f'{name}:{k} ({i}): does not name {need}')
    return n, F


TESTS = [('inputs', t_inputs), ('recount', t_recount), ('spoke', t_spoke), ('numbers', t_numbers), ('base', t_base), ('lines', t_lines),
         ('words', t_words), ('none', t_none), ('emphasis', t_emphasis), ('small', t_small), ('pronouns', t_pronouns),
         ('manifest', t_manifest), ('dates', t_dates), ('limits', t_limits), ('figure', t_figure), ('quotes', t_quotes),
         ('claims', t_claims), ('exact', t_exact), ('readfrom', t_readfrom), ('pages', t_pages)]


# ---------------------------------------------------------------- planted faults
def setel(D, k, f):
    for e in D['el']:
        if e['element_id'] == k:
            e['text'] = f(e['text'])
    D['html'] = re.sub(r'(data-el="' + re.escape(k) + r'">)(.*?)(</div>)', lambda m: m.group(1) + f(m.group(2)) + m.group(3), D['html'], count=1,
                       flags=re.S)


def p_sum(D):
    setel(D, 'line.emp.sum', lambda s: usd(int(D['R']['P.emp_cents'])))


def p_record(D):
    D['R']['L.emp_cents23'] = str(int(D['R']['L.emp_cents23']) + 100)


def p_base(D):
    setel(D, 'big.label', lambda s: 'senators who spoke')


def p_rest(D):
    setel(D, 'title', lambda s: s.split(' So do ')[0])


def p_degree(D):
    setel(D, 'cmp.head', lambda s: 'Most of the committee: ' + s)


def p_gave(D):
    setel(D, 'line.emp.what', lambda s: 'Anthropic gave')


def p_order(D):
    setel(D, 'against.why', lambda s: 'The gifts came ' + 'af' + 'ter the hearing.')


def p_order_claims(D):
    D['files']['claims.tsv'] = D['files']['claims.tsv'].replace('have a gift on at least one', 'have a gift, paid for, on at least one', 1)


def p_three(D):
    setel(D, 'foot.src', lambda s: s + ' Anthropic, PBC: ' + usd(D['R']['L.three_cents23']) + '.')


def p_name(D):
    first = D['R']['N.none23_names'].split('; ')[0]
    setel(D, 'against.none', lambda s: s.replace(first + ', ', ''))


def p_red(D):
    D['html'] = re.sub(r'<div class="row" data-row="', '<div class="row red" data-row="', D['html'], count=1)


def p_order_rows(D):
    a, b = D['R']['M1.name'], D['R']['M2.name']
    D['R']['M1.name'], D['R']['M2.name'] = b, a


def p_small(D):
    k = [k for k in card_order(D) if 0 < int(D['R'][f'M{k}.emp_cents']) < 10000][0]
    setel(D, f'row.{k}.emp', lambda s: 'none')


def p_pronoun(D):
    D['files']['LIMITS.md'] += '\nThe Senator spoke, and ' + 'h' + 'is turn came early.\n'


def p_manifest(D):
    D['files']['MANIFEST.sha256'] += sha(D['files']['MANIFEST.tsv'].encode()) + '  MANIFEST.tsv\n'


def p_date(D):
    setel(D, 'foot.dates', lambda s: s.replace(day(D['R']['D.through']), 'Dec. 1, 2026'))


def p_limits(D):
    s = D['files']['LIMITS.md']
    head, _, rest = s.partition('\n## ')
    D['files']['LIMITS.md'] = head.split('\n')[0] + '\n\n## ' + rest + '\n' + '\n'.join(head.split('\n')[1:])


def p_figure(D):
    D['html'] = D['html'].replace(f'>{drawn(D)["big.num"]}<', '>18 of 23<', 1)


def p_quote(D):
    D['files']['LIMITS.md'] += '\nThe filing says "a made up quotation of five".\n'


def p_claims(D):
    rows = D['files']['claims.tsv'].split('\n')
    c = rows[1].split('\t')
    c[3] = 'R.rest_any; R.rest_n'
    rows[1] = '\t'.join(c)
    D['files']['claims.tsv'] = '\n'.join(rows)


def p_spoke(D):
    D['captions'] = (E / 'record/hearing/webcast_captions_text_1.vtt').read_bytes() + \
        b'\n\n03:30:00.000 --> 03:30:01.000\nSEN. SMITH: A PLANTED LINE.\n'


def p_inputs(D):
    D['files']['record/input_tables.tsv'] = D['files']['record/input_tables.tsv'].replace(
        tsv_text(D['files']['record/input_tables.tsv'])[3]['sha256'], '0' * 64)


def p_pages(D):
    made = 'plorn vask tiderel umbo crastine welp morrowfen quillard asp brindle hosk varran tepple sunder gaunt orrel pibble cratch'
    D['pages'] = {'made_up_page.html': '<p>' + made + '</p>'}
    D['files']['LIMITS.md'] += '\n' + ' '.join(made.split()[:16]) + '\n'


def p_exact_record(D):
    D['R']['T.p_emp'] = '0.128818'


def p_exact_noline(D):
    D['el'] = [e for e in D['el'] if e['element_id'] != 'cmp.test']
    D['html'] = re.sub(r'<div class="t ctest" data-el="cmp\.test">.*?</div>', '', D['html'], count=1, flags=re.S)


def p_exact_card(D):
    setel(D, 'cmp.test', lambda s: s.replace('p = ' + p2(D['R']['T.p_any']), 'p = 0.68', 1))


def p_exact_foot(D):
    """the line moved into the foot"""
    m = re.search(r'<div class="t ctest" data-el="cmp\.test">.*?</div>', D['html'], flags=re.S)
    D['html'] = D['html'].replace(m.group(0), '', 1).replace('<div class="foot blk">', '<div class="foot blk">' + m.group(0), 1)


def p_readfrom_empty(D):
    L = D['files']['record.tsv'].split('\n')
    c = L[5].split('\t')
    c[-1] = ''
    L[5] = '\t'.join(c)
    D['files']['record.tsv'] = '\n'.join(L)


def p_readfrom_card(D):
    L = D['files']['record/card_rows.tsv'].split('\n')
    c = L[3].split('\t')
    c[-1] = ''
    L[3] = '\t'.join(c)
    D['files']['record/card_rows.tsv'] = '\n'.join(L)


def p_readfrom_wrong(D):
    L = D['files']['record.tsv'].split('\n')
    i = [k for k, x in enumerate(L) if x.startswith('T.p_any\t')][0]
    c = L[i].split('\t')
    c[-1] = c[-1].split(' | ', 1)[1]
    L[i] = '\t'.join(c)
    D['files']['record.tsv'] = '\n'.join(L)


PLANTS = [('a changed sum on the card', p_sum, 'numbers'), ('a changed record value', p_record, 'recount'),
          ('a missing base', p_base, 'base'), ('the other senators\' count dropped from the head', p_rest, 'base'),
          ('a word of degree without the rate', p_degree, 'base'), ('a refused phrase about the company', p_gave, 'words'),
          ('a word of order in a drawn text', p_order, 'words'), ('a word of cause in claims.tsv', p_order_claims, 'words'),
          ('a sum of the three lines under the company\'s name', p_three, 'lines'), ('a dropped name of those with no gift', p_name, 'none'),
          ('an emphasis without a record row', p_red, 'emphasis'), ('rows out of the record\'s order', p_order_rows, 'emphasis'),
          ('a small sum drawn as nothing', p_small, 'small'), ('a pronoun for a person', p_pronoun, 'pronouns'),
          ('a manifest that lists the other', p_manifest, 'manifest'), ('a changed date', p_date, 'dates'),
          ('LIMITS.md not opening on the two gifts left out', p_limits, 'limits'), ('a drawn text unlike elements.tsv', p_figure, 'figure'),
          ('a quotation not in quotes.tsv', p_quote, 'quotes'), ('a claim on rows that do not hold its facts', p_claims, 'claims'),
          ('a speaker label planted for the member with none', p_spoke, 'spoke'), ('an input table\'s changed sha256', p_inputs, 'inputs'),
          ('more than 14 words of an outside page', p_pages, 'pages'), ('a changed p-value in record.tsv', p_exact_record, 'exact'),
          ('the card without the line of the exact test', p_exact_noline, 'exact'), ('the card\'s line with a changed p', p_exact_card, 'exact'),
          ('the line of the exact test moved into the foot', p_exact_foot, 'exact'),
          ('an empty read_from_sha256 cell in record.tsv', p_readfrom_empty, 'readfrom'),
          ('an empty read_from_sha256 cell in record/card_rows.tsv', p_readfrom_card, 'readfrom'),
          ('a p-value row that does not name all_members_flags.tsv', p_readfrom_wrong, 'readfrom')]


def run(name, D):
    f = dict(TESTS)[name]
    try:
        if name == 'spoke':
            return f(D, D.get('captions'))
        return f(D)
    except (KeyError, IndexError, ValueError) as ex:
        return 0, [f'the test stopped: {type(ex).__name__}']


def main():
    D = load()
    if '--pages' in sys.argv:
        P = Path(sys.argv[sys.argv.index('--pages') + 1])
        D['pages'] = {p.name: p.read_text(encoding='utf-8', errors='replace') for p in sorted(P.iterdir()) if p.is_file()}
    bad = 0
    for name, _ in TESTS:
        n, F = run(name, D)
        if name == 'pages' and not D['pages']:
            print('pages: not tested (no folder of saved outside pages given; the entry quotes no outside page)')
            continue
        print(f'{name}: {n} items, {len(F)} faults' + (f' (the control, 23 of 23 beside 10 of 76: p = {EXACT_CONTROL["p"]:.2e})'
                                                         if name == 'exact' and 'p' in EXACT_CONTROL else ''))
        for x in F[:12]:
            print('  FAULT', x)
        bad += len(F)
    refused, by = 0, {}
    for what, plant, test in PLANTS:
        C = copy.deepcopy(D)
        plant(C)
        n, F = run(test, C)
        stopped = any(x.startswith('the test stopped') for x in F)
        ok = bool(F) and not stopped
        refused += ok
        by.setdefault(test, [0, 0])
        by[test][0] += ok
        by[test][1] += 1
        if not ok:
            print(f'  PLANT NOT REFUSED: {what} ({test})')
    print('planted faults by test: ' + '; '.join(f'{k} {a} of {b}' for k, (a, b) in by.items()))
    print(f'planted faults: {refused} of {len(PLANTS)} refused, each by its own test')
    ok = bad == 0 and refused == len(PLANTS)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
