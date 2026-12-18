"""The tests of this folder's tables, each run once on the tables as they are and once on a copy with a planted fault, which it must refuse.
Tests: the ranked rows are exactly the companies whose cell (all tied committees, variant A, measure M1) carries no "cannot move" mark;
they are sorted by the unrounded gap, Anthropic first; each row's counts equal record/per_company_corrected.tsv; every share equals its counts;
every printed gap equals the gap of the two shares rounded half up; every dot of elements.tsv sits at its row's share, all on the one scale
of 0 to 100; every row of card_rows.tsv has its name, gap and two dots in elements.tsv and no more; the title's company, "16" and "55" equal the
table; every row of elements.tsv rests on a table of record/ (or the axis); blind_recount.tsv holds every cell of both counts.
Plants: threshold, attribution, missing_checksum, wrong_gap, dot_moved, dot_off_scale, row_missing, cannot_move_ranked, unsorted, title_count.
Usage: python3 -I -B build/check.py      Reads only; writes nothing. Exit 0 when every test passes and every plant is refused."""
import copy
import sys
from fractions import Fraction
from pathlib import Path

E = Path(__file__).resolve().parent.parent


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


DISPLAY = {'anthropic': 'Anthropic'}


def half_up(q):
    s = -1 if q < 0 else 1
    return s * int(abs(q) + Fraction(1, 2))


def signed(n):
    return f'+{n}' if n > 0 else (f'\u2212{-n}' if n < 0 else '0')


def tests(T):
    F = []
    cell = {}
    for ln in (E / 'record/per_company_corrected.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')[1:]:
        r = ln.split('\t')
        if r[1:4] == ['all tied committees', 'A', 'M1']:
            cell[r[0]] = r
    cr, el = T['card_rows'], {e['element_id']: e for e in T['elements']}
    ranked = [r for r in cr if r['shown_as'] == 'ranked']
    want = {co for co, r in cell.items() if r[11] == '-'}
    got = [r['company'] for r in ranked]
    if set(got) != want or len(got) != len(want):
        F.append(f'ranked companies {sorted(got)} are not those without a mark {sorted(want)}')
    for r in ranked:
        if cell.get(r['company'], [''] * 12)[11] != '-':
            F.append(f'{r["company"]} is ranked but its cell is marked "{cell[r["company"]][11]}"')
    gaps = [Fraction(100 * int(r['with_1000_or_more']), int(r['pac_recipients'])) - Fraction(100 * int(r['with_1000_or_more_others']), int(r['other_members'])) for r in ranked]
    if gaps != sorted(gaps, reverse=True) or not ranked or ranked[0]['company'] != 'anthropic':
        F.append('ranked rows not sorted by the unrounded gap, Anthropic first')
    for r in cr:
        c = cell.get(r['company'])
        if not c or [r['pac_recipients'], r['with_1000_or_more'], r['other_members'], r['with_1000_or_more_others']] != [c[4], c[5], c[7], c[8]]:
            F.append(f'{r["company"]}: counts differ from record/per_company_corrected.tsv')
            continue
        nR, wR, nO, wO = (int(x) for x in c[4:6] + c[7:9])
        if nR:
            own, oth = Fraction(100 * wR, nR), Fraction(100 * wO, nO)
            if r['share_own_pac_recipients'] != f'{float(own):.4f}' or r['share_other_members'] != f'{float(oth):.4f}':
                F.append(f'{r["company"]}: shares differ from the counts')
    for i, r in enumerate(ranked, 1):
        k = f'r{i:02d}'
        g = signed(half_up(gaps[i - 1]))
        if r['gap_printed'] != g:
            F.append(f'{r["company"]}: printed gap {r["gap_printed"]} for {g}')
        txt = el.get(k + '.gap', {}).get('text', '')
        if txt.replace(' points', '') != g:
            F.append(f'{k}.gap "{txt}" is not {g}')
        if el.get(k + '.name', {}).get('text') is None:
            F.append(f'{k}: no name in elements.tsv')
        for mk, col in (('mown', 'share_own_pac_recipients'), ('moth', 'share_other_members')):
            v = el.get(f'{k}.{mk}', {}).get('value', '')
            if v.split(' ')[-1] != r[col]:
                F.append(f'{k}.{mk}: dot at {v} for {r[col]}')
    ids = [e for e in el if e.startswith('r') and e[1:3].isdigit()]
    if len({e.split('.')[0] for e in ids}) != len(ranked) or len(ids) != 4 * len(ranked):
        F.append(f'elements.tsv has {len({e.split(".")[0] for e in ids})} ranked rows ({len(ids)} rows) for {len(ranked)} in card_rows.tsv')
    for e in T['elements']:
        if e['kind'] == 'dot' and not 0 <= float(e['value'].split(' ')[1]) <= 100:
            F.append(f'{e["element_id"]}: off the scale of 0 to 100')
        if not (e['rests_on'].startswith('record/') or e['rests_on'] in ('axis',)):
            F.append(f'{e["element_id"]}: rests on "{e["rests_on"]}", not on record/')
    ti = el.get('title', {}).get('text', '')
    if ti != f'{DISPLAY.get(ranked[0]["company"], "?")} had the largest gap among {len(ranked)} companies at {half_up(gaps[0]) if gaps else "?"} percentage points.':
        F.append('title: its count or gap is not the table\'s')
    if 'the study counts 87 recipients for AnthroPAC' not in el.get('foot', {}).get('text', ''):
        F.append('the foot must attribute the 87 to the study')
    if el.get('counted', {}).get('text') != "Share of members whose committees received at least $1,000 in total from that company's employees":
        F.append('employee measure or threshold')
    reports = T['reports']
    used = [x for x in reports if x['status'] == 'used']
    saved = [x for x in reports if not x['status'].startswith('set aside')]
    if (len(reports), len(used), len(saved)) != (450,408,429) or any(len(z['sha256']) != 64 for z in saved):
        F.append('filing counts or checksum coverage')
    br = T['blind']
    if len(br) != 228 or any(r['first_gap'] == '' for r in br):
        F.append(f'blind_recount.tsv: {len(br)} cells')
    return F


