"""Build record.tsv for the Senate Armed Services named grid, from the input tables only.

Run from the figure's folder: python3 -I -B build/make_record.py --out <folder>   (or: --table <path to a copy of the seat table>)
Reads only the tables in record/. Recounts every committee figure from the member rows and compares it with the summary.tsv
row and with the all-committees table's row (gifts_by_committee.tsv). Prints every comparison; exits 1 on any difference.
With --table (a planted copy) it writes nothing and only compares. Otherwise it writes record.tsv into the folder given with --out
(which must exist) and refuses a record.tsv already there.
Source ids in the column `source` are those of sources.tsv: SEATS, SUMMARY, ALLC, CHAMBERS, PARTIES, WORDING (PARTIES is named as a
source of the Independent line; this script does not read parties.tsv). Removes nothing.
"""
import csv, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
if '--out' not in sys.argv and '--table' not in sys.argv:
    sys.exit('give --out <folder>: the folder to write into (it must exist; a record.tsv already in it is not overwritten)')
OUTDIR = pathlib.Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else None
GRIDS = HERE.parent / 'record'
TABLE = GRIDS / 'SSAS_senate-armed-services.tsv'
SUMMARY = GRIDS / 'summary.tsv'
ALLC = GRIDS / 'gifts_by_committee.tsv'
CHAMBERS = GRIDS / 'chambers.tsv'


