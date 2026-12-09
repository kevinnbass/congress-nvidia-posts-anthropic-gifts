"""Recomputes this entry's numbers from its own tables and tests them against record.tsv and elements.tsv.
- The measure: dollars a member of House Energy and Commerce (record/committee_members.tsv) against the House's (record/house_members_dec7.tsv):
  the multiple, the multiple without its three largest members, their share, the members with any gift, the two shares.
- The sponsors: each sponsor's figure equals the House table's; whole dollars, half up; place = members with a larger figure, plus one,
  tested against record/sponsors.tsv and against the place rows of record.tsv (the number and the word the tiles print); of the ten
  largest House figures, how many sponsor one of the four; each sponsor's gifts by kind of committee (record/sponsor_gifts_by_kind.tsv)
  add up to the sponsor's figure.
- The list of 34 (record/list_of_34.tsv): its rows, its House bills, and that its House bills are the rows of record/named_house_bills.tsv.
- The base rates: House bills named (record/named_house_bills.tsv) and House measures with AI in the title (record/ai_titled_house_bills.tsv:
  each row's title or official title holds "artificial intelligence", "AI" or "A.I.", any letter case, the token AI/AN not counted;
  bills and resolutions counted apart), and how many of each were referred to the committee.
- The stations: from record/actions.tsv, the stations each bill reached and the furthest, against record/bills.tsv; that no action of the
  four is a law action (text beginning "Became Public Law").
- The quarter cells: build/build.py's list of which quarter's own report names which bill, against record/namings.tsv.
- The strings: each string of elements.tsv carries, word for word, the printed form of every record row it rests on.
- No sum: no string prints a total of the sponsors' figures.
Optional: --study <root of the gifts study's repository> also tests every figure of record/house_members_dec7.tsv against the study's
data/money/member_totals.tsv, column anthropic_employee_all.
- The clients' counts: each count drawn against record/clients_counts.tsv (12 and 26 as counted; "more than 80" only where the client ids, the
  names as printed and the names folded both ways all exceed 80).
--plant: runs the tests eleven times more, each time with one fault planted in memory (the multiple, a sponsor's whole dollars, the
AI-titled measures referred, how many of the ten largest sponsor one of the four, a clients' count, the resolutions with AI in the title,
a row of record/ai_titled_house_bills.tsv whose two titles lack the words, one whose only AI is the token AI/AN, a row taken out of record/list_of_34.tsv, a sponsor's gifts of
one kind of committee changed, a naming of the third quarter's own report taken out of record/namings.tsv); each must give a fault.
Usage: python3 -I -B build/check.py [--folder <this folder>] [--study <root>] [--plant]   Prints a last line PASS or FAIL; reads only.
"""
import argparse
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path


import ast
import re

PLANT = {}  # record id -> (column, value): one cell of record.tsv changed in memory (--plant)
TPLANT = {}  # table file name -> a function that changes its rows in memory (--plant)
PLANTS = [('M.mult', 'value', '2.42'), ('S9925.usd', 'printed', '$102,258'), ('BR.aiec', 'value', '57'), ('H.top10', 'value', '3'),
          ('C5360.n', 'value', '13'), ('BR.ai.res', 'value', '8')]


def _no_words(rows):
    rows[0] = dict(rows[0], title='A bill', official_title='To do a thing.')
    return rows


def _aian(rows):
    rows[0] = dict(rows[0], title='AI/AN CAPTA', official_title='To amend the Child Abuse Prevention and Treatment Act.')
    return rows


def _kind(rows):
    rows[0] = dict(rows[0], usd='18401.00')
    return rows


TPLANTS = [('ai_titled_house_bills.tsv', _no_words, 'a row whose two titles lack the words'),
           ('ai_titled_house_bills.tsv', _aian, 'a row whose only AI is the token AI/AN'),
           ('list_of_34.tsv', lambda rows: rows[1:], 'a row taken out of the list of 34'),
           ('sponsor_gifts_by_kind.tsv', _kind, "a sponsor's gifts of one kind changed"),
           ('namings.tsv', lambda rows: [r for r in rows if not (r['quarter'] == '2026 Q3' and r['bill'] == 'H.R. 5360')],
            "a naming of the third quarter's own report taken out")]
