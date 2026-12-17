"""The tests of this folder. Reads only this folder; opens no browser; standard library only. Each test prints its items and faults; then each
planted fault is made in a copy held in memory and must be refused by its own test as a NEW fault (a test that already failed does not count).
Tests:
  recount   every number of record.tsv made again from record/members.tsv, record/who_gave_first.tsv, record/dollars_in_the_table.tsv,
            record/employers.tsv, record/markers.tsv and record/givers.tsv
  pac       every PAC line's fate made again from record/pac_lines.tsv by the rule for voids (a void undoes the payment its own purpose line names;
            where it names none, the latest earlier payment of the same amount to the same committee), then each member's net and first payment that stood
  texts     every number drawn on the seven cards found, in order, in the record.tsv values it rests on
  marks     every mark of the seven cards made again from the record tables: count, group, color, date or share
  words     wordings refused anywhere in the folder's text files
  limits    LIMITS.md opens with the sentence on coordination and carries the seven points and a paragraph for each card
Planted faults: one for each number of record.tsv that a card draws, one for each number drawn, one for each refused wording, the void of
Aug. 27, 2026 set against the wrong payment, a square too many, a square in the wrong group, a mark of the wrong color, a dot at the wrong date.
Usage: python3 -I -B build/check.py. Exit 0 when every test passes and every plant is refused."""
import copy
import datetime as dt
import re
import statistics
import sys
from fractions import Fraction
from pathlib import Path

E = Path(__file__).resolve().parent.parent
TABLES = ('record.tsv', 'elements.tsv', 'record/members.tsv', 'record/who_gave_first.tsv', 'record/pac_lines.tsv', 'record/dollars_in_the_table.tsv',
          'record/employers.tsv', 'record/markers.tsv', 'record/givers.tsv')
REFUSED = [r'\bcoordinated\b', r'\bdirected\b', r'\bbecause\b', r'before the PAC existed', r'\blobbied\b', r'10\.8 times as likely', r'AnthroPAC gave to 89',
           r'current net receipts', r'\bsteer\w*', r'follow(?:s|ed)? (?:its|the PAC\'s|AnthroPAC\'s) picks', r'\bties?\b', r'backed because']
ALLOWED = ['The overlap alone cannot tell us whether anyone shared information or coordinated.']
BIND = {'c1.title': ['A.pct', 'B.pct'], 'c2.title': ['EN', 'EG'], 'c3.title': ['F1', 'A'], 'c5.title': ['T0.pct', 'T3.pct'], 'c6.title': ['GV.f'], 'c3.big.label': ['F2', 'A', 'MED'], 'c1.a.label': ['A', 'P'], 'c1.a.pct': ['A.pct'], 'c1.b.label': ['B', 'O'], 'c1.b.pct': ['B.pct'], 'c1.foot': ['N'],
        'c2.key.87': ['P'], 'c2.key.446': ['O'], 'c2.r01.gap': ['EG'], 'c2.r02.gap': ['EG.next'], 'c2.foot': ['N'],
        'c3.big': ['F1', 'A'], 'c3.pacfirst': ['F2'], 'c3.foot': ['N'],
        'c4.title': ['P.pct', 'G.pct'], 'c4.bar1.label': ['P', 'N'], 'c4.bar2.label': ['G.pick.r', 'G.all.r'], 'c6.bar.label': ['GV.usd.r', 'G.all.r'], 'c4.bar1.pct': ['P.pct'], 'c4.bar2.pct': ['G.pct'], 'c4.foot': ['N'],
        **{f'c5.col{q}.pct': [f'T{q}.pct'] for q in range(4)}, **{f'c5.col{q}.n': [f'T{q}.has', f'T{q}'] for q in range(4)}, 'c5.foot': ['N'],
        'c6.bar.pct': ['GV.pct'], 'c6.people.label': ['GV'], 'c6.people.f': ['GV.f'], 'c6.people.o': ['GV.o'], 'c6.foot': ['N'],
        'c7.title': ['W.pct', 'WO.pct'], 'c7.a.label': ['W.p', 'W'], 'c7.a.pct': ['W.pct'], 'c7.b.label': ['WO.p', 'WO'], 'c7.b.pct': ['WO.pct'], 'c7.foot': ['N']}


def tsv(n, root=E):
    L = (root / n).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:]]


