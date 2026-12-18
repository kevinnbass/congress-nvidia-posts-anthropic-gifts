"""The tests of this folder's tables, each run once on the tables as they are and once on a copy with a planted fault, which it must refuse.
Tests: every row of record/card_rows.tsv equals its cell of record/per_company_corrected.tsv; every percentage printed on either card equals the
table's share rounded half up; every gap printed equals the table's gap rounded half up; every dot and bar of elements.tsv sits at its row's share
on the one scale of 0 to 100, and every strip mark at its row's gap; the strip marks run in the order of the ranked rows; the middle company of
record/middle_company.tsv is the 8th of the 15 after Anthropic, with 7 larger gaps and 7 smaller, and is the company of card B's second row;
record/pooled_other_15.tsv equals the sums of the 15 rows; every row of elements.tsv rests on a table of record/, the axis or the OP1 entry.
Plants: printed_85_a, printed_85_b, printed_25_b, deck_gap, middle_no_by_gap, wrong_gap, two_scales, dot_scale, middle_not_8th, middle_row_other, strip_order, pooled_wrong, row_missing.
Usage: python3 -I -B build/check.py      Reads only; writes nothing. Exit 0 when every test passes and every plant is refused."""
import copy
import re
import sys
from fractions import Fraction
from pathlib import Path

E = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(E / 'build'))
import make_record as MR  # noqa: E402


def tsv(p):
    return MR.tsv(p)


def load():
    return {'card': tsv(E / 'record/card_rows.tsv'), 'cells': MR.cells_of(E / 'record/per_company_corrected.tsv'),
            'el': tsv(E / 'elements.tsv'), 'mid': tsv(E / 'record/middle_company.tsv'), 'pool': tsv(E / 'record/pooled_other_15.tsv')}


def tests(T):
    F = MR.check_rows(T['card'], T['cells'])
    ranked = [r for r in T['card'] if r['shown_as'] == 'ranked']
    by = {r['company']: r for r in T['card']}
    place = {str(i): r for i, r in enumerate(ranked, 1)}
    el = {(e['figure'], e['element_id']): e for e in T['el']}
    a = ranked[0]
    # the middle company
    others = ranked[1:]
    yes = [r for r in T['mid'] if r['middle'] == 'yes']
    if len(others) != 15 or len(yes) != 1:
        F.append('middle: not one middle row among 15')
    else:
        y = yes[0]
        g = float(by[y['company']]['gap_points'])
        larger = sum(1 for o in others if float(o['gap_points']) > g)
        smaller = sum(1 for o in others if float(o['gap_points']) < g)
        if (y['rank_among_other_15'], larger, smaller) != ('8', 7, 7) or others[7]['company'] != y['company'] or y['larger_gaps_among_the_15'] != '7':
            F.append(f'middle: {y["company"]} is not the 8th of 15 (rank {y["rank_among_other_15"]}, {larger} larger, {smaller} smaller)')
        if [r['company'] for r in T['mid']] != [r['company'] for r in others]:
            F.append('middle: rows are not the 15 in order')
        if el.get(('b', 'b2.name'), {}).get('text') != MR.NAMES[y['company']]:
            F.append('middle: card B second row is not the middle company')
    m = others[7]
    # printed percentages and gaps
    want = {('a', 'r01.own.num'): a['share_own_pac_recipients'], ('a', 'r01.oth.num'): a['share_other_members'],
            ('b', 'b1.own.num'): a['share_own_pac_recipients'], ('b', 'b1.oth.num'): a['share_other_members'],
            ('b', 'b2.own.num'): m['share_own_pac_recipients'], ('b', 'b2.oth.num'): m['share_other_members']}
    for k, v in want.items():
        if el.get(k, {}).get('text') != MR.pct(v):
            F.append(f'printed {k[0]}:{k[1]} "{el.get(k, {}).get("text")}" is not {MR.pct(v)}')
    titles = {('a', 'title'): [a['share_own_pac_recipients'], a['share_other_members']], ('b', 'title'): [a['share_own_pac_recipients'], a['share_other_members']],
              ('b', 'title2'): [m['share_own_pac_recipients'], m['share_other_members']]}
    for (f, k), vs in titles.items():
        got = re.findall(r'\d+%', el.get((f, k), {}).get('text', ''))
        if got != [MR.pct(v) for v in vs]:
            F.append(f'printed {f}:{k} shares {got} are not {[MR.pct(v) for v in vs]}')
    if el.get(('a', 'deck'), {}).get('text', '').split('-point')[0] != f'A {MR.half_up(a["gap_points"])}':
        F.append('printed a:deck: its gap is not the table\'s')
    if not re.search(r'middle.*by gap|by gap.*middle', el.get(('b', 'title2'), {}).get('text', '')) or not re.search(r'middle.*by gap', el.get(('b', 'b2.note'), {}).get('text', '')):
        F.append('card B: "middle" without "by gap" in the same string')
    for (f, k), e in el.items():
        if e['kind'] == 'text' and re.fullmatch(r'r\d\d\.gap', k):
            r = place[str(int(k[1:3]))]
            if e['text'].replace(' points', '') != MR.signed(MR.half_up(r['gap_points'])):
                F.append(f'printed {f}:{k} "{e["text"]}" is not the gap {r["gap_points"]}')
    for k, r in (('b1.gap', a), ('b2.gap', m)):
        if el.get(('b', k), {}).get('text') != MR.signed(MR.half_up(r['gap_points'])) + ' points':
            F.append(f'printed b:{k} is not the gap')
    # marks
    ticks = []
    for (f, k), e in el.items():
        if e['kind'] == 'text':
            continue
        mm = re.match(r'record/card_rows\.tsv (?:place (\d+) )?(\w+) (share_own_pac_recipients|share_other_members|gap_points)', e['rests_on'])
        if not mm:
            F.append(f'mark {f}:{k} rests on no row')
            continue
        r = by[mm.group(2)]
        v = float(e['value'].split(' ')[1])
        if abs(v - float(r[mm.group(3)])) > 6e-5:
            F.append(f'mark {f}:{k}: {v} is not {mm.group(3)} {r[mm.group(3)]} of {r["company"]} (scale 0 to 100)')
        if e['kind'] == 'tick':
            ticks.append((k, v, r['company']))
    ticks.sort()
    if [c for _, _, c in ticks] != [r['company'] for r in ranked]:
        F.append('strip: marks are not the ranked rows in order')
    if any(ticks[i][1] < ticks[i + 1][1] for i in range(len(ticks) - 1)):
        F.append('strip: marks not in order of gap')
    # pooled
    sr = sum(int(r['pac_recipients']) for r in others)
    sw = sum(int(r['with_1000_or_more']) for r in others)
    so = sum(int(r['other_members']) for r in others)
    swo = sum(int(r['with_1000_or_more_others']) for r in others)
    p = T['pool'][0]
    pa, pb = Fraction(sw, sr) * 100, Fraction(swo, so) * 100
    if [p['recipient_pairs'], p['with_1000_or_more'], p['other_pairs'], p['with_1000_or_more_others']] != [str(sr), str(sw), str(so), str(swo)] or \
            p['share_own_pac_recipients'] != f'{float(pa):.4f}' or p['share_other_members'] != f'{float(pb):.4f}' or p['gap_points'] != f'{float(pa - pb):.4f}':
        F.append('pooled: not the sums of the 15 rows')
    # binding
    for e in T['el']:
        if not (e['rests_on'].startswith('record/') or e['rests_on'] == 'axis' or e['rests_on'].startswith('the OP1 entry')):
            F.append(f'binding {e["figure"]}:{e["element_id"]}: rests on "{e["rests_on"]}"')
    ra = [e for e in T['el'] if e['figure'] == 'a' and re.fullmatch(r'r\d\d\.(name|gap|mown|moth)', e['element_id'])]
    if len(ra) != 4 * len(ranked):
        F.append(f'card A: {len(ra)} row elements for {len(ranked)} rows')
    return F


