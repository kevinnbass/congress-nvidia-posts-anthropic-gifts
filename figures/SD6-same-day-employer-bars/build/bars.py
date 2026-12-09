"""Counts the bars: for each of the study's 21 employers of the second count, the gifts from its employees dated the same day as another
of its employees' gifts to the same member, against 1,000 shuffles of each month's days, on every gift and on gifts of $1,000 or more.

The lines. The study's second count, ../../data/controls/employee_lines/part-*.tsv, in its order, with the rows of
record/lines_went.tsv taken out (each row once, whole) and the rows of record/lines_came.tsv put in at the places
record/lines_came_places.tsv gives (after how many of the kept rows each stands). LIMITS.md says which gifts reported twice are taken
out this way and which stay. The order matters: the shuffle deals each month's dates in the order of the lines. With --basis published the two files are not applied (the repository's lines as they stand).
A line is counted when its channel is employees, its date is 2025-01-01 or later, its dollars are more than 0 (and, for the
cut of $1,000 or more, at least 1,000) and the study's column gift is 1 (a line refunded in full later carries 0 and is no gift). Lines whose giver_id (upper-cased) is a name_on_cards (upper-cased) of the main count,
../../data/money/frozen_employee_gifts.tsv, are left out of every employer but Anthropic, by giver.
The count. A line shares a member and a day when a line of ANOTHER giver of the same employer to the same member has the same date.
The shuffle. The dates of each calendar month are dealt out again among that month's lines (months in order; Python's
random.Random(seed).shuffle), 1,000 runs; the seed is 121000 (every gift) or 122000 (gifts of $1,000 or more) plus the employer's
place in the alphabet of the company keys, counted from 0.
Writes record/employers.tsv (42 rows: both cuts), record/long_runs.tsv (the longer runs of LONG), record/bars.tsv (the drawn bars: every gift, in order of their unrounded ratio),
record/cells.tsv and record.tsv; with --basis published, record/published.tsv only. Refuses a file that exists. Removes nothing.
Usage: python3 -I -B build/bars.py [--repo <the repository>] [--out <folder>] [--basis mended|published]
"""
import argparse
import collections
import csv
import datetime
import glob
import random
import statistics
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
RUNS = 1000
CUTS = (('all', 'every gift', 0.0, 121000), ('big', 'gifts of $1,000 or more', 1000.0, 122000))
MIN_BIG = 100            # LIMITS.md tables the employers with at least this many lines of $1,000 or more
RED = ('anthropic', 'openai')
# Longer runs on every gift, to show how far the second decimal moves with the seed (LIMITS.md): employer, seed, runs.
# OpenAI's and Anthropic's seeds and runs are those of a later recount of the second count, made by scripts and not in the repository,
# which this code gives again number for number.
LONG = (('openai', 131001, 100000), ('anthropic', 131003, 20000), ('qualcomm', 131019, 100000), ('micron', 131014, 100000))
NAMES = {'openai': 'OpenAI', 'anthropic': 'Anthropic', 'qualcomm': 'Qualcomm', 'broadcom': 'Broadcom', 'comcast': 'Comcast',
         'goldman_sachs': 'Goldman Sachs', 'pfizer': 'Pfizer', 'jpmorgan_chase': 'JPMorgan Chase', 'intel': 'Intel',
         'lockheed_martin': 'Lockheed Martin', 'boeing': 'Boeing', 'att': 'AT&T', 'meta': 'Meta', 'microsoft': 'Microsoft',
         'google': 'Google', 'apple': 'Apple', 'nvidia': 'Nvidia', 'walmart': 'Walmart', 'amazon': 'Amazon', 'amd': 'AMD',
         'micron': 'Micron'}
csv.field_size_limit(10**9)


def q(x, places):
    return str(Decimal(str(x)).quantize(Decimal(places), rounding=ROUND_HALF_UP))


def raw_rows(path):
    """The rows of a table as whole text lines, and its header."""
    t = Path(path).read_text(encoding='utf-8').split('\n')
    return t[0], [x for x in t[1:] if x]


