#!/usr/bin/env python3
"""A second route: recounts every number of the figure from the repository's tables itself (not from record.tsv) and compares
it with what is drawn; compares the drawn names and committee names with the tables they come from, and the names, party letters
and states written in LIMITS.md with the members' table; tests every sentence of the picture, of claims.tsv and of LIMITS.md that
says every, each, all, only, none, nobody, never, most, largest or first; recounts, from the all-committees tables of the repository,
the table of this figure's lines beside theirs (differences_from_the_all_committees_entry.tsv) and every figure LIMITS.md gives from
it; recounts from the dated gift lines who received the gifts, by the lines' column kind, as LIMITS.md gives it; and measures the bars and the dashed lines in the picture. Then
it makes each planted fault of its list in a copy and counts the fault as rejected only when the check ran through and reported
the fault's own code.

Reads from the repository root (two folders above this folder, or --root): data/members/members.tsv,
data/members/committee_rosters.tsv, data/money/member_totals.tsv, data/money/frozen_employee_gifts.tsv, METHODS.md,
data/committees/MA1-all-committees/chamber_changes.tsv, data/committees/MA1-all-committees/chambers.tsv,
data/committees/MA1-all-committees/gifts_by_committee.tsv.
Reads from --dir the elements.tsv and figure.html a rebuild wrote there (from this folder when --dir has none), and figure.png
(from this folder when --dir has none), and differences_from_the_all_committees_entry.tsv (from this folder when --dir has none);
from this folder LIMITS.md and claims.tsv.

Usage: python3 -I -B build/check.py --dir DIR [--root DIR]      (writes the planted copies under DIR/planted/, which must not exist)
Prints each problem, then one line: check: PASS|FAIL (tests N; problems N; planted faults rejected N of N)."""
import argparse
import csv
import html.parser
import re
import shutil
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
LONG_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
COMMITTEES = {'banking': ('Senate Banking', 'Senate'), 'intel': ('House Intelligence', 'House'),
              'hfa': ('House Foreign Affairs', 'House'), 'ccp': ('House Select Committee on the CCP', 'House')}
DRAWN_ORDER = ['all', 'senate', 'banking', 'house', 'intel', 'hfa', 'ccp']
DARK, RED = (59, 67, 64), (200, 50, 31)
NOT_IN_STUDY_STATES = {'AS', 'DC', 'GU', 'MP', 'PR', 'VI'}     # the delegates' and the resident commissioner's places
QUANT = re.compile(r'\b(every|each|all|only|none|nobody|never|most|largest|first)\b', re.I)
# the all-committees tables: the row there for each line of this figure (a chamber's by its basis, a committee's by its code)
P_CHAMBERS = 'data/committees/MA1-all-committees/chambers.tsv'
P_COMMITTEES = 'data/committees/MA1-all-committees/gifts_by_committee.tsv'
PAGE_BASIS = {'senate': 'as listed on senate.gov, read 2026-12-08 (UTC)', 'house': 'as the Clerk lists them, read 2026-12-08 (UTC)'}
COHORT_BASIS = "the study's members of Nov. 26, 2026"
CODES = {'banking': 'SSBK', 'intel': 'IG00', 'hfa': 'FA00', 'ccp': 'ZS00'}


