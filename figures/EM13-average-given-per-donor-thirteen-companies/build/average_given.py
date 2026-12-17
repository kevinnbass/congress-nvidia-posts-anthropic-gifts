#!/usr/bin/env python3
"""Average net dollars given per donor, Anthropic and 12 other technology employers, on two bases.

Run from the repository's root, with no arguments:

    python3 -I -B figures/EM13-average-given-per-donor-thirteen-companies/build/average_given.py

It writes record/averages.tsv of this folder and prints the pooled lines and the ratios.
    --check        compares with record/averages.tsv without writing; exit 1 on any difference
    --plant-error  adds $1.00 to one Anthropic line in the tally by donor only; the run must fail (exit 1)

Standard library only. It reads only these files of the repository (each must have the sha256 listed in INPUTS):
    data/controls/employee_lines/part-01.tsv .. part-04.tsv        the second count's lines, as published (the first count)
    figures/SD6-same-day-employer-bars/record/lines_went.tsv        rows taken out by the correction
    figures/SD6-same-day-employer-bars/record/lines_came.tsv        rows put in by the correction
    figures/EM11-gifts-by-month-anthropic-beside-four-employers/record/open_row.tsv   the one $7,000 line left out
    figures/BR1-blunt-rochester-campaign-refunds/record/conduit_lines.tsv            its receipt and same-day refund
    data/money/frozen_employee_gifts.tsv                            the main count's givers (an alternative printed only)

Definitions (those of figures/EM1-employers-compared):
    lines of channel 'employees' dated 2025-01-01 or later; amounts summed in whole cents;
    a member whose net from a company is at or below zero is left out with all of that member's lines of that company;
    a donor is a value of giver_id; donors are those whose net over the kept lines is above zero;
    average = net dollars / donors; median = median of the donors' nets;
    pooled 12 = the 12 companies other than Anthropic added: their net dollars over their donors (a name under two companies
    counts once under each); pooled median = median over all those donor nets.
Bases:
    main    Anthropic, Google, Microsoft, Amazon on the corrected lines; the other nine on the first count.
    second  every company on the corrected lines (the correction changes no row of OpenAI, Qualcomm or Micron).
    On both bases the one Anthropic line of record/open_row.tsv of EM11 ($7,000, refunded the same day) is left out.
Checks (any failure prints CHECK FAILED and exits 1):
    every input's sha256; every row taken out is found exactly once and every row put in is absent; the open row is found
    exactly once, and BR1 holds its receipt and a refund of the same amount on the same day; for every company and basis the
    dollars summed by donor equal the dollars summed by member; the pooled row equals the sum of its 12 rows.
"""
import csv
import hashlib
import statistics
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / 'record' / 'averages.tsv'
SD6 = 'figures/SD6-same-day-employer-bars/record/'
INPUTS = {
    'data/controls/employee_lines/part-01.tsv': '5cb37dabf87fa87a4abc97e7650347c77ccb96681fb683c135084abb3c55dcde',
    'data/controls/employee_lines/part-02.tsv': '1bb71b61193417688a6192df4f9f494a2b78c0209d073b0d29c0daae3c89fc59',
    'data/controls/employee_lines/part-03.tsv': '08ec68d414fc74bfe10a00f1265366fd51ffda88be88d9354c7eed6702cb55ba',
    'data/controls/employee_lines/part-04.tsv': '9f6378aea2a6e2314db4a1fa970e79dc157ea4e27ae83880723d2969651aed37',
    SD6 + 'lines_went.tsv': 'e8d38110e86eddad9a22e5d3fde7b2218b22a04f2a71ef77c16a7e964edc91fc',
    SD6 + 'lines_came.tsv': '81ccf2b866bc6a23f67cbc54067d89ff70ff8142d2b26f2a7abea33852e569ec',
    'figures/EM11-gifts-by-month-anthropic-beside-four-employers/record/open_row.tsv': None,
    'figures/BR1-blunt-rochester-campaign-refunds/record/conduit_lines.tsv':
        '125022e19eacb55d5b998827299824e12941e28524dfa2d64c68902a314f7c57',
    'data/money/frozen_employee_gifts.tsv': '4b8c42a28924a692ee10769dc1851f2083369a5ac38f8b4dc737f970d160a6d7',
}
OPEN_ROW_SHA = 'e297fbaf5cacc508e16a51a6cf3d49bcc20f9fe5341b5b8f8f03a78cf6162b71'
INPUTS['figures/EM11-gifts-by-month-anthropic-beside-four-employers/record/open_row.tsv'] = OPEN_ROW_SHA