def lines_of(repo, basis):
    parts = sorted(glob.glob(str(repo / 'data' / 'controls' / 'employee_lines' / 'part-*.tsv')))
    if not parts:
        sys.exit('bars: no part-*.tsv in data/controls/employee_lines of the repository')
    head, rows = None, []
    for p in parts:
        h, rs = raw_rows(p)
        if head is not None and h != head:
            sys.exit(f'bars: {p} has another header')
        head = h
        rows += rs
    went = came = 0
    if basis == 'mended':
        hw, w = raw_rows(FOLDER / 'record' / 'lines_went.tsv')
        hc, c = raw_rows(FOLDER / 'record' / 'lines_came.tsv')
        if hw != head or hc != head:
            sys.exit('bars: lines_went.tsv or lines_came.tsv has another header than the second count')
        left = collections.Counter(w)
        kept = []
        for x in rows:
            if left[x]:
                left[x] -= 1
            else:
                kept.append(x)
        if +left:
            sys.exit(f'bars: {sum((+left).values())} rows of lines_went.tsv are not in the second count')
        places = [tuple(int(v) for v in x.split('\t')) for x in raw_rows(FOLDER / 'record' / 'lines_came_places.tsv')[1]]
        if sorted(p[0] for p in places) != list(range(1, len(c) + 1)) or any(b < a for (_, a), (_, b) in zip(places, places[1:])):
            sys.exit('bars: record/lines_came_places.tsv does not place each row of lines_came.tsv once, in order')
        rows, i = [], 0
        for n in range(len(kept) + 1):
            while i < len(places) and places[i][1] == n:
                rows.append(c[places[i][0] - 1])
                i += 1
            if n < len(kept):
                rows.append(kept[n])
        went, came = len(w), len(c)
    cols = head.split('\t')
    return [dict(zip(cols, x.split('\t'))) for x in rows], went, came


def shared(ls, days):
    cell = collections.defaultdict(set)
    for (g, m, _), d in zip(ls, days):
        cell[(m, d)].add(g)
    return sum(1 for (g, m, _), d in zip(ls, days) if len(cell[(m, d)]) > 1)


def deal(days, keys, rng):
    groups = collections.defaultdict(list)
    for i, k in enumerate(keys):
        groups[k].append(i)
    out = [None] * len(days)
    for k in sorted(groups):
        idx = groups[k]
        ds = [days[i] for i in idx]
        rng.shuffle(ds)
        for i, d in zip(idx, ds):
            out[i] = d
    return out


def count(repo, basis):
    main = list(csv.DictReader(open(repo / 'data' / 'money' / 'frozen_employee_gifts.tsv', newline='', encoding='utf-8'), delimiter='\t'))
    own = set(r['name_on_cards'].strip().upper() for r in main)
    rows, went, came = lines_of(repo, basis)
    res = []
    extra = {}
    for cut, cut_name, least, base in CUTS:
        lines = collections.defaultdict(list)
        left = collections.Counter()
        left_g = collections.defaultdict(set)
        not_gift = collections.Counter()
        zero = neg = 0
        for r in rows:
            if r['channel'] != 'employees' or r['date'] < '2025-01-01':
                continue
            try:
                d = datetime.date.fromisoformat(r['date'])
                usd = float(r['dollars'])
            except ValueError:
                continue
            if usd == 0:
                zero += 1
                continue
            if usd < 0:
                neg += 1
                continue
            if usd < least:
                continue
            if r['gift'] != '1':
                not_gift[r['company']] += 1
                continue
            g = r['giver_id'].strip().upper()
            if r['company'] != 'anthropic' and g in own:
                left[r['company']] += 1
                left_g[r['company']].add(g)
                continue
            lines[r['company']].append((g, r['member_key'], d))
        extra[cut] = dict(zero=zero, neg=neg, left=sum(left.values()), left_g=len(set().union(*left_g.values())) if left_g else 0,
                          not_gift=sum(not_gift.values()), not_gift_anthropic=not_gift['anthropic'])
        for i, co in enumerate(sorted(lines)):
            ls = lines[co]
            days = [c.toordinal() for a, b, c in ls]
            keys = [(c.year, c.month) for a, b, c in ls]
            obs = shared(ls, days)
            rng = random.Random(base + i)
            xs = [shared(ls, deal(days, keys, rng)) for _ in range(RUNS)]
            mean = statistics.mean(xs)
            sd = statistics.pstdev(xs)
            res.append(dict(cut=cut, cut_name=cut_name, employer=co, name=NAMES[co], lines=len(ls), givers=len(set(a for a, b, c in ls)),
                            members=len(set(b for a, b, c in ls)), same_day=obs, runs=RUNS, seed=base + i,
                            shuffle_mean=f'{mean:.4f}', shuffle_sd=f'{sd:.4f}', shuffle_lowest=min(xs), shuffle_highest=max(xs),
                            ratio=q(Decimal(obs) / Decimal(f'{mean:.4f}'), '0.01') if mean else 'none',
                            runs_at_or_above=sum(1 for x in xs if x >= obs),
                            sd_above=q((Decimal(obs) - Decimal(f'{mean:.4f}')) / Decimal(f'{sd:.4f}'), '0.1') if sd else 'none',
                            left_out_lines=left.get(co, 0), left_out_givers=len(left_g.get(co, ())), left_out_not_gift=not_gift.get(co, 0)))
            print(f'bars: {basis} {cut} {co}: {obs} of {len(ls)}, mean {mean:.2f}', flush=True)
        if cut == 'all' and basis == 'mended':
            for co, seed, runs in LONG:
                ls = lines[co]
                days = [c.toordinal() for a, b, c in ls]
                keys = [(c.year, c.month) for a, b, c in ls]
                obs = shared(ls, days)
                rng = random.Random(seed)
                xs = [shared(ls, deal(days, keys, rng)) for _ in range(runs)]
                mean = statistics.mean(xs)
                k = sum(1 for x in xs if x >= obs)
                extra.setdefault('long', []).append(dict(
                    employer=co, name=NAMES[co], same_day=obs, runs=runs, seed=seed, shuffle_mean=f'{mean:.3f}',
                    shuffle_sd=f'{statistics.pstdev(xs):.3f}', shuffle_lowest=min(xs), shuffle_highest=max(xs),
                    ratio=q(Decimal(obs) / Decimal(f'{mean:.3f}'), '0.001'),
                    runs_at_or_above=k, share_at_or_above=q(Decimal(k + 1) / Decimal(runs + 1), '0.00001')))
                print(f'bars: {basis} long run {co}: {runs} runs, mean {mean:.3f}, at or above {k}', flush=True)
    return res, extra, went, came


