"""Checks this folder against itself and against figures/SD1-same-day-shuffle/ beside it:
1. Each bar of record/bars.tsv that the same-day figure also counts equals that folder's record.tsv cell for cell (every gift: lines,
   givers, count, the shuffles' mean, lowest and highest, the runs at or above, the ratio, the seed; each kind of committee: lines,
   givers, count, mean, highest, runs at or above and ratio, as that folder's record.tsv gives them; the two counts without some lines: lines, count, mean and highest; the lines of $1,000 or more: lines, count, mean).
2. The bars of figure.html, read from the page's own drawing (each bar's height and its foot), stand on the axis line at 0, and each bar's
   height over the axis's unit (the grey bar's height, the average shuffle's count over itself) equals the ratio record/bars.tsv gives.
3. elements.tsv is record/strings.tsv filled from the record, text for text.
4. Every number and date written in digits in LIMITS.md and elements.tsv is printed by a row of record.tsv or of the same-day figure's
   record.tsv, or is one of the few named in ALLOWED with its reason.
Then planted faults, each of which must be rejected. Usage: python3 -I -B build/check.py [--folder <this folder>]
Prints a last line PASS or FAIL; reads only.
"""
import argparse
import re
import sys
from pathlib import Path

NUM = re.compile(r'\$?[0-9][0-9,]*(?:\.[0-9]+)?%?')
ISO = re.compile(r'20[0-9]{2}-[0-9]{2}-[0-9]{2}')
DATE = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, 20[0-9]{2}')
ALLOWED = {  # numbers LIMITS.md prints that are not counts, each with its reason (only those a row of a record does not print)
    '2025': 'a calendar year', '2026': 'a calendar year', '48': 'the name of a 48-hour notice',
    '1': 'seeds 1 to 10, and the 1 of the folder name SD1-same-day-shuffle', 'Nov. 26, 2026': 'the study\'s members (METHODS.md)',
    '30': 'Sept. 30, the last day of the third calendar quarter', '256': 'in the name sha256',
}
SAME = {  # a cell of record/bars.tsv: the same-day figure's record.tsv id
    'main': {'lines': 'lines', 'count': 'observed', 'shuffle_mean': 'shuffle_mean', 'shuffle_min': 'shuffle_min', 'shuffle_max': 'shuffle_max',
             'runs_at_or_above': 'runs_at_or_above', 'ratio': 'ratio', 'seed': 'seed', 'givers': 'givers'},
    'no_shares': {k: f'without_shares_conduits_notices.{v}' for k, v in (('lines', 'lines'), ('count', 'observed'), ('shuffle_mean', 'shuffle_mean'), ('shuffle_max', 'shuffle_max'), ('ratio', 'ratio'))},
    'no_big6': {k: f'without_days_of_5plus.{v}' for k, v in (('lines', 'lines'), ('count', 'observed'), ('shuffle_mean', 'shuffle_mean'), ('shuffle_max', 'shuffle_max'), ('ratio', 'ratio'))},
    'large': {'lines': 'large.lines', 'count': 'large.observed', 'shuffle_mean': 'large.shuffle_mean'},
}
KIND = {'campaign': 'campaign_committee', 'joint': 'joint_fundraising_committee', 'leadership': 'leadership_PAC'}


