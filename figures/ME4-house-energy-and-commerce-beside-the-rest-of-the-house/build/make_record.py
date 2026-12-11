#!/usr/bin/env python3
"""Builds record.tsv from the tables in record/ only, through build/counts.py (its rules C1 to C7). Every row: id, kind,
value, printed, what, source, source_words, read_from (the files of record/ the row is read from) and read_from_sha256 (their sha256, in the same order).
Typed here, not counted: the legend's examples, the bar scale, the dates, the line on the 42's words around its counts.
Usage: python3 -I -B build/make_record.py [--out PATH] [--no-line-on-the-42]   (default out: out/record.tsv)
--no-line-on-the-42 leaves the line on the 42 committees off the figure (the alternate form). Refuses an existing output
file; removes nothing."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from decimal import Decimal
from fractions import Fraction
from common import *
from counts import load, fmt_p, shuffle_test

_A = sys.argv[1:]
NO42 = '--no-line-on-the-42' in _A
_A = [a for a in _A if a != '--no-line-on-the-42']
if len(_A) % 2 or any(a != '--out' for a in _A[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --out FILE and --no-line-on-the-42)')
outp = Path(_A[_A.index('--out') + 1]) if '--out' in _A else ROOT / 'out' / 'record.tsv'

H = {p.name: sha256(p) for p in sorted(OWN.iterdir())}

O = load()
rows = []
def add(i, kind, value, printed, what, source, words, files):
    assert all(r['id'] != i for r in rows), i
    assert files, i
    rows.append(dict(id=i, kind=kind, value=str(value), printed=printed, what=what, source=source, source_words=words,
                     read_from=';'.join(files), read_from_sha256=';'.join(H[f] for f in files)))

RF = ('members.tsv', 'chamber_changes.tsv', 'take_backs_with_their_filings.tsv', '2053904.fec', '2055012.fec')
SF = ('seats.tsv',) + RF
for r in O['roster']:
    m = f"M{r['seat']:02d}"
    src = f"seats.tsv, code {CODE}, voting member {r['seat']} in the page's order ({r['bioguide']})"
    add(f'{m}.name', 'name', r['name'], r['name'], 'name as the page prints it', src, 'member_name_as_printed', ('seats.tsv',))
    add(f'{m}.ps', 'party-state', f"{r['party']}-{r['state']}", f"{r['party']}-{r['state']}", 'party (study) and state (page)', src + '; members.tsv party', 'party; state', ('seats.tsv', 'members.tsv'))
    add(f'{m}.title', 'title', r['title'], r['title'], 'title as printed (empty if none)', src, 'title_as_printed', ('seats.tsv',))
    add(f'{m}.side', 'side', r['side'], r['side'], 'side of the page', src, 'side', ('seats.tsv',))
    add(f'{m}.count', 'flag', 'yes', 'yes', 'in the count (a voting member with a row in the study)', src, 'seat_kind; study_bioguide', ('seats.tsv', 'members.tsv'))
    add(f'{m}.usd_published', 'amount', f"{r['usd_published']:.2f}", dollars(r['usd_published']), "the study's figure as published", f"members.tsv {r['bioguide']}", 'anthropic_employee_all', ('members.tsv',))
    add(f'{m}.usd', 'amount', f"{r['usd']:.2f}", dollars(r['usd']), 'the figure with the refunds off (rule C4)', f"members.tsv {r['bioguide']} less its applied refunds", 'anthropic_employee_all; amount', SF[1:])
    add(f'{m}.gift', 'flag', 'yes' if r['usd'] > 0 else 'no', '', 'with a gift (rule C3)', f"members.tsv {r['bioguide']}", 'anthropic_employee_all', SF[1:])
    add(f'{m}.since_2025', 'amount', f"{r['since_2025']:.2f}", '', 'of it dated 2025 or later, as published', f"member_totals.tsv {r['bioguide']}", 'anthropic_employee_since_2025', ('member_totals.tsv',))
    add(f'{m}.pac', 'amount', f"{r['pac']:.2f}", '', "the company's PAC, as published (not drawn)", f"member_totals.tsv {r['bioguide']}", 'anthropic_pac', ('member_totals.tsv',))
    add(f'{m}.lobbyists', 'amount', f"{r['lobbyist']:.2f}", '', 'lobbyists registered for the company, as published (not drawn)', f"member_totals.tsv {r['bioguide']}", 'anthropic_lobbyist', ('member_totals.tsv',))
KINDS = ('campaign committee', 'joint fundraising committee', 'leadership PAC')
_G = read_tsv(GIFTS)
for r in O['roster']:
    m = f"M{r['seat']:02d}"
    by = {k: sum((Decimal(g['usd']) for g in _G if g['bioguide'] == r['bioguide'] and g['kind'] == k), Decimal(0)) for k in KINDS}
    assert sum(by.values()) == r['usd_published'], m
    add(f'{m}.by_kind', 'amounts', '; '.join(f'{k} {by[k]:.2f}' for k in KINDS), '', 'the published figure by kind of committee (gift rows of frozen_employee_gifts.tsv, column kind)',
        f"frozen_employee_gifts.tsv {r['bioguide']}", 'kind; usd', ('frozen_employee_gifts.tsv',))
_ap = {r['bioguide']: r for r in O['refunds'] if r['applied'] == 'yes'}
for k in KINDS:
    tot = sum((Decimal(g['usd']) for g in _G if g['bioguide'] in {r['bioguide'] for r in O['roster']} and g['kind'] == k), Decimal(0))
    off = sum((Decimal(x['amount']) for b, x in _ap.items() if b in {r['bioguide'] for r in O['roster']} and
               any(g['bioguide'] == b and g['kind'] == k and g['committee'].upper() == x['committee'].upper() for g in _G)), Decimal(0))
    add('KIND.' + k.replace(' ', '_'), 'amount', f'{tot - off:.2f}', dollars(tot - off), f"the committee's members together through a {k}, refunds off (a refund is taken off the kind of the committee that reported it)",
        'frozen_employee_gifts.tsv', 'kind; usd', ('frozen_employee_gifts.tsv',) + RF[2:])
for r in O['refunds']:
    i = 'REFUND.' + r['bioguide']
    add(i, 'refund', r['amount'], dollars(r['amount']), f"{r['member']}: {r['committee']}, report {r['filing']}, line {r['line_number_in_the_filing']}, {r['form_type']} transaction {r['transaction_id']} dated {r['date']}; applied: {r['applied']} ({r['why']})",
        f"take_backs_with_their_filings.tsv {r['bioguide']}; {r['filing']}", 'amount; line_number_in_the_filing; transaction_id', ('take_backs_with_their_filings.tsv',) + ((r['filing_copy_in_this_folder'],) if r['applied'] == 'yes' else ()))

ro = O['roster']; k, n, K, N = O['k'], O['n'], O['K'], O['N']
src = 'seats.tsv and members.tsv, recounted by counts.py'
add('N_SEATS', 'count', n, str(n), 'voting members of the committee on the page', src, 'seat_kind', ('seats.tsv',))
add('N_GIFT', 'count', k, str(k), 'members with a gift', src, 'anthropic_employee_all', SF)
add('N_NONE', 'count', n - k, str(n - k), 'members without a gift', src, 'anthropic_employee_all', SF)
gs = sorted(r['usd'] for r in O['roster'] if r['usd'] > 0)
add('N_UNDER_5K', 'count', sum(1 for v in gs if v < 5000), '', 'members with a gift of less than $5,000 in all, refunds off', src, '', SF)
add('MIN_GIFT', 'amount', f'{gs[0]:.2f}', dollars(gs[0]), 'the smallest figure among the members with a gift', src, '', SF)
add('N_10K', 'count', sum(1 for v in gs if v >= 10000), '', 'members with $10,000 or more, refunds off', src, '', SF)
_ob = {r['bioguide'] for r in O['other']}
add('O_10K', 'count', sum(1 for b in _ob if O['usd'][b] >= 10000), '', 'the rest of the House with $10,000 or more, refunds off', 'members.tsv', '', RF)
add('PCT', 'share', pct1(k, n), pct1(k, n) + '%', 'share of members with a gift', src, '', SF)
add('H_MEMBERS', 'count', N, str(N), 'the House as counted (rule C1)', 'members.tsv House rows less chamber_changes.tsv', 'chamber; change', ('members.tsv', 'chamber_changes.tsv'))
add('H_GIFT', 'count', K, str(K), 'the House as counted with a gift', 'members.tsv', 'anthropic_employee_all', RF)
add('O_MEMBERS', 'count', O['other_n'], str(O['other_n']), 'the rest of the House: the House as counted less the committee', src, '', SF)
add('O_GIFT', 'count', O['other_gift'], str(O['other_gift']), 'the rest of the House with a gift', src, 'anthropic_employee_all', SF)
add('O_PCT', 'share', pct1(O['other_gift'], O['other_n']), pct1(O['other_gift'], O['other_n']) + '%', 'share of the rest of the House with a gift', src, '', SF)
add('TEST_P', 'test', fmt_p(O['p']), fmt_p(O['p']), "Fisher's two-sided exact test, committee against the rest of the House (rule C5): "
    f"{k} with and {n - k} without; {O['other_gift']} with and {O['other_n'] - O['other_gift']} without", src, '', SF)
for pt, lab in (('D', 'Democrats'), ('R', 'Republicans')):
    t = O[f'party_{pt}']
    add(f'TEST_{pt}', 'test', fmt_p(t['p']), fmt_p(t['p']), f"{lab}: {t['k']} of {t['n']} on the committee beside {t['ok']} of the other {t['on']} House {lab} (rule C5)", src + '; members.tsv party', 'party', SF)
    add(f'TEST_{pt}.counts', 'count', f"{t['k']}/{t['n']}/{t['ok']}/{t['on']}", '', f'{lab}: committee with, committee, others with, others', src, 'party', SF)
T42 = O['tests']
add('ALLC_N', 'count', len(T42), str(len(T42)), 'full committees in gifts_by_committee.tsv', 'gifts_by_committee.tsv', 'code', ('gifts_by_committee.tsv',))
add('ALLC_MIN_CODE', 'code', T42[0]['code'], '', 'the committee with the smallest p of the 42, each beside the rest of its own chamber (rule C6)', 'gifts_by_committee.tsv; members.tsv; chamber_changes.tsv', 'with_any_gift; members_counted', ('gifts_by_committee.tsv', 'members.tsv', 'chamber_changes.tsv'))
add('ALLC_MIN_P', 'test', fmt_p(T42[0]['p']), '', 'the smallest p of the 42', 'gifts_by_committee.tsv', 'with_any_gift; members_counted', ('gifts_by_committee.tsv', 'members.tsv', 'chamber_changes.tsv'))
add('ALLC_MIN_P_X42', 'test', f"{float(T42[0]['p'] * 42):.4f}", '', 'the smallest p times 42 (the plain allowance for 42 tests)', 'gifts_by_committee.tsv', '', ('gifts_by_committee.tsv', 'members.tsv', 'chamber_changes.tsv'))
add('ALLC_SECOND_P', 'test', fmt_p(T42[1]['p']), '', f"the next smallest p of the 42 ({T42[1]['code']})", 'gifts_by_committee.tsv', '', ('gifts_by_committee.tsv', 'members.tsv', 'chamber_changes.tsv'))
_cname = lambda t: f"{t['chamber']} {t['name']}"
add('ALLC_LEAST_OFTEN', 'test', f"{T42[0]['code']} {fmt_p(T42[0]['p'])}; {T42[1]['code']} {fmt_p(T42[1]['p'])}", f"{fmt_p(T42[0]['p'])}; {fmt_p(T42[1]['p'])}",
    f"the line on the 42, \"least often\": the smallest p of the 42 ({_cname(T42[0])}, {fmt_p(T42[0]['p'])}) and the next smallest ({_cname(T42[1])}, {fmt_p(T42[1]['p'])}), each beside the rest of its own chamber (rule C6)",
    'gifts_by_committee.tsv; members.tsv; chamber_changes.tsv', 'with_any_gift; members_counted', ('gifts_by_committee.tsv', 'members.tsv', 'chamber_changes.tsv'))
# rule C10: the gap in points of share, each committee beside the rest of its own chamber, counted from the seats (seats.tsv),
# the chambers as counted (C1) and the gift marks after the refunds (C3, C4); printed to 0.1 point, half up
from counts import gap_points
for _code, _tag in ((CODE, 'IF00'), (T42[1]['code'], 'SECOND'), ('SLIN', 'SLIN')):
    _g = gap_points(O, _code)
    add(f'GAP_POINTS.{_tag}', 'points', f"{_g['code']};{_g['k']}/{_g['n']};{_g['ok']}/{_g['on']};{_g['points']}", _g['printed'],
        f"{_g['name']}: {_g['k']} of {_g['n']} beside {_g['ok']} of the other {_g['on']}; {_g['printed']} points {_g['dir']} the rest of the {_g['chamber']} (rule C10)",
        'seats.tsv; members.tsv; chamber_changes.tsv; take_backs_with_their_filings.tsv', 'study_bioguide; seat_kind; anthropic_employee_all', SF[:3] + RF[2:])
add('ALLC_UNDER_05', 'count', sum(1 for t in T42 if t['p'] < Fraction(5, 100)), '', 'of the 42, p below 0.05', 'gifts_by_committee.tsv', '', ('gifts_by_committee.tsv', 'members.tsv', 'chamber_changes.tsv'))
SH = shuffle_test(O)
add('SHUFFLE_P', 'test', f"{float(SH['share']):.5f}", '', f"rule C8: draws whose smallest p of the 42 is at or below the observed: {SH['hits']} of {SH['draws']} (seed {SH['seed']})", 'seats.tsv; members.tsv; gifts_by_committee.tsv', '', ('seats.tsv', 'members.tsv', 'chamber_changes.tsv', 'gifts_by_committee.tsv') + RF[2:])
add('SHUFFLE_SEED', 'count', SH['seed'], '', 'seed of random.Random for rule C8', 'typed in counts.py', '', ('seats.tsv',))
add('SHUFFLE_DRAWS', 'count', SH['draws'], '', 'draws of rule C8', 'typed in counts.py', '', ('seats.tsv',))
for key, lab in (('pac', "the company's PAC"), ('lobbyist', 'lobbyists registered for the company'), ('replay', "the study's replay count of employees' gifts")):
    t = O[f'line_{key}']
    add(f'LINE_{key.upper()}', 'test', fmt_p(t['p']), '', f"{lab}, as published: {t['k']} of {t['n']} beside {t['ok']} of the other {t['on']}; p (rule C5); times 42: {float(t['p'] * 42):.4f}", 'member_totals.tsv', key, ('member_totals.tsv', 'seats.tsv', 'members.tsv', 'chamber_changes.tsv'))

add('USD_ALL_PUBLISHED', 'amount', f"{O['csum_pub']:.2f}", dollars(O['csum_pub']), 'the members together, as published', src, 'anthropic_employee_all', ('seats.tsv', 'members.tsv'))
add('USD_ALL', 'amount', f"{O['csum']:.2f}", dollars(O['csum']), 'the members together, refunds off', src, 'anthropic_employee_all; amount', SF)
add('H_USD_PUBLISHED', 'amount', f"{O['hsum_pub']:.2f}", dollars(O['hsum_pub']), 'the House as counted together, as published', 'members.tsv', 'anthropic_employee_all', ('members.tsv', 'chamber_changes.tsv'))
add('H_USD', 'amount', f"{O['hsum']:.2f}", dollars(O['hsum']), 'the House as counted together, refunds off', 'members.tsv', 'anthropic_employee_all; amount', RF)
add('SHARE_DOLLARS_EXACT', 'share', pct2(O['csum'], O['hsum']), '', "the committee's share of the House's dollars, refunds off, to 0.01", src, '', SF)
add('SHARE_DOLLARS', 'share', pct1(O['csum'], O['hsum']), pct1(O['csum'], O['hsum']) + '%', "the committee's share of the House's dollars, refunds off", src, '', SF)
add('SHARE_MEMBERS', 'share', pct1(n, N), pct1(n, N) + '%', "the committee's members as a share of the House as counted", src, '', SF)
for side, tag in (('majority', 'MAJ'), ('minority', 'MIN')):
    s = [r for r in ro if r['side'] == side]
    parties = sorted({r['party'] for r in s})
    add(f'N_{tag}', 'count', len(s), str(len(s)), f'{side} seats', src, 'side', ('seats.tsv',))
    add(f'PARTY_{tag}', 'party', ';'.join(parties), ';'.join(parties), f'parties on the {side} side', src, 'party', ('seats.tsv', 'members.tsv'))
    add(f'N_GIFT_{tag}', 'count', sum(1 for r in s if r['usd'] > 0), str(sum(1 for r in s if r['usd'] > 0)), f'{side} members with a gift', src, '', SF)
    su = sum(r['usd'] for r in s)
    add(f'USD_{tag}', 'amount', f'{su:.2f}', dollars(su), f'{side} members together, refunds off', src, '', SF)
big = sorted(ro, key=lambda r: -r['usd'])
add('LARGEST_NAME', 'name', big[0]['name'], big[0]['name'], 'largest figure on the committee', src, '', SF)
add('LARGEST_USD', 'amount', f"{big[0]['usd']:.2f}", dollars(big[0]['usd']), 'largest figure on the committee', src, '', SF)
add('LARGEST_PCT', 'share', pct1(big[0]['usd'], O['csum']), '', "the chair's share of the committee's dollars, refunds off", src, '', SF)
add('TOP3_PCT', 'share', pct1(sum(r['usd'] for r in big[:3]), O['csum']), '', "the three largest figures' share of the committee's dollars, refunds off: " + '; '.join(r['name'] for r in big[:3]), src, '', SF)
add('PCT_WHOLE', 'share', pct0(k, n), pct0(k, n) + '%', 'share of members with a gift, to the whole percent', src, '', SF)
add('O_PCT_WHOLE', 'share', pct0(O['other_gift'], O['other_n']), pct0(O['other_gift'], O['other_n']) + '%', 'share of the rest of the House with a gift, to the whole percent', src, '', SF)
add('SHARE_DOLLARS_WHOLE', 'share', pct0(O['csum'], O['hsum']), pct0(O['csum'], O['hsum']) + '%', "the committee's share of the House's dollars, refunds off, to the whole percent", src, '', SF)
add('USD_ALL_MILLIONS', 'amount', f"{(O['csum'] / 1000000).quantize(Decimal('0.01'))}", '', "the members together, refunds off, in millions of dollars to 0.01", src, '', SF)
add('H_USD_MILLIONS', 'amount', f"{(O['hsum'] / 1000000).quantize(Decimal('0.1'))}", '', "the House as counted together, refunds off, in millions of dollars to 0.1", 'members.tsv', '', RF)
_c1, _c2 = O['chair_dates']
add('CHAIR_ROWS', 'count', O['chair_rows'], '', f"gift rows of the chair, {O['roster'][0]['name']}, in frozen_employee_gifts.tsv", 'frozen_employee_gifts.tsv', 'bioguide', ('frozen_employee_gifts.tsv',))
add('CHAIR_GIVERS', 'count', O['chair_givers'], '', 'givers among those rows (rule C9)', 'frozen_employee_gifts.tsv', 'name_as_filed', ('frozen_employee_gifts.tsv',))
add('CHAIR_DATES', 'dates', f'{_c1};{_c2}', (f"{usdate(_c1).rsplit(',', 1)[0]} to {usdate(_c2)}" if _c1[:4] == _c2[:4] else f'{usdate(_c1)} to {usdate(_c2)}'), 'first and last date of those rows', 'frozen_employee_gifts.tsv', 'date', ('frozen_employee_gifts.tsv',))
add('CHANCE_LO', 'count', 3, '', 'the line on the 42: the shuffle of rule C8 per 100 draws, rounded', 'SHUFFLE_P', '', ('seats.tsv', 'members.tsv', 'gifts_by_committee.tsv'))
add('CHANCE_HI', 'count', 5, '', 'the line on the 42: the plain allowance per 100, rounded', 'ALLC_MIN_P_X42', '', ('gifts_by_committee.tsv', 'members.tsv'))
add('CHANCE_PER', 'count', 100, '', 'the base of the two', 'typed in make_record.py', '', ('gifts_by_committee.tsv',))
add('SCALE_MAX', 'scale', '150000', '$150,000', 'bar scale: full tile width', 'typed in make_record.py (above the largest figure)', '', ('members.tsv',))
d25 = all(r['since_2025'] == r['usd_published'] for r in ro)
add('ALL_2025', 'flag', 'yes' if d25 else 'no', '', 'every member: dated 2025 or later equals the whole (as published)', 'member_totals.tsv', 'anthropic_employee_since_2025', ('member_totals.tsv', 'members.tsv'))
for tag, d in (('COMM', O['date_comm']), ('OTHER', O['date_other'])):
    add(f'DATE26_{tag}', 'share', pct1(d['y26'] - d['ref'], d['tot'] - d['ref']), '', ('the committee' if tag == 'COMM' else 'the rest of the House') + ': share of dollars dated 2026, refunds off (both refunds are dated 2026)', 'frozen_employee_gifts.tsv', 'date; usd', ('frozen_employee_gifts.tsv',) + RF)
    add(f'DATE26_{tag}.rows', 'count', f"{d['r26']}/{d['rows']}", '', 'gift rows dated 2026 / all gift rows', 'frozen_employee_gifts.tsv', 'date', ('frozen_employee_gifts.tsv',))
add('NEWEST_GIFT', 'date', O['newest_gift'], '', 'the newest gift date in frozen_employee_gifts.tsv', 'frozen_employee_gifts.tsv', 'date', ('frozen_employee_gifts.tsv',))
add('GIFT_ROWS_EQUAL', 'flag', 'yes' if O['gift_rows_match_totals'] else 'no', '', "each committee member's gift rows add to the published figure", 'frozen_employee_gifts.tsv; members.tsv', 'usd; anthropic_employee_all', ('frozen_employee_gifts.tsv', 'members.tsv'))
add('H_CUT', 'count', O['cut'], str(O['cut']), 'place marks: the most places, up to 15, that no two members share (rule C7)', 'members.tsv, refunds off', 'anthropic_employee_all', RF)
add('H_TIE_NEXT', 'name', ';'.join(a for a, b, c in O['ties_after_cut']), ';'.join(f'{a} ({b}) {c:.2f}' for a, b, c in O['ties_after_cut']), 'the members who share the place after the cut', 'members.tsv, refunds off', '', RF)
for pl, nm, st, u, b in O['largest']:
    add(f'H_PLACE.{b}', 'rank', pl, '', f'House place {pl}: {nm} ({st}) {u:.2f}, refunds off', 'members.tsv, refunds off', 'anthropic_employee_all', RF)
for r in ro:
    pl = O['place'][r['bioguide']]
    if pl <= O['cut']:
        add(f"M{r['seat']:02d}.place", 'rank', pl, f'HOUSE NO. {pl}' if pl != 1 else '', f"place among the House's {O['cut']} largest figures, refunds off" + ('' if pl != 1 else ' (no mark drawn: this tile carries F.top_mark)'), 'members.tsv, refunds off', 'anthropic_employee_all', RF)

P = {r['id']: r['printed'] for r in rows}

V = {r['id']: r['value'] for r in rows}
built = 'Dec. 11, 2026'   # the day this figure was built (fixed here so that a rebuild prints the same line)
mats = [r for r in O['refunds'] if r['applied'] == 'yes']
ref_words = '; '.join(f"{r['member']} {dollars(r['amount'])}" for r in sorted(mats, key=lambda r: r['member']))
TXT = [
    ('F.kicker', "HOUSE ENERGY AND COMMERCE · EVERY MEMBER · GIFTS FROM PEOPLE WHO LIST ANTHROPIC AS THEIR EMPLOYER"),
    ('F.headline', f"{P['N_GIFT']} of the {P['N_SEATS']} members of House Energy and Commerce have gifts from people who list Anthropic as their employer. Of the other {P['O_MEMBERS']} House members: {P['O_GIFT']}."),
    ('F.subtitle', "Every member as the Clerk of the House's committee page listed them on Dec. 7, 2026, in the page's order, with the gifts each received from people who gave Anthropic as their employer."),
    ('F.s1_num', f"{P['PCT']} against {P['O_PCT']}"),
    ('F.s1_cap', f"of its members have a gift ({P['N_GIFT']} of {P['N_SEATS']}), against {P['O_GIFT']} of the other {P['O_MEMBERS']} House members"),
    ('F.track_comm', 'this committee'),
    ('F.track_rest', 'the rest of the House'),
    ('F.s2_num', P['USD_ALL']),
    ('F.s2_cap', f"its members together received. They are {P['SHARE_MEMBERS']} of the House's members and received {P['SHARE_DOLLARS']} of the House's total ({P['H_USD']})"),
    ('F.s3_num', P['LARGEST_USD']),
    ('F.s3_cap', f"to its chair, {P['LARGEST_NAME']}: the largest figure of any House member"),
    ('F.side_maj', f"MAJORITY ({P['PARTY_MAJ']}) · {P['N_MAJ']} SEATS · {P['N_GIFT_MAJ']} WITH A GIFT · TOGETHER {P['USD_MAJ']}"),
    ('F.side_min', f"MINORITY ({P['PARTY_MIN']}) · {P['N_MIN']} SEATS · {P['N_GIFT_MIN']} WITH A GIFT · TOGETHER {P['USD_MIN']}"),
    ('F.leg_gift', "received gifts from people who list Anthropic as their employer"),
    ('F.leg_none', "none in the study's count ($0)"),
    ('F.leg_bar', f"Bar: the member's dollars, one scale for every tile (full width {P['SCALE_MAX']}). Rounded to the dollar."),
    ('F.top_mark', 'LARGEST IN THE HOUSE'),
    ('F.leg_place', f"House No. 2, No. 5 ...: the member's place among the {P['H_CUT']} largest figures of all House members."),
    ('F.foot1', "Each figure is the study's count of gifts to that member, whenever given." + (f" Every dollar of these {P['N_SEATS']} members is dated 2025 or later." if V['ALL_2025'] == 'yes' else '')),
    ('F.foot_refunds', f"Filings on file Nov. 26, 2026; two refunds in reports filed through Dec. 9, 2026 are taken off ({ref_words})."),
    ('F.foot2', 'A record of gifts shows who received them, not why.'),
    ('F.foot3', 'A roster shows who sits on a committee.'),
    ('F.source', f"Counted by script from the filings and the chambers' committee pages. Sources: Federal Election Commission filings as counted in the gifts study (github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts); the Clerk of the House's committee page. Built {built}."),
]
if not NO42:
    lo, hi = V['CHANCE_LO'], V['CHANCE_HI']   # "about 3 to 5 times in 100": the conditions' words; 3 is checked against rule C8, 5 against the allowance for 42
    assert V['ALLC_MIN_CODE'] == CODE and round(float(V['ALLC_MIN_P_X42']) * 100) == int(hi) and round(float(V['SHUFFLE_P']) * 100) == int(lo)
    assert V['ALLC_LEAST_OFTEN'].startswith(CODE + ' ')   # "least often": the committee's p is the smallest of the 42
    TXT.insert(13, ('F.line42', f"Of the {P['ALLC_N']} full committees this is the gap from its own chamber that chance alone would produce least often; even so, chance alone would give one this rare among {P['ALLC_N']} about {lo} to {hi} times in 100."))
for i, t in TXT:
    add(i, 'drawn text', t, t, 'text drawn on the figure', 'make_record.py template from the rows above', '', ('seats.tsv', 'members.tsv'))
write_tsv(outp, ['id', 'kind', 'value', 'printed', 'what', 'source', 'source_words', 'read_from', 'read_from_sha256'], rows)
print(f'record: {len(rows)} rows -> {outp.name}')
for i in ('N_SEATS', 'N_GIFT', 'PCT', 'H_MEMBERS', 'H_GIFT', 'O_MEMBERS', 'O_GIFT', 'O_PCT', 'TEST_P', 'TEST_D', 'TEST_R', 'ALLC_MIN_CODE', 'ALLC_MIN_P_X42',
          'USD_ALL', 'H_USD', 'SHARE_DOLLARS_EXACT', 'SHARE_MEMBERS', 'LARGEST_PCT', 'TOP3_PCT', 'DATE26_COMM', 'DATE26_OTHER', 'H_CUT', 'NEWEST_GIFT', 'SHUFFLE_P'):
    print(f'  {i}\t{V[i]}')
print(f"TEST_P {V['TEST_P']}")
