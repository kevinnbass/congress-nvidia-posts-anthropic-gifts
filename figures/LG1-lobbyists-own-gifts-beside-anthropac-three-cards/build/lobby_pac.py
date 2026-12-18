"""Lobbyists named for Anthropic beside AnthroPAC's recipients. Standard library only.

Remakes every table from PUB (the study's repository) and, for C2, from this folder's lake_export/ and pages/ (see c2_lake_export.sh, fetch_lda.py).
Writes into --out: per_member.tsv, c1_other_pacs.tsv, by_firm.tsv, main_stat.tsv, test_a.tsv, three_kinds.tsv, numbers.txt, checks.txt and, with
--c2, c2_*.tsv. Two sums must agree: the lobbyists' dollars by member and by firm (and each PAC's dollars by member and by line). --plant moves
one dollar on the member side and must then fail (exit 1).
Usage: python3 -I -B lobby_pac.py --out DIR [--pub PUB] [--c2] [--plant]"""
import argparse
import collections
import json
import random
import re
import sys
import unicodedata
from fractions import Fraction as F
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUB = str(HERE.parents[2])  # the repository root: this file stands at figures/<entry>/build/
START, SEED, N_PERM = '2025-01-01', 20261217, 10000
COS = ['anthropic', 'qualcomm', 'microsoft', 'meta', 'google', 'goldman_sachs', 'comcast', 'broadcom', 'amazon', 'jpmorgan_chase', 'intel',
       'lockheed_martin', 'boeing', 'att', 'pfizer', 'walmart']
dd = collections.defaultdict


def tsv(p):
    ls = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = ls[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in ls[1:]]


def write(p, head, rows):
    Path(p).write_text('\n'.join('\t'.join(str(c) for c in r) for r in [head] + rows) + '\n', encoding='utf-8')


def pc(a, b):
    return f'{100 * a / b:.2f}' if b else 'n/a'


def gap(P, L, keys):
    """P: PAC recipients, L: members with a gift. -> with, n, with, n, gap"""
    a, n, b, m = len(P & L), len(P), len(L - P), len(keys) - len(P)
    return a, n, b, m, (100 * a / n if n else float('nan')) - 100 * b / m


def exact_tail(strata, P, L, obs):
    """exact P(X >= obs) when, in each stratum, the flagged members are a random draw: convolution of hypergeometrics"""
    dist = [F(1)]
    for ks in strata.values():
        N, K, n = len(ks), sum(k in P for k in ks), sum(k in L for k in ks)
        h = [F(comb(K, x) * comb(N - K, n - x), comb(N, n)) if n - x <= N - K and x <= n else F(0) for x in range(K + 1)]
        new = [F(0)] * (len(dist) + K)
        for i, p in enumerate(dist):
            if p:
                for x, q in enumerate(h):
                    if q:
                        new[i + x] += p * q
        dist = new
    return float(sum(dist[obs:]))