def plant(T, name):
    T = copy.deepcopy(T)
    el = {(e['figure'], e['element_id']): e for e in T['el']}
    if name == 'printed_85_a':
        el[('a', 'title')]['text'] = el[('a', 'title')]['text'].replace('85%', '86%', 1)
    elif name == 'printed_85_b':
        el[('b', 'b1.own.num')]['text'] = '86%'
    elif name == 'printed_25_b':
        el[('b', 'title2')]['text'] = el[('b', 'title2')]['text'].replace('25%', '26%')
    elif name == 'deck_gap':
        el[('a', 'deck')]['text'] = el[('a', 'deck')]['text'].replace('A 55-point', 'A 56-point')
    elif name == 'middle_no_by_gap':
        el[('b', 'title2')]['text'] = el[('b', 'title2')]['text'].replace(' by gap', '')
    elif name == 'wrong_gap':
        el[('a', 'r02.gap')]['text'] = '+32'
    elif name == 'two_scales':
        e = el[('b', 'b2.own')]
        e['value'] = f'ink {float(e["value"].split()[1]) / 100:.4f}'
    elif name == 'dot_scale':
        e = el[('a', 'r05.mown')]
        e['value'] = f'ink {float(e["value"].split()[1]) * 1.1:.4f}'
    elif name == 'middle_not_8th':
        for r in T['mid']:
            r['middle'] = 'yes' if r['rank_among_other_15'] == '7' else 'no'
        el[('b', 'b2.name')]['text'] = 'Broadcom'
    elif name == 'middle_row_other':
        el[('b', 'b2.name')]['text'] = 'Broadcom'
    elif name == 'strip_order':
        a, b = el[('b', 's03')], el[('b', 's04')]
        a['value'], b['value'] = b['value'], a['value']
        a['rests_on'], b['rests_on'] = b['rests_on'], a['rests_on']
    elif name == 'pooled_wrong':
        T['pool'][0]['with_1000_or_more'] = str(int(T['pool'][0]['with_1000_or_more']) + 1)
    elif name == 'row_missing':
        T['el'] = [e for e in T['el'] if not (e['figure'] == 'a' and e['element_id'] == 'r05.mown')]
    return T


PLANTS = ['printed_85_a', 'printed_85_b', 'printed_25_b', 'deck_gap', 'middle_no_by_gap', 'wrong_gap', 'two_scales', 'dot_scale', 'middle_not_8th', 'middle_row_other', 'strip_order', 'pooled_wrong', 'row_missing']


def main():
    T = load()
    F = tests(T)
    for f in F:
        print('FAULT', f)
    print(f'check: tables {"FAIL" if F else "PASS"} ({len(T["card"])} rows of the card, {len(T["el"])} rows of elements.tsv, middle {T["mid"][7]["company"]})')
    n = 0
    for p in PLANTS:
        G = tests(plant(T, p))
        n += bool(G)
        print(f'check: plant {p} {"refused (" + G[0] + ")" if G else "NOT REFUSED"}')
    print(f'check: {n} of {len(PLANTS)} planted faults refused')
    return 0 if not F and n == len(PLANTS) else 1


if __name__ == '__main__':
    sys.exit(main())
