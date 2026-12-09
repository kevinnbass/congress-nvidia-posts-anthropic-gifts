"""Counts, from the study's public table data/money/frozen_employee_gifts.tsv (the main count: one line per gift), how many gift
lines share a member and a day with a line of ANOTHER giver, and the same count on 1,000 calendars with the days shuffled among all
lines of the same calendar month. Writes into record/ of this folder:
  count.tsv            the counts the picture and the texts use (id, value, what)
  shuffled_runs.tsv    the 1,000 shuffled calendars: run and the count on each
  by_kind.tsv          the same count by kind of committee, each kind with its own 1,000 shuffles (days moved only among lines of
                       that kind and month)
  largest_days.tsv     every member-day of three or more givers, largest first, each gift line of it (amount, kind, committee)
  other_seeds.tsv      the mean and highest of ten further sets of 1,000 shuffles, seeds 1 to 10
  limits.tsv           the counts LIMITS.md gives: where the dates come from (allocation_type), days of the week, the count without
                       the lines of shares, conduit reports and 48-hour notices and without the member-days of five or more givers
                       (each with its own 1,000 shuffles), the six largest member-days' weekdays and sources, and, from the study's
                       second count (data/controls/employee_lines), the gifts of $1,000 or more
                       from the employees of the other 20 employers to the same member on the same member-days (the main count's
                       own givers left out: the second count files some of their gifts under another employer), and how the lines
                       fall: a giver's second line, giver-member-days, where each date points, the notices' first and last days
  count.tsv also gives, on the lines of $1,000 or more only (a line's own amount), the count and the mean of 1,000 shuffles, same seed
A giver is the line's name_on_cards, spaces at the ends cut and upper case. A member is member_key. A day is the line's date.
The shuffle: for each calendar month, the dates of all lines of that month are put in a random order and dealt back to the same lines
(Python's random module, seed SEED below, random.shuffle once per month in the order the months first appear among the lines counted). So every
line keeps its giver, member, amount, committee and month; only the day inside the month moves.
Usage: python3 -I -B build/count.py [--repo <the repository's top folder; default ../..>] [--folder <this folder>]
Refuses a file that exists; removes nothing.
"""
import argparse
import calendar
import datetime
import glob
import collections
import csv
import random
import statistics
import sys
from pathlib import Path

SEED = 120805          # the seed of the picture's 1,000 runs
OTHER_SEEDS = tuple(range(1, 11))   # ten further sets, for LIMITS.md
KIND_SEED = 120806     # the shuffles by kind of committee
LESS_SEED = 120810     # the shuffles of the two counts without some lines
NOT_SCHEDULE_A = ('conduit', 'conduit_conflict', 'share', 'notice')
RUNS = 1000
LARGE_USD = 1000.0    # the one count of LIMITS.md on the lines of $1,000 or more (a line's own amount); and the least amount of
                      # the other employers' gifts in the count of the member's own day


def load(repo):
    G = list(csv.DictReader(open(repo / 'data' / 'money' / 'frozen_employee_gifts.tsv', newline=''), delimiter='\t'))
    return G


def same_day(givers, members, days):
    cell = collections.defaultdict(set)
    for g, m, d in zip(givers, members, days):
        cell[(m, d)].add(g)
    return sum(1 for g, m, d in zip(givers, members, days) if len(cell[(m, d)]) >= 2)


def shuffler(months, days, rng):
    by = collections.defaultdict(list)
    for i, k in enumerate(months):
        by[k].append(i)
    def one():
        out = [None] * len(days)
        for k, idx in by.items():
            ds = [days[i] for i in idx]
            rng.shuffle(ds)
            for i, d in zip(idx, ds):
                out[i] = d
        return out
    return one


def runs(givers, members, days, months, seed):
    rng = random.Random(seed)
    one = shuffler(months, days, rng)
    return [same_day(givers, members, one()) for _ in range(RUNS)]


