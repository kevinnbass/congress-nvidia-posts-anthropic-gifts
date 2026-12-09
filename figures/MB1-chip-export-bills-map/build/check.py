"""Checks the entry against itself: every number of the drawn strings and of the record, from the tables of record/.
Tests: (1) record.tsv equals what build/make_record.py makes from record/; (2) every string names cells of record.tsv, and every number
in it is a number of those cells (as printed), a quoted part of an official title stands whole in the title; (3) the set's rules, recounted
from record/list_of_34.tsv: rule B gives exactly the nine, rule A the nine and one more; the denominator from record/denominator.tsv;
(4) both directions recounted from record/members_main_count.tsv, record/sponsors.tsv and record/denominator.tsv; (5) the grid of
namings equals record/namings.tsv; (6) every sponsor's figure and rank equal the members table; (7) the namings by title alone stand
apart from every count; (8) the clients of record/clients_by_bill.tsv are counted once by the rule of LIMITS.md in two steps (the fold;
then names joined by reading only where one name itself says so), the counts of record.tsv equal the organisations counted, and
record/client_name_pairs.tsv lists every pair the rule folds or joins and only near pairs it leaves apart.
Test (1) copies the tables into a temporary folder, which Python removes when the test ends.
Usage: python3 -I -B build/check.py            exit 0 only when every test passes.
       python3 -I -B build/check.py --plant     plants one fault per test in a copy held in memory; exit 0 only when every planted fault
                                                is refused by its test (the controls).
Reads only this folder. Writes nothing and removes nothing."""
import copy
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
spec = importlib.util.spec_from_file_location('make_record', HERE / 'make_record.py')
MR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(MR)
NINE = ['H.R. 3447', 'H.R. 5885', 'H.R. 6875', 'H.R. 8170', 'S. 1705', 'S. 3150', 'S. 4281', 'S. 4456', 'S. 5252']
NUM = re.compile(r'\d(?:[\d,]*\d)?(?:\.\d+)?')


def tsv(p):
    return MR.tsv(p)


def load():
    R = FOLDER / 'record'
    d = {n: tsv(R / f'{n}.tsv') for n in ('bills', 'sponsors', 'members_main_count', 'list_of_34', 'denominator', 'denominator_referrals',
                                          'both_directions', 'grid', 'namings', 'title_only', 'filings', 'committee_rows', 'pairs', 'committee_measure', 'clients_by_bill', 'client_name_pairs', 'near_title', 'denominator_steps', 'sponsor_channels')}
    d['record'] = tsv(FOLDER / 'record.tsv')
    d['elements'] = tsv(FOLDER / 'elements.tsv')
    return d


def t_record(d):
    import tempfile
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        tR = Path(tmp) / 'record'
        tR.mkdir()
        for n in ('bills', 'sponsors', 'members_main_count', 'list_of_34', 'denominator', 'denominator_referrals', 'both_directions',
                  'grid', 'namings', 'title_only', 'filings', 'committee_rows', 'pairs', 'committee_measure', 'clients_by_bill', 'near_title', 'denominator_steps', 'sponsor_channels'):
            rows = d[n]
            h = list(rows[0])
            (tR / f'{n}.tsv').write_text('\t'.join(h) + '\n' + ''.join('\t'.join(r[x] for x in h) + '\n' for r in rows))
        made = MR.cells(tR)
    have = d['record']
    bad = []
    if len(made) != len(have):
        bad.append(f'record.tsv has {len(have)} cells, make_record gives {len(made)}')
    for a, b in zip(made, have):
        if any(a[h] != b[h] for h in MR.HEAD):
            bad.append(f'cell {b["id"]}: record.tsv {b["value"]!r}, made {a["value"]!r}')
    return bad


