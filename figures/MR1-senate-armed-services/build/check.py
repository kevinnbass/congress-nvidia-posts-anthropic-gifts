#!/usr/bin/env python3
"""A second route from the input tables to the picture's strings, by script.

Reads the tables in record/ directly (not record.tsv) and the strings drawn on the picture (elements.tsv). It recounts the
committee from its seat table and compares the counts, the dollars, the largest figure, the three largest, the rank by dollars
and the Senate's line with summary.tsv, gifts_by_committee.tsv and chambers.tsv; then compares with the seat table, as drawn,
each seat's number, party and state, its name and title, and its amount, and the strip, the headline, the party lines (with the
name and side in the Independent line's brackets), the legend's counts and longest bar, the seats in the count, the share dated
2025 or later and the block heads.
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
SEAT_FILE = REC / 'SSAS_senate-armed-services.tsv'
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


def load(table):
    return dict(seats=tsv(table),
                summ=[r for r in tsv(REC / 'summary.tsv') if r['code'] == 'SSAS'][0],
                allc=tsv(REC / 'gifts_by_committee.tsv'),
                ch=[r for r in tsv(REC / 'chambers.tsv') if r['chamber'] == 'Senate' and r['basis'].startswith('as listed')][0],
                el={r['element_id']: r['text'] for r in tsv(HERE / 'elements.tsv')})


def compare(d, study=None, page_text=None):
    """-> list of (comparison, ok, detail)."""
    out = []
    ok = lambda name, cond, detail='': out.append((name, bool(cond), str(detail)))
    seats, summ, allc, ch, el = d['seats'], d['summ'], d['allc'], d['ch'], d['el']
    g = lambda r: D(r['gifts_from_anthropic_employees_usd'])
    cnt = [r for r in seats if r['in_the_count'] == 'yes']
    n, w = len(cnt), sum(1 for r in cnt if g(r) > 0)
    tot = sum(g(r) for r in cnt)
    big = sorted(cnt, key=g, reverse=True)
    me = [r for r in allc if r['code'] == 'SSAS'][0]
    # the input tables against each other
    ok('members counted vs summary.tsv and gifts_by_committee.tsv', n == int(summ['members_counted']) == int(me['members_counted']), f"{n} | {summ['members_counted']} | {me['members_counted']}")
    ok('members with a gift vs summary.tsv and gifts_by_committee.tsv', w == int(summ['with_a_gift']) == int(me['with_any_gift']), f"{w} | {summ['with_a_gift']} | {me['with_any_gift']}")
    ok('dollars vs summary.tsv and gifts_by_committee.tsv', f'{tot:.2f}' == summ['dollars'] == me['dollars'], f"{tot:.2f} | {summ['dollars']} | {me['dollars']}")
    ok('seat rows vs summary.tsv', len(seats) == int(summ['seat_rows_on_the_page']), f"{len(seats)} | {summ['seat_rows_on_the_page']}")
    ok('largest member vs summary.tsv', big[0]['name_in_the_study'] == summ['largest_member'] and f'{g(big[0]):.2f}' == summ['largest_member_usd'], f"{big[0]['name_in_the_study']} {g(big[0]):.2f}")
    ok('three largest share vs summary.tsv', pct1(sum(g(r) for r in big[:3]), tot) == summ['three_largest_pct_of_dollars'], pct1(sum(g(r) for r in big[:3]), tot))
    ok("the Senate's line vs chambers.tsv and summary.tsv", f"{ch['with_any_gift']} of {ch['members']}" == summ['chamber_line'], f"{ch['with_any_gift']} of {ch['members']} | {summ['chamber_line']}")
    top = max(allc, key=lambda r: D(r['dollars']))
    slin = [r for r in allc if r['code'] == 'SLIN'][0]
    with_apart = re.findall(r'\$([\d,]+\.\d\d)', slin['note'])
    slin_all = D(with_apart[-1].replace(',', '')) if with_apart else None
    ok('rank by dollars: first of the full committees in gifts_by_committee.tsv, also against Senate Intelligence with its ex officio members',
       top['code'] == 'SSAS' and me['rank_by_dollars'] == '1' and D(me['dollars']) == tot and slin_all is not None and slin_all < tot,
       f"largest {top['code']} {top['dollars']}; rank {me['rank_by_dollars']}; Senate Intelligence with its ex officio members {slin_all}")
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
        if el.get(sid + '.o') != f"{int(r['seat_on_the_page'])} · {r['party']}-{r['state']}":
            bad_seat.append(f"{sid}: drawn {el.get(sid + '.o')!r}, table {r['party']}-{r['state']}")
        if el.get(sid + '.usd') != usd0(g(r)):
            bad_usd.append(f"{sid}: drawn {el.get(sid + '.usd')!r}, table {usd0(g(r))}")
    ok('every seat: number, party and state as drawn vs the seat table', not bad_seat, '; '.join(bad_seat))
    ok('every seat: amount as drawn vs the seat table (rounded half-up to the dollar)', not bad_usd, '; '.join(bad_usd))
    bad_nt = []
    for r in seats:
        sid = f"S{int(r['seat_on_the_page']):02d}"
        if el.get(sid + '.nm') != r['name_as_the_page_prints_it']:
            bad_nt.append(f"{sid}: drawn name {el.get(sid + '.nm')!r}, table {r['name_as_the_page_prints_it']!r}")
        if el.get(sid + '.tt') != (r['title_as_printed'] or None):
            bad_nt.append(f"{sid}: drawn title {el.get(sid + '.tt')!r}, table {r['title_as_printed']!r}")
    ok('every seat: name and title as drawn vs the seat table', not bad_nt, '; '.join(bad_nt))
    first = 'first' if top['code'] == 'SSAS' else 'not first'
    for k, v in (('strip.sum', usd0(tot)), ('strip.n', f'{w} of {n}'), ('strip.ch', f"{ch['with_any_gift']} of {ch['members']}"),
                 ('strip.sum.d', f'its {n} members together; {first} of the {len(allc)} full committees by dollars')):
        ok(f'drawn {k} vs the recount', el.get(k) == v, f'drawn {el.get(k)!r}, recount {v!r}')
    head = f"The {n} members of Senate Armed Services together received {usd0(tot)} from Anthropic's employees, the most of the {len(allc)} full committees of Congress"
    ok('drawn headline vs the recount', el.get('headline') == head and top['code'] == 'SSAS', f'drawn {el.get("headline")!r}, recount {head!r}')
    names = {'R': 'Republicans', 'D': 'Democrats', 'I': 'Independent'}
    bad = []
    for p, m in split.items():
        k, v = 'party.' + p, f"{sum(1 for r in m if g(r) > 0)} of {len(m)}"
        want = f"{names[p]}: {v} with a gift, {usd0(sum(g(r) for r in m))}" if p != 'I' else f"{names[p]}: {v}, {usd0(sum(g(r) for r in m))} ("
        if not (el.get(k, '') == want if p != 'I' else el.get(k, '').startswith(want)):
            bad.append(f'{k}: drawn {el.get(k)!r}, recount {want!r}')
    ok('drawn party lines vs the recount', not bad and set(k for k in el if k.startswith('party.') and k != 'party.h') == {'party.' + p for p in split}, '; '.join(bad))
    ind = split.get('I', [])
    br = '(' + '; '.join(f"{r['name_as_the_page_prints_it']}; listed on the {r['side']} side" for r in ind) + ')'
    ok("drawn Independent line's brackets (name and side) vs the seat table", len(ind) == 1 and el.get('party.I', '').endswith(' ' + br),
       f"drawn {el.get('party.I')!r}, table {br!r}")
    nz = sum(1 for r in cnt if g(r) == 0)
    ok('drawn legend counts (tiles with a gift, tiles with $0) vs the recount', el.get('key.gift', '').endswith(f'({w})') and el.get('key.zero', '').endswith(f'({nz})'),
       f"drawn {el.get('key.gift')!r} {el.get('key.zero')!r}, recount {w} and {nz}")
    ok('drawn longest bar vs the recount', f'the longest is {usd0(g(big[0]))}.' in el.get('key.bar', ''), f"drawn {el.get('key.bar')!r}, recount {usd0(g(big[0]))}")
    ok('drawn seats in the count vs the recount', el.get('allin') == f'All {len(seats)} seats the page printed are in the count.' and len(cnt) == len(seats), f"drawn {el.get('allin')!r}; {len(cnt)} of {len(seats)} in the count")
    p25 = pct1(sum(D(r['of_it_dated_2025_or_later_usd']) for r in cnt), tot)
    ok('drawn share dated 2025 or later vs the recount and summary.tsv', f'({p25}% of these dollars dated 2025 or later)' in el.get('foot3', '') and p25 == summ['pct_of_dollars_dated_2025_or_later'],
       f"recount {p25}; summary.tsv {summ['pct_of_dollars_dated_2025_or_later']}")
    sides = {'side.maj': f"Majority · {sum(1 for r in cnt if r['side'] == 'majority')} seats", 'side.min': f"Minority · {sum(1 for r in cnt if r['side'] == 'minority')} seats"}
    ok('drawn block heads vs the recount', all(el.get(k) == v for k, v in sides.items()), '; '.join(f'{k}: drawn {el.get(k)!r}, recount {v!r}' for k, v in sides.items()))
    return out


def set_cell(d, name, col, value):
    [r for r in d['seats'] if r['name_as_the_page_prints_it'] == name][0][col] = value


# Planted faults: (what is changed, the comparison that must fail, the change). Each changes a number, a party, a name, a title or
# a side the picture prints, or the table cell behind one.
FAULTS = [
    ("a seat's dollars in the seat table raised by $1 (Rounds, Mike: 161600.00 -> 161601.00)", 'every seat: amount as drawn vs the seat table (rounded half-up to the dollar)',
     lambda d: set_cell(d, 'Rounds, Mike', 'gifts_from_anthropic_employees_usd', '161601.00')),
    ("a drawn amount changed in elements.tsv (Wicker, Roger F.: $112,000 -> $112,001)", 'every seat: amount as drawn vs the seat table (rounded half-up to the dollar)',
     lambda d: d['el'].__setitem__('S01.usd', '$112,001')),
    ("a seat's party changed in the seat table (King, Angus S.: I -> D)", 'every seat: number, party and state as drawn vs the seat table',
     lambda d: set_cell(d, 'King, Angus S.', 'party', 'D')),
    ("the drawn total changed in elements.tsv ($1,284,003 -> $1,284,004)", 'drawn strip.sum vs the recount',
     lambda d: d['el'].__setitem__('strip.sum', '$1,284,004')),
    ("the Senate's line changed in chambers.tsv (63 -> 64 senators with a gift; the strip prints 63 of 100)", "the Senate's line vs chambers.tsv and summary.tsv",
     lambda d: d['ch'].__setitem__('with_any_gift', '64')),
    ("the drawn Republicans' line changed in elements.tsv (11 of 14 -> 12 of 14)", 'drawn party lines vs the recount',
     lambda d: d['el'].__setitem__('party.R', d['el']['party.R'].replace('11 of 14', '12 of 14'))),
    ("the longest bar's figure changed in the drawn legend ($161,600 -> $161,700)", 'drawn longest bar vs the recount',
     lambda d: d['el'].__setitem__('key.bar', d['el']['key.bar'].replace('$161,600', '$161,700'))),
    ("a seat's part dated 2025 or later set to 0 in the seat table (Rounds, Mike; the foot prints 99.7%)", 'drawn share dated 2025 or later vs the recount and summary.tsv',
     lambda d: set_cell(d, 'Rounds, Mike', 'of_it_dated_2025_or_later_usd', '0.00')),
    ("another committee's dollars raised above this one's in gifts_by_committee.tsv (Senate Appropriations: 1164539.00 -> 1300000.00; the picture prints the most of the 42)", 'rank by dollars: first of the full committees in gifts_by_committee.tsv, also against Senate Intelligence with its ex officio members',
     lambda d: [r for r in d['allc'] if r['code'] == 'SSAP'][0].__setitem__('dollars', '1300000.00')),
    ("a member with $0 given $1 in the seat table (the seat 5 tile; the legend prints 8 dashed tiles)", 'drawn legend counts (tiles with a gift, tiles with $0) vs the recount',
     lambda d: [r for r in d['seats'] if r['seat_on_the_page'] == '5'][0].__setitem__('gifts_from_anthropic_employees_usd', '1.00')),
    ("the drawn headline count changed in elements.tsv (The 27 members -> The 28 members)", 'drawn headline vs the recount',
     lambda d: d['el'].__setitem__('headline', d['el']['headline'].replace('The 27 members', 'The 28 members', 1))),
    ("a drawn name changed in elements.tsv (Wicker, Roger F. -> Wicker, Roger E.)", 'every seat: name and title as drawn vs the seat table',
     lambda d: d['el'].__setitem__('S01.nm', 'Wicker, Roger E.')),
    ("a drawn title changed in elements.tsv (Reed, Jack: Ranking Member -> Chairman)", 'every seat: name and title as drawn vs the seat table',
     lambda d: d['el'].__setitem__('S15.tt', 'Chairman')),
    ("the side in the seat table changed for the Independent (King, Angus S.: minority -> majority; the picture prints listed on the minority side)", "drawn Independent line's brackets (name and side) vs the seat table",
     lambda d: set_cell(d, 'King, Angus S.', 'side', 'majority')),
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
