"""The tests of this folder. Reads only this folder; opens no browser; standard library only. Each test prints its items and faults; then each
planted fault is made in a copy held in memory and must be refused by its own test as a NEW fault.
Tests:
  dates     gift, memo and transfer dates in the 28 examples, the heading on card 1 and the date caution on card 3
  recount   every number of record.tsv made again from record/timing_73.tsv, record/member_check.tsv, record/apg1_members.tsv,
            record/lobbyist_gifts.tsv, record/comparison_135.tsv and the date printed on the saved Form 1
  texts     every number drawn on the four cards found, in order, in the record.tsv values it rests on; no number drawn that is not in record.tsv
  marks     every mark made again: card 1 each member's square in the group its two dates give; card 2 both bars on one scale of dollars;
            card 3 each member's square in the block its row of member_check.tsv gives; card 4 each dot at its date, each crop the bytes of its png
  originals each saved original's sha256 equal to the one recorded with its address (record/originals/originals.tsv) and in crops.tsv
  words     wordings refused anywhere in the folder's text files
  limits    LIMITS.md opens with its first sentence and carries the points the review requires
Usage: python3 -I -B build/check.py. Exit 0 when every test passes and every plant is refused."""
import copy
import datetime as dt
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
import runpy
read_pages = runpy.run_path(str(Path(__file__).with_name('source_pages.py')))['read_pages']

E = Path(__file__).resolve().parent.parent
TABLES = ('record/allocation_dates.tsv', 'record/allocations_added.tsv', 'record.tsv', 'elements.tsv', 'record/four_committee_comparisons.tsv', 'record/timing_73.tsv', 'record/member_check.tsv', 'record/apg1_members.tsv', 'record/head_start.tsv', 'record/size.tsv',
          'record/gifts_of_3500.tsv', 'record/lobbyist_gifts.tsv', 'record/comparison_135.tsv', 'record/crops/crops.tsv', 'record/originals/originals.tsv')
REFUSED = [r'\bcoordinat\w*', r'\bsteer\w*', r'\bdirected\b', r'\bchose\b', r'\bdecided\b', r'\bbecause\b', r'\bviolat\w*', r'broke (?:a|the) (?:rule|law)', r'at the limit',
           r'maxed out', r'run out of room', r'\bexhausted\b', r'\bRisch\b', r'\bties?\b', r'\blobbied\b', r'\bduplicat\w*', r'AnthroPAC reported']
ALLOWED = ['The overlap alone cannot tell us whether anyone shared information or coordinated.', 'The tally cannot establish that donors had exhausted their options.',
           'That small overlap tells us nothing about who made the decisions.']
BIND = {'c1.title': ['G1', 'B73'], 'c1.G1.n': ['G1'], 'c1.G2.n': ['G2'], 'c1.G3.n': ['G3'], 'c1.G4.n': ['G4'],
        'c2.title': ['PAC.r', 'P', 'PERS.r'], 'c2.bar1.val': ['PAC.r'], 'c2.bar2.val': ['PERS.r'], 'c2.bar1.label': ['P'], 'c2.bar2.label': ['P'], 'c2.counted': ['B73', 'NONE'],
        'c3.title': ['C58', 'C66'], 'c3.big': ['C58', 'C66'], 'c3.A.label': ['C40'], 'c3.B.label': ['C18'], 'c3.C.label': ['C8'],
        'c4.total': ['L7', 'L.usd', 'L5', 'L7', 'LMIN', 'LMAX'], 'c1.foot': ['N'], 'c2.foot': ['N'], 'c3.foot': ['N'], 'c4.foot': ['N']}
MONTHS = {'Jan.': 1, 'Feb.': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 'July': 7, 'Aug.': 8, 'Sept.': 9, 'Oct.': 10, 'Nov.': 11, 'Dec.': 12}


def tsv_text(x):
    L = x.rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, r.split('\t'))) for r in L[1:]]