C13 = ['anthropic', 'google', 'microsoft', 'amazon', 'apple', 'meta', 'openai', 'nvidia', 'broadcom', 'intel', 'qualcomm',
       'amd', 'micron']
NAME = {'anthropic': 'Anthropic', 'google': 'Google', 'microsoft': 'Microsoft', 'amazon': 'Amazon', 'apple': 'Apple',
        'meta': 'Meta', 'openai': 'OpenAI', 'nvidia': 'Nvidia', 'broadcom': 'Broadcom', 'intel': 'Intel',
        'qualcomm': 'Qualcomm', 'amd': 'AMD', 'micron': 'Micron'}
CHANGED = {'anthropic', 'google', 'microsoft', 'amazon', 'apple', 'meta', 'nvidia', 'broadcom', 'intel', 'amd'}
CORRECTED = {'main': {'anthropic', 'google', 'microsoft', 'amazon'}, 'second': CHANGED}
HEADER = ['basis', 'company', 'net_dollars', 'donors', 'average', 'median', 'lines_used']


def fail(msg):
    print('CHECK FAILED: ' + msg)
    sys.exit(1)


def read(rel):
    p = Path(rel)
    if not p.is_file():
        fail('%s not found: run from the repository root' % rel)
    data = p.read_bytes()
    h = hashlib.sha256(data).hexdigest()
    if h != INPUTS[rel]:
        fail('%s has sha256 %s, expected %s' % (rel, h, INPUTS[rel]))
    return list(csv.DictReader(data.decode('utf-8').splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE))


def cents(x):
    return int((Decimal(x) * 100).to_integral_value(rounding=ROUND_HALF_UP))


