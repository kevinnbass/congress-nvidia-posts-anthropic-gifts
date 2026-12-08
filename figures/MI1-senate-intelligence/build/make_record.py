"""Writes record.tsv: every number, name and string the Senate Intelligence grid draws, and the counts the sentences of claims.tsv cite.

Reads only the tables in record/ (the seat table and summary.tsv). Counts and dollars are computed here from the seat table or taken
from summary.tsv; the Senate's line (63 of 100) and the block heads' counts (9 Republicans, 8 members) are typed in this script and
asserted against those tables, so a table that no longer gives them stops the script.
Writes record.tsv into the folder given with --out (which must exist); it refuses a record.tsv already there. Removes nothing.
Run from the figure's folder: python3 -I -B build/make_record.py --out <folder>
Source ids in the column `source` are those of sources.tsv: SEATS, SUMMARY, WORDING.
"""
import csv, pathlib, sys
from decimal import Decimal as D, ROUND_HALF_UP

HERE = pathlib.Path(__file__).resolve().parent
TABLES = HERE.parent / 'record'
if '--out' not in sys.argv:
    sys.exit('give --out <folder>: the folder to write into (it must exist; files already in it are not overwritten)')
OUTDIR = pathlib.Path(sys.argv[sys.argv.index('--out') + 1])
TABLE = TABLES / 'SLIN_senate-intelligence.tsv'
SUMMARY = TABLES / 'summary.tsv'
CHAMBER_LINE = (63, 100)          # checked against summary.tsv chamber_line below, never printed from here alone


def rows(p):
    with open(p, encoding='utf-8', newline='') as fh:
        out = list(csv.DictReader(fh, delimiter='\t'))
    for i, r in enumerate(out, 2):
        r['_line'] = i
    return out


def usd(v):
    v = D(v).quantize(D('1'), ROUND_HALF_UP)
    return f'${v:,}'


def hu(x, nd=1):
    return D(x).quantize(D(1).scaleb(-nd), ROUND_HALF_UP)


def page_name(n):
    """'Cotton, Tom' -> 'Tom Cotton' (the page's own words, reordered)."""
    sur, _, given = n.partition(', ')
    return f'{given} {sur}'.strip()


