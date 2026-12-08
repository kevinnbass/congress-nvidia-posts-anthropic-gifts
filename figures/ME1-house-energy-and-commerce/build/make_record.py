#!/usr/bin/env python3
"""Builds record.tsv from the tables in record/ only (counts and amounts filled from the tables; typed here: the legend's examples, "$1 million", the bar scale and the two dates). Every row: id, kind, value, printed, what, source, source_words.
Usage: python3 -I -B build/make_record.py [--table PATH] [--out PATH]   (defaults: record/IF00_house-energy-and-commerce.tsv; out/record.tsv)
Refuses an existing output file; removes nothing."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from decimal import Decimal
from common import *
_ARGS = [a for a in sys.argv[1:] if a not in ()]   # every option must be one this script takes, each followed by its value
if len(_ARGS) % 2 or any(a not in ('--table', '--out') for a in _ARGS[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --table FILE and --out FILE)')

args = sys.argv[1:]
tab = Path(args[args.index('--table') + 1]) if '--table' in args else TABLE
outp = Path(args[args.index('--out') + 1]) if '--out' in args else ROOT / 'out' / 'record.tsv'

T = read_tsv(tab)
H = {r['chamber']: r for r in read_tsv(CHAMBERS) if r['basis'].startswith('as the Clerk')}['House']
LG_ALL = [r for r in read_tsv(LARGEST) if r['chamber'] == 'House']
# the cut: the most places, up to the table's 15, each held by one member and none tied (column tied_at_this_place)
CUT = max(k for k in range(1, 16) if [int(r['place']) for r in LG_ALL if int(r['place']) <= k] == list(range(1, k + 1))
          and all(r.get('tied_at_this_place', '') == '' for r in LG_ALL if int(r['place']) <= k))
LG = [r for r in LG_ALL if int(r['place']) <= CUT]
rows = []

def add(i, kind, value, printed, what, source, words=''):
    assert all(r['id'] != i for r in rows), i
    rows.append(dict(id=i, kind=kind, value=str(value), printed=printed, what=what, source=source, source_words=words))

counted = [r for r in T if r['in_the_count'] == 'yes']
for n, r in enumerate(T, 1):
    m = f'M{n:02d}'
    src = f'{tab.name} line {n + 1} (seat {r["seat_on_the_page"]})'
    assert int(r['seat_on_the_page']) == n
    add(f'{m}.name', 'name', r['name_as_the_page_prints_it'], r['name_as_the_page_prints_it'], 'name as the page prints it', src, 'name_as_the_page_prints_it')
    add(f'{m}.ps', 'party-state', f"{r['party']}-{r['state']}", f"{r['party']}-{r['state']}", 'party and state', src, 'party; state')
    add(f'{m}.title', 'title', r['title_as_printed'], r['title_as_printed'], 'title as printed (empty if none)', src, 'title_as_printed')
    add(f'{m}.side', 'side', r['side'], r['side'], 'side of the page', src, 'side')
    add(f'{m}.count', 'flag', r['in_the_count'], r['in_the_count'], 'in the count', src, 'in_the_count')
    add(f'{m}.usd', 'amount', r['gifts_from_anthropic_employees_usd'], dollars(r['gifts_from_anthropic_employees_usd']), 'gifts from Anthropic\'s employees, the study\'s count for the member', src, 'gifts_from_anthropic_employees_usd')
    add(f'{m}.gift', 'flag', 'yes' if Decimal(r['gifts_from_anthropic_employees_usd']) > 0 else 'no', '', 'with a gift (recomputed: usd > 0)', src, 'with_a_gift=' + r['with_a_gift'])
    add(f'{m}.what', 'text', r['what_must_be_said'], r['what_must_be_said'], 'what must be said (seat not in the count)', src, 'what_must_be_said')

g = [r for r in counted if Decimal(r['gifts_from_anthropic_employees_usd']) > 0]
tot = sum(Decimal(r['gifts_from_anthropic_employees_usd']) for r in counted)
src = f'{tab.name}, recounted by make_record.py'
add('N_SEATS', 'count', len(T), str(len(T)), 'seat rows on the page', src)
add('N_COUNT', 'count', len(counted), str(len(counted)), 'members in the count', src)
add('N_APART', 'count', len(T) - len(counted), str(len(T) - len(counted)), 'seats not in the count', src)
add('N_GIFT', 'count', len(g), str(len(g)), 'members with a gift from Anthropic\'s employees', src)
add('N_10K', 'count', sum(1 for r in counted if Decimal(r['gifts_from_anthropic_employees_usd']) >= 10000), '', 'members with $10,000 or more', src)
add('USD_ALL', 'amount', f'{tot:.2f}', dollars(tot), 'the members together received (this committee only)', src)
add('PCT', 'share', pct1(len(g), len(counted)), pct1(len(g), len(counted)) + '%', 'share of members with a gift', src)
for side, party in (('majority', 'MAJ'), ('minority', 'MIN')):
    s = [r for r in counted if r['side'] == side]
    parties = sorted({r['party'] for r in s})
    add(f'N_{party}', 'count', len(s), str(len(s)), f'{side} seats in the count', src)
    add(f'PARTY_{party}', 'party', ';'.join(parties), ';'.join(parties), f'parties on the {side} side', src)
    sg = [r for r in s if Decimal(r['gifts_from_anthropic_employees_usd']) > 0]
    su = sum(Decimal(r['gifts_from_anthropic_employees_usd']) for r in s)
    add(f'N_GIFT_{party}', 'count', len(sg), str(len(sg)), f'{side} members with a gift', src)
    add(f'USD_{party}', 'amount', f'{su:.2f}', dollars(su), f'{side} members together received', src)
big = sorted(counted, key=lambda r: -Decimal(r['gifts_from_anthropic_employees_usd']))
add('LARGEST_NAME', 'name', big[0]['name_as_the_page_prints_it'], big[0]['name_as_the_page_prints_it'], 'largest figure on the committee', src)
add('LARGEST_USD', 'amount', big[0]['gifts_from_anthropic_employees_usd'], dollars(big[0]['gifts_from_anthropic_employees_usd']), 'largest figure on the committee', src)
add('LARGEST_PCT', 'share', pct1(Decimal(big[0]['gifts_from_anthropic_employees_usd']), tot), '', 'largest member share of committee dollars', src)
add('TOP3_PCT', 'share', pct1(sum(Decimal(r['gifts_from_anthropic_employees_usd']) for r in big[:3]), tot), '', 'three largest share of committee dollars', src)
add('SCALE_MAX', 'scale', '150000', '$150,000', 'bar scale: full tile width', 'build choice (above the largest figure)')
d25 = all(r['of_it_dated_2025_or_later_usd'] == r['gifts_from_anthropic_employees_usd'] for r in counted)
add('ALL_2025', 'flag', 'yes' if d25 else 'no', '', 'every member: dated 2025 or later equals the whole', src, 'of_it_dated_2025_or_later_usd')
# the House's line (chambers.tsv, the House row as the Clerk lists them)
src_h = f'{tab.name} and {CHAMBERS.name} House row, recounted by make_record.py'
add('H_MEMBERS', 'count', H['members'], H['members'], 'House members as listed', f'{CHAMBERS.name} House row (as the Clerk lists them)', 'members')
add('H_GIFT', 'count', H['with_any_gift'], H['with_any_gift'], 'House members with a gift', f'{CHAMBERS.name} House row', 'with_any_gift')
add('H_USD', 'amount', H['dollars'], dollars(H['dollars']), 'House members together received', f'{CHAMBERS.name} House row', 'dollars')
add('H_PCT', 'share', pct1(H['with_any_gift'], H['members']), pct1(H['with_any_gift'], H['members']) + '%', 'House share with a gift', f'{CHAMBERS.name} House row')
add('PTS', 'points', str((Decimal(len(g)) * 100 / len(counted) - Decimal(H['with_any_gift']) * 100 / Decimal(H['members'])).quantize(Decimal('0.1'))), '', 'points above the House share (exact, then rounded)', src_h)
add('SHARE_MEMBERS', 'share', pct1(len(counted), H['members']), pct1(len(counted), H['members']) + '%', 'the committee\'s members as a share of House members as listed', src_h)
add('SHARE_DOLLARS', 'share', pct1(tot, Decimal(H['dollars'])), pct1(tot, Decimal(H['dollars'])) + '%', 'the committee\'s members\' dollars as a share of the House\'s', src_h)
add('H_CUT', 'count', str(CUT), str(CUT), 'largest figures of all House members given a place mark: the most places, up to 15, with no tie at the cut', f'{LARGEST.name} House rows (place; tied_at_this_place)', 'place; tied_at_this_place')
add('H_RANK1', 'name', LG[0]['name_in_the_study'], LG[0]['name_in_the_study'], 'first in the House by gifts from Anthropic\'s employees', f'{LARGEST.name} House place {LG[0]["place"]}', 'name_in_the_study')
for r in LG:
    add(f'H_PLACE.{r["place"]}', 'name', r['name_in_the_study'], r['name_in_the_study'], f'House place {r["place"]} by gifts ({r["gifts_from_anthropic_employees_usd"]})', f'{LARGEST.name} House place {r["place"]}', r['their_codes'])
A = {r['code']: r for r in read_tsv(ALLC)}[CODE]
add('ALLC_RANK', 'rank', A['rank_by_dollars'], A['rank_by_dollars'], 'row of the all-committees ranking (42 committees)', f'{ALLC.name} {CODE}', 'rank_by_dollars')
add('ALLC_N', 'count', str(len(read_tsv(ALLC))), str(len(read_tsv(ALLC))), 'committees ranked', ALLC.name)
_h1m = [r for r in read_tsv(ALLC) if r['chamber'] == 'House' and Decimal(r['dollars']) > 1000000]
add('ALLC_HOUSE_OVER_1M', 'count', str(len(_h1m)), str(len(_h1m)), 'House committees whose members together received more than $1 million: ' + ';'.join(r['code'] for r in _h1m), ALLC.name)
# place among the House's largest figures (up to the cut), for members of this committee
for n, r in enumerate(T, 1):
    pl = [x for x in LG if x['name_in_the_study'] == r['name_in_the_study'] and x['state'] == r['state']]
    if pl:
        add(f'M{n:02d}.place', 'rank', pl[0]['place'], f"HOUSE NO. {pl[0]['place']}" if pl[0]['place'] != '1' else '', f"place among the House's {CUT} largest figures" + ('' if pl[0]['place'] != '1' else ' (no mark drawn: this tile carries F.top_mark)'), f'{LARGEST.name} House place {pl[0]["place"]}', 'name_in_the_study; state; gifts ' + pl[0]['gifts_from_anthropic_employees_usd'])

# drawn texts (counts and amounts filled from the rows above; typed here: the legend's examples, "$1 million", the bar scale and the two dates)
P = {r['id']: r['printed'] for r in rows}
built = 'Dec. 8, 2026'   # the day the figure was built (fixed here so that a rebuild prints the same line)
TXT = [
    ('F.kicker', "HOUSE ENERGY AND COMMERCE · EVERY MEMBER · GIFTS FROM ANTHROPIC'S EMPLOYEES"),
    ('F.headline', f"{P['N_GIFT']} of the {P['N_COUNT']} members of House Energy and Commerce received gifts from Anthropic's employees. Across the House: {P['H_GIFT']} of {P['H_MEMBERS']}."),
    ('F.subtitle', f"Every member as the Clerk of the House's committee page listed them on Dec. 7, 2026, in the page's order, with the gifts each received from people who gave Anthropic as their employer."),
    ('F.s1_num', f"{P['N_GIFT']} of {P['N_COUNT']}"),
    ('F.s1_cap', f"members with a gift ({P['PCT']}), against the House's {P['H_GIFT']} of {P['H_MEMBERS']} ({P['H_PCT']})"),
    ('F.s2_num', P['USD_ALL']),
    ('F.s2_cap', f"its members together received. They are {P['SHARE_MEMBERS']} of the House's members and received {P['SHARE_DOLLARS']} of the House's total ({P['H_USD']})"),
    ('F.s3_num', P['LARGEST_USD']),
    ('F.s3_cap', f"to its chair, {P['LARGEST_NAME']}: the largest figure of any House member"),
    ('F.side_maj', f"MAJORITY ({P['PARTY_MAJ']}) · {P['N_MAJ']} SEATS · {P['N_GIFT_MAJ']} WITH A GIFT · TOGETHER {P['USD_MAJ']}"),
    ('F.side_min', f"MINORITY ({P['PARTY_MIN']}) · {P['N_MIN']} SEATS · {P['N_GIFT_MIN']} WITH A GIFT · TOGETHER {P['USD_MIN']}"),
    ('F.leg_gift', "received gifts from Anthropic's employees"),
    ('F.leg_none', "none in the study's count ($0)"),
    ('F.leg_bar', f"Bar: the member's dollars, one scale for every tile (full width {P['SCALE_MAX']}). Rounded to the dollar."),
    ('F.top_mark', 'LARGEST IN THE HOUSE'),
    ('F.leg_place', f"House No. 2, No. 5 ...: the member's place among the {P['H_CUT']} largest figures of all House members."),
    ('F.rank_line', f"Of all {P['ALLC_N']} full committees of Congress ranked by the gifts their members received, this is row {P['ALLC_RANK']}, and the only House committee whose members together received more than $1 million."),
    ('F.foot1', "Each figure is the study's count of gifts to that member, whenever given." + (" Every dollar of these " + P['N_COUNT'] + " members is dated 2025 or later." if [r for r in rows if r['id'] == 'ALL_2025'][0]['value'] == 'yes' else '')),
    ('F.foot2', 'A record of gifts shows who received them, not why.'),
    ('F.foot3', 'A roster shows who sits on a committee.'),
    ('F.source', f"Counted by script from the filings and the chambers' committee pages. Sources: Federal Election Commission filings as counted in the gifts study (github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts); the Clerk of the House's committee page. Built {built}."),
]
for i, t in TXT:
    add(i, 'drawn text', t, t, 'text drawn on the figure', 'make_record.py template from the rows above')
write_tsv(outp, ['id', 'kind', 'value', 'printed', 'what', 'source', 'source_words'], rows)
print(f'record: {len(rows)} rows -> {outp}')
for i in ('N_SEATS', 'N_COUNT', 'N_APART', 'N_GIFT', 'N_10K', 'USD_ALL', 'PCT', 'N_MAJ', 'PARTY_MAJ', 'N_GIFT_MAJ', 'USD_MAJ', 'N_MIN', 'PARTY_MIN', 'N_GIFT_MIN', 'USD_MIN',
          'LARGEST_NAME', 'LARGEST_USD', 'LARGEST_PCT', 'TOP3_PCT', 'ALL_2025', 'H_GIFT', 'H_MEMBERS', 'H_PCT', 'H_USD', 'PTS', 'SHARE_MEMBERS', 'SHARE_DOLLARS', 'H_RANK1', 'ALLC_RANK', 'ALLC_N'):
    r = [x for x in rows if x['id'] == i][0]
    print(f'  {i}\t{r["value"]}\t{r["printed"]}')