TITLE_RULE = re.compile(r'(?i)artificial intelligence|\bA\.I\.(?=\s|$|,)|\bAI\b(?!/AN\b)')  # the token AI/AN (American Indian and Alaska Native) is not AI


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    if PLANT and Path(p).name == 'record.tsv':
        h = lines[0].split('\t')
        for k, ln in enumerate(lines[1:], 1):
            row = dict(zip(h, ln.split('\t')))
            if row['id'] in PLANT:
                col, v = PLANT[row['id']]
                row[col] = v
                lines[k] = '\t'.join(row[c] for c in h)
    h = lines[0].split('\t')
    rows = [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]
    if Path(p).name in TPLANT:
        rows = TPLANT[Path(p).name](rows)
    return rows


def r2(x, q='0.01'):
    return str(Decimal(x).quantize(Decimal(q), rounding=ROUND_HALF_UP))


def whole(x):
    return '${:,}'.format(int(Decimal(x).quantize(Decimal('1'), rounding=ROUND_HALF_UP)))


ORDER = ['INTRODUCED', 'REFERRED', 'SUBCOMMITTEE MARK-UP', 'COMMITTEE MARK-UP', 'REPORTED', 'PASSED THE HOUSE', 'RECEIVED IN THE SENATE',
         'SENATE FLOOR', 'BECAME LAW']