def money(c):
    return '%s%d.%02d' % ('-' if c < 0 else '', abs(c) // 100, abs(c) % 100)


def q2(x):
    return Decimal(x).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def key(r):
    return (r['company'], r['filing'], r['line'])


def tally(rows, company, plant):
    """Net cents and donors of one company: member rule, then donor rule; checks dollars by donor = by member."""
    ls = [r for r in rows if r['company'] == company]
    mnet = defaultdict(int)
    for r in ls:
        mnet[r['member_key']] += cents(r['dollars'])
    kept = {m for m, v in mnet.items() if v > 0}
    by_member = sum(mnet[m] for m in kept)
    gnet = defaultdict(int)
    planted = False
    for r in ls:
        if r['member_key'] in kept:
            v = cents(r['dollars'])
            if plant and company == 'anthropic' and not planted:
                v += 100
                planted = True
            gnet[r['giver_id']] += v
    by_donor = sum(gnet.values())
    if by_donor != by_member:
        fail('%s: dollars by donor %s != dollars by member %s' % (company, money(by_donor), money(by_member)))
    donors = {g: v for g, v in gnet.items() if v > 0}
    if sum(donors.values()) + sum(v for v in gnet.values() if v <= 0) != by_member:
        fail('%s: donor split does not add up' % company)
    return sum(donors.values()), donors, ls


def main():
    args = sys.argv[1:]
    if any(a not in ('--check', '--plant-error') for a in args):
        print(__doc__)
        sys.exit(2)
    check, plant = '--check' in args, '--plant-error' in args

    published = []
    for i in (1, 2, 3, 4):
        published += read('data/controls/employee_lines/part-%02d.tsv' % i)
    went = read(SD6 + 'lines_went.tsv')
    came = read(SD6 + 'lines_came.tsv')
    open_rows = read('figures/EM11-gifts-by-month-anthropic-beside-four-employers/record/open_row.tsv')
    br1 = read('figures/BR1-blunt-rochester-campaign-refunds/record/conduit_lines.tsv')
    frozen = read('data/money/frozen_employee_gifts.tsv')

    first = {}
    for r in published:
        if key(r) in first:
            fail('repeated key %s' % (key(r),))
        first[key(r)] = r
    corrected = dict(first)
    for r in went:
        if key(r) not in corrected:
            fail('row taken out not found %s' % (key(r),))
        del corrected[key(r)]
    for r in came:
        if key(r) in corrected:
            fail('row put in already present %s' % (key(r),))
        corrected[key(r)] = r
    touched = {r['company'] for r in went + came} & set(C13)
    if touched != CHANGED:
        fail('the correction changes rows of %s, expected %s' % (sorted(touched), sorted(CHANGED)))

    # the open row: the line of EM11 record/open_row.tsv, found once among the corrected lines and once among the first count
    o = [r for r in open_rows if r['where'] == 'the corrected lines']
    if len(o) != 1:
        fail('open_row.tsv: expected one row of the corrected lines, found %d' % len(o))
    o = o[0]
    match = lambda r: (r['company'], r['member_key'], r['date'], r['dollars'], r['transaction']) == (
        o['company'], o['member_key'], o['date'], o['dollars'], o['transaction'])
    open_keys = set()
    for name, lines in (('corrected', corrected), ('first count', first)):
        hits = [k for k, r in lines.items() if match(r)]
        if len(hits) != 1:
            fail('open row found %d times among the %s lines' % (len(hits), name))
        open_keys.add(hits[0])
    if len(open_keys) != 1:
        fail('open row differs between the two line sets')
    tid = o['transaction'].split('_', 1)[1]
    rec = [r for r in br1 if r['form_type'] == 'SA11AI' and r['transaction_id'] == o['transaction']]
    ref = [r for r in br1 if r['form_type'] == 'SB28A' and r['transaction_id'] == 'SB28A_' + tid]
    if not (len(rec) == 1 and len(ref) == 1 and rec[0]['date'] == ref[0]['date'] == o['date']
            and cents(rec[0]['amount']) == cents(ref[0]['amount']) == cents(o['dollars'])
            and ref[0]['memo_or_purpose'] == 'Contribution Refund'):
        fail('BR1 does not hold the open row\'s receipt and same-day refund')
    open_key = open_keys.pop()

    def lines_for(basis, company):
        src = corrected if company in CORRECTED[basis] else first
        return [r for k, r in src.items() if r['company'] == company and k != open_key]

    keep = lambda r: r['channel'] == 'employees' and r['date'] >= '2025-01-01'
    out_rows, report = [], []
    for basis in ('main', 'second'):
        rows = [r for c in C13 for r in lines_for(basis, c) if keep(r)]
        res = {c: tally(rows, c, plant) for c in C13}
        for c in C13:
            net, donors, _ = res[c]
            out_rows.append([basis, NAME[c], money(net), str(len(donors)), str(q2(Decimal(net) / len(donors) / 100)),
                             str(q2(statistics.median(Decimal(v) / 100 for v in donors.values()))),
                             'corrected' if c in CORRECTED[basis] else 'first count'])
        others = C13[1:]
        pn = sum(res[c][0] for c in others)
        pd = sum(len(res[c][1]) for c in others)
        if pn != sum(cents(r[2]) for r in out_rows[-13:][1:]) or pd != sum(int(r[3]) for r in out_rows[-13:][1:]):
            fail('pooled row of %s is not the sum of its 12 rows' % basis)
        allv = [Decimal(v) / 100 for c in others for v in res[c][1].values()]
        out_rows.append([basis, 'pooled 12 (all but Anthropic)', money(pn), str(pd), str(q2(Decimal(pn) / pd / 100)),
                         str(q2(statistics.median(allv))), 'corrected ' + str(len(CORRECTED[basis] - {'anthropic'}))
                         + ', first count ' + str(12 - len(CORRECTED[basis] - {'anthropic'}))])
        an = Decimal(res['anthropic'][0]) / len(res['anthropic'][1])
        pooled = Decimal(pn) / pd
        # sensitivity lines, printed only
        xo = [c for c in others if c != 'openai']
        xn, xd = sum(res[c][0] for c in xo), sum(len(res[c][1]) for c in xo)
        main_givers = {r['name_on_cards'].strip().upper() for r in frozen}
        rows_g = [r for r in rows if r['company'] == 'anthropic' or r['giver_id'].strip().upper() not in main_givers]
        res_g = {c: tally(rows_g, c, False) for c in others}
        gn, gd = sum(res_g[c][0] for c in others), sum(len(res_g[c][1]) for c in others)
        rep = defaultdict(lambda: [0, 0])
        for c in C13:
            seen = defaultdict(int)
            for r in res[c][2]:
                if cents(r['dollars']) > 0:
                    seen[(r['filing'], r['member_key'], r['giver_id'], r['date'], r['dollars'], r['committee_id'])] += 1
            for k, n in seen.items():
                if n > 1:
                    rep[c][0] += n - 1
                    rep[c][1] += (n - 1) * cents(k[4])
        report.append((basis, an, pooled, xn, xd, gn, gd, rep, (len(res['anthropic'][1]), pd)))

    text = '\t'.join(HEADER) + '\n' + ''.join('\t'.join(r) + '\n' for r in out_rows)
    for basis, an, pooled, xn, xd, gn, gd, rep, nd in report:
        print('basis %s: Anthropic average %s; pooled 12 average %s; ratio %s' % (basis, q2(an / 100), q2(pooled / 100),
                                                                                    q2(an / pooled)))
        print('  pooled 11 without OpenAI %s over %d donors, average %s, ratio %s' % (money(xn), xd, q2(Decimal(xn) / xd / 100),
                                                                                     q2(an / (Decimal(xn) / xd))))
        print('  pooled 12 leaving out lines of givers in the main Anthropic count: %s over %d donors, average %s, ratio %s' % (
            money(gn), gd, q2(Decimal(gn) / gd / 100), q2(an / (Decimal(gn) / gd))))
        print('  repeated lines within one filing (same member, giver, date, amount, committee), extra lines and dollars: '
              'Anthropic %d, %s; the 12 together %d, %s' % (rep['anthropic'][0], money(rep['anthropic'][1]),
                                                           sum(rep[c][0] for c in C13[1:]),
                                                           money(sum(rep[c][1] for c in C13[1:]))))
        ra, rp = rep['anthropic'][1], sum(rep[c][1] for c in C13[1:])
        print('  with every such extra line taken off the dollars (donors unchanged): Anthropic average %s, pooled 12 %s, '
              'ratio %s' % (q2((an * nd[0] - ra) / nd[0] / 100), q2((pooled * nd[1] - rp) / nd[1] / 100),
                            q2(((an * nd[0] - ra) / nd[0]) / ((pooled * nd[1] - rp) / nd[1]))))
    print('checks: input sha256 9 of 9; correction rows found, and it changes no row of OpenAI, Qualcomm or Micron; open row found once and its same-day refund in BR1; '
          'dollars by donor = dollars by member for 13 companies on 2 bases; pooled rows add up')
    if check:
        old = OUT.read_text(encoding='utf-8') if OUT.is_file() else ''
        if old != text:
            a, b = old.splitlines(), text.splitlines()
            for i in range(max(len(a), len(b))):
                if i >= len(a) or i >= len(b) or a[i] != b[i]:
                    print('DIFFERS at line %d:\n  record: %s\n  remade: %s' % (
                        i + 1, a[i] if i < len(a) else '(none)', b[i] if i < len(b) else '(none)'))
                    break
            print('check: FAIL')
            sys.exit(1)
        print('check: record/averages.tsv equals the remade table byte for byte (sha256 %s)' %
              hashlib.sha256(text.encode('utf-8')).hexdigest())
        print('check: PASS')
        return
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding='utf-8')
    print('wrote record/averages.tsv (sha256 %s)' % hashlib.sha256(text.encode('utf-8')).hexdigest())


if __name__ == '__main__':
    main()