def t_strings(d):
    cells = {r['id']: r for r in d['record']}
    bad = []
    for e in d['elements']:
        rs = [x.strip() for x in e['rests_on'].split(';') if x.strip()]
        rs = [x for x in rs if not x.startswith('census')]
        for x in rs:
            if x not in cells:
                bad.append(f'{e["element_id"]}: names {x}, not a cell of record.tsv')
        allowed = set()
        for x in rs:
            if x in cells:
                allowed |= set(NUM.findall(cells[x]['printed'])) | set(NUM.findall(cells[x]['value']))
        for n in NUM.findall(e['text']):
            if n not in allowed:
                bad.append(f'{e["element_id"]}: the number {n} is in none of its cells ({e["rests_on"]})')
        m = re.fullmatch(r'"\.\.\.(.+)\.\.\."', e['text'])
        if m:
            src = [cells[x]['value'] for x in rs if x in cells]
            if not any(m.group(1) in s for s in src):
                bad.append(f'{e["element_id"]}: the quoted part does not stand whole in the official title')
        if re.fullmatch(r'r\d\.[hs]\.tile', e['element_id']) and e['text'] != 'no such gift':
            if not any(cells[x]['printed'] == e['text'] for x in rs if x in cells):
                bad.append(f'{e["element_id"]}: the tile {e["text"]} is not its cell as printed')
    return bad


def t_rules(d):
    bad = []
    l34 = d['list_of_34']
    if len(l34) != 34:
        bad.append(f'the list holds {len(l34)} bills, not 34')
    for r in l34:
        if (r['rule_A'] == 'yes') != (r['rule_A_terms_found'] != '(none)'):
            bad.append(f'{r["bill"]}: rule A cell disagrees with its terms')
        if (r['rule_B'] == 'yes') != (r['rule_B_referred_to'] != '(none)'):
            bad.append(f'{r["bill"]}: rule B cell disagrees with its referrals')
    b = sorted(r['bill'] for r in l34 if r['rule_B'] == 'yes')
    if b != sorted(NINE):
        bad.append(f'rule B gives {b}, not the nine')
    a = sorted(r['bill'] for r in l34 if r['rule_A'] == 'yes')
    if not set(NINE) <= set(a):
        bad.append('rule A leaves out one of the nine')
    for c in d['committee_rows']:
        if c['bill'] in NINE and c['committee_code'] not in ('hsfa00', 'ssbk00'):
            bad.append(f'{c["bill"]}: a committee row other than the two ({c["committee_code"]})')
    den = d['denominator']
    for r in den:
        if r['second_filter_words_found'] in ('', '(none)'):
            bad.append(f'{r["bill"]}: in the denominator with no title word')
    named = sorted(r['bill'] for r in den if r['named_by_number_in_the_reports'] == 'yes')
    if named != sorted(NINE):
        bad.append(f'the denominator\'s named measures are {named}, not the nine')
    refs = {r['bill']: r for r in d['denominator_referrals']}
    if sorted(refs) != sorted(r['bill'] for r in den):
        bad.append('the referrals table is not the denominator')
    for r in d['denominator_referrals']:
        two = any(c in r['referred_to'] for c in ('(hsfa00)', '(ssbk00)'))
        if two != (r['to_house_foreign_affairs_or_senate_banking'] == 'yes'):
            bad.append(f'{r["bill"]}: the two-committee cell disagrees with its referrals')
    return bad


def t_both(d):
    bad = []
    mem = d['members_main_count']
    sp = d['sponsors']
    got = {r['measure']: int(r['value']) for r in d['both_directions']}
    want = {}
    spk = {s['bioguide'] for s in sp}
    if len(spk) != len(sp):
        bad.append('a sponsor is counted twice')
    want['sponsors'] = len(sp)
    want['sponsors_with_gift'] = sum(float(s['anthropic_employee_all']) > 0 for s in sp)
    for ch, k in (('House', 'house'), ('Senate', 'senate')):
        m = [x for x in mem if x['chamber'] == ch]
        want[f'{k}_members'] = len(m)
        want[f'{k}_with_gift'] = sum(float(x['anthropic_employee_all']) > 0 for x in m)
        s = [x for x in sp if x['chamber'] == ch]
        want[f'{k}_sponsors'] = len(s)
        want[f'{k}_sponsors_with_gift'] = sum(float(x['anthropic_employee_all']) > 0 for x in s)
        top = sorted(m, key=lambda x: -float(x['anthropic_employee_all']))
        tenth = float(top[9]['anthropic_employee_all'])
        t10 = [x for x in m if float(x['anthropic_employee_all']) >= tenth]
        want[f'{k}_top10_n'] = len(t10)
        want[f'{k}_top10_sponsoring'] = sum(x['bioguide'] in spk for x in t10)
    figs = {x['bioguide']: float(x['anthropic_employee_all']) for x in mem}
    ds = {r['sponsor_bioguide'] for r in d['denominator']}
    want['denominator_sponsors'] = len(ds)
    want['denominator_sponsors_with_gift'] = sum(figs.get(g, 0) > 0 for g in ds)
    for k, v in want.items():
        if got.get(k) != v:
            bad.append(f'both directions: {k} is {got.get(k)} in the table, {v} recounted')
    return bad