def load():
    D = {n: tsv_text((E / n).read_text(encoding='utf-8')) for n in TABLES}
    D['texts'] = {str(p.relative_to(E)): p.read_text(encoding='utf-8') for p in sorted(E.glob('*')) if p.is_file() and p.suffix in ('.md', '.tsv', '.txt')
                  and not p.name.startswith('MANIFEST')}
    D['bytes'] = {str(p.relative_to(E)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((E / 'record').rglob('*')) if p.is_file() and p.parent.name in ('crops', 'originals')}
    pages = read_pages()
    D['bytes'].update({'record/originals/' + k: hashlib.sha256(v).hexdigest() for k,v in pages.items()})
    D['form1'] = pages['fec_form1_1957481.html'].decode('latin-1')
    D['lda'] = json.loads((E / 'record' / 'originals' / 'lda_contributions_lobbyist_151129.json').read_text(encoding='utf-8'))
    D['board'] = {i:json.loads((E / f'record/originals/lda_contributions_lobbyist_{i}.json').read_bytes()) for i in ('151129', '152656')}
    D['payroll'] = (E / 'record/originals/1976505.fec').read_bytes().split(b'\n')[13].decode('latin1').split('\x1c')
    return D


def V(D):
    return {r['id']: r['value'] for r in D['record.tsv']}


def hu(fr):
    return int((fr * 2 + 1) // 2)


def c_(s):
    return int(round(Fraction(s) * 100))


def iso(text):
    m = re.search(r'(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) (\d{1,2}), (\d{4})', text)
    return f'{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}' if m else None


def t_recount(D):
    v, F = V(D), []
    T, C, M = D['record/timing_73.tsv'], D['record/member_check.tsv'], D['record/apg1_members.tsv']
    m = re.search(r'2\. Date: (\d\d)/(\d\d)/(\d{4})', D['form1'])
    reg = f'{m.group(3)}-{m.group(1)}-{m.group(2)}'
    d1 = min(t['first_pac'] for t in T)
    grp = lambda t: 'G4' if t['first_pac'] < t['first_personal'] else ('G1' if t['first_personal'] < reg else ('G2' if t['first_personal'] < d1 else 'G3'))  # noqa: E731
    P = [x for x in M if x['anthropac'] == 'yes']
    pers87 = sum(c_(x['personal_usd_since_2025']) for x in P)
    pers73 = sum(c_(t['dollars_before']) + c_(t['dollars_same_day']) + c_(t['dollars_after']) for t in T)
    if pers87 != pers73:
        F.append(f'personal dollars: {pers87} cents to the 87, {pers73} to the 73')
    pac = sum(c_(x['anthropac_net_usd']) for x in P)
    c66 = [x for x in C if x['pac'] == 'yes']
    lob = []
    for f in D['lda']['results']:
        lob += f['contribution_items']
    LG = D['record/lobbyist_gifts.tsv']
    if sorted((r['gift_date'], r['usd']) for r in LG) != sorted((c['date'], c['amount']) for c in lob):
        F.append('lobbyist_gifts.tsv: not the gifts of the saved lda.gov record')
    mm = {x['member_key']: x for x in M}
    days = []
    for r in LG:
        x = mm[r['member_key']]
        want = x['anthropac_first_standing_date'] if x['anthropac'] == 'yes' else '-'
        if r['anthropac_first_date'] != want:
            F.append(f'lobbyist_gifts {r["member_key"]}: AnthroPAC date {r["anthropac_first_date"]}, the APG1 record {want}')
        if want != '-':
            d = (dt.date.fromisoformat(want) - dt.date.fromisoformat(r['gift_date'])).days
            days.append(d)
            if str(d) != r['days']:
                F.append(f'lobbyist_gifts {r["member_key"]}: days')
    w = [r for r in D['record/comparison_135.tsv'] if r['basis'] == 'with_campaign_allocations']
    sm = lambda k: sum(int(r[k]) for r in w)  # noqa: E731
    tot = pers73
    p1 = lambda a: f'{hu(Fraction(1000 * a, tot)) / 10:.1f}'  # noqa: E731
    got = {'N': len(M), 'B73': len(T), 'REG': reg, 'D1': d1, **{g: sum(grp(t) == g for t in T) for g in ('G1', 'G2', 'G3', 'G4')},
           'P': len(P), 'PAC.usd': f'{pac / 100:.2f}', 'PAC.r': f'{hu(Fraction(pac, 100)):,}', 'PERS.usd': f'{pers87 / 100:.2f}', 'PERS.r': f'{hu(Fraction(pers87, 100)):,}',
           'NONE': sum(c_(x['personal_usd_since_2025']) == 0 for x in P), 'SCALE': '4000000',
           'C66': len(c66), 'C40': sum(x['before_first_PAC'] == 'campaign rows' for x in c66), 'C18': sum(x['before_first_PAC'] == 'allocation' for x in c66),
           'C8': sum(x['before_first_PAC'] == 'unresolved or below' for x in c66), 'L7': len(LG), 'L.usd': f"{sum(Fraction(r['usd']) for r in LG):,.0f}", 'L5': len(days),
           'LMIN': min(days), 'LMAX': max(days), 'PB': p1(sum(c_(t['dollars_before']) for t in T)), 'PS': p1(sum(c_(t['dollars_same_day']) for t in T)),
           'PA': p1(sum(c_(t['dollars_after']) for t in T)), 'CMP.f': f"{sm('found_pac')} of {sm('found_pac') + sm('found_no_pac')}",
           'CMP.o': f"{sm('other_pac')} of {sm('other_pac') + sm('other_no_pac')}",
           'CMP.alike': sum(int(r[k]) for r in w if int(r['found_pac']) + int(r['found_no_pac']) and int(r['other_pac']) + int(r['other_no_pac'])
                            for k in ('found_pac', 'found_no_pac', 'other_pac', 'other_no_pac'))}
    got['C58'] = got['C40'] + got['C18']
    four = D['record/four_committee_comparisons.tsv']
    ref = [r for r in four if (r['filing'], r['line']) in {('2025376', '22510'), ('2019533', '60')}]
    back = sorted({r['member_key'] for r in ref} - {x['member_key'] for x in P})
    got['ALT.P'] = len(P) + len(back)
    got['ALT.usd'] = f"{(pac + sum(c_(r['amount']) for r in ref)) / 100:,.0f}"
    got['ALT.pers'] = f"{(pers87 + sum(c_(mm[k]['personal_usd_since_2025']) for k in back)) / 100:,.2f}"
    got['ALT.both'] = len(T) + sum(c_(mm[k]['personal_usd_since_2025']) > 0 for k in back)
    for k in back:      # each such member: two equal receipts and one refund in the committee's reports, net equal to the PAC's own payment
        rows = [r for r in four if r['member_key'] == k]
        rec = [r for r in rows if r['form'].startswith('SA11')]
        if len(rec) != 2 or len({r['amount'] for r in rec}) != 1:
            F.append(f'four committees {k}: not two equal receipts')
    for t in T:
        if grp(t) != {'before registration': 'G1', 'registered before first outlay': 'G2', 'personal later in season but first for this member': 'G3', 'PAC first': 'G4'}[t['period']]:
            F.append(f'timing {t["member_key"]}: dates give {grp(t)}, the table says {t["period"]}')
    for k, x in got.items():
        if str(x) != v.get(k):
            F.append(f'{k}: {x} made again, {v.get(k)} in record.tsv')
    return len(got) + len(T), F


def nums(s):
    return [x.rstrip('.,').replace(',', '') for x in re.findall(r'\d[\d,.]*', s)]


def t_texts(D):
    v, F = V(D), []
    S = {e['element_id']: e['text'] for e in D['elements.tsv'] if e['kind'] == 'text'}
    for k, ids in BIND.items():
        if k not in S:
            F.append(f'{k}: no such text')
            continue
        want = [x for i in ids for x in nums(v[i])]
        it = iter(nums(S[k]))
        if not all(any(w == g for g in it) for w in want):
            F.append(f'{k}: "{S[k]}" does not carry {want} in order')
    for k, d in (('c1.reg', 'REG'), ('c1.d1', 'D1')):
        if iso(S.get(k, '')) != v[d]:
            F.append(f'{k}: the date drawn is not {v[d]}')
    allv = [n for x in v.values() for n in nums(x)]
    for i, r in enumerate(D['record/lobbyist_gifts.tsv'], 1):     # card 4's rows rest on record/lobbyist_gifts.tsv
        if nums(S.get(f'c4.r{i}.usd', '')) != [f"{Fraction(r['usd']):.0f}"] or (r['days'] != '-' and nums(S.get(f'c4.r{i}.days', '')) != [r['days']]):
            F.append(f'c4 row {i}: not {r["member"]} {r["usd"]} {r["days"]}')
        allv += [r['days'], f"{Fraction(r['usd']):.0f}"]
    for k, t in S.items():
        for n in nums(t):
            if n not in allv and not re.fullmatch(r'20\d\d|\d{1,2}|1957481|3500|0|1|2|3|4|1500|750|500|-', n):
                F.append(f'{k}: the number {n} is not in record.tsv')
    return len(BIND), F


def t_marks(D):
    F, v = [], V(D)
    K = [e for e in D['elements.tsv'] if e['kind'] != 'text']
    T = {t['member_key']: t for t in D['record/timing_73.tsv']}
    reg, d1 = v['REG'], v['D1']
    seen = []
    for e in K:
        if e['element_id'].startswith('c1.'):
            _, k, fp, fa = e['rests_on'].split(' ')
            k = k
            seen.append(k)
            t = T.get(k)
            g = None if not t else ('G4' if t['first_pac'] < t['first_personal'] else ('G1' if t['first_personal'] < reg else ('G2' if t['first_personal'] < d1 else 'G3')))
            if not t or (fp, fa) != (t['first_personal'], t['first_pac']) or g != e['element_id'].split('.')[1] or e['value'] != ('ink' if g == 'G4' else 'red'):
                F.append(f'card 1 {e["element_id"]}: {k} not in the group its dates give')
    if sorted(seen) != sorted(T):
        F.append('card 1: not every member of the 73 once')
    S = {r['what']: r for r in D['record/size.tsv']}
    scale = Fraction(v['SCALE'])
    for k, what in (('c2.bar1', 'AnthroPAC net to the 87 recipients'), ('c2.bar2', 'personal gifts to the 87 recipients')):
        e = [x for x in K if x['element_id'] == k]
        want = f"{float(Fraction(S[what]['usd']) / scale * 100):.4f}"
        if len(e) != 1 or e[0]['value'].split(' ')[1] != want:
            F.append(f'{k}: not {want}% of the one scale of ${scale:,}')
    C = {c['member_key']: c for c in D['record/member_check.tsv'] if c['pac'] == 'yes'}
    blk = {'campaign rows': 'A', 'allocation': 'B', 'unresolved or below': 'C'}
    seen = []
    for e in K:
        if e['element_id'].startswith('c3.'):
            k = e['rests_on'].split(' ')[1]
            seen.append(k)
            if k not in C or blk[C[k]['before_first_PAC']] != e['element_id'].split('.')[1] or e['value'] != ('grey' if blk[C[k]['before_first_PAC']] == 'C' else 'red'):
                F.append(f'card 3 {e["element_id"]}: {k} not in its block')
    if sorted(seen) != sorted(C):
        F.append('card 3: not every member of the 66 once')
    LG = {r['member_key']: r for r in D['record/lobbyist_gifts.tsv']}
    for e in K:
        if e['kind'] == 'dot' and e['element_id'].startswith('c4.'):
            k = e['rests_on'].split(' ')[1]
            want = LG[k]['gift_date'] if e['element_id'].endswith('.gift') else LG[k]['anthropac_first_date']
            if e['value'].split(' ')[1] != want:
                F.append(f'{e["element_id"]}: not at {want}')
    cr = {r['crop']: r for r in D['record/crops/crops.tsv']}
    for e in K:
        if e['kind'] == 'crop':
            r = cr[e['element_id'].split('.', 2)[2]]
            if not (e['value'] == r['png_sha256'] == D['bytes'].get('record/' + r['png'])):
                F.append(f'{e["element_id"]}: the crop is not the bytes recorded for it')
    return len(K), F


def t_originals(D):
    F = []
    O = {r['file']: r for r in D['record/originals/originals.tsv']}
    for name, r in O.items():
        if D['bytes'].get('record/originals/' + name) != r['sha256']:
            F.append(f'original {name}: its bytes are not the ones saved from {r["address"]}')
    for r in D['record/crops/crops.tsv']:
        n = r['original'].split('/')[-1]
        if n not in O or O[n]['sha256'] != r['original_sha256']:
            F.append(f'crop {r["crop"]}: rendered from bytes other than the saved original')
    for lid, uuid, name in [('151129', '4929fffa-404d-4e30-bb36-da3e6ae73834', 'POWELL'),
                            ('152656', 'd76c79be-b24e-4c07-a5f8-d7b6a817f661', 'PETERS')]:
        rows = D['board'][lid]['results']
        record = [z for z in rows if z['filing_uuid'] == uuid and z['filing_year'] == 2026 and z['filing_period'] == 'mid_year']
        if (len(record) != 1 or record[0]['lobbyist']['last_name'] != name or
                record[0]['registrant']['name'] != 'ANTHROPIC' or
                'Board Member for Anthropic PBC Political Action Committee (AnthroPAC)' not in (record[0]['comments'] or '')):
            F.append('LD-203 comments for ' + lid)
    pay = D['payroll']
    if (pay[1],pay[7],pay[8],pay[9],pay[19],pay[23],pay[24]) != ('C00946111','Powell','Jared','Kersey','20260430','Anthropic','Public Policy'):
        F.append('name on the payroll receipt')
    return len(O), F


def t_words(D):
    F, n = [], 0
    for name, x in D['texts'].items():
        for a in ALLOWED:
            x = x.replace(a, '')
        if name == 'elements.tsv':      # the drawn texts only; member keys in the rests_on column are not drawn
            x = '\n'.join(r.split('\t')[3] for r in x.split('\n') if r.count('\t') >= 5)
        if name == 'CHECKS.md':
            x = re.sub(r'The refused wordings[^\n]*', '', x)
        for p in REFUSED:
            n += 1
            if re.search(p, x, re.I):
                F.append(f'{name}: refused wording {p}')
    return n, F


def t_limits(D):
    x, F = D['texts'].get('LIMITS.md', ''), []
    body = [ln for ln in x.split('\n') if ln.strip() and not ln.startswith('#')]
    if not body or body[0] != ALLOWED[0]:
        F.append('LIMITS.md: does not open with its first sentence')
    v = V(D)
    for s in [ALLOWED[1], ALLOWED[2], 'Form 1 gives no middle name or common identifier.', 'before refund corrections', v['CMP.f'], v['CMP.o'], f"only {v['CMP.alike']} members",
              f"{v['PB']}%", f"{v['PS']}%", f"{v['PA']}%", 'by name', f"{v['ALT.P']} recipients and ${v['ALT.usd']}", f"${v['ALT.pers']}", 'Yakym',
              'each committee\'s net equals the PAC\'s own payment']:
        if s not in x:
            F.append(f'LIMITS.md: lacks "{s}"')
    return 17, F



def t_dates(D):
    problems = []
    details = D['record/allocation_dates.tsv']
    row = {x['key']: x for x in details}
    examples = D['record/allocations_added.tsv']
    if len(row) != 28 or len(details) != 28 or {q['member_key'] for q in examples} != set(row):
        return len(details), ['incomplete allocation examples']
    members = {z['member_key']: z for z in D['record/member_check.tsv']}
    timeline = {z['member_key']: z['first_pac'] for z in D['record/timing_73.tsv']}
    for label, counts in [('before_first_PAC', [10, 3, 5]), ('before_June29', [11, 1, 6])]:
        seen = set()
        found = [0, 0, 0]
        for z in examples:
            if label not in z['where_counted'].split(','):
                continue
            k = z['member_key']
            q = row[k]
            seen.add(k)
            cutoff = '20260629' if label == 'before_June29' else timeline[k].replace('-', '')
            if (q['gross_date'] != z['gross_date'].replace('-', '') or
                    q['allocation_date'] != z['allocation_date'].replace('-', '') or
                    max(q['gross_date'], q['allocation_date']) >= cutoff or
                    q['campaign_report'] != z['campaign_file'] or q['donor_report'] != z['gross_file'] or
                    q['transfer_line'] != z['transfer_line'] or q['share_line'] != z['allocation_line'] or
                    q['donor_line'] != z['gross_line'] or q['memo_id'] != z['transaction'] or
                    Fraction(z['allocation_usd']) != 3500):
                problems.append(f'{k}: source or date for allocation')
            dt.date.fromisoformat(q['transfer_date'][:4] + '-' + q['transfer_date'][4:6] + '-' + q['transfer_date'][6:])
            found[0 if q['transfer_date'] < cutoff else 1 if q['transfer_date'] == cutoff else 2] += 1
        if seen != {k for k, z in members.items() if z[label] == 'allocation'} or found != counts:
            problems.append(f'{label}: members or transfer dates {found}')
    text = {x['element_id']: x['text'] for x in D['elements.tsv']}
    if text.get('c1.kicker') != 'Personal gifts came first':
        problems.append('personal gift order in the heading')
    if 'campaign records date' not in text.get('c3.title', '') or '10 were earlier, 3 were on the same day and 5 were later' not in D['texts']['LIMITS.md']:
        problems.append('the gift and transfer dates must be distinguished')
    if 'the campaign dated before the PAC paid' not in text.get('c3.B.label', ''):
        problems.append('the square label must name the campaign date')
    return len(details), problems

TESTS = [('dates', t_dates), ('recount', t_recount), ('texts', t_texts), ('marks', t_marks), ('originals', t_originals), ('words', t_words), ('limits', t_limits)]


def plants(D):
    P = []
    bump = lambda s: re.sub(r'\d', lambda m: str((int(m.group(0)) + 1) % 10), s, count=1)  # noqa: E731
    for k in sorted({i for ids in BIND.values() for i in ids} | {'REG', 'D1', 'PB', 'PS', 'PA', 'ALT.P', 'ALT.usd', 'ALT.pers', 'ALT.both'}):
        def f(d, k=k):
            for r in d['record.tsv']:
                if r['id'] == k:
                    r['value'] = bump(r['value'])
        P.append((f'number {k} in record.tsv', 'recount', f))
    for k in sorted(BIND):
        def f(d, k=k):
            for e in d['elements.tsv']:
                if e['element_id'] == k:
                    e['text'] = bump(e['text'])
        P.append((f'number drawn {k}', 'texts', f))
    for p in ['coordinated', 'steered', 'directed', 'chose', 'decided', 'because', 'violated', 'broke the rule', 'Risch', 'ties', 'lobbied', 'duplicate', 'AnthroPAC reported']:
        def f(d, p=p):
            d['texts']['LIMITS.md'] += f'\nThe PAC: {p}.\n'
        P.append((f'refused wording "{p}"', 'words', f))
    for p in ['at the limit', 'maxed out', 'run out of room', 'exhausted']:     # a "limit" word on card 3
        def f(d, p=p):
            for e in d['elements.tsv']:
                if e['element_id'] == 'c3.A.label':
                    e['text'] += f', {p}'
            d['texts']['elements.tsv'] = '\n'.join('\t'.join(e.values()) for e in d['elements.tsv'])
        P.append((f'card 3: the words "{p}" on the card', 'words', f))

    def wrong_date_text(d):
        for e in d['elements.tsv']:
            if e['element_id'] == 'c1.reg':
                e['text'] = e['text'].replace('April 3', 'April 13')
    P.append(('card 1: a wrong registration date drawn', 'texts', wrong_date_text))

    def wrong_date_mark(d):
        for e in d['elements.tsv']:
            if e['element_id'] == 'c1.G2.01':
                p = e['rests_on'].split(' ')
                p[2] = '2026-03-01'
                e['rests_on'] = ' '.join(p)
    P.append(('card 1: a square at a wrong date', 'marks', wrong_date_mark))

    def two_scales(d):
        for e in d['elements.tsv']:
            if e['element_id'] == 'c2.bar1':
                e['value'] = 'ink 100.0000'
    P.append(('card 2: two bars on two scales', 'marks', two_scales))

    def crop_bytes(d):
        k = [n for n in d['bytes'] if n.endswith('form1_officers.png')][0]
        d['bytes'][k] = hashlib.sha256(b'another picture').hexdigest()
    P.append(('card 4: a crop that is not the bytes of its saved original render', 'marks', crop_bytes))

    def orig_bytes(d):
        k = [n for n in d['bytes'] if n.endswith('fec_form1_1957481.html')][0]
        d['bytes'][k] = hashlib.sha256(b'retyped').hexdigest()
    P.append(('card 4: a saved original changed', 'originals', orig_bytes))

    def block(d):
        for e in d['elements.tsv']:
            if e['element_id'] == 'c3.C.01':
                e['element_id'] = 'c3.A.99'
    P.append(('card 3: a member in the wrong block', 'marks', block))

    def dot(d):
        for e in d['elements.tsv']:
            if e['element_id'] == 'c4.r2.pac':
                e['value'] = 'ink 2026-08-06'
    P.append(('card 4: a payment at the wrong date', 'marks', dot))

    def lim(d):
        d['texts']['LIMITS.md'] = d['texts']['LIMITS.md'].replace('Form 1 gives no middle name', 'Form 1 gives no name')
    P.append(('LIMITS.md without the sentence on Form 1', 'limits', lim))
    def change_heading(d):
        for u in d['elements.tsv']:
            if u['element_id'] == 'c1.kicker':
                u['text'] = 'The PAC came first'
    P.append(('wrong heading', 'dates', change_heading))

    def early_transfer(d):
        for u in d['record/allocation_dates.tsv']:
            if u['key'] == 'coons':
                u['transfer_date'] = u['allocation_date']
    P.append(('transfer confused with the original gift', 'dates', early_transfer))

    def wrong_allocation(d):
        d['record/allocations_added.tsv'][0]['allocation_usd'] = '1000.00'
    P.append(('wrong allocation amount', 'dates', wrong_allocation))

    def note_without_dates(d):
        d['texts']['LIMITS.md'] = d['texts']['LIMITS.md'].replace('10 were earlier', '18 were earlier')
    P.append(('missing transfer qualification', 'dates', note_without_dates))
    def wrongly_dated(d):
        for u in d['elements.tsv']:
            if u['element_id'] == 'c3.B.label':
                u['text'] = '18 earlier transfers'
    P.append(('transfer in the square label', 'dates', wrongly_dated))
    for ident in ('151129', '152656'):
        def missing_board(d, ident=ident):
            for row in d['board'][ident]['results']:
                row['comments'] = None
        P.append(('board disclosure ' + ident, 'originals', missing_board))
    P.append(('payroll name', 'originals', lambda d: d['payroll'].__setitem__(9, '')))
    return P


def main():
    D = load()
    base = {n: f(D) for n, f in TESTS}
    bad = 0
    for n, (k, F) in base.items():
        print(f'{n}: {k} items, {len(F)} faults')
        for f in F[:20]:
            print('  FAULT', f)
        bad += len(F)
    caught, missed = 0, []
    P = plants(D)
    for name, test, f in P:
        d = copy.deepcopy(D)
        f(d)
        _, F = dict(TESTS)[test](d)
        if set(F) - set(base[test][1]):
            caught += 1
        else:
            missed.append(name)
    print(f'planted faults: {caught} of {len(P)} refused' + (f'; NOT REFUSED: {missed}' if missed else ''))
    ok = not bad and not missed
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
