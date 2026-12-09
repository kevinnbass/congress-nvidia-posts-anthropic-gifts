"""Counts the bars of the picture from the study's public table data/money/frozen_employee_gifts.tsv (the main count: one line per
gift), with the counting and the shuffle of build/count.py (its same_day() and runs(), its seeds). A bar is a set of gift lines; its
count is how many of them share a member and a day with a line of another giver of the same set; its shuffle is 1,000 calendars with the
days dealt out again among the set's lines of each calendar month; its ratio is the count over the shuffles' mean. Writes into record/:
  bars.tsv    one row a bar: every line; each kind of committee alone; without the lines of shares, conduit reports and 48-hour
              notices; without the member-days of five or more givers; the lines of $1,000 or more alone
  cells.tsv   the other cells the drawn texts use (lines, givers, members, the latest date, the conduit lines, the largest days and their
              least number of givers, the runs)
Usage: python3 -I -B build/bars.py [--repo <the repository's top folder; default ../..>] [--folder <this folder>]
Refuses a file that exists; removes nothing.
"""
import argparse
import importlib.util
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('count', HERE / 'count.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

KINDS = {'campaign committee': 'campaign', 'joint fundraising committee': 'joint', 'leadership PAC': 'leadership'}
BIG = 5   # a member-day of this many givers or more is one of the largest days (the rule of build/count.py)


def write(p, head, rows):
    if p.exists():
        sys.exit(f'refused: {p} exists')
    with open(p, 'x', newline='') as f:
        f.write('\t'.join(head) + '\n')
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(HERE.parent))
    ap.add_argument('--repo', default=str(HERE.parent.parent.parent))
    a = ap.parse_args()
    F, R = Path(a.folder), Path(a.repo)
    G = C.load(R)
    givers = [g['name_on_cards'].strip().upper() for g in G]
    members = [g['member_key'] for g in G]
    days = [g['date'] for g in G]
    months = [d[:7] for d in days]
    md = {}
    for m, d, g in zip(members, days, givers):
        md.setdefault((m, d), set()).add(g)
    md = {k: len(v) for k, v in md.items()}
    rows = []

    def bar(bid, what, ix, seed):
        gg, mm, dd, mo = ([X[i] for i in ix] for X in (givers, members, days, months))
        ob = C.same_day(gg, mm, dd)
        o = C.runs(gg, mm, dd, mo, seed)
        mean = statistics.mean(o)
        rows.append((bid, what, len(ix), len(set(gg)), ob, f'{mean:.1f}', f'{mean:.0f}', max(o), sum(1 for x in o if x >= ob),
                     f'{ob / mean:.2f}', seed))

    every = list(range(len(G)))
    bar('main', 'every line', every, C.SEED)
    for j, k in enumerate(sorted(set(x['kind'] for x in G))):
        bar(KINDS[k], f'the lines to a {k} alone, with their own shuffle', [i for i in every if G[i]['kind'] == k], C.KIND_SEED + j)
    bar('no_shares', 'without the lines of shares, conduit reports and 48-hour notices', [i for i in every if G[i]['allocation_type'] not in C.NOT_SCHEDULE_A],
        C.LESS_SEED)
    bar('no_big6', 'without the member-days of five or more givers', [i for i in every if md[(members[i], days[i])] < BIG], C.LESS_SEED + 1)
    bar('large', 'the lines of $1,000 or more alone (a line\'s own amount)', [i for i in every if float(G[i]['usd']) >= C.LARGE_USD], C.SEED)
    rec = F / 'record'
    rec.mkdir(exist_ok=True)
    write(rec / 'bars.tsv', ['bar', 'what', 'lines', 'givers', 'count', 'shuffle_mean', 'shuffle_mean_whole', 'shuffle_max',
                             'runs_at_or_above', 'ratio', 'seed'], rows)
    at = [g['allocation_type'] for g in G]
    cells = [('lines', len(G), 'gift lines in the table'), ('givers', len(set(givers)), 'givers by name_on_cards'),
             ('members', len(set(members)), 'members by member_key'), ('last_date', max(days), 'the latest date in the table'),
             ('conduit', sum(1 for x in at if x in ('conduit', 'conduit_conflict')), 'lines from a conduit\'s report'),
             ('member_days_5plus', sum(1 for v in md.values() if v >= BIG), 'member-days of five or more givers'),
             ('big_day_givers', BIG, 'the least number of givers on a member-day counted among the largest days'),
             ('runs', C.RUNS, 'shuffled calendars of each bar')]
    write(rec / 'cells.tsv', ['id', 'value', 'what'], cells)
    for r in rows:
        print('bars:', '\t'.join(str(x) for x in r))


if __name__ == '__main__':
    main()