def t_grid(d):
    bad = []
    nm = {(r['bill'], r['filer_as_filed'], r['quarter']) for r in d['namings']}
    for g in d['grid']:
        k = (g['bill'], g['filer_as_filed'], g['quarter'])
        if (g['named_by_number'] == 'yes') != (k in nm):
            bad.append(f'grid cell {k} disagrees with the namings')
    if not nm <= {(g['bill'], g['filer_as_filed'], g['quarter']) for g in d['grid']}:
        bad.append('a naming has no grid cell')
    fl = {}
    for r in d['namings']:
        fl.setdefault(r['filing_uuid'], set()).add(r['bill'])
    for f in d['filings']:
        if sorted(fl.get(f['filing_uuid'], ())) != sorted(x.strip() for x in f['bills_of_the_nine_it_names'].split(';')):
            bad.append(f'filing {f["filing_uuid"]}: its bills of the nine disagree with the namings')
    return bad


def t_figures(d):
    bad = []
    mem = {x['bioguide']: x for x in d['members_main_count']}
    for s in d['sponsors']:
        m = mem.get(s['bioguide'])
        if m is None or m['anthropic_employee_all'] != s['anthropic_employee_all']:
            bad.append(f'{s["sponsor"]}: figure {s["anthropic_employee_all"]} is not the members table\'s')
            continue
        v = float(m['anthropic_employee_all'])
        ch = [x for x in d['members_main_count'] if x['chamber'] == m['chamber']]
        rk = 1 + sum(float(x['anthropic_employee_all']) > v for x in ch)
        if v > 0 and s['rank_in_chamber'] != str(rk):
            bad.append(f'{s["sponsor"]}: rank {s["rank_in_chamber"]}, recounted {rk}')
        if (s['any_gift'] == 'yes') != (v > 0):
            bad.append(f'{s["sponsor"]}: any_gift disagrees with the figure')
    bills = {b['bill']: b for b in d['bills']}
    for s in d['sponsors']:
        for b in s['bills_of_the_nine'].split('; '):
            if bills[b]['sponsor_bioguide'] != s['bioguide']:
                bad.append(f'{b}: sponsor is not {s["sponsor"]}')
    return bad


def t_apart(d):
    bad = []
    to = {(r['filing_uuid'], r['activity']) for r in d['title_only']}
    for r in d['namings']:
        if (r['filing_uuid'], r['activity']) in to:
            bad.append(f'a naming by title alone is counted: {r["filing_uuid"]} activity {r["activity"]}')
        if r['how_named'] != 'by number':
            bad.append(f'a naming not by number is counted: {r["filing_uuid"]}')
    return bad


MARK = re.compile(r'\b(A/?K/?A|F/?K/?A|FORMERLY|O/?B/?O|ON BEHALF OF|AND (?:ITS|VARIOUS) SUBSIDIARIES)\b', re.I)
ENDINGS = ('INC', 'LLC', 'CORP', 'CORPORATION', 'CO', 'COMPANY', 'LTD', 'PBC', 'LP', 'LLP')