def limits(G, givers, members, days, months, obs, md, cell, R, own):
    L = []
    at = collections.Counter(g['allocation_type'] for g in G)
    L += [('dates.schedule_a', at[''], 'lines with no allocation_type: the receiving committee\'s own Schedule A day'),
          ('dates.share', at['share'], 'lines that are a member committee\'s share of a gift to a joint fundraiser (allocation_type share)'),
          ('dates.share_redated', sum(1 for g in G if g['allocation_type'] == 'share' and 're-dated' in g['donor_pointer_source']),
           'of them, shares the table marks "share re-dated by its gift" (donor_pointer_source)'),
          ('dates.notice', at['notice'], 'lines from 48-hour notices (allocation_type notice)'),
          ('dates.conduit', at['conduit'] + at['conduit_conflict'], 'lines from a conduit\'s report (allocation_type conduit or conduit_conflict)'),
          ('dates.before2025', at['before2025'], 'lines dated before 2025 (allocation_type before2025)'),
          ('dates.weekend', sum(1 for d in days if datetime.date.fromisoformat(d).weekday() >= 5), 'lines dated on a Saturday or a Sunday')]
    for j, (name, keep) in enumerate((('without_shares_conduits_notices', lambda i: G[i]['allocation_type'] not in NOT_SCHEDULE_A),
                                      ('without_days_of_5plus', lambda i: md[(members[i], days[i])] < 5))):
        ix = [i for i in range(len(G)) if keep(i)]
        gg, mm, dd, mo = ([X[i] for i in ix] for X in (givers, members, days, months))
        ob = same_day(gg, mm, dd)
        o = runs(gg, mm, dd, mo, LESS_SEED + j)
        L += [(f'{name}.lines', len(ix), f'{name}: lines'), (f'{name}.observed', ob, f'{name}: lines that share member and day with another giver'),
              (f'{name}.shuffle_mean', f'{statistics.mean(o):.1f}', f'{name}: mean of 1,000 shuffles, seed {LESS_SEED + j}'),
              (f'{name}.shuffle_max', max(o), f'{name}: highest of the 1,000 shuffles'),
              (f'{name}.ratio', f'{ob / statistics.mean(o):.2f}', f'{name}: observed over the mean')]
    L.append(('member_days_5plus', sum(1 for v in md.values() if v >= 5), 'member-days of five or more givers'))
    L.append(('member_days_all', len(md), 'member-days on which a member received such a gift (one or more givers)'))
    gv = collections.defaultdict(set)
    for g, m, d in zip(givers, members, days):
        gv[(m, d)].add(g)
    L.append(('household.member_days', sum(1 for v in gv.values() if len(v) >= 2 and len({x.split(',')[0] for x in v}) < len(v)),
              'member-days of two or more givers on which two givers share a family name (the part of name_on_cards before the comma)'))
    keys = collections.Counter(tuple(g[c] for c in ('filing_file', 'filing_line_no', 'filing_tran', 'donor_filing_file', 'donor_filing_tran',
                                                   'member_key', 'date', 'usd', 'name_on_cards')) for g in G)
    L.append(('repeat_lines', sum(c - 1 for c in keys.values() if c > 1),
              'lines whose filing pointers, member, date, amount and giver all repeat another line'))
    order = sorted((k for k, v in md.items() if v >= 5), key=lambda k: (-md[k], k[1], k[0]))
    for r, k in enumerate(order, 1):
        ats = sorted({G[i]['allocation_type'] or 'Schedule A' for i in cell[k]})
        L += [(f'big{r}.member_day', f'{k[0]} {k[1]}', f'the member-day ranked {r}'),
              (f'big{r}.weekday', datetime.date.fromisoformat(k[1]).strftime('%A'), f'its day of the week'),
              (f'big{r}.date_from', '; '.join(ats), 'where its lines\' dates come from (allocation_type; Schedule A where empty)'),
              (f'big{r}.donor_filing_lines', '; '.join(sorted({G[i]['donor_filing_line'] or 'none' for i in cell[k]})), 'the report lines its lines point to (donor_filing_line)'),
              (f'big{r}.receiving_committee_ids', '; '.join(sorted({G[i]['filing_committee_id'] for i in cell[k]})), 'the committee whose report holds its lines (filing_committee_id)')]
    # the study's second count (data/controls/employee_lines): the other 20 employers' employees, gifts of $1,000 or more, 2025 on.
    # Lines whose giver_id is one of the main count's own givers (every amount) are left out: the second count files some of
    # their gifts under another employer.
    # Read twice: every gift (ids others_all.*) and gifts of $1,000 or more (ids others.*), the same own givers left out.
    c25 = collections.defaultdict(set)
    for g, m, d in zip(givers, members, days):
        if d >= '2025-01-01':
            c25[(m, d)].add(g)
    for pre, least, word in (('others_all', None, 'every gift'), ('others', LARGE_USD, 'gifts of $1,000 or more')):
        od, om = collections.Counter(), collections.Counter()
        cos, own_lines, own_givers = set(), collections.Counter(), set()
        for p in sorted(glob.glob(str(R / 'data' / 'controls' / 'employee_lines' / 'part-*.tsv'))):
            for r in csv.DictReader(open(p, newline=''), delimiter='\t'):
                if r['channel'] != 'employees' or r['company'] == 'anthropic' or r['date'] < '2025-01-01':
                    continue
                try:
                    usd = float(r['dollars'])
                    datetime.date.fromisoformat(r['date'])
                except ValueError:
                    continue
                if least is not None and usd < least:
                    continue
                if r['giver_id'].strip().upper() in own:
                    own_lines[r['company']] += 1
                    own_givers.add(r['giver_id'].strip().upper())
                    continue
                od[(r['member_key'], r['date'])] += 1
                om[(r['member_key'], r['date'][:7])] += 1
                cos.add(r['company'])
        L += [(f'{pre}.employers', len(cos), f'other employers in the second count ({word})'),
              (f'{pre}.own_lines', sum(own_lines.values()), f'second-count lines ({word}), 2025 on, under another employer, whose giver is one of the main count\'s givers: left out'),
              (f'{pre}.own_givers', len(own_givers), 'the main count\'s givers among them'),
              (f'{pre}.own_lines_by_company', '; '.join(f'{k} {v}' for k, v in sorted(own_lines.items())), 'those lines by the employer the second count files them under')]
        for tag, test in (('two_plus', lambda n: n >= 2), ('three_plus', lambda n: n >= 3), ('one', lambda n: n == 1)):
            ob = ex = anyo = k2 = 0
            for (m, d), gs in c25.items():
                if not test(len(gs)):
                    continue
                k2 += 1
                o = od.get((m, d), 0)
                ob += o
                anyo += 1 if o else 0
                ex += om.get((m, d[:7]), 0) / calendar.monthrange(int(d[:4]), int(d[5:7]))[1]
            L += [(f'{pre}.{tag}.member_days', k2, f'member-days, 2025 on, of {tag.replace("_", " ")} givers of the main count'),
                  (f'{pre}.{tag}.lines', ob, f'{word} from the other employers\' employees to the same member on those member-days'),
                  (f'{pre}.{tag}.expected', f'{ex:.2f}', 'expected from each member\'s own month (that member\'s such gifts in the month over its days)'),
                  (f'{pre}.{tag}.days_with_any', anyo, 'of those member-days, how many have any such gift')]
    # how the counted lines fall: a giver's second line, giver-member-days
    gmd = collections.Counter(zip(givers, members, days))
    cnt_lines = [i for i in range(len(G)) if md[(members[i], days[i])] >= 2]
    L += [('lines.giver_member_days', len(gmd), 'giver-member-days the lines make'),
          ('lines.second_lines', len(G) - len(gmd), 'lines that are a giver\'s second or later line to that member that day'),
          ('count.giver_member_days', len({(givers[i], members[i], days[i]) for i in cnt_lines}), 'giver-member-days the counted lines make'),
          ('count.second_lines', len(cnt_lines) - len({(givers[i], members[i], days[i]) for i in cnt_lines}), 'counted lines that are a giver\'s second or later line to that member that day'),
          ('one_giver.second_lines', sum(1 for i in range(len(G)) if md[(members[i], days[i])] == 1) - sum(1 for k in md if md[k] == 1),
           'lines on member-days of one giver that are that giver\'s second or later line')]
    # where each date points
    dl = [g['donor_filing_line'] for g in G]
    L += [('dates.schedule_a.sa11ai', sum(1 for g, x in zip(G, dl) if g['allocation_type'] == '' and x.startswith('SA11AI')), 'no allocation_type, pointing to a line SA11AI of the receiving committee\'s report'),
          ('dates.schedule_a.sa11c', sum(1 for g, x in zip(G, dl) if g['allocation_type'] == '' and x.startswith('SA11C')), 'no allocation_type, pointing to a line SA11C'),
          ('dates.schedule_a.no_pointer', sum(1 for g, x in zip(G, dl) if g['allocation_type'] == '' and x == ''), 'no allocation_type and no filing pointer (donor_pointer_source "pack row")'),
          ('dates.notice_first', min(g['date'] for g in G if g['allocation_type'] == 'notice'), 'the earliest date of a notice line'),
          ('dates.notice_last', max(g['date'] for g in G if g['allocation_type'] == 'notice'), 'the latest date of a notice line'),
          ('who.employer', sum(1 for g in G if 'ANTHROPIC' in g['employer_as_filed'].upper()), 'lines whose employer as filed holds "Anthropic"'),
          ('who.occupation_only', sum(1 for g in G if 'ANTHROPIC' in g['occupation_as_filed'].upper() and 'ANTHROPIC' not in g['employer_as_filed'].upper()), 'lines with "Anthropic" in the occupation field only'),
          ('who.neither', sum(1 for g in G if 'ANTHROPIC' not in (g['employer_as_filed'] + g['occupation_as_filed']).upper()), 'lines whose employer and occupation as filed hold neither (a misspelling or an empty field)'),
          ('repeat_same_gift', sum(c - 1 for c in collections.Counter((g['name_on_cards'].strip().upper(), g['member_key'], g['committee'], g['date'], g['usd']) for g in G).values() if c > 1),
           'lines that repeat another line\'s giver, member, committee, day and amount under other filing pointers'),
          ('household.family_names_two_givers', sum(1 for v in collections.Counter(x.split(',')[0] for x in set(givers)).values() if v >= 2), 'family names carried by two or more givers')]
    return L


