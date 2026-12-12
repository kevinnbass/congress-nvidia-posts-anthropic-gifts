"""Makes record.tsv: every number and every drawn cell of the card, of LIMITS.md and of the texts, each with what it is and where it is read
from, out of the tables of record/ alone (plain tab-separated text, no quoting; newlines are written as backslash and n).
The count of the nine is made here a second time from record/left_side_124.tsv and record/right_side.tsv and must equal record/the_nine.tsv.
Usage: python3 -I -B build/make_record.py [--print]   (without --print it writes record.tsv in this folder; it removes nothing)"""
import collections
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent


def tsv(name):
    lines = (FOLDER / 'record' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def rows():
    out = []

    def add(i, v, what, src):
        out.append((i, str(v), what, src))
    serving = int(tsv('bases.tsv')[0]['value'])
    left = tsv('left_side_124.tsv')
    lb = {r['bioguide'] for r in left}
    on_bill = {r['bioguide'] for r in left if r['chip_export_bill_families'] != '0'}
    roster = {r['bioguide'] for r in left if r['on_the_roster_of_HK1_for_restricting'] == 'yes'}
    add('N.serving', serving, 'serving members of the 119th Congress in the members table', 'record/bases.tsv')
    add('N.left', len(lb), 'serving members with the left side: on a chip-export bill family, or on the roster of HK1 for restricting', 'record/left_side_124.tsv, rows')
    add('N.left_bill', len(on_bill), 'of them on one or more of the five chip-export bill families', 'record/left_side_124.tsv, column chip_export_bill_families')
    add('N.left_posts_only', len(roster - on_bill), 'of them on the roster of HK1 by own posts and on no bill', 'record/left_side_124.tsv')
    add('N.roster', len(roster), 'of them on the roster of HK1 for restricting (the 59)', 'record/left_side_124.tsv, column on_the_roster_of_HK1_for_restricting')
    add('N.no_roster', len(lb - roster), 'of them on a chip-export bill and on no roster', 'record/left_side_124.tsv')
    add('N.other', serving - len(lb), 'the other serving members (without the left side)', 'record/bases.tsv; record/left_side_124.tsv')
    right = tsv('right_side.tsv')
    kinds = collections.defaultdict(set)
    for r in right:
        kinds[r['bioguide']].add(r['kind'])
    for k in 'abcd':
        allk = {b for b, ks in kinds.items() if k in ks}
        add(f'N.{k}_all', len(allk), f'members of kind {k} of the right side, all serving members', 'record/right_side.tsv, column kind')
        add(f'N.{k}_left', len(allk & lb), f'members of kind {k} with the left side', 'record/right_side.tsv; record/left_side_124.tsv')
    a_all = {b for b, ks in kinds.items() if 'a' in ks}
    add('N.a_other', len(a_all - lb), 'members on a pause bill without the left side', 'record/right_side.tsv; record/left_side_124.tsv')
    both = {b for b in kinds if b in lb}
    nine = tsv('the_nine.tsv')
    assert both == {r['bioguide'] for r in nine}, 'the count of the nine differs from record/the_nine.tsv'
    add('N.nine', len(both), 'members with both sides on the record', 'record/left_side_124.tsv; record/right_side.tsv (made again); record/the_nine.tsv')
    add('N.nine_in59', len(both & roster), 'of the nine on the roster of HK1 (among the 59)', 'record/the_nine.tsv, column among_the_59')
    add('N.nine_out59', len(both - roster), 'of the nine on a chip-export bill and on no roster', 'record/the_nine.tsv, column among_the_59')
    add('N.two_kinds', sum(len(kinds[b]) > 1 for b in both), 'of the nine with two kinds of the right side', 'record/right_side.tsv')
    t15 = tsv('the_15.tsv')
    add('C.n15', len(t15), 'members of the 59 with an own post classed P, L or S in the entry HK2', 'record/the_15.tsv, rows')
    w = collections.Counter(r['what_the_posts_ask_read_whole'] for r in t15)
    add('C.cost_baaja', w['grid costs, in a post backing the permitting law'], 'of the 15: grid costs only, in a post backing the permitting law', 'record/the_15.tsv, column what_the_posts_ask_read_whole')
    add('C.cost', w['grid costs, in a post backing the permitting law'] + w['grid costs, in no post backing that law'], 'of the 15: grid costs only', 'record/the_15.tsv, column what_the_posts_ask_read_whole')
    add('C.critical', w['critical, asking for no pause and no rein'], 'of the 15: critical, asking for no pause and no rein', 'record/the_15.tsv, column what_the_posts_ask_read_whole')
    add('C.in_nine', sum(r['among_the_nine'] == 'yes' for r in t15), 'of the 15 among the nine', 'record/the_15.tsv, column among_the_nine')
    h2 = {r['row']: r for r in tsv('hk2_rows.tsv')}
    for k in ('PLS', 'ANY'):
        add(f'H2.{k}.59', h2[k]['the_59'], f"the entry HK2, row {k}: the 59", 'record/hk2_rows.tsv')
        add(f'H2.{k}.other', h2[k]['the_other_members'], f"the entry HK2, row {k}: the other members who posted", 'record/hk2_rows.tsv')
    assert h2['PLS']['the_59'] == f'{len(t15)} of {len(roster)}'
    osr = tsv('other_side_124.tsv')
    ag = [r for r in osr if r['posts_classed_A'] != '0' or r['outside_statements'].startswith('AGAINST')]
    add('O.against', len(ag), 'members with the left side on record against a pause (an own post classed A, or a statement outside the posts)', 'record/other_side_124.tsv')
    rm = next(r for r in osr if r['member'] == 'Richard McCormick')
    add('O.rmc_A', rm['posts_classed_A'], 'own posts of Richard McCormick classed A (against a pause or a limit) in the entry HK2', 'record/other_side_124.tsv')
    pairs = sorted(tsv('pairs.tsv'), key=lambda r: int(r['card_order']))
    add('D.rows', len(pairs), 'rows drawn on the card', 'record/pairs.tsv, rows')
    add('D.both_words', sum(not r['left_kind'].startswith('act') and not r['right_kind'].startswith('act') for r in pairs), 'rows with both sides in the member\'s own words', 'record/pairs.tsv')
    add('D.left_acts', sum(r['left_kind'].startswith('act') for r in pairs), 'rows with an act on the left', 'record/pairs.tsv, column left_kind')
    add('D.right_acts', sum(r['right_kind'].startswith('act') for r in pairs), 'rows with an act on the right', 'record/pairs.tsv, column right_kind')
    add('D.outside', sum(r['right_kind'].startswith('statement outside') for r in pairs), 'rows whose right side is a statement outside the posts', 'record/pairs.tsv, column right_kind')
    add('W.window', 'Oct. 27 to Dec. 4, 2026', 'the posts window of the entries HK1 and HK2', 'record/hk2_rows.tsv (the entry HK2)')
    for r in pairs:
        o = r['card_order']
        for col in ('member', 'party', 'state', 'chamber', 'among_the_59', 'left_kind', 'left_text', 'left_day', 'left_address', 'right_kind', 'right_text',
                    'right_day', 'right_address'):
            add(f'K{o}.{col}', r[col], f'card row {o}: {col}', f'record/pairs.tsv, row {r["member"]}, column {col}')
    return out


def text():
    return 'id\tvalue\twhat\tread_from\n' + ''.join('\t'.join(x) + '\n' for x in rows())


if __name__ == '__main__':
    t = text()
    if '--print' in sys.argv:
        sys.stdout.write(t)
    else:
        (FOLDER / 'record.tsv').write_text(t, encoding='utf-8')
        print('make_record: wrote record.tsv', t.count('\n') - 1, 'rows')
