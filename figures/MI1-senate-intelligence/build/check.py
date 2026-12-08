#!/usr/bin/env python3
"""A second route from the input tables to the picture's strings, by script.

Reads the tables in record/ directly (not record.tsv) and the strings drawn on the picture (elements.tsv). It recounts the
committee from its seat table and compares the counts, the dollars, the largest figure, the three largest and the Senate's line
with summary.tsv, gifts_by_committee.tsv and chambers.tsv; then compares with the seat table, as drawn, each seat's number, party
and state, its name and title, and its amount, and the strip's count and total, the headline's count, the party split, the three
largest, the members with $0 and the block heads; the strip's 63 of 100 it compares with chambers.tsv.
Options:
  --study <member_table.tsv>  the gifts study's member table (sources.tsv, S1): every seat's dollars and the part dated 2025 or
                              later against its row there (by bioguide id), and the party split by the study's party. Inside
                              the repository the file ../../expected/analysis_w1/member_table.tsv is read without this option.
  --page <saved page>         a saved copy of the Senate's committee page (sources.tsv, S2): every seat's name and state, in order.
  --table <copy>              a copy of the seat table to check instead of record/'s.
  --self-test                 runs the comparisons on the files here, then once more for each planted fault of FAULTS below (made
                              in memory; nothing is written), and reports whether the comparison named for the fault failed.
Prints one line per comparison; the last line is `check: PASS (<n> of <n> ok)` or `check: FAIL (<k> of <n>; <m> failed)`.
With --self-test the last line is `self-test: PASS (<n> of <n> planted faults caught)` or `self-test: FAIL (...)`; a planted
fault that makes the script stop with an error is reported as such and is not counted as caught. Exit 0 only on PASS.
Writes nothing. Run from the figure's folder: python3 -I -B build/check.py [options]
"""
import copy, csv, hashlib, html, re, sys
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REC = HERE / 'record'
SEAT_FILE = REC / 'SLIN_senate-intelligence.tsv'
STUDY_SHA = '8f65af63265d94959fffcbda854ae400dac70204af110811c6ab83b3aee53db6'
STUDY_IN_REPO = HERE.parent.parent / 'expected' / 'analysis_w1' / 'member_table.tsv'