def fold(s):
    """the rule of LIMITS.md: two client names are one client when they are equal after setting aside letter case, punctuation, any part in
    brackets and a company ending at the end (ENDINGS). In code: every part in brackets, ( ) or [ ], dropped; upper case; every character
    other than A-Z and 0-9 a space; spaces collapsed; then the endings dropped from the end, one after another, while one stands there."""
    s = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', s)
    w = re.sub(r'[^A-Z0-9]+', ' ', s.upper()).split()
    while len(w) > 1 and w[-1] in ENDINGS:
        w.pop()
    return ' '.join(w)


def t_clients(d):
    """each row of record/clients_by_bill.tsv: every name as filed folds to the row's name, no name twice for a bill, no client id or
    report under two names of a bill, and the counts of record.tsv equal the rows"""
    bad, seen, ids, reps = [], set(), {}, {}
    for r in d['clients_by_bill']:
        for nm in r['client_names_as_filed'].split(' | '):
            if fold(nm) != r['client_name_folded']:
                bad.append(f'{r["bill"]}: {nm} folds to {fold(nm)}, not {r["client_name_folded"]}')
        if (r['bill'], r['client_name_folded']) in seen:
            bad.append(f'{r["bill"]}: {r["client_name_folded"]} counted twice')
        seen.add((r['bill'], r['client_name_folded']))
        for i in r['client_ids'].split(' | '):
            if ids.setdefault((r['bill'], i), r['client_name_folded']) != r['client_name_folded']:
                bad.append(f'{r["bill"]}: client id {i} under two names')
        if r['counted_as'] != r['client_name_folded'] and not any(x['bill'] == r['bill'] and x['client_name_folded'] == r['counted_as']
                                                                  for x in d['clients_by_bill']):
            bad.append(f'{r["bill"]}: {r["client_name_folded"]} counted as {r["counted_as"]}, which is no client of the bill')
        if str(len(set(r['report_ids'].split(' | ')))) != r['reports']:
            bad.append(f'{r["bill"]}: {r["client_name_folded"]} reports column {r["reports"]}')
    cells = {r['id']: r['value'] for r in d['record']}
    for b in NINE:
        k = b.replace('.', '').replace(' ', '').lower()
        grp = {}
        for r in d['clients_by_bill']:
            if r['bill'] == b:
                grp.setdefault(r['counted_as'], []).append(r)
        for org, rs in grp.items():
            if len(rs) > 1 and not any(MARK.search(nm) for x in rs for nm in x['client_names_as_filed'].split(' | ')):
                bad.append(f'{b}: {len(rs)} folded names counted as {org} and no name says they are one')
        n = len(grp)
        if str(n) != cells.get(f'K.{k}.clients'):
            bad.append(f'{b}: {n} names in the table, {cells.get(f"K.{k}.clients")} in record.tsv')
        if not any(r['bill'] == b and r['client_name_folded'] == 'ANTHROPIC' for r in d['clients_by_bill']):
            bad.append(f'{b}: Anthropic not among the clients')
    # record/client_name_pairs.tsv: every pair the rule folds is one row of clients_by_bill.tsv; every near pair left apart is two rows
    rowsof = {(r['bill'], r['client_name_folded']): set(r['client_names_as_filed'].split(' | ')) for r in d['clients_by_bill']}
    folded = {(b, k) for (b, k), v in rowsof.items() if len(v) > 1}
    listed = set()
    for r in d['client_name_pairs']:
        if r['kind'] == 'step 2, joined by reading: one organisation':
            a, c = r['client_name_folded'].split(' / ')
            ca = {x['client_name_folded']: x['counted_as'] for x in d['clients_by_bill'] if x['bill'] == r['bill']}
            if a not in ca or c not in ca or ca[a] != ca[c]:
                bad.append(f'{r["bill"]}: the pair {a} / {c} joined by reading is not counted as one')
            continue
        if r['kind'] == 'step 1, folded: one client':
            listed.add((r['bill'], r['client_name_folded']))
            if rowsof.get((r['bill'], r['client_name_folded'])) != set(r['names_as_filed'].split(' | ')):
                bad.append(f'{r["bill"]}: the pair {r["client_name_folded"]} is not one row of the client table')
        else:
            a, c = r['client_name_folded'].split(' / ')
            ca = {x['client_name_folded']: x['counted_as'] for x in d['clients_by_bill'] if x['bill'] == r['bill']}
            if (r['bill'], a) not in rowsof or (r['bill'], c) not in rowsof or fold(a) == fold(c) or ca.get(a) == ca.get(c):
                bad.append(f'{r["bill"]}: the near pair {a} / {c} is not two clients of the table')
    if listed != folded:
        bad.append(f'client_name_pairs.tsv lists {len(listed)} folded pairs; the client table holds {len(folded)}')
    return bad