def tsv_text(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def tsv(p):
    return tsv_text(Path(p).read_text())


def against_same_day(bars, other):
    e = []
    for b in bars:
        pairs = dict(SAME.get(b['bar'], {}))
        if b['bar'] in KIND:
            k = KIND[b['bar']]
            pairs = {c: f'kind.{k}.{v}' for c, v in (('lines', 'lines'), ('givers', 'givers'), ('count', 'observed'), ('shuffle_mean', 'shuffle_mean'),
                                                     ('shuffle_max', 'shuffle_max'), ('runs_at_or_above', 'runs_at_or_above'), ('ratio', 'ratio'))}
        for c, oid in pairs.items():
            if oid not in other:
                e.append(f'bars.tsv {b["bar"]}.{c}: the same-day figure has no row {oid}')
            elif other[oid]['value'] != b[c]:
                e.append(f'bars.tsv {b["bar"]}.{c} is {b[c]}, the same-day figure\'s {oid} is {other[oid]["value"]}')
    if not any(b['bar'] in SAME or b['bar'] in KIND for b in bars):
        e.append('bars.tsv: no bar compared')
    return e


def geometry(html, bars):
    e = []
    R = {b['bar']: b['ratio'] for b in bars}
    rects = re.findall(r'<rect data-bar="([a-z_]+)" data-ratio="([0-9.]+)" x="([0-9.]+)" y="([0-9.]+)" width="([0-9.]+)" height="([0-9.]+)"', html)
    base = re.search(r'<line data-axis="base" x1="[0-9.]+" x2="[0-9.]+" y1="([0-9.]+)"', html)
    D = {r[0]: [float(x) for x in r[2:]] for r in rects}
    if not base or set(D) != {'shuffle', 'main'}:
        return ['figure.html: the axis line at 0 or the two bars are not found']
    y0 = float(base.group(1))
    unit = D['shuffle'][3]   # the grey bar: the average shuffle's count over itself, 1.0
    for bid, (x, y, w, h) in D.items():
        if abs(y + h - y0) > 0.01:
            e.append(f'figure.html: the bar {bid} does not stand on the axis line at 0')
    if abs(D['main'][3] / unit - float(R['main'])) > 0.005:
        e.append(f'figure.html: the red bar is {D["main"][3] / unit:.3f} grey bars high, the record\'s ratio is {R["main"]}')
    if abs(y0 - D['shuffle'][1] - unit) > 0.01:
        e.append('figure.html: the grey bar is not one unit high')
    return e


def number_faults(text, printed, where):
    e = []
    t = DATE.sub(lambda m: '' if m.group(0) in printed or m.group(0) in ALLOWED else f' BADDATE[{m.group(0)}] ', text)
    e += [f'{where}: the date {m} is not a row of a record' for m in re.findall(r'BADDATE\[([^]]+)\]', t)]
    t = re.sub(r'BADDATE\[[^]]+\]', '', t)
    t = ISO.sub(lambda m: '' if m.group(0) in printed or m.group(0) in ALLOWED else f' {m.group(0)} ', t)
    e += [f'{where}: the date {m} is not a row of a record' for m in ISO.findall(t)]
    t = ISO.sub('', t)
    for m in NUM.finditer(t):
        tok = m.group(0).rstrip('.,')
        if tok in printed or tok.rstrip('%') in printed or tok in ALLOWED:
            continue
        e.append(f'{where}: {tok!r} is not printed by a row of a record')
    return e


def checks(F, other, bars_text=None, html=None, limits=None, elements=None):
    bars = tsv_text(bars_text if bars_text is not None else (F / 'record' / 'bars.tsv').read_text())
    e = against_same_day(bars, other)
    e += geometry(html if html is not None else (F / 'figure.html').read_text(), bars)
    els = tsv_text(elements if elements is not None else (F / 'elements.tsv').read_text())
    C = {f'{b["bar"]}.{k}': v for b in bars for k, v in b.items()} | {r['id']: r['value'] for r in tsv(F / 'record' / 'cells.tsv')}
    rec = tsv(F / 'record.tsv')
    P = {r['id']: r['printed'] for r in rec}
    for s in tsv(F / 'record' / 'strings.tsv'):
        text = re.sub(r'\{([a-z0-9_.]+)\}', lambda m: P.get(m.group(1), '?'), s['frame'])
        got = [r['text'] for r in els if r['element_id'] == s['element_id']]
        if got != [text]:
            e.append(f'elements.tsv {s["element_id"]}: not the string filled from the record')
    printed = set()
    for r in rec + list(other.values()):
        printed |= {r['printed'], r['value']}
    e += number_faults(limits if limits is not None else (F / 'LIMITS.md').read_text(), printed, 'LIMITS.md')
    for r in els:
        e += number_faults(r['text'], printed, f'elements.tsv {r["element_id"]}')
    return e, bars, C


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    o = F.parent / 'SD1-same-day-shuffle' / 'record.tsv'
    if not o.exists():
        print(f'check: the same-day figure\'s record.tsv is not beside this folder ({o.parent.name}/record.tsv)')
        print('check: FAIL')
        sys.exit(1)
    other = {r['id']: r for r in tsv(o)}
    e, bars, C = checks(F, other)
    print(f'check: {len(bars)} bars against the same-day figure\'s record, the two drawn bars against the record, elements.tsv against '
          f'the strings, the numbers of LIMITS.md and elements.tsv: {len(e)} faults')
    for x in e:
        print('  FAULT', x)
    bt, html, lim, el = ((F / n).read_text() for n in ('record/bars.tsv', 'figure.html', 'LIMITS.md', 'elements.tsv'))
    plants = [
        ('a ratio of bars.tsv changed', dict(bars_text=bt.replace('\t2.55\t', '\t2.56\t', 1))),
        ('the red bar drawn shorter', dict(html=re.sub(r'(data-bar="main"[^>]*height=")([0-9.]+)', lambda m: m.group(1) + f'{float(m.group(2)) - 6:.2f}', html, count=1))),
        ('the grey bar lifted off the axis line at 0', dict(html=re.sub(r'(data-bar="shuffle"[^>]*y=")([0-9.]+)', lambda m: m.group(1) + f'{float(m.group(2)) - 20:.2f}', html, count=1))),
        ('a number of LIMITS.md changed', dict(limits=lim.replace('ran from 196 to 286', 'ran from 197 to 286', 1))),
        ('a drawn string changed', dict(elements=el.replace('THE REAL CALENDAR: 454', 'THE REAL CALENDAR: 455', 1))),
    ]
    caught = 0
    for label, kw in plants:
        if list(kw.values())[0] in (bt, html, lim, el):
            sys.exit(f'planted fault cannot be placed: {label}')
        if checks(F, other, **kw)[0]:
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    print(f'planted faults: {caught} of {len(plants)} rejected')
    ok = not e and caught == len(plants)
    print('check:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