def load():
    D = {n: tsv(n) for n in TABLES}
    D['texts'] = {str(p.relative_to(E)): p.read_text(encoding='utf-8') for p in sorted(E.rglob('*')) if p.is_file() and p.suffix in ('.md', '.tsv', '.txt')
                  and 'fonts' not in p.parts and not p.name.startswith('MANIFEST')}
    return D


def V(D):
    return {r['id']: r['value'] for r in D['record.tsv']}


def hu(fr):
    return int((fr * 2 + 1) // 2)


def pc(a, b):
    return hu(Fraction(100 * a, b))


def t_recount(D):
    v, M, Wf, F = V(D), D['record/members.tsv'], D['record/who_gave_first.tsv'], []
    yes = lambda m, c: m[c] == 'yes'  # noqa: E731
    P = [m for m in M if yes(m, 'anthropac')]
    O = [m for m in M if not yes(m, 'anthropac')]
    a, b = sum(yes(m, 'personal') for m in P), sum(yes(m, 'personal') for m in O)
    gaps = [int(w['days_personal_before_anthropac']) for w in Wf]
    W0 = [m for m in M if yes(m, 'personal_before_2026_06_29')]
    dol = {r['who']: r for r in D['record/dollars_in_the_table.tsv']}
    gall = round(float(dol['all members with such gifts']['usd_in_the_nov26_table']) * 100)
    gpick = round(float(dol['the members AnthroPAC gave to']['usd_in_the_nov26_table']) * 100)
    emp = D['record/employers.tsv']
    G = D['record/givers.tsv']
    fund = sum(round(float(g['personal_usd_to_members_since_2025']) * 100) for g in G if g['gave_to_anthropac'] == 'yes')
    got = {'N': len(M), 'P': len(P), 'O': len(O), 'A': a, 'B': b, 'A.pct': pc(a, len(P)), 'B.pct': pc(b, len(O)),
           'F1': sum(g > 0 for g in gaps), 'F2': sum(g < 0 for g in gaps), 'F0': sum(g == 0 for g in gaps), 'MED': f'{statistics.median(gaps):g}',
           'D1': min(m['anthropac_first_standing_date'] for m in P), 'P.pct': pc(len(P), len(M)),
           'G.all': f'{gall / 100:.2f}', 'G.pick': f'{gpick / 100:.2f}', 'G.pct': pc(gpick, gall),
           'EN': len(emp), 'E1': emp[0]['of_87'], 'E2': emp[0]['of_446'], 'E1.pct': pc(int(emp[0]['of_87']), len(P)), 'E2.pct': pc(int(emp[0]['of_446']), len(O)),
           'EG': hu(Fraction(100 * int(emp[0]['of_87']), len(P)) - Fraction(100 * int(emp[0]['of_446']), len(O))),
           'EG.next': f"{hu(Fraction(100 * int(emp[1]['of_87']), len(P)) - Fraction(100 * int(emp[1]['of_446']), len(O)))} {emp[1]['as_drawn']}",
           'GV': len(G), 'GV.f': sum(g['gave_to_anthropac'] == 'yes' for g in G), 'GV.o': sum(g['gave_to_anthropac'] == 'no' for g in G),
           'GV.usd': f'{fund / 100:.2f}', 'GV.pct': pc(fund, gall), 'GV.usd.r': f'{hu(Fraction(fund, 100)):,}', 'G.pick.r': f'{hu(Fraction(gpick, 100)):,}', 'G.all.r': f'{hu(Fraction(gall, 100)):,}',
           'W': len(W0), 'W.p': sum(yes(m, 'anthropac') for m in W0), 'WO': len(M) - len(W0), 'WO.p': len(P) - sum(yes(m, 'anthropac') for m in W0),
           'GIFTS': sum(int(m['personal_gifts_since_2025']) for m in M),
           'P.usd': f"{sum(float(m['anthropac_net_usd']) for m in P):.2f}"}
    got['W.pct'] = pc(got['W.p'], got['W'])
    got['WO.pct'] = pc(got['WO.p'], got['WO'])
    for q in range(4):
        g = [m for m in M if m['markers'] == str(q)]
        got[f'T{q}'], got[f'T{q}.has'] = len(g), sum(yes(m, 'personal') for m in g)
        got[f'T{q}.pct'] = pc(got[f'T{q}.has'], len(g))
    for m in M:
        n = (m['anthropac'] == 'yes') + (m['marker_lobbyist_gift'] == 'yes') + (m['marker_named_bill'] != 'no')
        if str(n) != m['markers']:
            F.append(f'markers {m["member_key"]}: {n} made again, {m["markers"]} in the table')
        if yes(m, 'personal') != (m['first_personal_date'] != '-') or yes(m, 'personal_before_2026_06_29') != (m['first_personal_date'] < '2026-06-29' and m['first_personal_date'] != '-'):
            F.append(f'personal {m["member_key"]}')
    both = sorted(m['member_key'] for m in P if yes(m, 'personal'))
    if sorted(w['member_key'] for w in Wf) != both:
        F.append('who_gave_first.tsv: not the members with both')
    mm = {m['member_key']: m for m in M}
    for w in Wf:
        m = mm[w['member_key']]
        d = (dt.date.fromisoformat(w['first_anthropac_date']) - dt.date.fromisoformat(w['first_personal_date'])).days
        if (w['first_personal_date'], w['first_anthropac_date']) != (m['first_personal_date'], m['anthropac_first_standing_date']) or str(d) != w['days_personal_before_anthropac']:
            F.append(f'who_gave_first {w["member_key"]}: dates or days differ from members.tsv')
    if gall != sum(round(float(m['personal_usd_since_2025']) * 100) for m in M) or gpick != sum(round(float(m['personal_usd_since_2025']) * 100) for m in P):
        F.append('dollars_in_the_table.tsv: not the sum of members.tsv')
    if gall != sum(round(float(g['personal_usd_to_members_since_2025']) * 100) for g in G):
        F.append('givers.tsv: the givers do not add to the dollars of the table')
    for r in emp:
        if f"{float(Fraction(100 * int(r['of_87']), int(r['n_87'])) - Fraction(100 * int(r['of_446']), int(r['n_446']))):.2f}" != r['gap_points'] or int(r['n_87']) != len(P) or int(r['n_446']) != len(O):
            F.append(f'employers {r["employer"]}: gap not made again')
    if [r['employer'] for r in emp] != [r['employer'] for r in sorted(emp, key=lambda r: (-Fraction(100 * int(r['of_87']), len(P)) + Fraction(100 * int(r['of_446']), len(O)), r['employer']))]:
        F.append('employers: not sorted by the gap')
    for r in D['record/markers.tsv']:
        if (int(r['members']), int(r['with_personal_gifts'])) != (got[f"T{r['markers']}"], got[f"T{r['markers']}.has"]):
            F.append(f'markers.tsv {r["markers"]}: not made again')
    for k, x in got.items():
        if str(x) != v.get(k):
            F.append(f'{k}: {x} made again, {v.get(k)} in record.tsv')
    return len(got) + len(M), F


def named_date(purpose):
    m = re.search(r'\b(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})\b', purpose)
    return None if not m else f"{m.group(3) if len(m.group(3)) == 4 else '20' + m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"


def t_pac(D):
    L, F = D['record/pac_lines.tsv'], []
    by = {}
    for x in L:
        by.setdefault(x['member_key'], []).append(x)
    first = {}
    for k, xs in by.items():
        live = sorted([x for x in xs if float(x['usd']) > 0], key=lambda x: (x['date'], x['transaction']))
        fate = {id(x): 'stands' for x in xs}
        for v in sorted([x for x in xs if float(x['usd']) < 0], key=lambda x: (x['date'], x['transaction'])):
            same = [p for p in live if p['committee_id'] == v['committee_id'] and float(p['usd']) == -float(v['usd']) and p['date'] <= v['date']]
            nd = named_date(v['purpose']) if v['kind'] == 'void' else None
            hit = ([p for p in same if p['date'] == nd] or [None])[0] if nd else (same[-1] if same else None)
            if hit is None:
                F.append(f'pac {k}: the line of {v["date"]} undoes nothing')
                continue
            fate[id(hit)] = f"undone by the line of {v['date']} ({v['filing']}, line {v['line']})"
            fate[id(v)] = 'undoes'
            live.remove(hit)
        for x in xs:
            w = x['what_became_of_it']
            if (fate[id(x)] == 'undoes') != w.startswith('undoes') or (fate[id(x)] != 'undoes' and fate[id(x)] != w):
                F.append(f'pac {k} {x["date"]} line {x["line"]}: "{w}" in the table; the rule gives "{fate[id(x)]}"')
        net = round(sum(float(x['usd']) for x in xs), 2)
        if net > 0:
            s = sorted([x for x in xs if fate[id(x)] == 'stands' and float(x['usd']) > 0], key=lambda x: (x['date'], x['filing'], int(x['line']) if x['line'] != '-' else 0))
            first[k] = (s[0]['date'], s[0]['filing'], s[0]['line'], f'{net:.2f}')
    for m in D['record/members.tsv']:
        want = first.get(m['member_key'])
        have = (m['anthropac_first_standing_date'], m['anthropac_first_standing_filing'], m['anthropac_first_standing_line'], m['anthropac_net_usd']) if m['anthropac'] == 'yes' else None
        if want != have:
            F.append(f'pac {m["member_key"]}: {have} in members.tsv, {want} made again')
    r = V(D).get('RISCH')
    if first.get('risch') and r != f"{first['risch'][0]} {first['risch'][1]} line {first['risch'][2]}":
        F.append(f'RISCH: {r} in record.tsv')
    if sum(1 for x in L if x['table'] == 'record/pac_report_2055736_lines.tsv') != 9:
        F.append('the nine lines of FEC-2055736 are not all read')
    return len(L), F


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
        got = nums(S[k])
        it = iter(got)
        if not all(any(w == g for g in it) for w in want):
            F.append(f'{k}: "{S[k]}" does not carry {want} in order')
        if k.endswith(('.pct', '.n', '.label', '.big', '.gap')) and len(got) != len(want):
            F.append(f'{k}: "{S[k]}" carries numbers not in record.tsv {ids}')
    emp = D['record/employers.tsv']
    for i, r in enumerate(emp, 1):
        g = S.get(f'c2.r{i:02d}.gap', '')
        if nums(g) != [r['gap_points_rounded']] or S.get(f'c2.r{i:02d}.name') != r['as_drawn']:
            F.append(f'c2 row {i}: "{S.get(f"c2.r{i:02d}.name")}" "{g}" is not {r["as_drawn"]} {r["gap_points_rounded"]}')
    Wf = D['record/who_gave_first.tsv']
    for i, w in enumerate(Wf, 1):
        n = w['name'][1:-1].replace('""', '"') if w['name'][:1] == '"' else w['name']
        if S.get(f'c3.r{i:02d}.name') != n:
            F.append(f'c3 row {i}: not {n}')
    for k, t in S.items():
        for n in nums(t):
            if not any(n in nums(x) for x in v.values()) and not re.fullmatch(r'20\d\d|\d{1,2}|1000|100|75|50|25|0|533|21|34|2025|2026', n):
                F.append(f'{k}: the number {n} is not in record.tsv')
    return len(BIND) + len(emp) + len(Wf), F


def t_marks(D):
    F = []
    K = [e for e in D['elements.tsv'] if e['kind'] != 'text']
    M = {m['member_key']: m for m in D['record/members.tsv']}
    v = V(D)
    by = {}
    for e in K:
        c, g = e['element_id'].split('.')[:2]
        by.setdefault((c, g), []).append(e)
    cnt = lambda c, g, col: sum(e['value'] == col for e in by.get((c, g), []))  # noqa: E731
    want = {('c1', 'A', 'red'): v['A'], ('c1', 'A', 'grey'): int(v['P']) - int(v['A']), ('c1', 'B', 'red'): v['B'], ('c1', 'B', 'grey'): int(v['O']) - int(v['B']),
            ('c7', 'A', 'red'): v['W.p'], ('c7', 'A', 'grey'): int(v['W']) - int(v['W.p']), ('c7', 'B', 'red'): v['WO.p'], ('c7', 'B', 'grey'): int(v['WO']) - int(v['WO.p']),
            ('c6', 'F', 'red'): v['GV.f'], ('c6', 'O', 'ink'): v['GV.o'], ('c6', 'F', 'ink'): 0, ('c6', 'O', 'red'): 0}
    for (c, g, col), n in want.items():
        if cnt(c, g, col) != int(n):
            F.append(f'marks {c} {g} {col}: {cnt(c, g, col)} for {n}')
    for c in ('c1', 'c7', 'c6'):
        n = sum(e['kind'] == 'square' for (cc, g), x in by.items() if cc == c for e in x)
        if n != {'c1': 533, 'c7': 533, 'c6': int(v['GV'])}[c]:
            F.append(f'marks {c}: {n} squares')
    # every member once on cards 1 and 7, in the right group and color
    for c, grp, red in (('c1', lambda m: 'A' if m['anthropac'] == 'yes' else 'B', lambda m: m['personal'] == 'yes'),
                        ('c7', lambda m: 'A' if m['personal_before_2026_06_29'] == 'yes' else 'B', lambda m: m['anthropac'] == 'yes')):
        seen = []
        for e in K:
            if e['element_id'].startswith(c + '.'):
                k = e['rests_on'].split(' ')[-1]
                seen.append(k)
                if k not in M or grp(M[k]) != e['element_id'].split('.')[1] or (e['value'] == 'red') != red(M[k]):
                    F.append(f'mark {e["element_id"]}: {k} not in its group or color')
        if sorted(seen) != sorted(M):
            F.append(f'marks {c}: not every member once')
    emp = D['record/employers.tsv']
    for i, r in enumerate(emp, 1):
        for s, col in (('m446', 'pct_446'), ('m87', 'pct_87')):
            e = [x for x in K if x['element_id'] == f'c2.r{i:02d}.{s}']
            colr = 'red' if r['employer'] == 'anthropic' else ('grey' if s == 'm446' else 'ink')
            if len(e) != 1 or e[0]['value'] != f'{colr} {r[col]}':
                F.append(f'c2 row {i} {s}: not {colr} {r[col]}')
    for i, w in enumerate(D['record/who_gave_first.tsv'], 1):
        for s, d, col in (('dot', w['first_personal_date'], 'red'), ('sq', w['first_anthropac_date'], 'ink')):
            e = [x for x in K if x['element_id'] == f'c3.r{i:02d}.{s}']
            if len(e) != 1 or e[0]['value'] != f'{col} {d}':
                F.append(f'c3 row {i} {s}: not {col} {d}')
    T = {r['markers']: r for r in D['record/markers.tsv']}
    dol = {r['who']: r for r in D['record/dollars_in_the_table.tsv']}
    gall = Fraction(dol['all members with such gifts']['usd_in_the_nov26_table'])
    fund = sum(Fraction(g['personal_usd_to_members_since_2025']) for g in D['record/givers.tsv'] if g['gave_to_anthropac'] == 'yes')
    bars = {'c4.bar1': f"red {float(Fraction(100 * int(v['P']), int(v['N']))):.2f}",
            'c4.bar2': f"red {float(100 * Fraction(dol['the members AnthroPAC gave to']['usd_in_the_nov26_table']) / gall):.2f}",
            'c6.bar': f'red {float(100 * fund / gall):.2f}', **{f'c5.col{q}.bar': f"red {T[str(q)]['pct']}" for q in range(4)}}
    for k, val in bars.items():
        e = [x for x in K if x['element_id'] == k]
        if len(e) != 1 or e[0]['value'] != val:
            F.append(f'{k}: not {val}')
    return len(K), F


def t_words(D):
    F, n = [], 0
    for name, x in D['texts'].items():
        for a in ALLOWED:
            x = x.replace(a, '')
        if name == 'CHECKS.md':
            x = re.sub(r'The refused wordings of its test `words` are:[^\n]*', '', x)
        for p in REFUSED:
            n += 1
            if re.search(p, x, re.I):
                F.append(f'{name}: refused wording {p}')
        for ln in x.split('\n'):
            if '10.8' in ln and re.search(r'\b73\b', ln):
                F.append(f'{name}: 10.8 beside 73')
            if re.search(r'\b74\b', ln) and re.search(r'\b73\b', ln):
                F.append(f'{name}: 74 beside 73')
    return n, F


def t_limits(D):
    x, F = D['texts'].get('LIMITS.md', ''), []
    body = [ln for ln in x.split('\n') if ln.strip() and not ln.startswith('#')]
    if not body or body[0] != ALLOWED[0]:
        F.append('LIMITS.md: does not open with the sentence on coordination')
    for i in range(1, 8):
        if not re.search(rf'^{i}\. \*\*', x, re.M):
            F.append(f'LIMITS.md: point {i} missing')
        if f'### Card {i}' not in x:
            F.append(f'LIMITS.md: no paragraph for card {i}')
    return 15, F


TESTS = [('recount', t_recount), ('pac', t_pac), ('texts', t_texts), ('marks', t_marks), ('words', t_words), ('limits', t_limits)]


def run(D):
    out = {}
    for n, f in TESTS:
        out[n] = f(D)
    return out


def plants(D):
    P = []
    v = V(D)
    drawn = set()
    for ids in BIND.values():
        drawn |= set(ids)
    drawn |= {'MED', 'D1', 'F0'} - {'D1'}
    for k in sorted(drawn):
        def f(d, k=k):
            for r in d['record.tsv']:
                if r['id'] == k:
                    r['value'] = re.sub(r'\d', lambda m: str((int(m.group(0)) + 1) % 10), r['value'], count=1)
        P.append((f'number {k} in record.tsv', 'recount', f))
    for k in sorted(BIND):
        if not BIND[k]:
            continue

        def f(d, k=k):
            for e in d['elements.tsv']:
                if e['element_id'] == k:
                    e['text'] = re.sub(r'\d', lambda m: str((int(m.group(0)) + 1) % 10), e['text'], count=1)
        P.append((f'number drawn {k}', 'texts', f))
    for i, p in enumerate(['coordinated', 'directed', 'because', 'before the PAC existed', 'lobbied', '10.8 times as likely', 'AnthroPAC gave to 89',
                           'current net receipts', 'steered', 'followed its picks', '10.8 of the 73', 'ties', 'backed because', '74 and 73']):
        def f(d, p=p):
            d['texts']['LIMITS.md'] += f'\nThe PAC words: {p}.\n'
        P.append((f'refused wording "{p}"', 'words', f))

    def risch(d):
        for x in d['record/pac_lines.tsv']:
            if x['member_key'] == 'risch' and x['line'] == '104':
                x['what_became_of_it'] = 'stands'
            if x['member_key'] == 'risch' and x['line'] == '115':
                x['what_became_of_it'] = 'undone by the line of 2026-08-27 (FEC-2013792, line 114)'
        for m in d['record/members.tsv']:
            if m['member_key'] == 'risch':
                m['anthropac_first_standing_date'], m['anthropac_first_standing_line'] = '2026-08-06', '104'
    P.append(('the void of Aug. 27, 2026 set against the payment of Aug. 6 by the old rule (Risch)', 'pac', risch))

    def more(d):
        e = [x for x in d['elements.tsv'] if x['element_id'] == 'c1.A.001'][0]
        d['elements.tsv'].append(dict(e, element_id='c1.A.088'))
    P.append(('a square too many on card 1', 'marks', more))

    def group(d):
        for x in d['elements.tsv']:
            if x['element_id'] == 'c7.B.001':
                x['element_id'] = 'c7.A.999'
    P.append(('a member in the wrong group on card 7', 'marks', group))

    def color(d):
        for x in d['elements.tsv']:
            if x['element_id'] == 'c6.O.087' or (x['element_id'].startswith('c6.O.') and x is [y for y in d['elements.tsv'] if y['element_id'].startswith('c6.O.')][-1]):
                x['value'] = 'red'
    P.append(('a mark of the wrong color on card 6', 'marks', color))

    def dot(d):
        for x in d['elements.tsv']:
            if x['element_id'] == 'c3.r10.sq':
                x['value'] = 'ink 2026-06-29'
    P.append(('a dot at the wrong date on card 3', 'marks', dot))

    def bar(d):
        for x in d['elements.tsv']:
            if x['element_id'] == 'c5.col2.bar':
                x['value'] = 'red 66.12'
    P.append(('a bar at the wrong share on card 5', 'marks', bar))

    def lim(d):
        d['texts']['LIMITS.md'] = d['texts']['LIMITS.md'].replace('### Card 4', '### card 4')
    P.append(('LIMITS.md without the paragraph of card 4', 'limits', lim))
    return P


def main():
    D = load()
    base = run(D)
    bad = 0
    for n, (k, F) in base.items():
        print(f'{n}: {k} items, {len(F)} faults')
        for f in F[:20]:
            print('  FAULT', f)
        bad += len(F)
    P = plants(D)
    caught, missed = 0, []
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