def unrounded(r):
    return Decimal(r['same_day']) / Decimal(r['shuffle_mean'])


def write(p, head, rows):
    with open(p, 'x', encoding='utf-8', newline='') as f:
        f.write('\t'.join(head) + '\n')
        for r in rows:
            f.write('\t'.join(str(r[h]) for h in head) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo')
    ap.add_argument('--out')
    ap.add_argument('--basis', choices=('mended', 'published'), default='mended')
    a = ap.parse_args()
    repo = Path(a.repo) if a.repo else FOLDER.parent.parent
    out = Path(a.out) if a.out else FOLDER
    (out / 'record').mkdir(parents=True, exist_ok=True)
    made = [out / 'record' / 'published.tsv'] if a.basis == 'published' else \
        [out / 'record' / n for n in ('employers.tsv', 'bars.tsv', 'cells.tsv', 'long_runs.tsv')] + [out / 'record.tsv']
    for p in made:
        if p.exists():
            sys.exit(f'refused: {p.name} exists')
    res, extra, went, came = count(repo, a.basis)
    head = ['cut', 'employer', 'name', 'lines', 'givers', 'members', 'same_day', 'runs', 'seed', 'shuffle_mean', 'shuffle_sd',
            'shuffle_lowest', 'shuffle_highest', 'ratio', 'runs_at_or_above', 'sd_above', 'left_out_lines', 'left_out_givers', 'left_out_not_gift']
    if a.basis == 'published':
        write(out / 'record' / 'published.tsv', head, res)
        print(f'bars: wrote record/published.tsv ({len(res)} rows)')
        return
    write(out / 'record' / 'employers.tsv', head, res)
    write(out / 'record' / 'long_runs.tsv', list(extra['long'][0]), extra['long'])
    E = {(r['cut'], r['employer']): r for r in res}
    bars = []
    for cut, cut_name, least, base in CUTS[:1]:   # the picture draws every gift only; the cut of $1,000 or more stands in LIMITS.md
        rs = [r for r in res if r['cut'] == cut]
        rs.sort(key=lambda r: (-unrounded(r), r['name']))
        for i, r in enumerate(rs, 1):
            mean1 = q(Decimal(r['shuffle_mean']), '0.1')
            bars.append(dict(bar=f'{cut}.{r["employer"]}', cut=cut_name, place=i, employer=r['employer'], name=r['name'],
                             red='yes' if r['employer'] in RED else 'no', lines=r['lines'], same_day=r['same_day'],
                             shuffle_mean=mean1, runs=r['runs'], at_or_above=r['runs_at_or_above'], ratio=r['ratio'],
                             ratio1=q(Decimal(r['ratio']), '0.1')))
    write(out / 'record' / 'bars.tsv', list(bars[0]), bars)
    first = [b for b in bars if b['cut'] == 'every gift']
    others = [Decimal(b['ratio']) for b in first if b['red'] == 'no']
    zero_others = [b['name'] for b in first if b['red'] == 'no' and b['at_or_above'] == 0]
    sd_rank = sorted((r for r in res if r['cut'] == 'all' and r['sd_above'] != 'none'), key=lambda r: -Decimal(r['sd_above']))
    nd = E[('big', 'openai')]
    cells = [('n_emp', len(first), 'employers on the picture'),
             ('n_other', len(others), 'employers on the picture other than Anthropic and OpenAI'),
             ('other_lo', q(min(others), '0.1'), 'the lowest ratio of those, to one place'),
             ('other_hi', q(max(others), '0.1'), 'the highest ratio of those, to one place'),
             ('n_big', sum(1 for r in res if r['cut'] == 'big' and r['lines'] >= MIN_BIG), 'employers with 100 or more lines of $1,000 or more (LIMITS.md)'),
             ('min_big', MIN_BIG, 'lines of $1,000 or more an employer needs to stand in the table of LIMITS.md'),
             ('runs', RUNS, 'shuffles of each set'),
             ('left_all', extra['all']['left'], 'lines left out of the other employers on every gift: a giver of the main count'),
             ('left_all_g', extra['all']['left_g'], 'givers of those lines'),
             ('left_big', extra['big']['left'], 'the same at $1,000 or more: lines'),
             ('left_big_g', extra['big']['left_g'], 'the same at $1,000 or more: givers'),
             ('zero_lines', extra['all']['zero'], 'lines of $0 left out'),
             ('refund_lines', extra['all']['neg'], 'lines below $0 left out'),
             ('went', went, 'rows of record/lines_went.tsv taken out of the second count'),
             ('came', came, 'rows of record/lines_came.tsv put in'),
             ('not_gift', extra['all']['not_gift'], 'lines of more than $0 (every gift, 21 employers) left out because the column gift is not 1: gifts refunded in full later'),
             ('not_gift_anthropic', extra['all']['not_gift_anthropic'], 'of those, Anthropic\'s'),
             ('zero_reach_others', len(zero_others), 'other employers on the picture whose real count no shuffle reached'),
             ('sd_first', sd_rank[0]['name'], 'the employer whose count stands most standard deviations above its shuffles (every gift)'),
             ('sd_second', sd_rank[1]['name'], 'the next'),
             ('sd_second_value', sd_rank[1]['sd_above'], 'its standard deviations above'),
             ('not_drawn_openai_lines', nd['lines'], 'OpenAI\'s lines of $1,000 or more (under the minimum)'),
             ('not_drawn_openai_same_day', nd['same_day'], 'of those, the count'),
             ('not_drawn_openai_mean', q(Decimal(nd['shuffle_mean']), '0.1'), 'their shuffles\' mean'),
             ('not_drawn_openai_ratio', nd['ratio'], 'their ratio'),
             ('not_drawn_openai_at_or_above', nd['runs_at_or_above'], 'their runs at or above')]
    with open(out / 'record' / 'cells.tsv', 'x', encoding='utf-8') as f:
        f.write('id\tvalue\twhat\n')
        for k, v, w in cells:
            f.write(f'{k}\t{v}\t{w}\n')
    src = "the study's data/controls/employee_lines with record/lines_went.tsv and record/lines_came.tsv applied, counted by build/bars.py"
    with open(out / 'record.tsv', 'x', encoding='utf-8') as f:
        f.write('id\tkind\tvalue\twhat\tsource\n')
        for r in res:
            for h in head[3:]:
                f.write(f'{r["cut"]}.{r["employer"]}.{h}\t{"seed" if h == "seed" else "count"}\t{r[h]}\t{r["name"]}, {r["cut_name"]}: {h}\t{src}\n')
        for k, v, w in cells:
            f.write(f'{k}\tcell\t{v}\t{w}\t{src}\n')
        for r in extra['long']:
            for h in list(r)[2:]:
                f.write(f'long.{r["employer"]}.{h}\t{"seed" if h == "seed" else "count"}\t{r[h]}\t{r["name"]}, every gift, the long run: {h}\t{src}\n')
    print(f'bars: wrote record/employers.tsv ({len(res)} rows), record/bars.tsv ({len(bars)} bars), record/cells.tsv, record.tsv')


if __name__ == '__main__':
    main()