def perm(strata, P, L, seed=SEED, n=N_PERM):
    obs = len(P & L)
    exp = sum(F(sum(k in P for k in ks) * sum(k in L for k in ks), len(ks)) for ks in strata.values())
    # second reading: each stratum's rate taken from the members who are not recipients
    exp2 = sum(F(sum(k in P for k in ks) * sum(k in L and k not in P for k in ks), max(1, sum(k not in P for k in ks))) for ks in strata.values())
    rng = random.Random(seed)
    S = [([k in P for k in ks], [k in L for k in ks]) for ks in strata.values()]
    ge = tot = 0
    for _ in range(n):
        x = 0
        for p, f in S:
            rng.shuffle(f)
            x += sum(a and b for a, b in zip(p, f))
        tot += x
        ge += x >= obs
    return dict(obs=obs, exp=float(exp), exp2=float(exp2), ge=ge, p=(ge + 1) / (n + 1), mean=tot / n, exact=exact_tail(strata, P, L, obs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--pub', default=PUB)
    ap.add_argument('--c2', action='store_true')
    ap.add_argument('--plant', action='store_true')
    a = ap.parse_args()
    out, R = Path(a.out), Path(a.pub)
    out.mkdir(parents=True, exist_ok=True)
    checks, say = [], []

    def check(n, ok, d=''):
        checks.append(('PASS' if ok else 'FAIL', n, str(d)))
    A = R / 'figures/APG1-anthropac-and-personal-gifts/record'
    O = R / 'figures/OP1-each-companys-employees-beside-its-own-pac/record'
    M = {r['member_key']: r for r in tsv(A / 'members.tsv')}
    keys = sorted(M)
    check('533 members', len(keys) == 533, len(keys))
    P87 = {k for k in keys if M[k]['anthropac'] == 'yes'}
    check('87 recipients', len(P87) == 87, len(P87))
    pers = {k for k in keys if M[k]['personal'] == 'yes'}
    check('73 of the 87 with personal gifts; 135 of 446', (len(P87 & pers), len(pers - P87)) == (73, 135), (len(P87 & pers), len(pers - P87)))
    strata = dd(list)
    for k in keys:
        strata[M[k]['stratum']].append(k)
    pub = {r['stratum']: r for r in tsv(A / 'strata.tsv')}
    check('strata equal strata.tsv', set(pub) >= set(strata) and all(int(pub[s]['members']) == len(v) and int(pub[s]['anthropac_members']) == sum(k in P87 for k in v)
                                                                      for s, v in strata.items()), len(strata))
    # ---- the PACs
    nets = {c: dd(F) for c in COS}
    own = dd(F)
    byline = dd(F)
    for r in tsv(O / 'pac_lines.tsv'):
        if r['company'] in nets and r['date'] >= START:
            ms = r['member_keys'].split(',')
            byline[r['company']] += F(r['amount']) * len(ms)
            for m in ms:
                nets[r['company']][m] += F(r['amount'])
                if r['company'] == 'anthropic' and r['how_bound'] != 'APG1 record':
                    own[m] += F(r['amount'])
    for c in COS:
        check(f'{c}: PAC dollars by member = by line', sum(nets[c].values()) == byline[c], float(byline[c]))
    P88 = {m for m, v in own.items() if v > 0}
    check('88 on its own reports, the 87 and yakym', P88 == P87 | {'yakym'} and len(P88) == 88, sorted(P88 ^ P87))

    def recips(c):
        pos = {m: v for m, v in nets[c].items() if v > 0 and m in M}
        if len(pos) <= 87:
            return set(pos), set(pos)
        cut = sorted(pos.values(), reverse=True)[86]
        return set(pos), {m for m, v in pos.items() if v >= cut}
    card = {r['company']: int(r['pac_recipients']) for r in tsv(O / 'card_rows.tsv')}
    PAC = {c: recips(c) for c in COS}
    check('PAC recipients equal card_rows.tsv', all(len(PAC[c][0]) == card[c] for c in COS) and PAC['anthropic'][0] == P87, {c: len(PAC[c][0]) for c in COS})
    # ---- the lobbyist gifts
    rows = [r for r in tsv(R / 'data/money/anthropic_lobbyist_gifts.tsv') if r['date'] >= START]
    check('every lobbyist row names one of the 533', all(r['member_key'] in M for r in rows), len(rows))
    tot = {'all': dd(F), 'outside': dd(F), 'in-house': dd(F)}
    firm = dd(lambda: dd(F))
    frows = dd(list)
    for r in rows:
        u, inh = F(r['amount_usd']), r['registrant'] == 'ANTHROPIC'
        tot['all'][r['member_key']] += u
        tot['in-house' if inh else 'outside'][r['member_key']] += u
        firm[r['registrant']][r['member_key']] += u
        frows[r['registrant']].append(r)
    if a.plant:
        tot['all'][rows[0]['member_key']] += 1
    s1, s2, s3 = sum(tot['all'].values()), sum(sum(v.values()) for v in firm.values()), sum(F(r['amount_usd']) for r in rows)
    check('lobbyist dollars: by member = by firm = by row', s1 == s2 == s3, f'{float(s1):.2f} / {float(s2):.2f} / {float(s3):.2f}')
    check('all = outside + in-house, member by member', all(tot['all'][k] == tot['outside'].get(k, 0) + tot['in-house'].get(k, 0) for k in keys))
    say.append(f"table: {len(rows)} rows since {START}; {len({r['lobbyist_id'] for r in rows})} lobbyists; {len(firm)} registrants; ${float(s3):,.2f}; "
               f"first {min(r['date'] for r in rows)}, last {max(r['date'] for r in rows)}; members {len({r['member_key'] for r in rows})}")
    L = {(w, m): {k for k in keys if tot[w].get(k, 0) > 0 and (m == 'L_any' or tot[w][k] >= 1000)} for w in tot for m in ('L_any', 'L_1000')}
    check('L_any equals the marker of APG1 members.tsv', L[('all', 'L_any')] == {k for k in keys if M[k]['marker_lobbyist_gift'] == 'yes'}, len(L[('all', 'L_any')]))
    # ---- main statistic, both ways round, and test (a)
    ms, ta = [], []
    for base, P in (('87', P87), ('88', P88)):
        for w in ('all', 'outside', 'in-house'):
            for m in ('L_any', 'L_1000'):
                g = L[(w, m)]
                x, n, y, o, d = gap(P, g, keys)
                wi, wo = len(g), 533 - len(g)
                ms.append([base, w, m, x, n, pc(x, n), y, o, pc(y, o), f'{d:.2f}', x, wi, pc(x, wi), n - x, wo, pc(n - x, wo), f'{100 * x / wi - 100 * (n - x) / wo:.2f}'])
                t = perm(strata, P, g)
                check(f'(a) {base} {w} {m}: permutation mean = expected within 0.2', abs(t['mean'] - t['exp']) < 0.2, f"{t['mean']:.3f} / {t['exp']:.3f}")
                ta.append([base, w, m, 'real', t['obs'], f"{t['exp']:.2f}", f"{t['obs'] - t['exp']:.2f}", f"{t['exp2']:.2f}", f"{t['obs'] - t['exp2']:.2f}", t['ge'], f"{t['p']:.5f}",
                           f"{t['exact']:.3g}", 'PASSES' if t['p'] < .01 else 'does not pass'])
    # controls of (a): a shuffled outcome (and how often 400 of them pass); a planted effect of 12 members on a shuffled outcome
    g0, rng = L[('all', 'L_any')], random.Random(SEED + 1)

    def shuffled():
        s = set()
        for ks in strata.values():
            s |= set(rng.sample(ks, sum(k in g0 for k in ks)))
        return s
    sh = shuffled()
    pl, moved = set(sh), 0
    for ks in strata.values():
        while moved < 12:
            t = [k for k in ks if k in P87 and k not in pl]
            f = [k for k in ks if k not in P87 and k in pl]
            if not t or not f:
                break
            pl.remove(f[0])
            pl.add(t[0])
            moved += 1
    for nm, g in (('control: shuffled outcome', sh), (f'control: shuffled outcome with {moved} planted', pl)):
        t = perm(strata, P87, g)
        ta.append(['87', 'all', 'L_any', nm, t['obs'], f"{t['exp']:.2f}", f"{t['obs'] - t['exp']:.2f}", f"{t['exp2']:.2f}", f"{t['obs'] - t['exp2']:.2f}", t['ge'], f"{t['p']:.5f}",
                   f"{t['exact']:.3g}", 'PASSES' if t['p'] < .01 else 'does not pass'])
        check(f'(a) {nm}', (t['p'] < .01) == ('planted' in nm), t['p'])
    cnt = 0
    for _ in range(400):
        s = shuffled()
        cnt += exact_tail(strata, P87, s, len(P87 & s)) < .01
    say.append(f'(a) control: of 400 shuffled outcomes {cnt} pass at 0.01 by the exact tail')
    check('(a) false passes near or under 1% of 400', cnt <= 12, cnt)
    hd = ['base', 'lobbyists', 'measure']
    write(out / 'main_stat.tsv', hd + ['pac_with_gift', 'pac_n', 'pac_pct', 'other_with_gift', 'other_n', 'other_pct', 'gap_points', 'gift_and_pac', 'with_gift_n', 'pct_pac_gave',
                                      'no_gift_and_pac', 'no_gift_n', 'pct_pac_gave_no_gift', 'gap_points_reverse'], ms)
    write(out / 'test_a.tsv', hd + ['run', 'observed', 'expected', 'observed_minus_expected', 'expected_from_other_members_only', 'observed_minus_that', 'shuffles_at_or_above', 'p_permutation',
                                   'p_exact', 'result_at_0.01'], ta)
    # ---- (b)
    first = {}
    for r in rows:
        first[r['member_key']] = min(first.get(r['member_key'], '9'), r['date'])
    both = sorted(P87 & set(first))
    pf = {k: M[k]['anthropac_first_standing_date'] for k in both}
    say.append(f"(b) both: {len(both)}; lobbyist gift earlier {sum(first[k] < pf[k] for k in both)}, same day {sum(first[k] == pf[k] for k in both)}, later {sum(first[k] > pf[k] for k in both)}; "
               f"AnthroPAC first standing payments run {min(pf.values())} to {max(pf.values())}; lobbyist rows dated after {min(pf.values())}: {sum(r['date'] > min(pf.values()) for r in rows)}")
    # ---- C1
    c1 = []
    for m in ('L_any', 'L_1000'):
        for w in ('all', 'outside'):
            for cut, i in (('full period', 0), ('largest 87', 1)):
                t = []
                for c in COS:
                    P = PAC[c][i]
                    x, n, y, o, d = gap(P, L[(w, m)], keys)
                    e = sum(F(sum(k in P for k in ks) * sum(k in L[(w, m)] for k in ks), len(ks)) for ks in strata.values())
                    t.append([m, w, cut, c, n, x, pc(x, n), o, y, pc(y, o), d, float(e), x - float(e), exact_tail(strata, P, L[(w, m)], x)])
                t.sort(key=lambda r: -r[10])
                for j, r in enumerate(t, 1):
                    c1.append(r[:3] + [j] + r[3:10] + [f'{r[10]:.2f}', f'{r[11]:.2f}', f'{r[12]:.2f}', f'{100 * r[12] / r[4]:.2f}', f'{r[13]:.3g}'])
    write(out / 'c1_other_pacs.tsv', ['measure', 'lobbyists', 'cut', 'place', 'company', 'recipients', 'with_gift', 'pct', 'others', 'others_with_gift', 'others_pct', 'gap_points',
                                      'extra_expected_in_strata', 'extra_observed_minus_expected', 'extra_per_100_recipients', 'extra_p_exact'], c1)

    def c1v(m, w):
        res = []
        for cut in ('full period', 'largest 87'):
            t = [r for r in c1 if r[:3] == [m, w, cut]]
            res.append((t[0][4], float(t[0][11]), t[1][4], float(t[1][11]), [r[3] for r in t if r[4] == 'anthropic'][0], [float(r[11]) for r in t if r[4] == 'anthropic'][0]))
        ok = res[0][0] == res[1][0] == 'anthropic' and res[1][1] - res[1][3] >= 10
        return ok, res
    for m in ('L_any', 'L_1000'):
        for w in ('all', 'outside'):
            say.append(f'C1 {m} {w}: passes {c1v(m, w)}')
    for m in ('L_any', 'L_1000'):
        x, n, y, o, d = gap(P88, L[(('all', m))], keys)
        nx = {cut: max((float(r[11]), r[4]) for r in c1 if r[:3] == [m, 'all', cut] and r[4] != 'anthropic') for cut in ('full period', 'largest 87')}
        say.append(f'C1 {m} all, AnthroPAC on its own reports (88): {x} of {n}, {y} of {o}, gap {d:.2f}; largest other: {nx}')
    # ---- by firm
    bf = []
    big = max(firm, key=lambda f: (len(firm[f]), sum(firm[f].values())))

    def frow(nm, inc):
        t = dd(F)
        for f in inc:
            for k, v in firm[f].items():
                t[k] += v
        g = set(t)
        x, n, y, o, d = gap(P87, g, keys)
        q = perm(strata, P87, g, n=1 if nm.startswith('only') else N_PERM)
        rr = [r for f in inc for r in frows[f]]
        bf.append([nm, len(rr), len({r['lobbyist_id'] for r in rr}), f'{float(sum(t.values())):.2f}', len(g), x, n, pc(x, n), y, o, pc(y, o), f'{d:.2f}', pc(x, len(g)),
                   f"{q['exp']:.2f}", f"{x - q['exp']:.2f}", f"{q['exact']:.3g}", 'n/a' if nm.startswith('only') else f"{q['p']:.5f}"])
    frow('all registrants', list(firm))
    frow('in-house left out', [f for f in firm if f != 'ANTHROPIC'])
    frow(f'largest firm left out ({big})', [f for f in firm if f != big])
    frow('in-house and largest firm left out', [f for f in firm if f not in (big, 'ANTHROPIC')])
    for f in sorted(firm, key=lambda f: -len(firm[f])):
        frow('only ' + f, [f])
    for f in sorted(firm, key=lambda f: -len(firm[f])):
        if f not in (big, 'ANTHROPIC'):
            frow('without ' + f, [x for x in firm if x != f])
    write(out / 'by_firm.tsv', ['registrants', 'rows', 'lobbyists', 'usd', 'members', 'of_the_87', 'n_87', 'pct_87', 'of_the_446', 'n_446', 'pct_446', 'gap_points', 'pct_of_its_members_anthropac_gave_to',
                                'expected_in_strata', 'observed_minus_expected', 'p_exact', 'p_permutation'], bf)
    # ---- rule 6
    g, tk = L[('all', 'L_any')], []
    for nm, S in (('AnthroPAC gave to (87)', P87), ('other members (446)', set(keys) - P87)):
        c = [len(S & pers), len(S & g), len(S & pers & g), len((S & pers) - g), len((S & g) - pers), len(S - pers - g)]
        check(f'rule 6 {nm}: parts sum to the whole', sum(c[2:]) == len(S), c)
        tk.append([nm, len(S)] + c)
    write(out / 'three_kinds.tsv', ['members', 'n', 'personal_gifts_anthropic_employer', 'lobbyist_gift', 'both', 'personal_only', 'lobbyist_only', 'neither'], tk)
    write(out / 'per_member.tsv', ['member_key', 'member', 'chamber', 'party', 'stratum', 'anthropac', 'anthropac_own_reports', 'lobbyist_gift_any', 'lobbyist_usd', 'in_house_usd', 'outside_usd',
                                   'first_lobbyist_gift', 'personal_gifts', 'personal_usd'],
          [[k, M[k]['name'], M[k]['chamber'], M[k]['party'], M[k]['stratum'], M[k]['anthropac'], 'yes' if k in P88 else 'no', 'yes' if k in g else 'no', f"{float(tot['all'].get(k, 0)):.2f}",
            f"{float(tot['in-house'].get(k, 0)):.2f}", f"{float(tot['outside'].get(k, 0)):.2f}", first.get(k, '-'), M[k]['personal'], M[k]['personal_usd_since_2025']] for k in keys])
    pa = [r for r in ta if r[:4] == ['87', 'all', 'L_any', 'real']][0][-1] == 'PASSES'
    say.append('VERDICT 1: ' + ('THE OVERLAP HOLDS' if pa else 'DOES NOT HOLD BEYOND CHAMBER, PARTY AND FUNDRAISING'))
    say.append('VERDICT 2: ' + ('SPECIFIC TO ANTHROPAC' if c1v('L_any', 'all')[0] else "THE SAME LOBBYISTS LINE UP WITH OTHER COMPANIES' PACS TOO"))
    if a.c2:
        c2(out, R, M, keys, PAC, strata, rows, check, say)
    (out / 'numbers.txt').write_text('\n'.join(say) + '\n', encoding='utf-8')
    (out / 'checks.txt').write_text('\n'.join('\t'.join(c) for c in checks) + '\n', encoding='utf-8')
    bad = [c for c in checks if c[0] == 'FAIL']
    print('\n'.join(say))
    for c in bad:
        print('\t'.join(c))
    print(f'lobby_pac: {len(checks)} checks, {len(bad)} failed')
    return 1 if bad else 0


CLIENT = {'anthropic': r'anthropic', 'qualcomm': r'qualcomm', 'microsoft': r'^microsoft', 'meta': r'^meta platforms', 'google': r'\bgoogle\b', 'goldman_sachs': r'goldman sachs',
          'comcast': r'comcast|nbcuniversal', 'broadcom': r'broadcom', 'amazon': r'^amazon(\.com|$| corporate| web)', 'jpmorgan_chase': r'^jp ?morgan',
          'intel': r'^intel( corp| corporation)?$', 'lockheed_martin': r'lockheed|sikorsky', 'boeing': r'boeing(?! employees)', 'att': r'\bat&t\b', 'pfizer': r'^pfizer', 'walmart': r'wal-?mart'}
QN = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().upper().replace('&', ' AND ')
    return ' '.join(re.sub(r'[^A-Z0-9 ]', ' ', s.replace("'", '')).split())


def jl(p):
    for x in Path(p).read_text(encoding='utf-8').split('\n'):
        if x:
            yield json.loads(x.replace('\\\\', '\\'))  # COPY's text form doubles each backslash


def c2(out, R, M, keys, PAC, strata, rows, check, say, upto='2026-06-30'):
    """Like for like. Named: on any filing for the company covering the quarter of the gift, from the client's effective date on that filing. Gift: a FECA item on the lobbyist's latest LD-203 of that half-year, given by the
    lobbyist (contributor SELF, blank or own surname), whose payee is by name a committee tied to a member, or, where the payee is no tied committee's name,
    whose honoree or payee names one serving member. No hand corrections, so the study's table is beside it as the control."""
    nick = [('MICHAEL', 'MIKE'), ('JAMES', 'JIM'), ('THOMAS', 'TOM'), ('RICHARD', 'DICK'), ('RICHARD', 'RICK'), ('RICHARD', 'RICH'), ('ROBERT', 'BOB'), ('ROBERT', 'ROB'), ('WILLIAM', 'BILL'),
            ('KATHERINE', 'KATIE'), ('KATHERINE', 'CATHERINE'), ('CHARLES', 'CHUCK'), ('STEVEN', 'STEVE'), ('ANTHONY', 'TONY'), ('EDWARD', 'ED'), ('JOSEPH', 'JOE'), ('DANIEL', 'DAN'),
            ('GREGORY', 'GREG'), ('CHRISTOPHER', 'CHRIS'), ('DAVID', 'DAVE'), ('JEFFREY', 'JEFF'), ('RONALD', 'RON'), ('DONALD', 'DON'), ('TIMOTHY', 'TIM'), ('KENNETH', 'KEN'),
            ('DEBBIE', 'DEBORAH'), ('GERALD', 'JERRY'), ('LAWRENCE', 'LARRY'), ('PATRICIA', 'PATTY'), ('SUZANNE', 'SUZAN'), ('BENJAMIN', 'BEN'), ('SAMUEL', 'SAM'), ('JACOB', 'JAKE'), ('ZACHARY', 'ZACH'), ('VICENTE', 'VINCENTE')]
    nk = dd(set)
    for x, y in nick:
        nk[x].add(y)
        nk[y].add(x)
    tied = dd(set)
    for r in tsv(R / 'data/controls/reference_committee_coverage.tsv'):
        tied[norm(r['name'])].add(r['member_key'])
    who, sur = {}, dd(set)
    for k in keys:
        t = [x for x in norm(M[k]['name'].replace('""', '"')).split() if x not in ('JR', 'SR', 'II', 'III', 'IV')]
        particle = len(t) > 2 and t[-2] in ('VAN', 'DE', 'LA', 'DEL', 'MCMORRIS', 'WASSERMAN', 'BLUNT', 'CORTEZ', 'SCHAKOWSKY')
        last = ' '.join(t[-2:]) if particle else t[-1]
        firsts = {x for x in t[:-1] if len(x) > 1}
        who[k] = (last, firsts | {n for f in firsts for n in nk[f]})
        sur[last].add(k)

    def named(text):
        s = ' ' + norm(text) + ' '
        c = {k for last, ks in sur.items() if f' {last} ' in s for k in ks}
        f = {k for k in c if any(f' {x} ' in s for x in who[k][1])}
        if len(f) == 1:
            return f
        if not f and len(c) == 1:
            last = who[next(iter(c))][0]
            rest = [x for x in s.replace(f' {last} ', ' ').split() if len(x) > 2 and x not in TITLES]
            return c if not rest else set()
        return set()
    TITLES = {'REP', 'SEN', 'SENATOR', 'REPRESENTATIVE', 'CONGRESSMAN', 'CONGRESSWOMAN', 'HONORABLE', 'HON', 'THE', 'FOR', 'CONGRESS', 'SENATE', 'MEMBER', 'PAC', 'COMMITTEE', 'ELECT', 'FRIENDS',
              'TEAM', 'VICTORY', 'FUND', 'CAMPAIGN', 'INC'}
    party = re.compile(r'\b(NRCC|NRSC|DCCC|DSCC|RNC|DNC|NATIONAL REPUBLICAN|DEMOCRATIC CONGRESSIONAL|DEMOCRATIC SENATORIAL|NATIONAL COMMITTEE|REPUBLICAN PARTY|DEMOCRATIC PARTY)\b')

    def bind(i):
        p = norm(i.get('payee_name'))
        if tied.get(p):
            return tied[p], 'payee'
        if party.search(p):
            return set(), 'party'
        hn = norm(i.get('honoree_name'))
        if p == 'ROGERS FOR SENATE':  # the candidate in Michigan, not the member from Alabama of the same name
            return set(), 'other person'
        h = named(hn)
        if not h and not any(f' {x} ' in f' {hn} ' for x in sur):  # the honoree gives no member's surname: read the payee
            h = named(p)
        return h, 'honoree' if h else 'none'
    # filings: who was named for which company in which quarter
    nm, nf, cl = dd(dict), collections.Counter(), dd(set)
    people = {}

    def filing(client, y, per, ids, eff):
        if per not in QN:
            return
        for c, p in CLIENT.items():
            if re.search(p, client, re.I):
                nf[(c, f'{y}Q{QN[per]}')] += 1
                cl[c].add(client)
                for i in ids:
                    k = (str(i), f'{y}Q{QN[per]}')
                    nm[c][k] = min(nm[c].get(k, '9999'), eff or '0000')
    for j in jl(HERE.parent / 'record/lake_export/filings2025.jsonl'):
        filing(j['client'], j['year'], j['period'], [x.split('|')[0] for x in j['lobbyists'] or []], j['effective'])
    seen = set()
    for f in sorted((HERE.parent / 'record' / 'pages').glob('filings2026_*/p*.json')):
        for r in json.loads(f.read_bytes())['results']:
            if r['filing_uuid'] in seen:
                continue
            seen.add(r['filing_uuid'])
            filing(r['client']['name'], r['filing_year'], r['filing_period'], [x['lobbyist']['id'] for a in r['lobbying_activities'] for x in a['lobbyists']], r['client'].get('effective_date'))
    want = {i for s in nm.values() for i, _ in s}
    rep, got26, raw26 = {}, set(), 0

    def report(u, lid, rid, y, per, posted, name, items):
        k = (str(lid), str(rid), str(y), per)
        if str(lid) in want and (k not in rep or posted > rep[k][0]):
            rep[k] = (posted, u, name, items or [])
    for j in (j for q in [HERE.parent / 'record/lake_export' / ln.split('\t')[0] for ln in (HERE.parent / 'record/lake_export/contrib2025.parts.tsv').read_text().split('\n')[1:] if ln.startswith('contrib2025.part')] for j in jl(q)):  # the 2025 export in parts, read in order
        report(j['uuid'], j['lobbyist_id'], j['registrant_id'], j['year'], j['period'], j['posted'], j['lobbyist'] or '', j['items'])
    for s in ('contrib2025_late', 'contrib2026_mid'):
        n, cnt = 0, {}
        for f in sorted((HERE.parent / 'record' / 'pages' / s).glob('**/p*.json')):
            d = json.loads(f.read_bytes())
            cnt[f.parent.name] = d['count']
            n = sum(cnt.values())
            for r in d['results']:
                if s == 'contrib2026_mid':
                    got26.add(r['filing_uuid'])
                if r['filer_type'] == 'lobbyist' and r['lobbyist']:
                    report(r['filing_uuid'], r['lobbyist']['id'], r['registrant']['id'], r['filing_year'], r['filing_period'], r['dt_posted'],
                           (r['lobbyist']['first_name'] or '') + ' ' + (r['lobbyist']['last_name'] or ''), r['contribution_items'])
        raw26 = n
    full = raw26 > 0 and len(got26) == raw26 and (HERE.parent / 'record/pages/DONE').exists()
    say.append(f'C2 mid-2026 LD-203 reports saved: {len(got26)} of {raw26}; complete: {full}')
    end = upto if full else '2025-12-31'
    items, how = dd(list), collections.Counter()
    for (lid, rid, y, per), (po, u, name, its) in rep.items():
        ln = norm(name).split()[-1:] or ['?']
        for i in its:
            cn = norm(i.get('contributor_name'))
            if i['contribution_type'] != 'feca' or not (cn in ('SELF', '') or ln[0] in cn.split()) or not (START <= (i['date'] or '') <= end):
                continue
            ks, h = bind(i)
            how[h] += 1
            q = f"{i['date'][:4]}Q{(int(i['date'][5:7]) + 2) // 3}"
            items[(lid, q)].append((ks, F(i['amount'] or 0), u, i))
    tab = {}
    for c in COS:
        t = dd(F)
        for k in nm[c]:
            for ks, u, _, i in items.get(k, []):
                if i['date'] < nm[c][k]:
                    continue
                for m in ks:
                    t[m] += u
        tab[c] = {m for m, v in t.items() if v > 0}, {m for m, v in t.items() if v >= 1000}, len({i for i, q in nm[c] if q <= f'{end[:4]}Q{(int(end[5:7]) + 2) // 3}'}), sum(i['date'] >= e for k, e in nm[c].items() for _, _, _, i in items.get(k, []))
    # control: Anthropic by this rule against the study's table over the same dates
    st = {r['member_key'] for r in rows if r['date'] <= end}
    au = tab['anthropic'][0]
    say.append(f'C2 control through {end}: study table {len(st)} members, automatic rule {len(au)}, in both {len(st & au)}; only in the study {sorted(st - au)}; only automatic {sorted(au - st)}; '
               f'items bound by {dict(how)}')
    ours = {r['lobbyist_id'] for r in rows}
    last = f'{end[:4]}Q{(int(end[5:7]) + 2) // 3}'
    shared = {c: ours & {i for i, q in nm[c] if q <= last} for c in COS}
    say.append(f"C2: of the {len(ours)} lobbyists in the study's table since {START}, named through {last} also for: " + ', '.join(f'{c} {len(v)}' for c, v in shared.items())
               + f"; for at least one of the 15: {len(set().union(*(v for c, v in shared.items() if c != 'anthropic')))}")
    inh = {k for r in rows if r['registrant'] != 'ANTHROPIC' for k in [r['lobbyist_id']] if any(k in v for c, v in shared.items() if c != 'anthropic')}
    say.append('C2: members reached by those shared lobbyists: ' + str(len({r['member_key'] for r in rows if r['lobbyist_id'] in inh})) + '; by the others: '
               + str(len({r['member_key'] for r in rows if r['lobbyist_id'] not in inh})))
    o = []
    for cut, n in (('full period', 0), ('largest 87', 1)):
        for mi, m in ((0, 'L_any'), (1, 'L_1000')):
            t = []
            for c in COS + ['anthropic (study table)']:
                P = PAC[c.split(' ')[0]][n]
                if c in tab:
                    g, nl, ni = tab[c][mi], tab[c][2], tab[c][3]
                else:
                    s = dd(F)
                    for r in rows:
                        if r['date'] <= end:
                            s[r['member_key']] += F(r['amount_usd'])
                    g, nl, ni = {k for k, v in s.items() if v >= (1000 if mi else 1)}, len({r['lobbyist_id'] for r in rows if r['date'] <= end}), sum(r['date'] <= end for r in rows)
                x, np, y, no, d = gap(P, g, keys)
                e = float(sum(F(sum(k in P for k in ks) * sum(k in g for k in ks), len(ks)) for ks in strata.values()))
                t.append([end, cut, m, c, nl, ni, len(g), np, x, pc(x, np), no, y, pc(y, no), d, f'{e:.2f}', f'{x - e:.2f}', f'{exact_tail(strata, P, g, x):.3g}'])
            t.sort(key=lambda r: -r[13])
            o += [r[:13] + [f'{r[13]:.2f}'] + r[14:] for r in t]
    write(out / 'c2_own_lobbyists.tsv', ['gifts_through', 'cut', 'measure', 'company', 'lobbyists_named', 'gift_items', 'members_reached', 'pac_recipients', 'with_gift', 'pct', 'others', 'others_with_gift',
                                         'others_pct', 'gap_points', 'expected_in_strata', 'observed_minus_expected', 'p_exact'], o)
    write(out / 'c2_clients.tsv', ['company', 'client_names_taken', 'filings_by_quarter'],
          [[c, ' | '.join(sorted(cl[c])), ' '.join(f'{q}:{n}' for (x, q), n in sorted(nf.items()) if x == c)] for c in COS])
    return tab


if __name__ == '__main__':
    sys.exit(main())