def _givers_by_date(days, givers):
    out = collections.defaultdict(set)
    for d, g in zip(days, givers):
        out[d].add(g)
    return out


def write(p, head, rows):
    if p.exists():
        sys.exit(f'refused: {p} exists')
    with open(p, 'x', newline='') as f:
        f.write('\t'.join(head) + '\n')
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')


def main():
    ap = argparse.ArgumentParser()
    here = Path(__file__).resolve().parent.parent
    ap.add_argument('--folder', default=str(here))
    ap.add_argument('--repo', default=str(here.parent.parent))
    a = ap.parse_args()
    F, R = Path(a.folder), Path(a.repo)
    G = load(R)
    GA = [g for g in G if float(g['usd']) >= LARGE_USD]
    givers = [g['name_on_cards'].strip().upper() for g in G]
    members = [g['member_key'] for g in G]
    days = [g['date'] for g in G]
    months = [d[:7] for d in days]
    obs = same_day(givers, members, days)
    sims = runs(givers, members, days, months, SEED)
    ga = [g['name_on_cards'].strip().upper() for g in GA]
    ma = [g['member_key'] for g in GA]
    da = [g['date'] for g in GA]
    obs_all = same_day(ga, ma, da)
    sims_all = runs(ga, ma, da, [d[:7] for d in da], SEED)
    cell = collections.defaultdict(list)
    for i, (m, d) in enumerate(zip(members, days)):
        cell[(m, d)].append(i)
    md = {k: len({givers[i] for i in v}) for k, v in cell.items()}
    usd = collections.Counter()
    for g, x in zip(givers, G):
        usd[g] += float(x['usd'])
    tot = sum(usd.values())
    top = sorted(usd.values(), reverse=True)
    C = [
        ('lines', len(G), 'gift lines in the table'),
        ('givers', len(set(givers)), 'givers by name_on_cards'),
        ('members', len(set(members)), 'members by member_key'),
        ('usd_total', f'{tot:.2f}', 'the dollars of all lines'),
        ('first_date', min(days), 'the earliest date in the table'),
        ('last_date', max(days), 'the latest date in the table'),
        ('observed', obs, 'lines that share member and day with a line of another giver'),
        ('observed_pct', f'{100 * obs / len(G):.1f}', 'the same, as a share of all lines (per cent)'),
        ('member_days_2plus', sum(1 for v in md.values() if v >= 2), 'member-days with two or more givers'),
        ('member_days_3plus', sum(1 for v in md.values() if v >= 3), 'member-days with three or more givers'),
        ('dates_2plus', len({k[1] for k, v in md.items() if v >= 2}), 'calendar dates on which the member-days with two or more givers fall'),
        ('dates_3plus', len({k[1] for k, v in md.items() if v >= 3}), 'calendar dates on which the member-days with three or more givers fall'),
        ('dates_all', len(set(days)), 'calendar dates on which the lines fall'),
        ('dates_5plus', len({k[1] for k, v in md.items() if v >= 5}), 'calendar dates on which the member-days with five or more givers fall'),
        ('dates_any_5plus', sum(1 for gs in _givers_by_date(days, givers).values() if len(gs) >= 5), 'calendar dates on which five or more givers gave, to any member'),
        ('runs', RUNS, 'shuffled calendars'),
        ('seed', SEED, 'the seed of the shuffled calendars'),
        ('shuffle_mean', f'{statistics.mean(sims):.1f}', 'the mean count of the shuffled calendars'),
        ('shuffle_min', min(sims), 'the lowest count of the shuffled calendars'),
        ('shuffle_max', max(sims), 'the highest count of the shuffled calendars'),
        ('runs_at_or_above', sum(1 for x in sims if x >= obs), 'shuffled calendars with a count at or above the observed'),
        ('ratio', f'{obs / statistics.mean(sims):.2f}', 'observed over the mean of the shuffled calendars'),
        ('large.min_usd', int(LARGE_USD), 'the least amount of a large gift (a line\'s own amount)'),
        ('large.lines', len(GA), 'lines of $1,000 or more'),
        ('large.observed', obs_all, 'on the lines of $1,000 or more only: lines that share member and day with such a line of another giver'),
        ('large.shuffle_mean', f'{statistics.mean(sims_all):.1f}', 'on the lines of $1,000 or more only: the mean of 1,000 shuffles, the same seed'),
        ('top5_pct', f'{100 * sum(top[:5]) / tot:.1f}', 'share of the dollars given by the five largest givers (per cent)'),
        ('top20_pct', f'{100 * sum(top[:20]) / tot:.1f}', 'share of the dollars given by the twenty largest givers (per cent)'),
    ]
    rec = F / 'record'
    rec.mkdir(exist_ok=True)
    write(rec / 'count.tsv', ['id', 'value', 'what'], C)
    write(rec / 'shuffled_runs.tsv', ['run', 'lines_sharing_member_and_day'], [(i + 1, x) for i, x in enumerate(sims)])
    rows = []
    for s in OTHER_SEEDS:
        o = runs(givers, members, days, months, s)
        rows.append((s, RUNS, f'{statistics.mean(o):.1f}', min(o), max(o), sum(1 for x in o if x >= obs)))
    write(rec / 'other_seeds.tsv', ['seed', 'runs', 'mean', 'lowest', 'highest', 'runs_at_or_above_observed'], rows)
    rows = []
    for j, kind in enumerate(sorted(set(x['kind'] for x in G))):
        ix = [i for i, x in enumerate(G) if x['kind'] == kind]
        gg, mm, dd, mo = ([L[i] for i in ix] for L in (givers, members, days, months))
        ob = same_day(gg, mm, dd)
        o = runs(gg, mm, dd, mo, KIND_SEED + j)
        rows.append((kind, len(ix), len(set(gg)), ob, f'{statistics.mean(o):.1f}', max(o), sum(1 for x in o if x >= ob),
                     f'{ob / statistics.mean(o):.2f}', KIND_SEED + j))
    write(rec / 'by_kind.tsv', ['kind', 'lines', 'givers', 'observed', 'shuffle_mean', 'shuffle_max', 'runs_at_or_above', 'ratio', 'seed'], rows)
    rows = []
    order = sorted((k for k, v in md.items() if v >= 3), key=lambda k: (-md[k], k[1], k[0]))
    for r, k in enumerate(order, 1):
        for i in sorted(cell[k], key=lambda i: (G[i]['kind'], G[i]['committee'], G[i]['usd'], int(G[i]['seq']))):
            rows.append((r, k[0], k[1], md[k], len(cell[k]), G[i]['seq'], G[i]['usd'], G[i]['kind'], G[i]['committee']))
    write(rec / 'largest_days.tsv', ['rank', 'member_key', 'date', 'givers', 'lines', 'seq', 'usd', 'kind', 'committee'], rows)
    L = limits(G, givers, members, days, months, obs, md, cell, R, set(givers))
    write(rec / 'limits.tsv', ['id', 'value', 'what'], L)
    print(f'count: {len(G)} lines, {obs} share member and day with another giver; shuffled mean {statistics.mean(sims):.1f}, '
          f'lowest {min(sims)}, highest {max(sims)}, {sum(1 for x in sims if x >= obs)} of {RUNS} at or above')


if __name__ == '__main__':
    main()