def arg(name):
    return Path(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else None


def tsv(p):
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def usd0(v):
    return '$' + f"{int(D(str(v)).quantize(D('1'), rounding=ROUND_HALF_UP)):,}"


def pct1(a, b):
    return str((D(a) * 100 / D(b)).quantize(D('0.1'), rounding=ROUND_HALF_UP))


def given_first(n):
    sur, _, given = n.partition(', ')
    return f'{given} {sur}'.strip()


def load(table):
    return dict(seats=tsv(table),
                summ=[r for r in tsv(REC / 'summary.tsv') if r['code'] == 'SLIN'][0],
                allc=[r for r in tsv(REC / 'gifts_by_committee.tsv') if r['code'] == 'SLIN'][0],
                ch=[r for r in tsv(REC / 'chambers.tsv') if r['chamber'] == 'Senate' and r['basis'].startswith('as listed')][0],
                el={r['element_id']: r['text'] for r in tsv(HERE / 'elements.tsv')})


def compare(d, study=None, page_text=None):
    """-> list of (comparison, ok, detail)."""
    out = []
    ok = lambda name, cond, detail='': out.append((name, bool(cond), str(detail)))
    seats, summ, allc, ch, el = d['seats'], d['summ'], d['allc'], d['ch'], d['el']
    g = lambda r: D(r['gifts_from_anthropic_employees_usd'])
    cnt = [r for r in seats if r['in_the_count'] == 'yes']
    apart = [r for r in seats if r['in_the_count'] != 'yes']
    n, w = len(cnt), sum(1 for r in cnt if g(r) > 0)
    tot = sum(g(r) for r in cnt)
    big = sorted(cnt, key=g, reverse=True)
    # the input tables against each other
    ok('members counted vs summary.tsv and gifts_by_committee.tsv', n == int(summ['members_counted']) == int(allc['members_counted']), f"{n} | {summ['members_counted']} | {allc['members_counted']}")
    ok('members with a gift vs summary.tsv and gifts_by_committee.tsv', w == int(summ['with_a_gift']) == int(allc['with_any_gift']), f"{w} | {summ['with_a_gift']} | {allc['with_any_gift']}")
    ok('dollars vs summary.tsv and gifts_by_committee.tsv', f'{tot:.2f}' == summ['dollars'] == allc['dollars'], f"{tot:.2f} | {summ['dollars']} | {allc['dollars']}")
    ok('seat rows vs summary.tsv', len(seats) == int(summ['seat_rows_on_the_page']), f"{len(seats)} | {summ['seat_rows_on_the_page']}")
    ok('largest member vs summary.tsv', big[0]['name_in_the_study'] == summ['largest_member'] and f'{g(big[0]):.2f}' == summ['largest_member_usd'], f"{big[0]['name_in_the_study']} {g(big[0]):.2f}")
    ok('three largest share vs summary.tsv', pct1(sum(g(r) for r in big[:3]), tot) == summ['three_largest_pct_of_dollars'], pct1(sum(g(r) for r in big[:3]), tot))
    ok("the Senate's line vs chambers.tsv and summary.tsv", f"{ch['with_any_gift']} of {ch['members']}" == summ['chamber_line'], f"{ch['with_any_gift']} of {ch['members']} | {summ['chamber_line']}")
    parties = sorted({r['party'] for r in cnt})
    split = {p: [r for r in cnt if r['party'] == p] for p in parties}
    rec_split = '; '.join(f"{p}: {sum(1 for r in m if g(r) > 0)} of {len(m)}, ${sum(g(r) for r in m):,.2f}" for p, m in split.items())
    ok("party split (the seat table's party column) vs summary.tsv", rec_split == summ['by_party_with_a_gift_of_members_and_dollars'], rec_split)
    if study is not None:
        sp = lambda r: study[r['bioguide']]['party']
        ss = '; '.join(f"{p}: {sum(1 for r in cnt if sp(r) == p and g(r) > 0)} of {sum(1 for r in cnt if sp(r) == p)}, ${sum(g(r) for r in cnt if sp(r) == p):,.2f}"
                       for p in sorted({sp(r) for r in cnt}))
        ok("party split (the study's party) vs summary.tsv", ss == summ['by_party_with_a_gift_of_members_and_dollars'], ss)
        bad = [r['name_as_the_page_prints_it'] for r in seats if r['bioguide'] not in study
               or D(study[r['bioguide']]['anthropic_employee_all']) != g(r)
               or D(study[r['bioguide']]['anthropic_employee_since_2025']) != D(r['of_it_dated_2025_or_later_usd'])]
        ok("every seat's dollars and the part dated 2025 or later vs the study's member table", not bad, ', '.join(bad))
    if page_text is not None:
        pos, bad = -1, []
        for r in seats:
            k = page_text.find(f"{r['name_as_the_page_prints_it']} ({r['state']})", pos + 1)
            if k < 0:
                bad.append(r['name_as_the_page_prints_it'])
            else:
                pos = k
        ok("every seat's name and state on the saved page, in the seat order", not bad, ', '.join(bad))
    # the drawn strings against the seat table
    bad_seat, bad_usd = [], []
    for r in seats:
        sid = f"S{int(r['seat_on_the_page']):02d}"
        if el.get(sid + '.seat') != f"{int(r['seat_on_the_page'])} · {r['party']}-{r['state']}":
            bad_seat.append(f"{sid}: drawn {el.get(sid + '.seat')!r}, table {r['party']}-{r['state']}")
        if el.get(sid + '.usd') != usd0(g(r)):
            bad_usd.append(f"{sid}: drawn {el.get(sid + '.usd')!r}, table {usd0(g(r))}")
    ok('every seat: number, party and state as drawn vs the seat table', not bad_seat, '; '.join(bad_seat))
    ok('every seat: amount as drawn vs the seat table (rounded half-up to the dollar)', not bad_usd, '; '.join(bad_usd))
    bad_nt = []
    for r in seats:
        sid = f"S{int(r['seat_on_the_page']):02d}"
        drawn = f"{el.get(sid + '.given')} {el.get(sid + '.sur')}"
        if drawn != given_first(r['name_as_the_page_prints_it']):
            bad_nt.append(f"{sid}: drawn name {drawn!r}, table {r['name_as_the_page_prints_it']!r}")
        want_t = r['title_as_printed'].upper() if r['title_as_printed'] else None
        if el.get(sid + '.title') != want_t:
            bad_nt.append(f"{sid}: drawn title {el.get(sid + '.title')!r}, table {r['title_as_printed']!r}")
    ok('every seat: name and title as drawn vs the seat table', not bad_nt, '; '.join(bad_nt))
    for k, v in (('strip.a.v', f'{w} of {n}'), ('strip.b.v', f"{ch['with_any_gift']} of {ch['members']}"), ('strip.c.v', usd0(tot)),
                 ('strip.c.d', f'its {n} members together received')):
        ok(f'drawn {k} vs the recount', el.get(k) == v, f'drawn {el.get(k)!r}, recount {v!r}')
    ok('drawn headline vs the recount', el.get('headline', '').startswith(f'{w} of the {n} members of '), el.get('headline'))
    drawn_split = '   ·   '.join(f"{p}: {sum(1 for r in m if g(r) > 0)} of {len(m)}, {usd0(sum(g(r) for r in m))}" for p, m in split.items())
    ok('drawn party split vs the recount', el.get('party.v') == drawn_split, f'drawn {el.get("party.v")!r}, recount {drawn_split!r}')
    t3 = f"Its three largest figures, {', '.join(given_first(r['name_as_the_page_prints_it']) for r in big[:3])}, hold {pct1(sum(g(r) for r in big[:3]), tot)}% of its members' dollars."
    ok('drawn three largest (names and share) vs the recount', el.get('top3') == t3, f'drawn {el.get("top3")!r}, recount {t3!r}')
    nz = 'No gift: ' + ', '.join(given_first(r['name_as_the_page_prints_it']) for r in cnt if g(r) == 0) + '.'
    ok('drawn members with $0 vs the recount', el.get('none') == nz, f'drawn {el.get("none")!r}, recount {nz!r}')
    maj = [r for r in cnt if r['side'] == 'majority']
    mnr = [r for r in cnt if r['side'] == 'minority']
    heads = {'side_maj': f'MAJORITY · {len(maj)} REPUBLICANS' if all(r['party'] == 'R' for r in maj) else 'majority not all R',
             'side_min': f'MINORITY · {len(mnr)} MEMBERS', 'side_apart': f'EX OFFICIO · COUNTED APART, NOT IN THE {n}'}
    ok('drawn block heads vs the recount', all(el.get(k) == v for k, v in heads.items()) and len(apart) == 4,
       '; '.join(f'{k}: drawn {el.get(k)!r}, recount {v!r}' for k, v in heads.items()) + f'; seats counted apart {len(apart)}')
    return out


def set_cell(d, name, col, value):
    [r for r in d['seats'] if r['name_as_the_page_prints_it'] == name][0][col] = value


# Planted faults: (what is changed, the comparison that must fail, the change). Each changes a number, a party, a name or a title
# the picture prints, or the table cell behind one.
FAULTS = [
    ("a seat's dollars in the seat table raised by $1 (Ossoff, Jon: 218639.00 -> 218640.00)", 'every seat: amount as drawn vs the seat table (rounded half-up to the dollar)',
     lambda d: set_cell(d, 'Ossoff, Jon', 'gifts_from_anthropic_employees_usd', '218640.00')),
    ("a drawn amount changed in elements.tsv (Cotton, Tom: $106,000 -> $106,001)", 'every seat: amount as drawn vs the seat table (rounded half-up to the dollar)',
     lambda d: d['el'].__setitem__('S01.usd', '$106,001')),
    ("a seat's party changed in the seat table (King, Angus S.: I -> D)", 'every seat: number, party and state as drawn vs the seat table',
     lambda d: set_cell(d, 'King, Angus S.', 'party', 'D')),
    ("a seat moved out of the count in the seat table (Cotton, Tom: in_the_count yes -> no; the strip prints 14 of 17)", 'drawn strip.a.v vs the recount',
     lambda d: set_cell(d, 'Cotton, Tom', 'in_the_count', 'no')),
    ("the Senate's line changed in summary.tsv, the table the strip's 63 of 100 is drawn from (63 of 100 -> 64 of 100)", "the Senate's line vs chambers.tsv and summary.tsv",
     lambda d: d['summ'].__setitem__('chamber_line', '64 of 100')),
    ("the drawn total changed in elements.tsv ($937,899 -> $937,900)", 'drawn strip.c.v vs the recount',
     lambda d: d['el'].__setitem__('strip.c.v', '$937,900')),
    ("the drawn party split changed in elements.tsv (D: 6 of 7 -> D: 5 of 7)", 'drawn party split vs the recount',
     lambda d: d['el'].__setitem__('party.v', d['el']['party.v'].replace('D: 6 of 7', 'D: 5 of 7'))),
    ("the drawn share of the three largest changed in elements.tsv (54.7% -> 54.8%)", 'drawn three largest (names and share) vs the recount',
     lambda d: d['el'].__setitem__('top3', d['el']['top3'].replace('54.7%', '54.8%'))),
    ("a member with $0 given $1 in the seat table (Collins, Susan M.: 0.00 -> 1.00; the picture prints her among those with no gift)", 'drawn members with $0 vs the recount',
     lambda d: set_cell(d, 'Collins, Susan M.', 'gifts_from_anthropic_employees_usd', '1.00')),
    ("the drawn headline count changed in elements.tsv (14 of the 17 -> 15 of the 17)", 'drawn headline vs the recount',
     lambda d: d['el'].__setitem__('headline', d['el']['headline'].replace('14 of the 17', '15 of the 17', 1))),
    ("a drawn name changed in elements.tsv (Cotton, Tom: Cotton -> Coton)", 'every seat: name and title as drawn vs the seat table',
     lambda d: d['el'].__setitem__('S01.sur', 'Coton')),
    ("a drawn title changed in elements.tsv (Warner, Mark R.: VICE CHAIRMAN -> CHAIRMAN)", 'every seat: name and title as drawn vs the seat table',
     lambda d: d['el'].__setitem__('S12.title', 'CHAIRMAN')),
]


def self_test(base):
    real = compare(base)
    bad = [c for c in real if not c[1]]
    print(f"on the files here: {len(real) - len(bad)} of {len(real)} comparisons ok")
    caught = 0
    for k, (what, must_fail, change) in enumerate(FAULTS, 1):
        d = copy.deepcopy(base)
        try:
            change(d)
            res = {name: good for name, good, _ in compare(d)}
        except Exception as ex:
            print(f"fault {k}: the script stopped with an error ({type(ex).__name__}); not counted as caught: {what}")
            continue
        if must_fail not in res:
            print(f"fault {k}: no comparison named {must_fail!r}; not counted as caught: {what}")
        elif res[must_fail]:
            print(f"fault {k}: NOT CAUGHT ({must_fail} still passes): {what}")
        else:
            caught += 1
            print(f"fault {k}: caught by '{must_fail}': {what}")
    good = not bad and caught == len(FAULTS)
    print(f"self-test: {'PASS' if good else 'FAIL'} ({caught} of {len(FAULTS)} planted faults caught"
          + (f'; {len(bad)} comparisons fail on the files here)' if bad else ')'))
    return 0 if good else 1


def main():
    base = load(arg('--table') or SEAT_FILE)
    if '--self-test' in sys.argv:
        return self_test(base)
    study = None
    sp = arg('--study') or (STUDY_IN_REPO if STUDY_IN_REPO.is_file() else None)
    results = []
    if sp:
        sha = hashlib.sha256(Path(sp).read_bytes()).hexdigest()
        results.append(("the study's member table is the copy sources.tsv names (sha256)", sha == STUDY_SHA, sha))
        study = {r['bioguide']: r for r in tsv(sp)}
    else:
        print("SKIP the seats' dollars and the study's party: the study's member table is not at hand (--study)")
    page = arg('--page')
    page_text = None
    if page:
        page_text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', Path(page).read_text(encoding='utf-8', errors='replace'))))
    results += compare(base, study, page_text)
    for name, good, detail in results:
        print(f"{'OK  ' if good else 'FAIL'} {name}" + (f'  [{detail}]' if detail and not good else ''))
    k = sum(1 for x in results if not x[1])
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(results) - k} of {len(results)}" + (' ok)' if not k else f'; {k} failed)'))
    return 0 if not k else 1


if __name__ == '__main__':
    sys.exit(main())