def main():
    seats = rows(TABLE)
    summ = {r['code']: r for r in rows(SUMMARY)}['SLIN']
    assert summ['chamber_line'] == f'{CHAMBER_LINE[0]} of {CHAMBER_LINE[1]}', summ['chamber_line']
    rec = []

    def add(i, kind, value, printed, what, source, words):
        rec.append(dict(id=i, kind=kind, value=str(value), printed=printed, what=what, source=source, source_words=words))

    src = 'SEATS line '
    for r in seats:
        sid = f"S{int(r['seat_on_the_page']):02d}"
        e = D(r['gifts_from_anthropic_employees_usd'])
        add(sid + '.name', 'name', r['name_as_the_page_prints_it'], page_name(r['name_as_the_page_prints_it']), 'name as the page prints it, given name first',
            src + str(r['_line']), 'name_as_the_page_prints_it=' + r['name_as_the_page_prints_it'])
        add(sid + '.party', 'party', r['party'], f"{r['party']}-{r['state']}", 'party and state as the table gives them', src + str(r['_line']), f"party={r['party']}; state={r['state']}")
        add(sid + '.title', 'title', r['title_as_printed'], r['title_as_printed'], 'title as printed (blank if none)', src + str(r['_line']), 'title_as_printed=' + r['title_as_printed'])
        add(sid + '.usd', 'amount', f'{e:.2f}', usd(e), 'gifts from Anthropic\'s employees (study count, whenever given)', src + str(r['_line']), 'gifts_from_anthropic_employees_usd=' + r['gifts_from_anthropic_employees_usd'])
        add(sid + '.count', 'flag', r['in_the_count'], r['in_the_count'], 'in the count', src + str(r['_line']), 'in_the_count=' + r['in_the_count'])
        if r['what_must_be_said']:
            add(sid + '.must', 'text', r['what_must_be_said'], r['what_must_be_said'], 'what_must_be_said', src + str(r['_line']), r['what_must_be_said'])

    cnt = [r for r in seats if r['in_the_count'] == 'yes']
    apart = [r for r in seats if r['in_the_count'] != 'yes']
    E = lambda r: D(r['gifts_from_anthropic_employees_usd'])
    n, w = len(cnt), sum(1 for r in cnt if E(r) > 0)
    tot = sum(E(r) for r in cnt)
    top3 = sorted(cnt, key=lambda r: -E(r))[:3]
    none = [r for r in cnt if E(r) == 0]
    S = 'SUMMARY (row SLIN)'
    add('N_COUNT', 'count', n, str(n), 'members in the count', 'recount of SEATS', 'in_the_count=yes rows')
    add('N_GIFT', 'count', w, str(w), 'members in the count with a gift', 'recount of SEATS', 'in_the_count=yes and gifts > 0')
    add('N_NONE', 'count', len(none), str(len(none)), 'members in the count with $0', 'recount of SEATS', 'gifts = 0')
    add('NONE_NAMES', 'names', '; '.join(r['name_as_the_page_prints_it'] for r in none), ', '.join(page_name(r['name_as_the_page_prints_it']) for r in none), 'members in the count with no gift', 'recount of SEATS', 'gifts = 0')
    add('USD_TOTAL', 'amount', f'{tot:.2f}', usd(tot), 'its counted members together', 'recount of SEATS', 'sum of gifts, in_the_count=yes')
    add('N_APART', 'count', len(apart), str(len(apart)), 'ex officio seats counted apart', 'recount of SEATS', 'in_the_count=no')
    add('USD_APART', 'amount', f'{sum(E(r) for r in apart):.2f}', usd(sum(E(r) for r in apart)), 'ex officio seats together', 'recount of SEATS', 'sum, in_the_count=no')
    add('CH_GIFT', 'count', CHAMBER_LINE[0], str(CHAMBER_LINE[0]), 'senators with a gift (the Senate line)', S, 'chamber_line=' + summ['chamber_line'])
    add('CH_N', 'count', CHAMBER_LINE[1], str(CHAMBER_LINE[1]), 'senators as listed', S, 'chamber_line=' + summ['chamber_line'])
    add('PCT_GIFT', 'pct', hu(D(w) * 100 / n), f'{hu(D(w) * 100 / n)}%', 'share of members with a gift', 'recount', f'{w}/{n}')
    add('PCT_CH', 'pct', hu(D(CHAMBER_LINE[0]) * 100 / CHAMBER_LINE[1]), f'{hu(D(CHAMBER_LINE[0]) * 100 / CHAMBER_LINE[1])}%', 'the Senate share', S, 'chamber_pct=' + summ['chamber_pct'])
    t3 = sum(E(r) for r in top3)
    add('TOP3_PCT', 'pct', hu(t3 * 100 / tot), f'{hu(t3 * 100 / tot)}%', 'share of its dollars held by its three largest', 'recount', f'{t3}/{tot}')
    add('TOP3_NAMES', 'names', '; '.join(r['name_as_the_page_prints_it'] for r in top3), ', '.join(page_name(r['name_as_the_page_prints_it']) for r in top3), 'its three largest, largest first', 'recount', '')
    add('TOP1_PCT', 'pct', hu(E(top3[0]) * 100 / tot), f'{hu(E(top3[0]) * 100 / tot)}%', 'largest member share of its dollars', 'recount', '')
    # the party split as summary.tsv gives it (the study's party, as in the seat table's column `party`: Angus S. King is I in both, D only in `party_as_printed`)
    add('PARTY_SPLIT', 'text', summ['by_party_with_a_gift_of_members_and_dollars'], summ['by_party_with_a_gift_of_members_and_dollars'].replace('.00', ''),
        'split by party, the study\'s party', S, 'by_party_with_a_gift_of_members_and_dollars=' + summ['by_party_with_a_gift_of_members_and_dollars'])
    # the fixed words of this figure (sources.tsv WORDING)
    rule = 'WORDING'
    T = [
        ('T_KICKER', 'SENATE INTELLIGENCE · EVERY MEMBER BY NAME', 'kicker'),
        ('T_HEADLINE', '{N_GIFT} of the {N_COUNT} members of the Senate Intelligence Committee received gifts from Anthropic\'s employees', 'headline'),
        ('T_SUB', 'Each tile is one seat on the committee\'s page, in the page\'s order, with the gifts the study counts for that member from people who gave Anthropic as their employer, whenever given. One scale for every bar.', 'subtitle'),
        ('T_SIDE_MAJ', 'Majority · 9 Republicans', 'block head'),
        ('T_SIDE_MIN', 'Minority · 8 members', 'block head'),
        ('T_SIDE_APART', 'Ex officio · counted apart, not in the {N_COUNT}', 'block head'),
        ('T_TRI_A_D', 'members with a gift', 'strip'),
        ('T_TRI_B_D', 'senators with a gift: the Senate\'s own line', 'strip'),
        ('T_TRI_C_D', 'its {N_COUNT} members together received', 'strip'),
        ('T_PARTY_HEAD', 'By party (the study\'s party):', 'strip'),
        ('T_KING_NOTE', 'The study counts Angus S. King as an independent; the committee\'s page lists him in the minority.', 'note'),
        ('T_TOP3', 'Its three largest figures, {TOP3_NAMES}, hold {TOP3_PCT} of its members\' dollars.', 'note'),
        ('T_NONE', 'No gift: {NONE_NAMES}.', 'note'),
        ('T_KEY', 'Filled tile: gifts from Anthropic\'s employees on record. Dashed tile: $0 from them. Bar: the member\'s dollars on one scale.', 'legend'),
        ('FOOT_1', 'A record of gifts shows who received them, not why.', 'foot'),
        ('FOOT_2', 'A roster shows who sits on a committee.', 'foot'),
        ('FOOT_3', 'Members as the Senate\'s page listed them on Dec. 7, 2026.', 'foot'),
        ('FOOT_4', 'A member\'s figure is the study\'s count for that member, whenever given. The company\'s PAC and lobbyists are not in these gifts.', 'foot'),
        ('FOOT_SRC', 'Counted by script from the filings and the chambers\' committee pages. Sources: Federal Election Commission filings as counted in the public gifts study (github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts); senate.gov\'s committee page. Built Dec. 8, 2026.', 'source line'),
    ]
    for i, t, what in T:
        add(i, 'template', t, '', what, rule, 'fixed words of this figure (typed in build/make_record.py)')
    # counts used in the block heads, checked here
    maj = [r for r in cnt if r['side'] == 'majority']
    mnr = [r for r in cnt if r['side'] == 'minority']
    assert len(maj) == 9 and all(r['party'] == 'R' for r in maj), 'block head T_SIDE_MAJ'
    assert len(mnr) == 8, 'block head T_SIDE_MIN'
    with open(OUTDIR / 'record.tsv', 'x', encoding='utf-8', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=['id', 'kind', 'value', 'printed', 'what', 'source', 'source_words'], delimiter='\t', lineterminator='\n')
        wr.writeheader()
        wr.writerows(rec)
    print(f'record.tsv: {len(rec)} rows; counted {n}, with a gift {w}, dollars {tot}, top3 {t3} ({hu(t3 * 100 / tot)}%), apart {len(apart)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