TESTS = [('record.tsv from record/', t_record), ('strings rest on cells', t_strings), ('the set\'s rules', t_rules),
         ('both directions', t_both), ('the grid of namings', t_grid), ('figures and ranks', t_figures), ('title alone kept apart', t_apart),
         ('clients counted once by name', t_clients)]


def plants(d):
    """One fault per test, each in a copy; test (8) takes two (a name folded wrongly; two legal persons joined with no name saying so)."""
    out = []
    p = copy.deepcopy(d)
    p['record'][5]['value'] = p['record'][5]['value'] + 'x'
    out.append(('record.tsv from record/', p))
    p = copy.deepcopy(d)
    e = next(x for x in p['elements'] if x['element_id'] == 'h1')
    assert ' 9 ' in e['text']
    e['text'] = e['text'].replace(' 9 ', ' 8 ', 1)
    out.append(('strings rest on cells', p))
    p = copy.deepcopy(d)
    p['list_of_34'] = [dict(r, rule_B='no', rule_B_referred_to='(none)') if r['bill'] == 'S. 5252' else r for r in p['list_of_34']]
    out.append(('the set\'s rules', p))
    p = copy.deepcopy(d)
    p['both_directions'] = [dict(r, value=str(int(r['value']) + 1)) if r['measure'] == 'house_top10_sponsoring' else r for r in p['both_directions']]
    out.append(('both directions', p))
    p = copy.deepcopy(d)
    g = next(x for x in p['grid'] if x['named_by_number'] == 'no')
    g['named_by_number'] = 'yes'
    out.append(('the grid of namings', p))
    p = copy.deepcopy(d)
    p['sponsors'][0]['anthropic_employee_all'] = '30001.00'
    out.append(('figures and ranks', p))
    p = copy.deepcopy(d)
    to = p['title_only'][0]
    p['namings'].append(dict(p['namings'][0], filing_uuid=to['filing_uuid'], activity=to['activity'], how_named='by title'))
    out.append(('title alone kept apart', p))
    p = copy.deepcopy(d)
    r = next(x for x in p['clients_by_bill'] if x['client_name_folded'] == 'NVIDIA')
    p['clients_by_bill'].append(dict(r, client_name_folded='NVIDIA CORP', client_names_as_filed='NVIDIA CORP.'))
    out.append(('clients counted once by name', p))
    p = copy.deepcopy(d)
    p['clients_by_bill'] = [dict(x, counted_as='ORACLE') if x['bill'] == 'S. 1705' and x['client_name_folded'] == 'ORACLE AMERICA' else x
                            for x in p['clients_by_bill']]
    out.append(('clients counted once by name', p))
    return out


def main():
    d = load()
    if '--plant' in sys.argv:
        ok = 0
        pl = plants(d)
        for name, p in pl:
            f = dict(TESTS)[name]
            bad = f(p)
            print(f'planted fault for "{name}": {"refused" if bad else "NOT REFUSED"}' + (f' ({bad[0]})' if bad else ''))
            ok += bool(bad)
        print(f'check --plant: {ok} of {len(pl)} planted faults refused')
        sys.exit(0 if ok == len(pl) else 1)
    nbad = 0
    for name, f in TESTS:
        bad = f(d)
        nbad += len(bad)
        print(f'{"PASS" if not bad else "FAIL"} {name}' + ''.join(f'\n  {b}' for b in bad[:20]))
    print(f'check: {"PASS" if nbad == 0 else "FAIL"} ({len(TESTS)} tests, {nbad} faults)')
    sys.exit(0 if nbad == 0 else 1)


if __name__ == '__main__':
    main()