def rd(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def day(y, m, d, year=True):
    return f'{MONTHS[m - 1]} {d}, {y}' if year else f'{MONTHS[m - 1]} {d}'


def pct(n, m, places):
    q = Decimal('1') if places == 0 else Decimal('0.1')
    return f'{(Decimal(n) * 100 / Decimal(m)).quantize(q, rounding=ROUND_HALF_UP)}%'


class Spans(html.parser.HTMLParser):
    """The text of every element that carries data-el, as the browser's textContent gives it."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.texts = [], {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.stack.append(a.get('data-el'))
        if a.get('data-el'):
            self.texts[a['data-el']] = ''

    def handle_endtag(self, tag):
        self.stack.pop()

    def handle_data(self, data):
        for e in self.stack:
            if e:
                self.texts[e] += data


def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z"(])', text) if s.strip()]


def gifts_by_kind(lines):
    """The dated gift lines summed by their column kind: dollars per kind, the number of lines, each member's dollars and kinds."""
    from collections import defaultdict
    kind_usd, member_usd, member_kinds = defaultdict(Decimal), defaultdict(Decimal), defaultdict(set)
    for r in lines:
        kind_usd[r['kind']] += Decimal(r['usd'])
        member_usd[r['bioguide']] += Decimal(r['usd'])
        member_kinds[r['bioguide']].add(r['kind'])
    return dict(kind_usd), len(lines), member_usd, member_kinds


def run(p):
    """All tests on the files named in p. Returns (number of tests, problems as (code, message))."""
    probs, n = [], [0]

    def t(ok, code, msg):
        n[0] += 1
        if not ok:
            probs.append((code, msg))

    mem = rd(p['members'])
    by_bio = {m['bioguide']: m for m in mem}
    tot = {r['bioguide']: r for r in rd(p['totals'])}
    ros = rd(p['rosters'])
    chg = rd(p['changes'])
    methods = Path(p['methods']).read_text(encoding='utf-8')
    E = {r['element']: r for r in rd(p['elements'])}
    sp = Spans()
    sp.feed(Path(p['html']).read_text(encoding='utf-8'))
    H = sp.texts
    limits = Path(p['limits']).read_text(encoding='utf-8')
    claims = rd(p['claims'])

    # 0. the page and the elements table hold the same texts
    t(set(H) == set(E), 'ELEMENT', f'elements of the page and of elements.tsv differ: {sorted(set(H) ^ set(E))}')
    for k in E:
        t(H.get(k) == E[k]['text'], 'ELEMENT', f'{k}: page {H.get(k)!r} against elements.tsv {E[k]["text"]!r}')
    D = {k: E[k]['text'] for k in E}

    # 1. the recount
    usd = lambda b: Decimal(tot[b]['anthropic_employee_all'])
    groups = {'all': [m['bioguide'] for m in mem], 'senate': [m['bioguide'] for m in mem if m['chamber'] == 'Senate'],
              'house': [m['bioguide'] for m in mem if m['chamber'] == 'House']}
    for key, (cname, ch) in COMMITTEES.items():
        groups[key] = sorted({r['bioguide'] for r in ros if r['committee'] == cname and r['in_serving_cohort'] == 'yes'})
    G = {}
    for key, bios in groups.items():
        amts = [usd(b) for b in bios]
        G[key] = dict(n=len(bios), any=sum(1 for x in amts if x > 0), k10=sum(1 for x in amts if x >= 10000), usd=sum(amts, Decimal(0)))
        g = G[key]
        t(D.get(f'label_{key}') == f'{g["any"]} of {g["n"]} ({pct(g["any"], g["n"], 1)})', 'LABEL', f'label_{key}: {D.get("label_" + key)!r}')
        t(D.get(f'k10_{key}') == str(g['k10']), 'COUNT', f'k10_{key}: {D.get("k10_" + key)!r}, recount {g["k10"]}')
        t(D.get(f'dollars_{key}') == f'${g["usd"]:,.2f}', 'AMOUNT', f'dollars_{key}: {D.get("dollars_" + key)!r}, recount ${g["usd"]:,.2f}')
    # the dates
    m = re.search(r'members serving on (\d{4})-(\d\d)-(\d\d)', methods)
    cy, cm, cd = int(m.group(1)), int(m.group(2)), int(m.group(3))
    mdate, cdate = day(cy, cm, cd, False), day(cy, cm, cd)
    m = re.search(r'Receipts dated in the employee extract span (\d{4})-(\d\d)-(\d\d) to (\d{4})-(\d\d)-(\d\d)', methods)
    gfrom, gto = day(*map(int, m.group(1, 2, 3))), day(*map(int, m.group(4, 5, 6)))
    a, s, h = G['all'], G['senate'], G['house']
    nums = lambda x: re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?', x or '')
    t(nums(D.get('title')) == [str(a['any']), str(a['n']), str(s['any']), str(s['n']), str(h['any']), str(h['n']), str(cd)]
      and D['title'].endswith(f'in filings on file as of {mdate}.'), 'COUNT', f'title: {D.get("title")!r}')
    t(D.get('name_all') == f'All {a["n"]} members of Congress', 'COUNT', f'name_all: {D.get("name_all")!r}')
    t(D.get('col_k10') == 'Members with $10,000 or more', 'COUNT', f'col_k10: {D.get("col_k10")!r}')
    # the second title line: four shares rounded to whole percent, each in its place
    kick = {'banking': pct(G['banking']['any'], G['banking']['n'], 0), 'senate': pct(s['any'], s['n'], 0),
            'hfa': pct(G['hfa']['any'], G['hfa']['n'], 0), 'house': pct(h['any'], h['n'], 0)}
    for k, v in kick.items():
        t(D.get(f'kicker_fig_{k}') == v, 'COUNT', f'kicker_fig_{k}: {D.get("kicker_fig_" + k)!r}, recount {v}')
    t(D.get('kicker') == f"Each committee beside its chamber: Senate Banking {kick['banking']} against the Senate's {kick['senate']}; "
      f"House Foreign Affairs {kick['hfa']} against the House's {kick['house']}.", 'COUNT', f'kicker: {D.get("kicker")!r}')
    # above or below its own chamber
    for key, (cname, ch) in COMMITTEES.items():
        c = G[ch.lower()]
        rel = 'above' if Decimal(G[key]['any']) / G[key]['n'] > Decimal(c['any']) / c['n'] else 'below'
        t(D.get(f'note_{key}') == f"{rel} the {ch}'s share", 'NOTE', f'note_{key}: {D.get("note_" + key)!r}, the recount gives {rel}')

    # 2. names drawn and written, compared with their tables
    for key, (cname, ch) in COMMITTEES.items():
        t(D.get(f'name_{key}') == cname and any(r['committee'] == cname for r in ros), 'NAME', f'name_{key}: {D.get("name_" + key)!r} is not the roster table\'s "{cname}"')
    moves = {'H001082': 'Kevin Hern', 'A000383': 'Alan Armstrong', 'G000585': 'Jimmy Gomez'}
    for bio, drawn in moves.items():
        t(by_bio.get(bio, {}).get('name') == drawn and drawn in D.get('foot_count', ''), 'NAME',
          f'{bio}: drawn "{drawn}", members table {by_bio.get(bio, {}).get("name")!r}')
    for name, party, state in re.findall(r'([A-Z][\w.]+(?: [A-Z][\w.]+)+) \(([A-Z])-([A-Z]{2})\)', limits):
        hit = [mm for mm in mem if mm['name'] == name]
        t(len(hit) == 1, 'NAME', f'LIMITS.md names {name!r}, not one row of the members table')
        if len(hit) == 1:
            t(hit[0]['party'] == party, 'PARTY', f'LIMITS.md: {name} ({party}-{state}); members table party {hit[0]["party"]}')
            t(hit[0]['state'] == state, 'PARTY', f'LIMITS.md: {name} ({party}-{state}); members table state {hit[0]["state"]}')
    n_named = len(re.findall(r'\(([A-Z])-([A-Z]{2})\)', limits))
    t(n_named >= 3, 'NAME', f'LIMITS.md names {n_named} members with party and state; 3 expected')

    # 3. the sentence about who moved: each part against the tables
    fc = D.get('foot_count', '')
    hern, arm = by_bio.get('H001082', {}), by_bio.get('A000383', {})
    words = {(r['change'], r['study_bioguide'], r['page_source_id']): r['page_words'] for r in chg}
    t(hern.get('chamber') == 'House' and arm.get('chamber') == 'Senate' and '(Hern is counted here in the House, Armstrong in the Senate)' in fc,
      'MOVE', 'Hern is not a House member and Armstrong not a senator in the members table')
    t(hern.get('state') == 'OK' and arm.get('state') == 'OK' and 'Oklahoma Republican' in words.get(('moved_to_senate', 'H001082', 'P-senate-_senators'), '')
      and 'does not occur' in words.get(('not_on_senate_page', 'A000383', 'P-senate-_senators'), ''), 'MOVE',
      'the Oklahoma seat: Hern or Armstrong not of Oklahoma, Hern not on the Senate\'s page, or Armstrong on it')
    t('Resigned November 27, 2026 Rep. Kevin Hern' in words.get(('moved_to_senate', 'H001082', 'P-house-_vacancies'), ''), 'MOVE', 'Hern\'s resignation from the House is not in the changes table')
    gw = re.search(r'Resigned (\w+) (\d\d), (\d{4}) Rep\. Jimmy Gomez', words.get(('resigned_house', 'G000585', 'P-house-_vacancies'), ''))
    gday = day(int(gw.group(3)), LONG_MONTHS.index(gw.group(1)) + 1, int(gw.group(2)), False) if gw else None
    t(gday is not None and f'has resigned ({gday}).' in fc, 'DATE', f'Gomez: the changes table gives {gday}; the foot reads {fc[-40:]!r}')
    t(any(r['committee'] == 'House Intelligence' and r['bioguide'] == 'G000585' and r['in_serving_cohort'] == 'yes' for r in ros),
      'MOVE', 'Jimmy Gomez is not on House Intelligence in the roster table')
    t(f'Since {mdate} Kevin Hern' in fc, 'DATE', 'the moves are not dated from the membership day')

    # 4. every sentence with every, each, all, only, none, never, most, largest or first, and its test
    # what the sentence says, tested against every number the picture shows
    committee_sets = {k: set(groups[k]) for k in COMMITTEES}
    chamber_sets = {'Senate': set(groups['senate']), 'House': set(groups['house'])}
    drawn_usd = {k: Decimal(re.sub(r'[$,]', '', D.get(f'dollars_{k}', '$0'))) for k in DRAWN_ORDER}

    def never_added():     # no drawn amount is a sum of two or more committees' amounts; each committee's is its own members' sum
        from itertools import combinations
        ok = all(drawn_usd[k] == G[k]['usd'] for k in DRAWN_ORDER)
        for r in (2, 3, 4):
            for combo in combinations(COMMITTEES, r):
                tot_c = sum((drawn_usd[k] for k in combo), Decimal(0))
                ok &= all(tot_c != drawn_usd[k] for k in DRAWN_ORDER)
        return ok

    def overlaps():
        want = (len(committee_sets['intel'] & committee_sets['hfa']), len(committee_sets['intel'] & committee_sets['ccp']),
                len(committee_sets['hfa'] & committee_sets['ccp']))
        got = re.search(r'\((\d+) are on both House Intelligence and Foreign Affairs, (\d+) on Intelligence and the CCP committee, (\d+) on Foreign Affairs and the CCP committee\)', D.get('foot_overlap', ''))
        return got is not None and tuple(int(x) for x in got.groups()) == want

    def each_beside():     # each committee row is drawn under its own chamber's line and before the next group
        order = [k for k in re.findall(r'data-key="(\w+)"', Path(p['html']).read_text(encoding='utf-8'))]
        heads = re.findall(r'data-el="(ghead_\w+)"', Path(p['html']).read_text(encoding='utf-8'))
        return order == DRAWN_ORDER and heads == ['ghead_senate', 'ghead_house'] and all(
            committee_sets[k] <= chamber_sets[COMMITTEES[k][1]] for k in COMMITTEES)

    def all_lines():       # "All ..." lines: every member of the table, of each chamber
        return a['n'] == len(by_bio) and s['n'] + h['n'] == a['n'] and \
            {m['chamber'] for m in mem} == {'Senate', 'House'} and D.get('name_senate') == 'All senators' and D.get('name_house') == 'All House members'

    def legend_all():      # dark bars: all of Congress and the two chambers; red: the committees (measured in check 5)
        return D.get('legend_1', '').startswith('All of Congress or a whole chamber') and D.get('legend_2') == "A committee's members"

    def every_year():      # the gifts column is every year the study holds: not limited to 2025 or later
        later = sum(1 for b in by_bio if Decimal(tot[b]['anthropic_employee_since_2025']) < usd(b))
        return later > 0 and all(Decimal(tot[b]['anthropic_employee_since_2025']) <= usd(b) for b in by_bio)

    def main_count_only():  # the figure's dollars are the main count, not the second count
        replay = sum((Decimal(tot[b]['anthropic_employee_replay_all']) for b in by_bio), Decimal(0))
        return drawn_usd['all'] == G['all']['usd'] and replay != G['all']['usd']

    def lines_ok():        # every member's figure is the sum of the study's dated gift lines, every line within the foot's dates
        from collections import defaultdict
        lines = rd(p['lines'])
        sums = defaultdict(Decimal)
        for r in lines:
            sums[r['bioguide']] += Decimal(r['usd'])
        ga, gb = re.search(r'span (\d{4}-\d\d-\d\d) to (\d{4}-\d\d-\d\d)', methods).groups()
        return all(sums.get(b, Decimal(0)) == usd(b) for b in by_bio) and set(sums) <= set(by_bio) and \
            all(ga <= r['date'] <= gb for r in lines)

    def each_chamber_includes():
        return all(committee_sets[k] <= chamber_sets[COMMITTEES[k][1]] for k in COMMITTEES)

    def no_pac_lobby():    # "not included": the drawn dollars leave out the PAC and lobbyists' columns
        with_all = sum((usd(b) + Decimal(tot[b]['anthropic_pac']) + Decimal(tot[b]['anthropic_lobbyist']) for b in by_bio), Decimal(0))
        return drawn_usd['all'] == G['all']['usd'] and with_all != G['all']['usd']

    TESTS = [
        ("Each committee beside its chamber", each_beside),
        ("All of Congress or a whole chamber", legend_all),
        ("All 533 members of Congress", all_lines),
        ("All senators", all_lines),
        ("All House members", all_lines),
        ("never added across committees", lambda: never_added() and overlaps()),
        ("in every year the study holds", every_year),
        ("sum of the study's dated gift lines", lines_ok),
        ("Each chamber's line includes the members of its committees", each_chamber_includes),
        ("uses the gifts study's main count only", main_count_only),
        ("leaves out the PAC's and the lobbyists' columns", no_pac_lobby),
        ("is counted on each", lambda: never_added() and overlaps()),
        ("gives other figures for", lambda: main_count_only() and f'gives other figures for {replay_n} of the {a["n"]} members' in limits),
        ("where each roster was taken from", lambda: own('Senate Banking') and own('House Select Committee on the CCP')
         and 'committee-membership-current.yaml' in src.get('House Intelligence', '') and 'committee-membership-current.yaml' in src.get('House Foreign Affairs', '')),
        ("a line for all of Congress", lambda: {r['chamber'] for r in cham} == {'Senate', 'House'} and
         {r['chamber'] for r in comm.values()} == {'Senate', 'House'} and diff_rows['all'] == 'no line there'),
    ]
    # the numbers of LIMITS.md's further limits, each against the tables
    def has(fragment, code='LIMITS'):
        t(fragment in limits, code, f'LIMITS.md lacks, or words otherwise: {fragment!r}')
    replay_n = sum(1 for b in by_bio if Decimal(tot[b]['anthropic_employee_replay_all']) != usd(b))
    has(f'gives other figures for {replay_n} of the {a["n"]} members; none of them is drawn.')
    small = sorted((usd(b), by_bio[b]['name']) for b in by_bio if 0 < usd(b) < 100)
    words_n = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six'}
    has(f'{words_n.get(len(small), len(small))} members have less than $100 (' + ', '.join(f'{nm} ${v:,.2f}' for v, nm in small) + ')')
    bsm = sorted(usd(b) for b in groups['banking'] if usd(b) > 0)[:3]
    has(f'The three smallest on Senate Banking are ${bsm[0]:,.2f}, ${bsm[1]:,.2f} and ${bsm[2]:,.2f}.')
    frac_n = sum(1 for b in by_bio if usd(b) % 1)
    has(f'the study\'s figures for {frac_n} members are not whole dollars')
    rows_of = lambda c: [r for r in ros if r['committee'] == c]
    yes_of = lambda c: len({r['bioguide'] for r in rows_of(c) if r['in_serving_cohort'] == 'yes'})
    has(f'{yes_of("Senate Banking")} for Senate Banking, {yes_of("House Intelligence")} of {len(rows_of("House Intelligence"))} rows for House Intelligence, '
        f'{yes_of("House Foreign Affairs")} of {len(rows_of("House Foreign Affairs"))} rows for House Foreign Affairs, '
        f'{yes_of("House Select Committee on the CCP")} for the House Select Committee on the CCP.')
    no_rows = [r for c in COMMITTEES.values() for r in rows_of(c[0]) if r['in_serving_cohort'] != 'yes']
    t(len(no_rows) == 3 and not any(r['bioguide'] in by_bio for r in no_rows), 'LIMITS', 'the rows marked no are not three people outside the study')
    sub_rows = [r for r in ros if r['committee'] not in [c for c, _ in COMMITTEES.values()]]
    t(len(sub_rows) == 4 and sorted(r['title'] for r in sub_rows) == ['Chair', 'Chairman', 'Ranking Member', 'Ranking Member']
      and {r['committee'].split(' ')[0] + ' ' + r['committee'].split(' ')[1] for r in sub_rows} == {'House Foreign', 'Senate Banking'},
      'LIMITS', 'the subcommittee rows are not a chair and a ranking member of one subcommittee each of House Foreign Affairs and Senate Banking')
    full_of = {'House Foreign': 'hfa', 'Senate Banking': 'banking'}
    t(all(r['bioguide'] in groups[full_of[' '.join(r['committee'].split(' ')[:2])]] for r in sub_rows if ' '.join(r['committee'].split(' ')[:2]) in full_of)
      and len(sub_rows) == 4, 'LIMITS', 'a member of a subcommittee row is not on the roster of its full committee, where the figure counts it')
    has(f'It also has {words_n.get(len(sub_rows), len(sub_rows))} rows for the chair and the ranking member of one subcommittee of House Foreign Affairs and of one of Senate Banking. '
        f'The figure does not use those {words_n.get(len(sub_rows), len(sub_rows))} rows; the {words_n.get(len(sub_rows), len(sub_rows))} members are on the rosters of the full committees and are counted there.')
    # who received the gifts, by kind of committee: the dated gift lines summed by their column kind
    kind_usd, kind_n, member_usd, member_kinds = gifts_by_kind(rd(p['lines']))
    tot_k = sum(kind_usd.values(), Decimal(0))
    t(sorted(kind_usd) == ['campaign committee', 'joint fundraising committee', 'leadership PAC'], 'LIMITS', f'the kinds of the gift lines: {sorted(kind_usd)}')
    t(tot_k == G['all']['usd'], 'LIMITS', f'the gift lines by kind sum to ${tot_k:,.2f}, the figure draws ${G["all"]["usd"]:,.2f}')
    has(f'(build/gifts_by_kind.py sums its {kind_n:,} lines): campaign committees ${kind_usd.get("campaign committee", 0):,.2f}, '
        f'joint fundraising committees ${kind_usd.get("joint fundraising committee", 0):,.2f}, leadership PACs ${kind_usd.get("leadership PAC", 0):,.2f}; together ${tot_k:,.2f}.')
    with_gift = [b for b, v in member_usd.items() if v > 0]
    no_campaign = [b for b in with_gift if 'campaign committee' not in member_kinds[b]]
    t(len(with_gift) == a['any'], 'LIMITS', f'members with a gift line above $0: {len(with_gift)}; the figure draws {a["any"]}')
    has(f'{len(no_campaign)} of the {len(with_gift)} members with a gift have no line of a campaign committee.')
    quote = 'Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs.'
    t(quote in methods, 'LIMITS', 'METHODS.md does not hold the sentence LIMITS.md quotes from it')
    has(f'METHODS.md: "{quote}"')
    # the three names drawn for the CCP committee
    ccp_names = [(D.get('name_ccp', ''), 'House Select Committee on the CCP'), (D.get('foot_overlap', ''), 'the CCP committee'), (D.get('foot_source', ''), 'the China committee')]
    t(ccp_names[0][0] == ccp_names[0][1] and all(nm in txt for txt, nm in ccp_names[1:]), 'NAME', 'the three names LIMITS.md gives for the CCP committee are not drawn where it says')
    has(f'The figure uses three names for one committee, the House Select Committee on the CCP: "{ccp_names[0][1]}" (its line), "{ccp_names[1][1]}" (the foot\'s sentence on overlaps) and "{ccp_names[2][1]}" (the source line).')
    # the second title line: House Foreign Affairs against the House, to one decimal, and one member more
    hfa = G['hfa']
    gap = ((Decimal(h['any']) / h['n'] - Decimal(hfa['any']) / hfa['n']) * 100).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    t(Decimal(hfa['any'] + 1) / hfa['n'] > Decimal(h['any']) / h['n'] > Decimal(hfa['any']) / hfa['n'], 'LIMITS', 'House Foreign Affairs is not less than one member under the House\'s share')
    has(f"House Foreign Affairs' {pct(hfa['any'], hfa['n'], 1)} and the House's {pct(h['any'], h['n'], 1)} are {gap} points apart, less than one member of {hfa['n']} "
        f"({hfa['any'] + 1} of {hfa['n']} would be {pct(hfa['any'] + 1, hfa['n'], 1)}); the second title line prints them as {kick['hfa']} and {kick['house']}.")
    src = {r['committee']: r['source'] for r in ros if r['in_serving_cohort'] == 'yes'}
    t('banking.senate.gov' in src.get('Senate Banking', ''), 'LIMITS', 'Senate Banking\'s source is not banking.senate.gov')
    has(f'"{src.get("House Select Committee on the CCP")}" for that committee')
    t('committee-membership-current.yaml' in src.get('House Intelligence', '') and 'committee-membership-current.yaml' in src.get('House Foreign Affairs', ''),
      'LIMITS', 'the two House rosters are not from committee-membership-current.yaml')
    hw = words.get(('moved_to_senate', 'H001082', 'P-house-_vacancies'), '')
    tm = re.search(r'Rep\. Mark Tedford Oath of Office on (\w+) (\d+), (\d{4})', hw)
    t(tm is not None and f'Mark Tedford as sworn in on {day(int(tm.group(3)), LONG_MONTHS.index(tm.group(1)) + 1, int(tm.group(2)))}' in limits
      and not any('Tedford' in m_['name'] for m_ in mem), 'LIMITS', 'Mark Tedford\'s day or his absence from the study')
    t(f'Jimmy Gomez (D-CA) as resigned on {gday}, 2026' in limits and 'Kevin Hern (R-OK) as resigned from the House on Nov. 27, 2026' in limits, 'LIMITS', 'the resignation days of LIMITS.md')
    # the lines of the all-committees entry beside this figure's: recounted here from its two tables and this script's own recount,
    # then compared with the table of this folder, cell by cell, and with every figure LIMITS.md gives from it
    cham = rd(p['chambers'])
    comm = {r['code']: r for r in rd(p['committees'])}
    usd2 = lambda v: f'${Decimal(v):,.2f}'
    there, cause, cohort_equal = {}, {}, {}
    for k in ('senate', 'house'):
        hit = [r for r in cham if r['chamber'] == k.capitalize() and r['basis'] == PAGE_BASIS[k]]
        coh = [r for r in cham if r['chamber'] == k.capitalize() and r['basis'] == COHORT_BASIS]
        t(len(hit) == 1 and len(coh) == 1, 'DIFF', f'{P_CHAMBERS}: not one row of the {k} for each basis')
        if hit and coh:
            there[k], cause[k] = (int(hit[0]['members']), int(hit[0]['with_any_gift']), int(hit[0]['with_10000_plus']), Decimal(hit[0]['dollars'])), hit[0]['note']
            cohort_equal[k] = (int(coh[0]['members']), int(coh[0]['with_any_gift']), int(coh[0]['with_10000_plus']), Decimal(coh[0]['dollars'])) == \
                (G[k]['n'], G[k]['any'], G[k]['k10'], G[k]['usd'])
    for k, code in CODES.items():
        r = comm.get(code)
        t(r is not None and r['chamber'] == COMMITTEES[k][1], 'DIFF', f'{P_COMMITTEES}: no row {code} of the {COMMITTEES[k][1]}')
        if r:
            there[k], cause[k] = (int(r['members_counted']), int(r['with_any_gift']), int(r['with_10000_plus']), Decimal(r['dollars'])), r['note']
    here = {k: (G[k]['n'], G[k]['any'], G[k]['k10'], G[k]['usd']) for k in DRAWN_ORDER}
    diff_rows = {k: ('differs' if here[k] != there[k] else 'equal') if k in there else 'no line there' for k in DRAWN_ORDER}
    held = rd(p['differences'])
    t([r['line'] for r in held] == [D.get(f'name_{k}') for k in DRAWN_ORDER], 'DIFF', 'the lines of the differences table are not the drawn lines in order')
    for k, r in zip(DRAWN_ORDER, held):
        th = there.get(k)
        want = [str(here[k][0]), str(here[k][1]), str(here[k][2]), f'{here[k][3]:.2f}'] + \
            ([str(th[0]), str(th[1]), str(th[2]), f'{th[3]:.2f}'] if th else ['', '', '', '']) + \
            [diff_rows[k], cause[k] if diff_rows[k] == 'differs' else '']
        got = [r['here_members'], r['here_with_any_gift'], r['here_with_10000_plus'], r['here_dollars'], r['there_members'],
               r['there_with_any_gift'], r['there_with_10000_plus'], r['there_dollars'], r['status'], r['cause_as_the_note_column_gives_it']]
        t(got == want, 'DIFF', f'differences table, line {k}: {got} against the recount {want}')
        if k in ('senate', 'house'):
            t(r['same_table_row_for_the_members_of_nov_26'].endswith(': equal') == cohort_equal.get(k, False), 'DIFF', f'line {k}: the row of the members of Nov. 26')
    words_of = {'senate': 'the Senate', 'house': 'the House', 'intel': 'House Intelligence'}
    differ = [k for k in DRAWN_ORDER if diff_rows[k] == 'differs']
    t(differ == ['senate', 'house', 'intel'], 'LIMITS', f'LIMITS.md names three lines that differ; the recount gives {differ}')
    for k in [x for x in differ if x in words_of]:
        h_, th = here[k], there[k]
        k10 = f'{h_[2]} with $10,000 or more in both' if h_[2] == th[2] else f'{h_[2]} and {th[2]} with $10,000 or more'
        dol = f'{usd2(h_[3])} in both' if h_[3] == th[3] else f'{usd2(h_[3])} and {usd2(th[3])}'
        has(f'{words_of[k]} {h_[1]} of {h_[0]} here, {th[1]} of {th[0]} there ({k10}; {dol})')
        has(f'for {words_of[k]}, "{cause[k]}"')
    intel_no = [r for r in rows_of('House Intelligence') if r['in_serving_cohort'] != 'yes']
    t(len(intel_no) == 1 and intel_no[0]['bioguide'] not in by_bio and cause.get('intel', '').startswith('1 delegate')
      and there.get('intel', (0,))[0] == G['intel']['n'] - 1 and 'G000585' in groups['intel'], 'LIMITS',
      'House Intelligence: not one row marked no outside the study, the note there names no delegate, or Gomez is not one of the 26 here and the one fewer there')
    has("The delegate's seat is outside both counts (the roster table's row marked no). "
        f"Jimmy Gomez, who resigned on {gday}, 2026, is one of this figure's {G['intel']['n']}.")
    eq = [k for k in DRAWN_ORDER if diff_rows[k] == 'equal']
    names_eq = {'banking': 'Senate Banking', 'hfa': 'House Foreign Affairs', 'ccp': 'the House Select Committee on the CCP'}
    t(eq == ['banking', 'hfa', 'ccp'], 'LIMITS', f'LIMITS.md names three lines equal in both; the recount gives {eq}')
    eq = [k for k in eq if k in names_eq]
    if eq:
        has('Equal in both: ' + ', '.join(f'{names_eq[k]} {here[k][1]} of {here[k][0]} ({usd2(here[k][3])})' for k in eq[:-1])
            + f' and {names_eq[eq[-1]]} {here[eq[-1]][1]} of {here[eq[-1]][0]} ({usd2(here[eq[-1]][3])}).')
    t(all(cohort_equal.get(k) for k in ('senate', 'house')), 'LIMITS', 'the chambers table\'s rows of the members of Nov. 26 are not this figure\'s lines')
    has(f'as this figure draws them: the Senate {s["any"]} of {s["n"]} and the House {h["any"]} of {h["n"]}.')
    has(f'"{a["any"]} of {a["n"]}" is the gifts study\'s own count: its members, the {a["n"]} serving on {cdate}')
    t(D.get('title', '').count(f'{a["any"]} of the {a["n"]}') == 1, 'LIMITS', 'the title does not give the count LIMITS.md names')
    has('counts the chambers as their own pages listed them, read 2026-12-08 (UTC) (data/committees/MA1-all-committees/chambers.tsv, column basis)')
    t(all(any(r['basis'] == b for r in cham) for b in PAGE_BASIS.values()), 'LIMITS', 'the chambers table\'s column basis does not say the pages were read 2026-12-08 (UTC)')

    # the other sentences of the foot, each against its table
    t(f'gift lines dated {gfrom} to {gto}' in fc and f'in filings on file as of {mdate};' in fc, 'DATE', 'the gift-line dates or the filing day of the foot')
    t(lines_ok(), 'DATE', 'the dated gift lines do not sum to every member\'s figure, or a line is dated outside the foot\'s dates')
    t(f'Members: the {a["n"]} serving on {cdate} ({s["n"]} senators, {h["n"]} House members); delegates are outside the study.' in fc
      and not any(m_['state'] in NOT_IN_STUDY_STATES for m_ in mem), 'SENTENCE', 'members and delegates sentence')
    t(sum(1 for b in by_bio if usd(b) > 0) == a['any'] and min(usd(b) for b in by_bio if usd(b) > 0) < 100 and 'any amount counts' in fc,
      'SENTENCE', '"any amount counts": the count is not of every member above $0')
    t(no_pac_lobby() and "The company's PAC and lobbyists are not included." in fc, 'SENTENCE', 'PAC and lobbyists sentence')
    own = lambda c: 'congress-legislators' not in src.get(c, 'congress-legislators')
    t(own('Senate Banking') and own('House Select Committee on the CCP') and not own('House Intelligence') and not own('House Foreign Affairs')
      and 'Senate Banking and the China committee from the committees\' own rosters, House Intelligence and House Foreign Affairs from the congress-legislators file'
      in D.get('foot_source', ''), 'SENTENCE', 'the roster sources sentence against the table\'s column source')
    t(f'federal campaign filings on file as of {mdate};' in D.get('foot_source', ''), 'DATE', 'the source line\'s day')

    texts = [('picture', k, x) for k, v in D.items() for x in sentences(v)]
    texts += [('claims.tsv', c['n'], x) for c in claims for x in sentences(c['sentence'])]
    texts += [('LIMITS.md', i, x) for i, line in enumerate(limits.split('\n'), 1) for x in sentences(line.lstrip('-# '))]
    for where, ref, sent in texts:
        bare = re.sub(r'\S*[/_]\S*', ' ', sent)          # paths and column names are not words of a sentence
        if not QUANT.search(bare):
            continue
        hit = [(k, f) for k, f in TESTS if k in sent]
        t(bool(hit), 'UNTESTED', f'{where} {ref}: a sentence that says {QUANT.search(bare).group(0)!r} has no test: {sent!r}')
        for k, f in hit:
            t(f(), 'SENTENCE', f'{where} {ref}: not true of the tables: {sent!r}')

    # 5. the picture measured: bars on one scale, colours, dashed lines at the chambers' shares
    try:
        from PIL import Image
    except ImportError:
        t(False, 'PICTURE', 'Pillow is not installed: the picture was not measured')
        return n[0], probs
    with Image.open(p['png']) as im0:
        im = im0.convert('RGB')
    W, Hh = im.size
    px = im.load()
    x0 = 836                                        # the plot's left edge: (56 + 342 + 20) css px at scale 2
    bands, cur = [], None
    for y in range(0, Hh):
        c = px[x0 + 2, y]
        if c in (DARK, RED) and y > 900:
            if cur and cur['c'] == c and cur['y1'] == y - 1:
                cur['y1'] = y
            else:
                cur = {'c': c, 'y0': y, 'y1': y}
                bands.append(cur)
    bands = [b for b in bands if b['y1'] - b['y0'] > 40]
    t(len(bands) == 7, 'BAR', f'{len(bands)} bars found in the picture, 7 drawn')
    if len(bands) == 7:
        widths = []
        for b, key in zip(bands, DRAWN_ORDER):
            want_c = RED if key in COMMITTEES else DARK
            t(b['c'] == want_c, 'BAR', f'bar {key}: colour {b["c"]}')
            ym = (b['y0'] + b['y1']) // 2
            right = max(x for x in range(x0, W) if px[x, ym] == b['c'])
            widths.append(right + 1 - x0)
        shares = [Decimal(G[k]['any']) / G[k]['n'] for k in DRAWN_ORDER]
        scale = sorted(float(w) / float(sh) for w, sh in zip(widths, shares))[3]
        for key, w, sh in zip(DRAWN_ORDER, widths, shares):
            t(abs(w - float(sh) * scale) <= 2.0, 'BAR', f'bar {key}: {w} px, on the common scale {float(sh) * scale:.1f} px')
        for ch, first, last in (('senate', 1, 2), ('house', 3, 6)):
            xc = x0 + float(shares[first]) * scale
            ys = [y for y in range(bands[first]['y1'] + 6, bands[last]['y1'])
                  if not any(bb['y0'] - 2 <= y <= bb['y1'] + 2 for bb in bands)]
            xs = [x for y in ys for x in range(int(xc) - 12, int(xc) + 13) if px[x, y] == DARK]
            got = (min(xs) + max(xs) + 1) / 2 if xs else None
            t(got is not None and abs(got - xc) <= 2.5, 'DASH', f'dashed line of the {ch}: at {got}, its share gives {xc:.1f}')
    return n[0], probs


PLANTS = [
    # (what, file key, change, the code that must be reported)
    ('one dollar added to the gifts of the first Senate Banking member with a gift, in a copy of data/money/member_totals.tsv', 'totals', 'amount', 'AMOUNT'),
    ('Kevin Hern written Kevin Hearn in a copy of data/members/members.tsv', 'members', 'name', 'NAME'),
    ('Kevin Hern\'s party letter R changed to D in a copy of data/members/members.tsv', 'members', 'party', 'PARTY'),
    ('Jimmy Gomez drawn as Jimmy Gomes in copies of elements.tsv and figure.html', 'drawn', 'drawn_name', 'NAME'),
    ('House Intelligence\'s bar label drawn 13 of 26 (50.0%) in copies of elements.tsv and figure.html', 'drawn', 'label', 'LABEL'),
    ('House Foreign Affairs\' note drawn "above the House\'s share" in copies of elements.tsv and figure.html', 'drawn', 'note', 'NOTE'),
    ('the House\'s members there written 432 in a copy of data/committees/MA1-all-committees/chambers.tsv', 'chambers', 'there', 'DIFF'),
    ('Senate Banking\'s roster source changed to the congress-legislators file in a copy of data/members/committee_rosters.tsv', 'rosters', 'source', 'SENTENCE'),
    ('Jimmy Gomez\'s resignation day changed to December 04 in a copy of data/committees/MA1-all-committees/chamber_changes.tsv', 'changes', 'gomez', 'DATE'),
    ('Senate Banking\'s bar drawn 30 pixels longer in a copy of figure.png', 'png', 'bar', 'BAR'),
    ('a sentence "Every member gave." added to a copy of LIMITS.md', 'limits', 'untested', 'UNTESTED'),
    ('one gift line dated 2026-11-02 in a copy of data/money/frozen_employee_gifts.tsv', 'lines', 'late', 'DATE'),
    ('the Senate\'s line there written 64 of 100 in a copy of LIMITS.md', 'limits', 'there64', 'LIMITS'),
    ('the first gift line of a leadership PAC written as a campaign committee in a copy of data/money/frozen_employee_gifts.tsv', 'lines', 'kind', 'LIMITS'),
]


def plant(p, kind, dest):
    dest.mkdir(parents=True)
    q = dict(p)

    def copy(key, name):
        q[key] = str(dest / name)
        shutil.copyfile(p[key], q[key])
        return Path(q[key])

    def sub(path, old, new):
        txt = path.read_text(encoding='utf-8')
        if txt.count(old) < 1:
            raise SystemExit(f'planted fault: {old!r} not found')
        path.write_text(txt.replace(old, new), encoding='utf-8')

    if kind == 'amount':
        f = copy('totals', 'member_totals.tsv')
        ros = rd(p['rosters'])
        tot = {r['bioguide']: r for r in rd(p['totals'])}
        b = next(r['bioguide'] for r in ros if r['committee'] == 'Senate Banking' and r['in_serving_cohort'] == 'yes'
                 and Decimal(tot[r['bioguide']]['anthropic_employee_all']) > 0)
        lines = f.read_text(encoding='utf-8').split('\n')
        head = lines[0].split('\t')
        ci = head.index('anthropic_employee_all')
        for i, line in enumerate(lines):
            cells = line.split('\t')
            if cells[0] == b:
                cells[ci] = f'{Decimal(cells[ci]) + 1:.2f}'
                lines[i] = '\t'.join(cells)
        f.write_text('\n'.join(lines), encoding='utf-8')
    elif kind == 'name':
        sub(copy('members', 'members.tsv'), '\tKevin Hern\t', '\tKevin Hearn\t')
    elif kind == 'party':
        sub(copy('members', 'members.tsv'), '\tKevin Hern\tR\t', '\tKevin Hern\tD\t')
    elif kind in ('drawn_name', 'label', 'note'):
        e, h = copy('elements', 'elements.tsv'), copy('html', 'figure.html')
        old, new = {'drawn_name': ('Jimmy Gomez', 'Jimmy Gomes'), 'label': ('12 of 26 (46.2%)', '13 of 26 (50.0%)'),
                    'note': ("below the House's share", "above the House's share")}[kind]
        sub(e, old, new)
        sub(h, old.replace("'", '&#x27;'), new.replace("'", '&#x27;'))
    elif kind == 'there':
        sub(copy('chambers', 'chambers.tsv'), 'House\tas the Clerk lists them, read 2026-12-08 (UTC)\t431\t', 'House\tas the Clerk lists them, read 2026-12-08 (UTC)\t432\t')
    elif kind == 'source':
        f = copy('rosters', 'committee_rosters.tsv')
        sub(f, '\thttps://www.banking.senate.gov/about/membership', '\thttps://github.com/unitedstates/congress-legislators (committee-membership-current.yaml)')
    elif kind == 'gomez':
        sub(copy('changes', 'chamber_changes.tsv'), 'Resigned December 03, 2026 Rep. Jimmy Gomez', 'Resigned December 04, 2026 Rep. Jimmy Gomez')
    elif kind == 'bar':
        from PIL import Image
        f = copy('png', 'figure.png')
        with Image.open(f) as im0:
            im = im0.convert('RGB')
        px = im.load()
        ys = [y for y in range(900, im.size[1]) if px[838, y] == RED]
        y0 = ys[0]
        band = [y for y in ys if y - y0 < 60 and all(px[838, yy] == RED for yy in range(y0, y + 1))]
        right = max(x for x in range(836, im.size[0]) if px[x, (band[0] + band[-1]) // 2] == RED)
        for y in band:
            for x in range(right, right + 30):
                px[x, y] = RED
        im.save(f)
    elif kind == 'there64':
        sub(copy('limits', 'LIMITS.md'), 'the Senate 62 of 100 here, 63 of 100 there', 'the Senate 62 of 100 here, 64 of 100 there')
    elif kind == 'late':
        f = copy('lines', 'frozen_employee_gifts.tsv')
        rows = f.read_text(encoding='utf-8').split('\n')
        cells = rows[1].split('\t')
        cells[3] = '2026-11-02'
        rows[1] = '\t'.join(cells)
        f.write_text('\n'.join(rows), encoding='utf-8')
    elif kind == 'kind':
        f = copy('lines', 'frozen_employee_gifts.tsv')
        rows = f.read_text(encoding='utf-8').split('\n')
        ki = rows[0].split('\t').index('kind')
        i = next(j for j, line in enumerate(rows[1:], 1) if line.split('\t')[ki:ki + 1] == ['leadership PAC'])
        cells = rows[i].split('\t')
        cells[ki] = 'campaign committee'
        rows[i] = '\t'.join(cells)
        f.write_text('\n'.join(rows), encoding='utf-8')
    elif kind == 'untested':
        f = copy('limits', 'LIMITS.md')
        with open(f, 'a', encoding='utf-8') as fh:
            fh.write('- Every member gave.\n')
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--root', default=str(FOLDER.parent.parent))
    a = ap.parse_args()
    d, root = Path(a.dir), Path(a.root)
    d.mkdir(parents=True, exist_ok=True)
    pick = lambda name: str(d / name) if (d / name).is_file() else str(FOLDER / name)
    p = {'members': root / 'data/members/members.tsv', 'rosters': root / 'data/members/committee_rosters.tsv',
         'totals': root / 'data/money/member_totals.tsv', 'methods': root / 'METHODS.md',
         'lines': root / 'data/money/frozen_employee_gifts.tsv',
         'changes': root / 'data/committees/MA1-all-committees/chamber_changes.tsv',
         'chambers': root / P_CHAMBERS, 'committees': root / P_COMMITTEES,
         'differences': pick('differences_from_the_all_committees_entry.tsv'),
         'elements': pick('elements.tsv'), 'html': pick('figure.html'), 'png': pick('figure.png'),
         'limits': FOLDER / 'LIMITS.md', 'claims': FOLDER / 'claims.tsv'}
    p = {k: str(v) for k, v in p.items()}
    ntest, probs = run(p)
    for code, msg in probs:
        print(f'PROBLEM {code}: {msg}')
    base = d / 'planted'
    if base.exists():
        sys.exit(f'{base} exists; give a new --dir')
    caught = 0
    for i, (what, key, kind, code) in enumerate(PLANTS, 1):
        try:
            q = plant(p, kind, base / f'{i:02d}_{kind}')
            _, pp = run(q)
            ok = any(c == code for c, _ in pp)
        except Exception as ex:          # a crash is not a fault caught
            ok, pp = False, [('CRASH', repr(ex))]
        caught += ok
        print(f'planted {i} ({what}): {"rejected as " + code if ok else "NOT REJECTED as " + code + " " + repr(pp[:2])}')
    good = not probs and caught == len(PLANTS)
    print(f'check: {"PASS" if good else "FAIL"} (tests {ntest}; problems {len(probs)}; planted faults rejected {caught} of {len(PLANTS)})')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
