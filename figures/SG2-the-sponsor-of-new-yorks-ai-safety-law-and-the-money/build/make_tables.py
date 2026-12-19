#!/usr/bin/env python3
"""Make tables/card_numbers.tsv: every figure the four cards print, each recomputed from the gifts study's tables
(tables/*.tsv, copied under their own names) or from the two filings of the first report (record/<file number>.fec).
Also writes tables/employers_joined_1958064.tsv and tables/employers_joined_1941843.tsv: the ranking by the key plus the joins of JOINS
(every join a row: the joined name, each printed string, its lines, names and dollars).
  python3 -I -B build/make_tables.py"""
import csv, os, re
from decimal import Decimal as D

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = lambda *a: os.path.join(ROOT, *a)


def rows(name):
    with open(P('tables', name), encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def fec_lines(name):
    raw = open(P('record', name), 'rb').read().decode('latin-1')
    out = []
    for ln in raw.split('\n'):
        f = ln.rstrip('\r').split('\x1c')
        if f[0].startswith('SA') and len(f) > 43 and f[42] != 'X':
            out.append(f)
    return out


def key(s):
    """the gifts study's stated key, as its employers_read.py makes it: upper case, a comma made a space, every character but letters,
    digits and spaces taken out; a legal form (PBC, INC, LLC, LLP, PC, CORP or CORPORATION) dropped only where it is the last WORD of
    the string; then the spaces taken out ("KR Capital LP" -> KRCAPITALLP, "Hartzog Law PLLC" -> HARTZOGLAWPLLC, "Anthropic, PBC" -> ANTHROPIC)"""
    k = re.sub(r'[^A-Z0-9 ]', '', s.upper().replace(',', ' ')).strip()
    k = re.sub(r'\s+(PBC|INC|LLC|LLP|PC|CORP|CORPORATION)$', '', k)
    return re.sub(r'\s+', '', k)


# The rule of joins (the gifts study's ruling of Dec. 19, 2026): its key, PLUS joins by hand only where the printed strings name one body
# by its own name and differ in case, spacing, punctuation, a legal form, or a word of that body's own longer name. Not joined: a parent
# with a subsidiary; a string that says "formerly"; initials beside the long name.  group shown -> the keys it joins.
JOINS = {'Palantir': ('PALANTIR', 'PALANTIRTECHNOLOGIES'),
         'OpenAI': ('OPENAI', 'OPENAILP'),
         'Jane Street': ('JANESTREET', 'JANESTREETCAPITAL', 'JANESTREETGROUP'),
         'Self Employed': ('SELFEMPLOYED', 'SELF'),
         'MATS': ('MATS', 'MATSRESEARCH')}             # the gifts study's answer of Dec. 19, 2026; "MATS Program" (key MATSPROGRAM) is NOT joined
SHOWN = {'NOTEMPLOYED': 'Not Employed', 'ANTHROPIC': 'Anthropic', 'OPENPHILANTHROPY': 'Open Philanthropy', 'GOOGLE': 'Google',
         'REDWOODRESEARCH': 'Redwood Research', '80000HOURS': '80000 Hours', 'METR': 'METR', 'MICROSOFT': 'Microsoft',
         'MACHINEINTELLIGENCERESEARCHINSTITUT': 'Machine Intelligence Research Institut', 'EPOCHAI': 'Epoch AI', 'META': 'Meta'}
APART = ('Not Employed', 'Self Employed')


def joined_ranking(fn):
    """the ranking of record/<fn>.fec by the key plus JOINS: (groups ranked by dollars, string rows)"""
    L = [f for f in fec_lines(f'{fn}.fec') if f[5] == 'IND']
    k2g = {k: g for g, ks in JOINS.items() for k in ks}
    G, Srow = {}, {}
    for f in L:
        k = key(f[23]); g = k2g.get(k, k)
        e = G.setdefault(g, dict(usd=D(0), lines=0, names=set(), keys=set(), strings={}))
        e['usd'] += D(f[20]); e['lines'] += 1; e['names'].add((f[7], f[8])); e['keys'].add(k); e['strings'][f[23]] = e['strings'].get(f[23], 0) + 1
        s = Srow.setdefault((g, f[23]), dict(usd=D(0), lines=0, names=set()))
        s['usd'] += D(f[20]); s['lines'] += 1; s['names'].add((f[7], f[8]))
    out = []
    for g, e in sorted(G.items(), key=lambda x: (-x[1]['usd'], x[0])):
        out.append(dict(group=g, shown=g if g in JOINS else SHOWN.get(g, sorted(e['strings'].items(), key=lambda x: (-x[1], x[0]))[0][0]), usd=e['usd'], lines=e['lines'], names=len(e['names']),
                        keys=sorted(e['keys']), joined=g in JOINS))
    rank = 0
    for i, r in enumerate(out):
        rank = i + 1 if i == 0 or r['usd'] != out[i - 1]['usd'] else rank
        r['rank'] = rank
    return out, Srow


def write_joined(fn):
    out, Srow = joined_ranking(fn)
    with open(P('tables', f'employers_joined_{fn}.tsv'), 'w', encoding='utf-8') as f:
        f.write('file\trank\tgroup\trow\tprinted_string\tkey\tlines\tnames\tusd\n')
        for r in out:
            f.write(f"{fn}\t{r['rank']}\t{r['shown']}\t{'joined group' if r['joined'] else 'group (key alone)'}\t\t{'+'.join(r['keys'])}\t{r['lines']}\t{r['names']}\t{r['usd']}\n")
            if r['joined']:
                for (g, s), v in sorted(Srow.items(), key=lambda x: (-x[1]['usd'], x[0][1])):
                    if g == r['group']:
                        f.write(f"{fn}\t{r['rank']}\t{r['shown']}\tjoin: a printed string\t{s}\t{key(s)}\t{v['lines']}\t{len(v['names'])}\t{v['usd']}\n")


def numbers():
    N = []
    add = lambda k, v, src: N.append((k, str(v), src))
    # ---- outside spending, recomputed line by line from outside_expenditures_read.tsv
    E = rows('outside_expenditures_read.tsv')
    by = {}
    for r in E:
        k = (r['spender_id'], r['side'])
        s = by.setdefault(k, [D(0), 0, '99999999', '00000000'])
        s[0] += D(r['usd']); s[1] += 1; s[2] = min(s[2], r['disbursement_date']); s[3] = max(s[3], r['disbursement_date'])
    for side, lab in (('S', 'for'), ('O', 'against')):
        add(f'outside {lab} total', sum(v[0] for k, v in by.items() if k[1] == side), 'outside_expenditures_read.tsv summed by side')
        add(f'outside {lab} committees', sum(1 for k in by if k[1] == side), 'outside_expenditures_read.tsv')
        add(f'outside {lab} first date', min(v[2] for k, v in by.items() if k[1] == side), 'outside_expenditures_read.tsv disbursement_date')
        add(f'outside {lab} last date', max(v[3] for k, v in by.items() if k[1] == side), 'outside_expenditures_read.tsv disbursement_date')
    add('outside for other three total', sum(v[0] for k, v in by.items() if k[1] == 'S' and k[0] != 'C00928374'), 'outside_expenditures_read.tsv, for, less C00928374')
    SA = {r['spender_id']: r for r in rows('spenders_all_candidates.tsv') if r['candidate_id'] == 'ALL'}
    for (cid, side), v in by.items():
        add(f'{cid} spent', v[0], 'outside_expenditures_read.tsv'); add(f'{cid} first date', v[2], 'outside_expenditures_read.tsv')
        add(f'{cid} last date', v[3], 'outside_expenditures_read.tsv')
        pct = (v[0] * 100 / D(SA[cid]['usd'])).quantize(D('0.1'))
        add(f'{cid} share pct', pct, 'spent / spenders_all_candidates.tsv ALL')
        add(f'{cid} all independent expenditures', SA[cid]['usd'], 'spenders_all_candidates.tsv ALL')
    T = {r['row']: r for r in rows('outside_totals.tsv')}
    for r in T.values():
        m = re.match(r'(C\d{8}) .*: the reports\' own total receipts', r['row'])
        if m:
            add(f'{m.group(1)} receipts', r['usd'], 'outside_totals.tsv')
    F = rows('outside_funders_read.tsv')
    pfa = sum(D(r['usd']) for r in F if r['spender_id'] == 'C00928374' and r['rank'] and r['who'].startswith('Public First Action'))
    add('JDP from Public First Action', pfa, 'outside_funders_read.tsv, both printed names')
    # Public First Action's lines on Jobs and Democracy PAC's own reports, each with its date (latest version of each report):
    # the money and the in-kind part recomputed line by line, and their dates; each must equal the gifts study's outside_totals.tsv
    PL = [r for r in rows('pfa_to_jdp_lines_read.tsv') if r['file'] != 'ALL' and r['version'] == 'latest version' and not r['memo_code']]
    for kind, lab, trow in (('money', 'in money', 'of it contributions in money'),
                            ('in kind', 'in kind', 'of it in-kind (staff time 39,985.04 and a consultant 9,000.00, both dated 2026-06-30)')):
        K = [r for r in PL if r['kind'] == kind]
        s = sum(D(r['usd']) for r in K)
        if s != D(T[trow]['usd']):
            raise SystemExit(f'REFUSED: pfa_to_jdp_lines_read.tsv gives {s} {kind}, outside_totals.tsv {T[trow]["usd"]}')
        src = 'pfa_to_jdp_lines_read.tsv latest versions, line by line'
        add(f'JDP from Public First Action {lab}', s, src)
        add(f'JDP from Public First Action {lab} lines', len(K), src)
        add(f'JDP from Public First Action {lab} first date', min(r['date'] for r in K), src)
        add(f'JDP from Public First Action {lab} last date', max(r['date'] for r in K), src)
    for r in F:
        if r['rank']:
            add(f"{r['spender_id']} funder {r['who']}", r['usd'], 'outside_funders_read.tsv')
    dz = sum(D(r['usd']) for r in F if r['spender_id'] == 'C00928069' and not r['rank'] and 'Anthropic' in r['who'])
    add('Dream NYC Ziegler lines sum', dz, 'outside_funders_read.tsv lines naming Anthropic')
    PF = rows('public_first_read.tsv')
    add('Public First receipts', PF[0]['usd'], 'public_first_read.tsv')
    add('Public First Anthropic PBC lines', sum(D(r['usd']) for r in PF if r['what'] == 'a name on a line naming Anthropic'), 'public_first_read.tsv')
    for r in PF:
        if r['what'] == 'a name on a line naming Anthropic':
            add(f"Public First line {r['who']}", r['usd'], 'public_first_read.tsv')
    # ---- the gifts (bores_totals.tsv; the counted lines recounted)
    C = [r for r in rows('bores_counted_read.tsv') if r['class'] == 'counted']
    add('gifts gross', sum(D(r['usd']) for r in C), 'bores_counted_read.tsv counted'); add('gifts lines', len(C), 'bores_counted_read.tsv')
    add('gifts names', len({r['name'] for r in C}), 'bores_counted_read.tsv')
    Rf = rows('bores_refunds_read.tsv')
    add('refunds total', sum(D(r['usd']) for r in Rf), 'bores_refunds_read.tsv'); add('refunds lines', len(Rf), 'bores_refunds_read.tsv')
    a6 = [r for r in Rf if r['date'] == '20260806']
    add('refunds 20260806 lines', len(a6), 'bores_refunds_read.tsv'); add('refunds 20260806 total', sum(D(r['usd']) for r in a6), 'bores_refunds_read.tsv')
    add('gifts net', sum(D(r['usd']) for r in C) - sum(D(r['usd']) for r in Rf), 'computed')
    ye = [r for r in C if r['file'] == '1958064']
    add('first report gross', sum(D(r['usd']) for r in ye), 'bores_counted_read.tsv file 1958064'); add('first report names', len({r['name'] for r in ye}), 'same')
    add('first report lines', len(ye), 'same')
    BT = {r['row']: r for r in rows('bores_totals.tsv')}
    g = BT['year-end 2025 report, counted lines with election code G2026 (the helper\'s counted.tsv, equal to my read line by line)']
    add('first report general-election gifts', g['usd'], 'bores_totals.tsv'); add('first report general-election lines', g['lines'], 'bores_totals.tsv')
    o20 = [r for r in C if r['date'] == '20251020']
    add('Oct 20 gifts lines', len(o20), 'bores_counted_read.tsv'); add('Oct 20 gifts names', len({r['name'] for r in o20}), 'same')
    add('Oct 20 gifts usd', sum(D(r['usd']) for r in o20), 'same')
    for fn in ('1941843.fec', '1958064.fec'):
        L = fec_lines(fn)
        add(f'{fn} itemized lines', len(L), f'record/{fn} Schedule A lines, not memo')
        add(f'{fn} itemized lines dated 20251020', sum(1 for f in L if f[19] == '20251020'), f'record/{fn}')
    # ---- the ranking (employers_read.tsv, the amendment, top 10 groups) and the key checked on the filing
    ER = [r for r in rows('employers_read.tsv') if r['file'] == '1958064' and int(r['rank']) <= 10]
    L = [f for f in fec_lines('1958064.fec') if f[5] == 'IND']
    for r in ER:
        s = sum(D(f[20]) for f in L if key(f[23]) == r['group_key'])
        if s != D(r['usd']):
            raise SystemExit(f'REFUSED: the key gives {s} for {r["group_key"]}, the gifts study {r["usd"]}')
        add(f"rank {r['rank']} {r['group_key']}", f"{r['usd']}|{r['givers']}", 'employers_read.tsv file 1958064; key rechecked on record/1958064.fec')
    # ---- the joined ranking (the gifts study's rule of joins), both versions
    for fn in ('1958064', '1941843'):
        for r in joined_ranking(fn)[0]:
            if r['rank'] <= 14:
                add(f"joined {fn} rank {r['rank']} {r['group']}", f"{r['usd']}|{r['names']}", f'tables/employers_joined_{fn}.tsv')
    # ---- the primary
    PR = {r['row']: r['value'] for r in rows('ny12_primary_result.tsv')}
    add('primary Bores', PR['primary 2026-06-23: ALEX BORES'], 'ny12_primary_result.tsv'); add('primary Lasher', PR['primary 2026-06-23: MICAH C. LASHER'], 'ny12_primary_result.tsv')
    # ---- lobbying periods
    for r in rows('ny_lobbying_by_filing.tsv'):
        if r['kind'] == 'lobbyist bi-monthly report':
            add(f"lobbying {r['form_submission_id']}", f"{r['period']} {r['year']} ## {r['bills_as_printed']} ## {r['parties_lobbied_as_printed']} ## {r['individual_lobbyists']}", 'ny_lobbying_by_filing.tsv')
    return N


def main():
    write_joined('1958064'); write_joined('1941843')
    N = numbers()
    with open(P('tables', 'card_numbers.tsv'), 'w', encoding='utf-8') as f:
        f.write('key\tvalue\tsource\n')
        for k, v, s in N:
            f.write(f'{k}\t{v}\t{s}\n')
    print(len(N), 'figures')


if __name__ == '__main__':
    main()