def rows(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def usd0(v):
    """Rounded half-up to the dollar, as drawn."""
    from decimal import Decimal, ROUND_HALF_UP
    return '$' + f"{int(Decimal(str(v)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)):,}"


def usd2(v):
    return f'${float(v):,.2f}'


def recount(table_rows):
    m = [r for r in table_rows if r['in_the_count'] == 'yes']
    g = lambda r: float(r['gifts_from_anthropic_employees_usd'])
    out = {
        'members': len(m), 'with_gift': sum(g(r) > 0 for r in m), 'with_10000': sum(g(r) >= 10000 for r in m),
        'dollars': round(sum(g(r) for r in m), 2),
        'dated_2025': round(sum(float(r['of_it_dated_2025_or_later_usd']) for r in m), 2),
        'pac_n': sum(float(r['anthropic_pac_usd']) > 0 for r in m), 'lob_n': sum(float(r['anthropic_lobbyists_usd']) > 0 for r in m),
        'any_n': sum(float(r['gifts_from_anthropic_employees_usd']) + float(r['anthropic_pac_usd']) + float(r['anthropic_lobbyists_usd']) > 0 for r in m),
    }
    big = sorted(m, key=g, reverse=True)
    out['largest_name'], out['largest_usd'] = big[0]['name_in_the_study'], g(big[0])
    out['largest_pct'] = round(100 * g(big[0]) / out['dollars'], 1)
    out['three_pct'] = round(100 * sum(g(r) for r in big[:3]) / out['dollars'], 1)
    out['pct_2025'] = round(100 * out['dated_2025'] / out['dollars'], 1)
    return out, m


def main(argv):
    table = pathlib.Path(argv[argv.index('--table') + 1]) if '--table' in argv else TABLE
    planted = table != TABLE
    t = rows(table)
    rc, m = recount(t)
    s = [r for r in rows(SUMMARY) if r['code'] == 'SSAS'][0]
    a = [r for r in rows(ALLC) if r['code'] == 'SSAS'][0]
    ch = [r for r in rows(CHAMBERS) if r['chamber'] == 'Senate' and r['basis'].startswith('as listed')][0]
    # party split as summary.tsv gives it, recomputed from the seat table's column `party` (the study's party; Angus S. King is I)
    split = []
    for p in ('D', 'I', 'R'):
        pm = [r for r in m if r['party'] == p]
        n = sum(float(r['gifts_from_anthropic_employees_usd']) > 0 for r in pm)
        d = sum(float(r['gifts_from_anthropic_employees_usd']) for r in pm)
        split.append(f'{p}: {n} of {len(pm)}, {usd2(d)}')
    split = '; '.join(split)
    comps = [
        ('members counted', rc['members'], int(s['members_counted']), int(a['members_counted'])),
        ('with a gift', rc['with_gift'], int(s['with_a_gift']), int(a['with_any_gift'])),
        ('with $10,000 or more', rc['with_10000'], int(s['with_10000_or_more']), int(a['with_10000_plus'])),
        ('dollars', f"{rc['dollars']:.2f}", s['dollars'], a['dollars']),
        ('largest member', rc['largest_name'], s['largest_member'], None),
        ('largest member usd', f"{rc['largest_usd']:.2f}", s['largest_member_usd'], None),
        ('largest pct of dollars', f"{rc['largest_pct']:.1f}", s['largest_member_pct_of_dollars'], None),
        ('three largest pct', f"{rc['three_pct']:.1f}", s['three_largest_pct_of_dollars'], None),
        ('by party', split, s['by_party_with_a_gift_of_members_and_dollars'], None),
        ('members with PAC money', rc['pac_n'], int(s['members_with_pac_money']), None),
        ('members with lobbyist gifts', rc['lob_n'], int(s['members_with_lobbyist_gifts']), None),
        ('members with any of the three', rc['any_n'], int(s['members_with_any_of_the_three']), None),
        ('pct dated 2025 or later', f"{rc['pct_2025']:.1f}", s['pct_of_dollars_dated_2025_or_later'], None),
        ('seat rows on the page', len(t), int(s['seat_rows_on_the_page']), int(a['seat_rows_on_the_page'])),
        ('rank by dollars (all 42)', '1' if a['rank_by_dollars'] == '1' else a['rank_by_dollars'], s['rank_by_dollars'], a['rank_by_dollars']),
        ('chamber line', f"{ch['with_any_gift']} of {ch['members']}", s['chamber_line'], f"{ch['with_any_gift']} of {ch['members']}"),
    ]
    bad = 0
    for name, val, summ, allc in comps:
        ok = str(val) == str(summ) and (allc is None or str(val) == str(allc))
        bad += not ok
        print(f"{'OK  ' if ok else 'DIFF'} {name}: recount {val} | summary.tsv {summ} | all-committees {'(no such column)' if allc is None else allc}")
    n_ranked = len(rows(ALLC))
    print(f'committees ranked in the all-committees table: {n_ranked}')
    print(f'recount: {len(comps) - bad} OK, {bad} DIFF')
    if planted or bad:
        return 1 if bad else 0

    R = []
    def add(i, value, printed, what, source, words):
        R.append(dict(id=i, value=value, printed=printed, what=what, source=source, source_words=words))
    sp = 'SUMMARY'
    add('N_MEMBERS', rc['members'], str(rc['members']), 'members counted', sp + ' SSAS members_counted', s['members_counted'])
    add('N_GIFT', rc['with_gift'], str(rc['with_gift']), 'members with a gift from Anthropic\'s employees', sp + ' SSAS with_a_gift', s['with_a_gift'])
    add('N_10K', rc['with_10000'], str(rc['with_10000']), 'members with $10,000 or more', sp + ' SSAS with_10000_or_more', s['with_10000_or_more'])
    add('SUM', f"{rc['dollars']:.2f}", usd0(rc['dollars']), 'the members\' gifts from Anthropic\'s employees, together', sp + ' SSAS dollars', s['dollars'])
    add('RANK', a['rank_by_dollars'], a['rank_by_dollars'], 'rank by dollars among the ranked full committees', 'ALLC' + ' SSAS rank_by_dollars', a['rank_by_dollars'])
    add('N_COMMITTEES', n_ranked, str(n_ranked), 'full committees ranked (rows of gifts_by_committee.tsv)', 'ALLC', f'{n_ranked} rows')
    add('CH_GIFT', ch['with_any_gift'], ch['with_any_gift'], 'senators with a gift, as listed on the day', 'CHAMBERS' + ' Senate as listed', ch['with_any_gift'])
    add('CH_N', ch['members'], ch['members'], 'senators as listed', 'CHAMBERS' + ' Senate as listed', ch['members'])
    add('SPLIT', split, split, 'by party, as summary.tsv gives it', sp + ' SSAS by_party_with_a_gift_of_members_and_dollars', s['by_party_with_a_gift_of_members_and_dollars'])
    import re as _re
    for x in split.split('; '):
        p, n, of, d = _re.fullmatch(r'(\w): (\d+) of (\d+), (\$[\d,\.]+)', x).groups()
        add(f'SPLIT_{p}', f'{n} of {of}; {d}', f'{n} of {of}', f'party {p}: members with a gift of members; dollars {d}', sp + ' SSAS by_party_with_a_gift_of_members_and_dollars', f'{p}: {n} of {of}, {d}')
        add(f'SPLIT_{p}_USD', d.replace('$', '').replace(',', ''), usd0(d.replace('$', '').replace(',', '')), f'party {p}: dollars', sp + ' SSAS by_party', d)
    add('LARGEST', f"{rc['largest_usd']:.2f}", usd0(rc['largest_usd']), 'largest member: ' + rc['largest_name'], sp + ' SSAS largest_member_usd', s['largest_member_usd'])
    add('PCT_2025', rc['pct_2025'], f"{rc['pct_2025']:.1f}%", 'share of the dollars dated 2025 or later', sp + ' SSAS pct_of_dollars_dated_2025_or_later', s['pct_of_dollars_dated_2025_or_later'])
    add('ANY3', rc['any_n'], str(rc['any_n']), 'members with any of the three (employees, PAC, lobbyists): notes only, not drawn', sp + ' SSAS members_with_any_of_the_three', s['members_with_any_of_the_three'])
    for line, r in enumerate(t, 2):
        sid = f"S{int(r['seat_on_the_page']):02d}"
        add(sid + '_NAME', r['name_as_the_page_prints_it'], r['name_as_the_page_prints_it'], f"seat {r['seat_on_the_page']} name as the page prints it", f'SEATS line {line}', r['name_as_the_page_prints_it'])
        add(sid + '_PS', f"{r['party']}-{r['state']}", f"{r['party']}-{r['state']}", 'party and state (table columns party, state)', f'SEATS line {line}', f"party={r['party']}; state={r['state']}")
        add(sid + '_USD', r['gifts_from_anthropic_employees_usd'], usd0(r['gifts_from_anthropic_employees_usd']), 'gifts from Anthropic\'s employees', f'SEATS line {line} gifts_from_anthropic_employees_usd', r['gifts_from_anthropic_employees_usd'])
        add(sid + '_GIFT', r['with_a_gift'], r['with_a_gift'], 'with a gift', f'SEATS line {line} with_a_gift', r['with_a_gift'])
        add(sid + '_SIDE', r['side'], r['side'], 'side', f'SEATS line {line} side', r['side'])
        if r['title_as_printed']:
            add(sid + '_TITLE', r['title_as_printed'], r['title_as_printed'], 'title as printed', f'SEATS line {line} title_as_printed', r['title_as_printed'])
        add(sid + '_COUNT', r['in_the_count'], r['in_the_count'], 'in the count', f'SEATS line {line} in_the_count', r['in_the_count'] + ('' if not r['what_must_be_said'] else ' / ' + r['what_must_be_said']))
    # Drawn strings. {ID} is filled with that row's printed value by build.py: the fixed words of this figure (sources.tsv WORDING).
    # The headline and the strip say "the most" and "first": typed here, so the rank they rest on is asserted first.
    assert a['rank_by_dollars'] == '1' and max(rows(ALLC), key=lambda r: float(r['dollars']))['code'] == 'SSAS', 'the words "the most" and "first" need rank 1'
    FD = 'WORDING'
    FA = 'WORDING'
    T = [
        ('T_KICKER', 'Senate Armed Services · every member · gifts from Anthropic\'s employees', 'kicker', FA, 'Gifts from Anthropic\'s employees'),
        ('T_HEADLINE', 'The {N_MEMBERS} members of Senate Armed Services together received {SUM} from Anthropic\'s employees, the most of the {N_COMMITTEES} full committees of Congress', 'headline', FD + '; ALLC', 'the members together received; $1,284,003, the largest of all 42 committees'),
        ('T_SUB', 'Every member as the Senate\'s page listed them on Dec. 7, 2026, in the page\'s order, with the gifts each received from people who gave Anthropic as their employer.', 'subtitle', FA, 'as each chamber\'s page listed them on Dec. 7, 2026; from people who gave Anthropic as their employer'),
        ('T_STRIP_SUM', 'its {N_MEMBERS} members together; first of the {N_COMMITTEES} full committees by dollars', 'strip label', 'ALLC', 'rank_by_dollars 1'),
        ('T_STRIP_N', '{N_GIFT} of {N_MEMBERS}', 'strip number', 'SUMMARY', 'with_a_gift; members_counted'),
        ('T_STRIP_N_LAB', 'members with a gift from Anthropic\'s employees', 'strip label', FA, 'Gifts from Anthropic\'s employees'),
        ('T_STRIP_CH', '{CH_GIFT} of {CH_N}', 'strip number', 'CHAMBERS', 'Senate as listed'),
        ('T_STRIP_CH_LAB', 'senators with a gift: the Senate\'s line', 'strip label', FA, 'Senate, as listed on the day: 63 of 100 senators with a gift'),
        ('T_PARTY_HEAD', 'By party, as the study records it', 'label', 'SUMMARY', 'by_party_with_a_gift_of_members_and_dollars'),
        ('T_PARTY_R', 'Republicans: {SPLIT_R} with a gift, {SPLIT_R_USD}', 'party line', 'SUMMARY', 'R: 11 of 14, $1,013,723.00'),
        ('T_PARTY_D', 'Democrats: {SPLIT_D} with a gift, {SPLIT_D_USD}', 'party line', 'SUMMARY', 'D: 7 of 12, $265,280.00'),
        ('T_PARTY_I', 'Independent: {SPLIT_I}, {SPLIT_I_USD} (King, Angus S.; listed on the {S21_SIDE} side)', 'party line', 'SUMMARY' + '; ' + 'SEATS' + ' line 22 (side; what_must_be_said); PARTIES Senate I; WORDING', 'I: 1 of 1, $5,000.00; side minority; fixed words of this figure: "listed on the minority side"'),
        ('T_SIDE_MAJ', 'Majority · {N_MAJ} seats', 'side header', 'SEATS', 'side = majority'),
        ('T_SIDE_MIN', 'Minority · {N_MIN} seats', 'side header', 'SEATS', 'side = minority'),
        ('T_ZERO', 'no gift on file', 'tile label', 'SEATS', 'with_a_gift = no'),
        ('T_LEG_GIFT', 'Shaded tile: a gift from Anthropic\'s employees ({N_GIFT})', 'legend', 'SUMMARY', 'with_a_gift'),
        ('T_LEG_ZERO', 'Dashed tile: none on file, $0 ({N_ZERO})', 'legend', 'SEATS', 'with_a_gift = no'),
        ('T_LEG_BAR', 'Bars: one scale for every tile; the longest is {LARGEST}. Figures rounded to the dollar.', 'legend', 'SUMMARY', 'largest_member_usd'),
        ('T_ALLIN', 'All {N_SEATS} seats the page printed are in the count.', 'note', 'SEATS', 'in_the_count = yes on every row'),
        ('T_FOOT1', 'A record of gifts shows who received them, not why.', 'required', FA, 'A record of gifts shows who received them, not why.'),
        ('T_FOOT2', 'A roster shows who sits on a committee.', 'required', FA, 'A roster shows who sits on a committee.'),
        ('T_FOOT3', 'Each member\'s figure is the study\'s count for that member, every year it holds ({PCT_2025} of these dollars dated 2025 or later). The company\'s PAC and lobbyists are not in these figures. A member who sits on several committees is counted on each.', 'foot', FA, 'counted to each member by the study, every year it holds; NOT the company\'s PAC, not lobbyists; A member who sits on several committees is counted on each.'),
        ('T_SOURCE', 'Counted by script from the filings and the chambers\' committee pages. Sources: Federal Election Commission filings as counted in the public gifts study (github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts); senate.gov\'s committee membership page. Built Dec. 8, 2026.', 'source', FA, 'Counted by script from the filings and the chambers\' committee pages.'),
    ]
    add('N_MAJ', sum(r['side'] == 'majority' for r in t), str(sum(r['side'] == 'majority' for r in t)), 'majority seats', 'SEATS', 'side')
    add('N_MIN', sum(r['side'] == 'minority' for r in t), str(sum(r['side'] == 'minority' for r in t)), 'minority seats', 'SEATS', 'side')
    add('N_ZERO', rc['members'] - rc['with_gift'], str(rc['members'] - rc['with_gift']), 'members with no gift', 'SEATS', 'with_a_gift = no')
    add('N_SEATS', len(t), str(len(t)), 'seat rows on the page', 'SEATS', 'rows')
    for i, v, what, src, words in T:
        R.append(dict(id=i, value=v, printed='template', what=what, source=src, source_words=words))
    with open(OUTDIR / 'record.tsv', 'x', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['id', 'value', 'printed', 'what', 'source', 'source_words'], delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(R)
    print(f'record.tsv: {len(R)} rows')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