def check(f, study=None):
    e, n = [], 0

    def eq(name, got, want):
        nonlocal n
        n += 1
        if str(got) != str(want):
            e.append(f'{name}: recomputed {got}, the entry gives {want}')
    rec = {r['id']: r for r in tsv(f / 'record.tsv')}
    meas = {r['item']: r['value'] for r in tsv(f / 'record/committee_measure.tsv')}
    house = tsv(f / 'record/house_members_dec7.tsv')
    com = tsv(f / 'record/committee_members.tsv')
    hv = {r['bioguide']: Decimal(r['anthropic_employee_all']) for r in house}
    hd = sum(hv.values())
    hdpm = hd / len(hv)
    cv = sorted((Decimal(r['anthropic_employee_all']) for r in com), reverse=True)
    cd = sum(cv)
    cdpm = cd / len(cv)
    rest = cv[3:]
    eq('House members', len(hv), rec['H.n']['value'])
    eq('House members with any gift', sum(1 for v in hv.values() if v > 0), rec['H.with']['value'])
    eq('committee members (M1)', len(cv), rec['M.n']['value'])
    eq('committee members without the three largest', len(rest), rec['M.rest']['value'])
    eq('the multiple', r2(cdpm / hdpm), rec['M.mult']['value'])
    eq('the multiple without the three largest', r2((sum(rest) / len(rest)) / hdpm), rec['M.m2']['value'])
    eq('share of the three largest', r2(sum(cv[:3]) / cd * 100, '0.1'), rec['M.top3']['value'])
    eq('dollars of the three largest', r2(sum(cv[:3])), meas['top3_dollars'])
    eq('committee members with any gift', sum(1 for v in cv if v > 0), rec['M.with']['value'])
    eq('share of the House\'s members', r2(Decimal(len(cv)) / len(hv) * 100, '0.1'), rec['M.shm']['value'])
    eq('share of the House\'s total', r2(cd / hd * 100, '0.1'), rec['M.sht']['value'])
    eq('committee dollars', r2(cd), meas['dollars'])
    for c in com:
        eq(f"committee member {c['bioguide']} figure", c['anthropic_employee_all'], r2(hv[c['bioguide']]))
    top10 = sorted(hv, key=lambda b: hv[b], reverse=True)[:10]
    sp = tsv(f / 'record/sponsors.tsv')
    for s in sp:
        b, v = s['bill'], hv[s['bioguide']]
        num = b.split()[-1]
        eq(f'{b} sponsor figure', r2(v), s['anthropic_employee_all'])
        eq(f'{b} sponsor figure in record.tsv', r2(v), rec[f'S{num}.usd']['value'])
        eq(f'{b} sponsor whole dollars', whole(v), rec[f'S{num}.usd']['printed'])
        place = 1 + sum(1 for x in hv.values() if x > v) if v > 0 else ''
        eq(f'{b} sponsor place', s['place_in_the_house'], place)
        if place:
            eq(f'{b} sponsor place in record.tsv', rec[f'S{num}.place']['value'], place)
            word = {1: 'first', 2: 'second'}.get(place, f'No. {place}')
            eq(f'{b} sponsor place as record.tsv prints it', rec[f'S{num}.place']['printed'], word)
        else:
            eq(f'{b} sponsor with no gift has no place row', f'S{num}.place' in rec, False)
    eq('sponsors among the ten largest', sum(1 for s in sp if s['bioguide'] in top10), rec['H.top10']['value'])
    kinds = tsv(f / 'record/sponsor_gifts_by_kind.tsv')
    for s in sp:
        mine = [k for k in kinds if k['bioguide'] == s['bioguide']]
        eq(f"{s['bill']} sponsor's gifts by kind of committee, summed", r2(sum((Decimal(k['usd']) for k in mine), Decimal('0'))), s['anthropic_employee_all'])
    l34 = tsv(f / 'record/list_of_34.tsv')
    eq('the list of 34: rows', len(l34), rec['BR.list']['value'])
    eq('the list of 34: House bills', sum(1 for r in l34 if r['bill'].startswith('H.')), rec['BR.house']['value'])
    eq('the list of 34: Senate bills', sum(1 for r in l34 if r['bill'].startswith('S.')), rec['LIST.senate']['value'])
    nb = tsv(f / 'record/named_house_bills.tsv')
    ai = tsv(f / 'record/ai_titled_house_bills.tsv')
    eq('House bills named', len(nb), rec['BR.house']['value'])
    eq('of them referred to the committee', sum(1 for r in nb if r['referred_to_energy_and_commerce'] == 'yes'), rec['BR.ec']['value'])
    eq('the named House bills are the House bills of the list of 34', sorted(r['bill'] for r in nb), sorted(r['bill'] for r in l34 if r['bill'].startswith('H.')))
    for r in ai:
        n += 1
        if not (TITLE_RULE.search(r['title']) or TITLE_RULE.search(r.get('official_title', ''))):
            e.append(f"title rule: {r['bill']} holds none of the words in its title or its official title")
    eq('House measures with AI in the title', len(ai), rec['BR.ai']['value'])
    eq('of them bills (H.R.)', sum(1 for r in ai if r['bill'].startswith('H.R. ')), rec['BR.ai.bills']['value'])
    eq('of them resolutions (H.Res.)', sum(1 for r in ai if r['bill'].startswith('H.Res. ')), rec['BR.ai.res']['value'])
    aiec = [r for r in ai if r['referred_to_energy_and_commerce'] == 'yes']
    eq('of them referred to the committee', len(aiec), rec['BR.aiec']['value'])
    eq('referred, bills (H.R.)', sum(1 for r in aiec if r['bill'].startswith('H.R. ')), rec['BR.aiec.bills']['value'])
    eq('referred, resolutions (H.Res.)', sum(1 for r in aiec if r['bill'].startswith('H.Res. ')), rec['BR.aiec.res']['value'])
    acts = tsv(f / 'record/actions.tsv')
    for b in tsv(f / 'record/bills.tsv'):
        st = sorted({a['station'] for a in acts if a['bill'] == b['bill']}, key=ORDER.index)
        eq(f"{b['bill']} furthest station", st[-1], b['furthest_station'])
        first = {}
        for a in sorted(acts, key=lambda a: a['action_date']):
            # a station's date is its first action; the House's passage is dated by the vote that passed it, not by the floor steps before
            if a['bill'] == b['bill'] and not (a['station'] == 'PASSED THE HOUSE' and a['role'] != 'passed'):
                first.setdefault(a['station'], a['action_date'])
        eq(f"{b['bill']} stations reached", '; '.join(f'{s} {first[s]}' for s in st), b['stations_reached'])
        eq(f"{b['bill']} referred the day it was introduced", first.get('REFERRED'), first.get('INTRODUCED'))
    eq('bills of the four that passed the House', sum(1 for a in {(x['bill'], x['station']) for x in acts} if a[1] == 'PASSED THE HOUSE'), rec['PASS.n']['value'])
    eq('bills of the four with a law action', len({x['bill'] for x in acts if x['action_text'].startswith('Became Public Law')}), rec['LAW.n']['value'])
    m = re.search(r"^NAMES = (\{.*\})", (f / 'build' / 'build.py').read_text(), re.M)
    names = ast.literal_eval(m.group(1))  # the typed list of build.py: quarter -> bills its own report lists
    nam = tsv(f / 'record/namings.tsv')
    got = {q: sorted({r['bill'].split()[-1] for r in nam if r['quarter'] == f'2026 Q{q}' and r['filer'] == 'ANTHROPIC'}) for q in '123'}
    eq("build.py's quarter cells against record/namings.tsv", {q: sorted(v) for q, v in names.items()}, got)
    cc = {r['bill']: r for r in tsv(f / 'record/clients_counts.tsv')}
    for b, cid in (('H.R. 5360', 'C5360.n'), ('H.R. 9925', 'C9925.n')):
        eq(f'{b} clients counted', cc[b]['ids'], rec[cid]['value'])
    for b, cid in (('H.R. 7757', 'C7757.n'), ('H.R. 9340', 'C9340.n')):
        low = min(int(cc[b][k]) for k in ('ids', 'printed', 'folded', 'folded_tight', 'names_folded_as_the_count_table_prints'))
        eq(f'{b}: "more than 80" holds for ids and every folding of names', low > 80 and rec[cid]['printed'] == 'more than 80', True)
        eq(f'{b} client ids', cc[b]['ids'], rec[cid]['value'].split()[0])
    els = tsv(f / 'elements.tsv')
    for x in els:
        for i in [i.strip() for i in x['rests_on'].split(';') if i.strip()]:
            n += 1
            if i not in rec or rec[i]['printed'] not in x['text']:
                e.append(f"string {x['element_id']}: does not carry {i} as record.tsv prints it")
    total = whole(sum(Decimal(s['anthropic_employee_all']) for s in sp))
    for x in els:
        n += 1
        if total in x['text']:
            e.append(f"string {x['element_id']}: prints the sum of the sponsors' figures")
    if study:
        mt = {r['bioguide']: r['anthropic_employee_all'] for r in tsv(Path(study) / 'data/money/member_totals.tsv')}
        for b, v in hv.items():
            eq(f'{b} figure against the study', r2(Decimal(mt.get(b, '0') or '0')), r2(v))
        fg = tsv(Path(study) / 'data/money/frozen_employee_gifts.tsv')
        for k in kinds:
            eq(f"{k['sponsor']} {k['kind']} against the study", r2(sum((Decimal(g['usd']) for g in fg if g['bioguide'] == k['bioguide'] and g['kind'] == k['kind']), Decimal('0'))), k['usd'])
    return e, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument('--study', default=None)
    ap.add_argument('--plant', action='store_true')
    a = ap.parse_args()
    e, n = check(Path(a.folder), a.study)
    for x in e:
        print('FAULT', x)
    print(f'tests: {n}; faults: {len(e)}')
    ok = not e
    if a.plant:
        refused = 0
        for i, col, v in PLANTS:
            PLANT.clear()
            PLANT[i] = (col, v)
            try:
                pe, _ = check(Path(a.folder), a.study)
            except Exception as x:  # an exception is not a refusal
                pe = []
                print(f'planted {i} {col} = {v}: the test raised {type(x).__name__}, not refused')
            refused += bool(pe)
            print(f'planted {i} {col} = {v}: ' + (f'refused ({pe[0][:90]})' if pe else 'NOT REFUSED'))
        PLANT.clear()
        for name, fn, what in TPLANTS:
            TPLANT.clear()
            TPLANT[name] = fn
            try:
                pe, _ = check(Path(a.folder), a.study)
            except Exception as x:
                pe = []
                print(f'planted in record/{name} ({what}): the test raised {type(x).__name__}, not refused')
            refused += bool(pe)
            print(f'planted in record/{name} ({what}): ' + (f'refused ({pe[0][:90]})' if pe else 'NOT REFUSED'))
        TPLANT.clear()
        total = len(PLANTS) + len(TPLANTS)
        print(f'planted faults refused: {refused} of {total}')
        ok = ok and refused == total
    print('PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
