"""A second route for the main counts of this folder, and tests of its texts.
1. Recounts from the study's table, by another route (sorting the lines by member and date and reading the runs): the lines, givers,
   members, the lines that share a member and a date with another giver, the member-days in all and of two, three and five or more
   givers, the calendar dates they fall on, and the calendar dates on which five or more givers gave to any member.
2. The 1,000 shuffled calendars: their mean, lowest, highest and the runs at or above the observed count, from record/shuffled_runs.tsv,
   against record/count.tsv; and the first 25 runs dealt again here by code written apart from build/count.py (the same seed, the same
   order of months), each compared with its row.
3. record/largest_days.tsv against the table: every member-day of three or more givers is there and no other, its givers and lines,
   and each line's amount, kind and committee.
3b. The FEC's page in record/fec_page/: its sha256, and its Utah Primary row found again (by a pattern written apart from
   build/make_record.py) equal to the rows FEC.utah_primary and FEC.utah_48h of record.tsv.
3c. For each row drawn without a calendar fact (the rows rK.fec_state of record.tsv): the page's rows read again by code written apart
   from build/make_record.py; no row of the member's state has a 48-hour notice period that holds the member-day, the state's rows,
   the nearest row and the control row (another state's row whose period holds the day) equal record.tsv; and the same test, with the
   day moved into the nearest row's period, must find a row (planted).
3d. The rows the drawn texts take their words from: row 1's days to Utah's primary day, row 3's next day the last of a quarter, rows 5
   and 6 every line a notice, the committees' names and kinds as the table prints them; the page's footnote on 48-hour notices found
   whole in the page; the page's rows with a period counted, none for South Carolina's or New Mexico's general election.
4. Every number in LIMITS.md is printed by a row of record.tsv, or is one of the few named in ALLOWED with its reason; every number of a
   drawn text of elements.tsv is printed by one of the rows that text rests on (or is in ALLOWED).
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
    shared, md2, md3, md5, mdall, i = 0, 0, 0, 0, 0, 0
    d2, d3, d5 = set(), set(), set()
    while i < len(s):
        j = i
        while j < len(s) and s[j][:2] == s[i][:2]:
            j += 1
        n = len({x[2] for x in s[i:j]})
        if n >= 2:
            shared += j - i
            md2 += 1
            d2.add(s[i][1])
        if n >= 3:
            md3 += 1
            d3.add(s[i][1])
        if n >= 5:
            md5 += 1
            d5.add(s[i][1])
        mdall += 1
        i = j
    byd = {}
    for m, d, g in s:
        byd.setdefault(d, set()).add(g)
    return {'lines': len(G), 'givers': len({x[2] for x in s}), 'members': len({x[0] for x in s}), 'observed': shared,
            'member_days_2plus': md2, 'member_days_3plus': md3, 'dates_2plus': len(d2), 'dates_3plus': len(d3), 'dates_all': len({x[1] for x in s}),
            'member_days_all': mdall, 'member_days_5plus': md5, 'dates_5plus': len(d5), 'dates_any_5plus': sum(1 for v in byd.values() if len(v) >= 5)}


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


def fec_periods(body):
    out = []
    for chunk in body.split('</tr>'):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', chunk, re.S)
        if len(tds) != 6:
            continue
        txt = [' '.join(re.sub(r'<[^>]+>', ' ', x).split()) for x in tds]
        per = re.fullmatch(r'([0-9]{2})/([0-9]{2})/([0-9]{4}) - ([0-9]{2})/([0-9]{2})/([0-9]{4})', txt[5])
        if per:
            a = f'{per.group(3)}-{per.group(1)}-{per.group(2)}'
            b = f'{per.group(6)}-{per.group(4)}-{per.group(5)}'
            out.append((txt[0].split('~')[0].strip(), a, b))
    return out


def fec_state_faults(body, REC, LD, move=False):
    e = []
    P = fec_periods(body)
    for key in sorted(k for k in REC if k.endswith('.fec_state')):
        k = key.split('.')[0]
        rank = k[1:]
        day = next(r['date'] for r in LD if r['rank'] == rank)
        if move:
            day = REC[f'{k}.fec_nearest_first']
        st = REC[key]
        mine = [p for p in P if p[0] == st or p[0].startswith(st + ' ')]
        hold = [p for p in mine if p[1] <= day <= p[2]]
        other = [p for p in P if p not in mine and p[1] <= day <= p[2]]
        if hold:
            e.append(f'the FEC page: {len(hold)} rows of {st} hold {k}\'s day {day}')
        if str(len(mine)) != REC[f'{k}.fec_state_rows'] or str(len(other)) != REC[f'{k}.fec_control_rows']:
            e.append(f'the FEC page: rows of {st} or control rows for {k} differ from record.tsv')
        if not other or (other[0][0], other[0][1], other[0][2]) != (REC[f'{k}.fec_control'], REC[f'{k}.fec_control_first'], REC[f'{k}.fec_control_last']):
            e.append(f'the FEC page: the control row for {k} differs from record.tsv')
        if not any((p[0], p[1], p[2]) == (REC[f'{k}.fec_nearest'], REC[f'{k}.fec_nearest_first'], REC[f'{k}.fec_nearest_last']) for p in mine):
            e.append(f'the FEC page: the nearest row for {k} is not a row of {st}')
    return e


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


def checks(F, R, count_text=None, limits_text=None, elements_text=None):
    e = []
    G = list(csv.DictReader(open(R / 'data' / 'money' / 'frozen_employee_gifts.tsv', newline=''), delimiter='\t'))
    C = {r['id']: r['value'] for r in tsv_text(count_text if count_text is not None else (F / 'record' / 'count.tsv').read_text())}
    LT = {r['id']: r['value'] for r in tsv(F / 'record' / 'limits.tsv')}
    rc = recount(G)
    for k, v in rc.items():
        want = C.get(k, LT.get(k))
        if str(v) != want:
            e.append(f'recount: {k} is {v}, record/count.tsv or record/limits.tsv says {want}')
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
    e += fec_state_faults(body, REC, LD)
    e += fixed_state_rows(F, body)
    e += tied_rows(G, REC, body, {r['id']: r['printed'] for r in tsv(F / 'record.tsv')})
    printed = set()
    PR = {}
    for r in tsv(F / 'record.tsv'):
        printed |= {r['printed'], r['value']}
        PR[r['id']] = r['printed']
    lt = limits_text if limits_text is not None else (F / 'LIMITS.md').read_text()
    e += number_faults(lt, printed, 'LIMITS.md')
    for r in tsv_text(elements_text if elements_text is not None else (F / 'elements.tsv').read_text()):
        own = sorted((PR[i.strip()] for i in r['rests_on'].split(';') if i.strip() in PR), key=len, reverse=True)
        t = r['text']
        for p in own:
            t = t.replace(p, ' ')
        e += number_faults(t, set(), f'elements.tsv {r["element_id"]}')
    return e, again


def fixed_state_rows(F, body):
    """The fixed cells of record/fec_own_state_rows_2026.tsv found again in the page, row for row."""
    e = []
    per = {(p[0], p[1], p[2]) for p in fec_periods(body)}
    for r in tsv(F / 'record' / 'fec_own_state_rows_2026.tsv'):
        a, b = [x.strip() for x in r['48_hour_notices'].split(' - ')]
        iso = lambda x: f'{x[6:10]}-{x[0:2]}-{x[3:5]}'
        if (r['fec_row'], iso(a), iso(b)) not in per:
            e.append(f'the FEC page: the fixed row {r["fec_row"]} is not a row of the page')
    return e


def tied_rows(G, REC, body, PRN):
    """The rows whose printed words the drawn texts take, each made again from the table, the calendar or the page."""
    import datetime
    e = []
    for k in range(1, 7):
        m, d = REC[f'big{k}.member_day'].split()
        L = [g for g in G if g['member_key'] == m and g['date'] == d]
        if PRN.get(f'r{k}.committee_title') != L[0]['committee'].title() or PRN.get(f'r{k}.kind') != L[0]['kind'] or len({(g['committee'], g['kind']) for g in L}) != 1:
            e.append(f'row {k}: its committee or kind differs from the table')
        notice = all(g['allocation_type'] == 'notice' for g in L)
        if (f'r{k}.all_notice' in REC) != notice:
            e.append(f'row {k}: "every line from a 48-hour notice" differs from the table')
        nxt = datetime.date.fromisoformat(d) + datetime.timedelta(days=1)
        qe = (nxt + datetime.timedelta(days=1)).day == 1 and nxt.month in (3, 6, 9, 12)
        if (f'r{k}.quarter_end' in REC) != qe:
            e.append(f'row {k}: "the day before a quarter\'s end" differs from the calendar')
    prim = datetime.date.fromisoformat('-'.join([REC['FEC.utah_primary'][6:10], REC['FEC.utah_primary'][0:2], REC['FEC.utah_primary'][3:5]]))
    if str((prim - datetime.date.fromisoformat(REC['big1.member_day'].split()[1])).days) != REC['r1.days_to_primary']:
        e.append('row 1: its days to Utah\'s primary day differ from the page')
    flat = body.replace('\\u003Cb\\u003E', '').replace('\\u003C/b\\u003E', '')
    if REC.get('Q.fec_48h', '#') not in flat:
        e.append('the FEC page: its footnote on 48-hour notices is not found whole')
    P = fec_periods(body)
    if str(len(P)) != REC.get('FEC.rows_with_period') or any(p[0].startswith(('South Carolina', 'New Mexico')) and 'General' in p[0] for p in P):
        e.append('the FEC page: its rows with a period, or a general election of South Carolina or New Mexico, differ from record.tsv')
    return e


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
    print(f'check: recounts by sorting, the shuffles\' summary, the first {len(again)} runs dealt again, the largest days, the FEC page\'s Utah row and its rows of the states of the rows without a calendar fact, the numbers of LIMITS.md and elements.tsv: {len(e)} faults')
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
    et = (F / 'elements.tsv').read_text()
    for label, c2, l2 in plants:
        if c2 == ct and l2 == lt:
            sys.exit(f'planted fault cannot be placed: {label}')
        if checks(F, R, c2, l2)[0]:
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    e2 = et.replace("Utah's June 23 primary day", "Utah's June 24 primary day", 1)
    if e2 == et:
        sys.exit('planted fault cannot be placed: a date in a drawn text')
    if checks(F, R, ct, lt, e2)[0]:
        caught += 1
    else:
        print('  PLANTED FAULT NOT CAUGHT: a date in a drawn text (June 23 to June 24)')
    REC = {r['id']: r['value'] for r in tsv(F / 'record.tsv')}
    moved = fec_state_faults((F / 'record' / 'fec_page' / 'body.html').read_text(), REC, tsv(F / 'record' / 'largest_days.tsv'), move=True)
    nst = sum(1 for k in REC if k.endswith('.fec_state'))
    found = sum(1 for x in moved if ' hold ' in x)
    if nst and found == nst:
        caught += 1
    else:
        print('  PLANTED FAULT NOT CAUGHT: a day moved into its state\'s nearest 48-hour notice period', found, nst)
    import csv as _csv
    G = list(_csv.DictReader(open(R / 'data' / 'money' / 'frozen_employee_gifts.tsv', newline=''), delimiter='\t'))
    body = (F / 'record' / 'fec_page' / 'body.html').read_text()
    PRN = {r['id']: r['printed'] for r in tsv(F / 'record.tsv')}
    if tied_rows(G, REC, body, dict(PRN, **{'r4.kind': 'campaign committee'})) and tied_rows(G, {k: v for k, v in REC.items() if k != 'r3.quarter_end'}, body, PRN):
        caught += 1
    else:
        print('  PLANTED FAULT NOT CAUGHT: a committee\'s kind changed, or the quarter\'s end taken away, in record.tsv')
    b2 = body.replace('05/07/2026 - 05/23/2026', '05/08/2026 - 05/23/2026', 1)
    if b2 == body:
        sys.exit('planted fault cannot be placed: a period of the page')
    if fixed_state_rows(F, b2):
        caught += 1
    else:
        print('  PLANTED FAULT NOT CAUGHT: the page\'s period of the Texas Runoff changed, so a fixed row is no longer on it')
    nplants = len(plants) + 4
    print(f'planted faults: {caught} of {nplants} rejected')
    ok = not e and caught == nplants and nst > 0
    print('check:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