PLANTS = {
    'threshold': lambda T: [e.update(text=e['text'].replace('$1,000', '$100')) for e in T['elements'] if e['element_id'] == 'counted'],
    'attribution': lambda T: [e.update(text=e['text'].replace('the study counts', 'the PAC gave to')) for e in T['elements'] if e['element_id'] == 'foot'],
    'missing_checksum': lambda T: T['reports'][0].update(sha256='-'),
    'wrong_gap': lambda T: [e.update(text='+32') for e in T['elements'] if e['element_id'] == 'r02.gap'],
    'dot_moved': lambda T: [e.update(value=e['value'].split(' ')[0] + f' {float(e["value"].split(" ")[1]) + 3:.4f}') for e in T['elements'] if e['element_id'] == 'r04.mown'],
    'dot_off_scale': lambda T: [e.update(value='ink 112.0000') for e in T['elements'] if e['element_id'] == 'r05.mown'],
    'row_missing': lambda T: T.update(elements=[e for e in T['elements'] if not e['element_id'].startswith('r05.')]),
    'cannot_move_ranked': lambda T: [r.update(shown_as='ranked') for r in T['card_rows'] if r['company'] == 'micron'],
    'unsorted': lambda T: T['card_rows'].insert(2, T['card_rows'].pop(1)),
    'title_count': lambda T: [e.update(text=e['text'].replace('among 16', 'among 15')) for e in T['elements'] if e['element_id'] == 'title'],
}


def main():
    T0 = {'reports': tsv(E / 'record/pac_reports.tsv'), 'card_rows': tsv(E / 'record/card_rows.tsv'), 'elements': tsv(E / 'elements.tsv'), 'blind': tsv(E / 'record/blind_recount.tsv')}
    F = tests(T0)
    for f in F:
        print('FAULT', f)
    print(f'check: tables {"FAIL" if F else "PASS"} ({len(T0["card_rows"])} rows of the card, {len(T0["elements"])} rows of elements.tsv)')
    refused = 0
    for name, plant in PLANTS.items():
        T = copy.deepcopy(T0)
        plant(T)
        Fp = tests(T)
        refused += bool(Fp)
        print(f'check: plant {name} {"refused" if Fp else "NOT REFUSED"}' + (f' ({Fp[0]})' if Fp else ''))
    print(f'check: {refused} of {len(PLANTS)} planted faults refused')
    return 0 if not F and refused == len(PLANTS) else 1


if __name__ == '__main__':
    sys.exit(main())
