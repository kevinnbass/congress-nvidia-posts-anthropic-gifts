"""A second route for the main counts of this folder, and tests of its texts.
1. Recounts from the study's table, by another route (sorting the lines by member and date and reading the runs): the lines, givers,
   members, the lines that share a member and a date with another giver, the member-days of two and of three or more givers.
2. The 1,000 shuffled calendars: their mean, lowest, highest and the runs at or above the observed count, from record/shuffled_runs.tsv,
   against record/count.tsv; and the first 25 runs dealt again here by code written apart from build/count.py (the same seed, the same
   order of months), each compared with its row.
3. record/largest_days.tsv against the table: every member-day of three or more givers is there and no other, its givers and lines,
   and each line's amount, kind and committee.
3b. The FEC's page in record/fec_page/: its sha256, and its Utah Primary row found again (by a pattern written apart from
   build/make_record.py) equal to the rows FEC.utah_primary and FEC.utah_48h of record.tsv.
4. Every number in LIMITS.md and elements.tsv is printed by a row of record.tsv, or is one of the few named in ALLOWED with its reason.
5. Planted faults, each of which must be rejected.
Usage: python3 -I -B build/check.py [--repo <the repository's top folder; default ../..>] [--folder <this folder>]
Reads only; prints a last line PASS or FAIL.
"""
import argparse
import csv
import random
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
NUM = re.compile(r'\$?[0-9][0-9,]*(?:\.[0-9]+)?%?')
ALLOWED = {  # numbers LIMITS.md prints that are not counts of this folder, each with its reason (every other number is a row of record.tsv)
    '2022-10-30': 'quoted from METHODS.md', '2026-10-29': 'quoted from METHODS.md', '2025': 'a calendar year', '2026': 'a calendar year',
    '48': 'the name of a 48-hour notice', '1': 'seeds 1 to 10', '10': 'seeds 1 to 10',
    'Nov. 26, 2026': 'the study\'s members (METHODS.md)', '30': 'Sept. 30, the last day of the third calendar quarter', '256': 'in the name sha256',
    '06/23/2026': 'the FEC page\'s own printing of Utah\'s primary day (the row FEC.utah_primary)',
}
ISO = re.compile(r'20[0-9]{2}-[0-9]{2}-[0-9]{2}')
DATE = re.compile(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, 20[0-9]{2}')


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def recount(G):
    s = sorted(((g['member_key'], g['date'], g['name_on_cards'].strip().upper()) for g in G))
    shared, md2, md3, i = 0, 0, 0, 0
    while i < len(s):
        j = i
        while j < len(s) and s[j][:2] == s[i][:2]:
            j += 1
        n = len({x[2] for x in s[i:j]})
        if n >= 2:
            shared += j - i
            md2 += 1
        md3 += n >= 3
        i = j
    return {'lines': len(G), 'givers': len({x[2] for x in s}), 'members': len({x[0] for x in s}), 'observed': shared,
            'member_days_2plus': md2, 'member_days_3plus': md3}


def deal(G, seed, n):
    rng = random.Random(seed)
    order, idx = [], {}
    for i, g in enumerate(G):
        k = g['date'][:7]
        if k not in idx:
            idx[k] = []
            order.append(k)
        idx[k].append(i)
    out = []
    for _ in range(n):
        d = [None] * len(G)
        for k in order:
            ds = [G[i]['date'] for i in idx[k]]
            rng.shuffle(ds)
            for i, x in zip(idx[k], ds):
                d[i] = x
        out.append(recount([dict(g, date=x) for g, x in zip(G, d)])['observed'])
    return out


def number_faults(text, printed, where):
    e = []
    t = DATE.sub(lambda m: '' if m.group(0) in printed or m.group(0) in ALLOWED else f' BADDATE[{m.group(0)}] ', text)
    e += [f'{where}: the date {m} is not a row of record.tsv' for m in re.findall(r'BADDATE\[([^]]+)\]', t)]
    t = re.sub(r'BADDATE\[[^]]+\]', '', t)
    t = ISO.sub(lambda m: '' if m.group(0) in printed or m.group(0) in ALLOWED else f' {m.group(0)} ', t)
    e += [f'{where}: the date {m} is not a row of record.tsv' for m in ISO.findall(t)]
    t = ISO.sub('', t)
    for m in NUM.finditer(t):
        tok = m.group(0).rstrip('.,')
        if tok in printed or tok.rstrip('%') in printed or tok in ALLOWED:
            continue
        e.append(f'{where}: {tok!r} is not printed by a row of record.tsv')
    return e


def checks(F, R, count_text=None, limits_text=None):
    e = []
    G = list(csv.DictReader(open(R / 'data' / 'money' / 'frozen_employee_gifts.tsv', newline=''), delimiter='\t'))
    C = {r['id']: r['value'] for r in tsv_text(count_text if count_text is not None else (F / 'record' / 'count.tsv').read_text())}
    rc = recount(G)
    for k, v in rc.items():
        if str(v) != C[k]:
            e.append(f'recount: {k} is {v}, record/count.tsv says {C[k]}')
    runs = [int(r['lines_sharing_member_and_day']) for r in tsv(F / 'record' / 'shuffled_runs.tsv')]
    for k, v in (('runs', len(runs)), ('shuffle_mean', f'{statistics.mean(runs):.1f}'), ('shuffle_min', min(runs)), ('shuffle_max', max(runs)),
                 ('runs_at_or_above', sum(1 for x in runs if x >= rc['observed']))):
        if str(v) != C[k]:
            e.append(f'shuffles: {k} is {v}, record/count.tsv says {C[k]}')
    again = deal(G, int(C['seed']), 25)
    if again != runs[:25]:
        e.append('shuffles: the first 25 runs dealt again here differ from record/shuffled_runs.tsv')
    byk = {}
    for g in G:
        byk.setdefault((g['member_key'], g['date']), []).append(g)
    LD = tsv(F / 'record' / 'largest_days.tsv')
    want = {k: v for k, v in byk.items() if len({g['name_on_cards'].strip().upper() for g in v}) >= 3}
    got = {(r['member_key'], r['date']) for r in LD}
    if got != set(want):
        e.append(f'largest days: {len(got ^ set(want))} member-days of three or more givers differ from the table')
    for r in LD:
        v = want.get((r['member_key'], r['date']), [])
        if r['givers'] != str(len({g['name_on_cards'].strip().upper() for g in v})) or r['lines'] != str(len(v)):
            e.append(f'largest days: {r["member_key"]} {r["date"]}: givers or lines differ from the table')
    if len(LD) != sum(len(v) for v in want.values()):
        e.append('largest days: a line is missing or extra')
    for r in LD:
        hit = [g for g in byk.get((r['member_key'], r['date']), []) if g['seq'] == r['seq']]
        if len(hit) != 1 or hit[0]['usd'] != r['usd'] or hit[0]['kind'] != r['kind'] or hit[0]['committee'] != r['committee']:
            e.append(f'largest days: {r["member_key"]} {r["date"]} line {r["seq"]} is not the table\'s line')
    FP = F / 'record' / 'fec_page'
    import hashlib
    body = (FP / 'body.html').read_text()
    if hashlib.sha256((FP / 'body.html').read_bytes()).hexdigest() != (FP / 'sha256').read_text().split()[0]:
        e.append('the FEC page: its sha256 differs from record/fec_page/sha256')
    rows = re.findall(r'<tr>(.*?)</tr>', body, re.S)
    utah = [re.findall(r'<td>\s*([^<]*?)\s*</td>', x) for x in rows if re.search(r'>Utah\s+Primary</a>', x)]
    REC = {r['id']: r['value'] for r in tsv(F / 'record.tsv')}
    if len(utah) != 1 or utah[0][0] != '/'.join(REC.get('FEC.utah_primary', '--').split('-')[1:] + REC.get('FEC.utah_primary', '--').split('-')[:1]) or utah[0][-1] != REC.get('FEC.utah_48h'):
        e.append(f'the FEC page: its Utah Primary row {utah} differs from record.tsv')
    printed = set()
    for r in tsv(F / 'record.tsv'):
        printed |= {r['printed'], r['value']}
    lt = limits_text if limits_text is not None else (F / 'LIMITS.md').read_text()
    e += number_faults(lt, printed, 'LIMITS.md')
    for r in tsv(F / 'elements.tsv'):
        e += number_faults(r['text'], printed, f'elements.tsv {r["element_id"]}')
    return e, again


def tsv_text(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(HERE))
    ap.add_argument('--repo', default=str(HERE.parent.parent))
    a = ap.parse_args()
    F, R = Path(a.folder), Path(a.repo)
    e, again = checks(F, R)
    print(f'check: recounts by sorting, the shuffles\' summary, the first {len(again)} runs dealt again, the largest days, the FEC page\'s Utah row, the numbers of LIMITS.md and elements.tsv: {len(e)} faults')
    for x in e:
        print('  FAULT', x)
    ct, lt = (F / 'record' / 'count.tsv').read_text(), (F / 'LIMITS.md').read_text()
    C0 = {r['id']: r['value'] for r in tsv_text(ct)}
    m = re.search(r'against a mean of ([0-9]+)\.([0-9])', lt)
    plants = [('a recount', ct.replace(f"observed\t{C0['observed']}\t", f"observed\t{int(C0['observed']) + 1}\t", 1), lt),
              ('the highest shuffle', ct.replace(f"shuffle_max\t{C0['shuffle_max']}\t", f"shuffle_max\t{int(C0['shuffle_max']) - 1}\t", 1), lt),
              ('a number in LIMITS.md', ct, lt.replace(m.group(0), f'against a mean of {m.group(1)}.{m.group(2)}7', 1)),
              ('a date in LIMITS.md', ct, lt.replace('June 18, 2026', 'June 19, 2026', 1))]
    caught = 0
    for label, c2, l2 in plants:
        if c2 == ct and l2 == lt:
            sys.exit(f'planted fault cannot be placed: {label}')
        if checks(F, R, c2, l2)[0]:
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    print(f'planted faults: {caught} of {len(plants)} rejected')
    ok = not e and caught == len(plants)
    print('check:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
