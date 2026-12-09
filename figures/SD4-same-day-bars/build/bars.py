"""Counts the bars of the picture from the study's public table data/money/frozen_employee_gifts.tsv (the main count: one line per
gift), with the counting and the shuffle of build/count.py (its same_day() and runs(), its seeds). A bar is a set of gift lines; its
count is how many of them share a member and a day with a line of another giver of the same set; its shuffle is 1,000 calendars with the
days dealt out again among the set's lines of each calendar month; its ratio is the count over the shuffles' mean. Writes into record/:
  bars.tsv    one row a bar: every line; each kind of committee alone; without the lines of shares, conduit reports and 48-hour
              notices; without the member-days of five or more givers; the lines of $1,000 or more alone. For each: lines, givers, the
              count, the shuffles' mean (and whole), lowest and highest, each over the mean, the runs at or above the count, the ratio
              and the seed
  cells.tsv   the other cells the drawn texts use (lines, givers, members, the latest date, the conduit lines, the runs)
and record.tsv in this folder: every cell of the two tables as one row (id, kind, value, printed, what, source), the rows the drawn
texts, LIMITS.md and claims.tsv rest on.
Usage: python3 -I -B build/bars.py [--repo <the repository's top folder; default ../..>] [--folder <this folder>]
Refuses a file that exists; removes nothing.
"""
import argparse
import datetime
import importlib.util
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('count', HERE / 'count.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

MONTHS = ('Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.')
KIND_OF = {'ratio': 'ratio', 'min_over_mean': 'ratio', 'max_over_mean': 'ratio', 'seed': 'seed', 'shuffle_mean': 'mean',
           'shuffle_mean_whole': 'mean'}
KINDS = {'campaign committee': 'campaign', 'joint fundraising committee': 'joint', 'leadership PAC': 'leadership'}


def printed(v, key=''):
    """A cell as the texts print it: a whole number with commas, a seed without them, the latest date as a date, every other cell as it stands."""
    v = str(v)
    if key == 'last_date':
        d = datetime.date.fromisoformat(v)
        return f'{MONTHS[d.month - 1]} {d.day}, {d.year}'
    if key == 'seed':
        return v
    return f'{int(v):,}' if v.isdigit() else v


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
        rows.append((bid, what, len(ix), len(set(gg)), ob, f'{mean:.1f}', f'{mean:.0f}', min(o), max(o), f'{min(o) / mean:.2f}',
                     f'{max(o) / mean:.2f}', sum(1 for x in o if x >= ob), f'{ob / mean:.2f}', seed))

    every = list(range(len(G)))
    bar('main', 'every line', every, C.SEED)
    for j, k in enumerate(sorted(set(x['kind'] for x in G))):
        bar(KINDS[k], f'the lines to a {k} alone, with their own shuffle', [i for i in every if G[i]['kind'] == k], C.KIND_SEED + j)
    bar('no_shares', 'without the lines of shares, conduit reports and 48-hour notices', [i for i in every if G[i]['allocation_type'] not in C.NOT_SCHEDULE_A],
        C.LESS_SEED)
    bar('no_big6', 'without the member-days of five or more givers', [i for i in every if md[(members[i], days[i])] < 5], C.LESS_SEED + 1)
    bar('large', 'the lines of $1,000 or more alone (a line\'s own amount)', [i for i in every if float(G[i]['usd']) >= C.LARGE_USD], C.SEED)
    rec = F / 'record'
    rec.mkdir(exist_ok=True)
    head = ['bar', 'what', 'lines', 'givers', 'count', 'shuffle_mean', 'shuffle_mean_whole', 'shuffle_min', 'shuffle_max',
            'min_over_mean', 'max_over_mean', 'runs_at_or_above', 'ratio', 'seed']
    write(rec / 'bars.tsv', head, rows)
    at = [g['allocation_type'] for g in G]
    cells = [('lines', len(G), 'gift lines in the table'), ('givers', len(set(givers)), 'givers by name_on_cards'),
             ('members', len(set(members)), 'members by member_key'), ('last_date', max(days), 'the latest date in the table'),
             ('conduit', sum(1 for x in at if x in ('conduit', 'conduit_conflict')), 'lines from a conduit\'s report'),
             ('member_days_5plus', sum(1 for v in md.values() if v >= 5), 'member-days of five or more givers'),
             ('runs', C.RUNS, 'shuffled calendars of each bar')]
    write(rec / 'cells.tsv', ['id', 'value', 'what'], cells)
    src = 'the study\'s data/money/frozen_employee_gifts.tsv, counted by build/bars.py with build/count.py'
    flat = []
    for r in rows:
        for k, v in zip(head[2:], r[2:]):
            flat.append((f'{r[0]}.{k}', KIND_OF.get(k, 'count'), v, printed(v, k), f'{k} of the bar {r[0]}: {r[1]}', src))
    for k, v, w in cells:
        flat.append((k, 'date' if k == 'last_date' else 'count', v, printed(v, k), w, src))
    flat.append(('grey.ratio', 'ratio', '1.0', '1.0', 'the grey bar: the average shuffle\'s count over itself', 'build/bars.py'))
    write(F / 'record.tsv', ['id', 'kind', 'value', 'printed', 'what', 'source'], flat)
    for r in rows:
        print('bars:', '\t'.join(str(x) for x in r))


if __name__ == '__main__':
    main()
