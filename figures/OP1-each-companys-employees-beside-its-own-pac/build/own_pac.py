"""Each company's employees beside its own PAC: the statistic of record/rules.md, made again from this entry's own tables and the repository's.

Reads, from the repository: data/members/members.tsv (the 533 members), data/controls/reference_committee_coverage.tsv (every committee tied
to a member, all 1,546 rows), data/controls/employee_lines/part-*.tsv (the lines of people who listed each company as employer) and the
correction of those lines in figures/SD6-same-day-employer-bars/record/ (lines_went.tsv taken out, lines_came.tsv put in, applied as the
APG1 entry applies it); from this folder: record/pac_lines.tsv (every PAC line bound to a member, with its FEC file number and line).
Writes into a new folder:
  per_company.tsv            the count by the rules fixed beforehand, on the raw employee lines (rule 5 as written);
  per_company_corrected.tsv  the same 228 cells on the corrected employee lines (the lines the card is drawn from);
  checks.txt                 every check, the verdict of rule 9 on both counts, and the sensitivity counts of LIMITS.md.
Each table is compared with this folder's record/ copy byte for byte when that copy exists.
Two sums must agree for every PAC: its net dollars by member and by line. --plant moves one dollar on the member side for Microsoft and
must then fail. Standard library only.
Usage: python3 -I -B <this folder>/build/own_pac.py --out <new folder> [--repo <root; default the folder two levels up>] [--plant]
Refuses a folder that exists; removes nothing. Exit 0 when every check passes and the tables equal the record."""
import argparse
import collections
import sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
W0, W1, B0 = '2025-01-01', '2026-11-23', '2026-06-29'
EMPLOYERS = ['anthropic', 'microsoft', 'openai', 'google', 'apple', 'comcast', 'amazon', 'goldman_sachs', 'meta', 'att', 'qualcomm',
             'jpmorgan_chase', 'boeing', 'pfizer', 'lockheed_martin', 'walmart', 'nvidia', 'broadcom', 'micron', 'intel', 'amd']
WITH_PAC = ['anthropic', 'microsoft', 'google', 'comcast', 'amazon', 'goldman_sachs', 'meta', 'att', 'qualcomm', 'jpmorgan_chase', 'boeing',
            'pfizer', 'lockheed_martin', 'walmart', 'nvidia', 'broadcom', 'micron', 'intel', 'amd']
KEY = ('company', 'channel', 'member_key', 'date', 'dollars', 'giver_id', 'recipient', 'filing', 'line', 'transaction')
CV = ('all tied committees', 'campaign committees only')


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--repo', default=str(E.parent.parent))
    ap.add_argument('--plant', action='store_true')
    a = ap.parse_args()
    out, R = Path(a.out), Path(a.repo)
    if out.exists():
        sys.exit(f'own_pac: {out} exists')
    out.mkdir(parents=True)
    checks = []

    def check(name, ok, detail=''):
        checks.append((name, 'PASS' if ok else 'FAIL', str(detail)))

    M = {r['member_key'] for r in tsv(R / 'data/members/members.tsv')}
    check('533 members', len(M) == 533, len(M))
    cov = tsv(R / 'data/controls/reference_committee_coverage.tsv')
    check('committees tied to members: all 1,546 rows read', len(cov) == 1546, len(cov))
    tied = collections.defaultdict(set)
    for c in cov:
        tied[c['committee_id']].add(c['member_key'])
    raw = [r for f in sorted((R / 'data/controls/employee_lines').glob('part-*.tsv')) for r in tsv(f)]
    check('employee lines read', len(raw) == 120600, len(raw))
    sd = R / 'figures/SD6-same-day-employer-bars/record'
    went = collections.Counter(tuple(r[c] for c in KEY) for r in tsv(sd / 'lines_went.tsv'))
    nwent, cor = sum(went.values()), []
    for r in raw:
        k = tuple(r[c] for c in KEY)
        if went[k] > 0:
            went[k] -= 1
        else:
            cor.append(r)
    came = tsv(sd / 'lines_came.tsv')
    cor += came
    check('correction: every line of lines_went.tsv found and taken out; lines_came.tsv put in', sum(went.values()) == 0,
          f'{nwent} out, {len(came)} in, {len(cor)} lines')

    def employee_money(lines):
        emp = collections.defaultdict(float)
        for r in lines:
            if r['date'] >= W0 and r['member_key'] in M and r['member_key'] in tied.get(r['committee_id'], ()):
                emp[(r['company'], r['member_key'])] += float(r['dollars'])
        return {(co, ms): {m for m in M if (emp[(co, m)] >= 1000 if ms == 'M1' else emp[(co, m)] > 0.005)} for co in EMPLOYERS for ms in ('M1', 'M2')}
    with_raw, with_cor = employee_money(raw), employee_money(cor)

    pl = tsv(E / 'record/pac_lines.tsv')
    for ln in pl:
        ln['members'] = ln['member_keys'].split(',')
        ln['amount'] = float(ln['amount'])
    check('PAC lines: every member key is a member, every line inside Jan. 1, 2025 to Nov. 23, 2026',
          all(set(ln['members']) <= M and W0 <= ln['date'] <= W1 for ln in pl), len(pl))

    def nets(co, d0, campaign_only=False, lines=pl):
        nt = collections.defaultdict(float)
        for ln in lines:
            if ln['company'] != co or ln['date'] < d0 or (campaign_only and ln['kind'] != 'campaign committee'):
                continue
            for m in ln['members']:
                nt[m] += ln['amount']
        return nt
    for co in WITH_PAC:
        nt = nets(co, W0)
        if a.plant and co == 'microsoft':
            nt[sorted(nt)[0]] += 1.0
        bm = round(sum(nt.values()), 2)
        bl = round(sum(ln['amount'] * len(ln['members']) for ln in pl if ln['company'] == co), 2)
        check(f'{co}: dollars by member = dollars by line', abs(bm - bl) < 0.005, f'{bm:.2f} / {bl:.2f}')

    def recips(co, var, campaign_only=False, lines=pl):
        if var == 'B':
            return {m for m, v in nets(co, B0, campaign_only, lines).items() if v > 0.005 and m in M}
        pos = {m: v for m, v in nets(co, W0, campaign_only, lines).items() if v > 0.005 and m in M}
        if var == 'A' or len(pos) <= 87:
            return set(pos)
        cut = sorted(pos.values(), reverse=True)[86]
        return {m for m, v in pos.items() if v >= cut - 0.005}

    def table(with_m):
        rows, cells = ['company\tcommittees\tvariant\tmeasure\trecipients\twith\tshare\tothers\twith\tshare\tgap\tmark'], {}
        for co in WITH_PAC:
            for cv in CV:
                for var in 'ABC':
                    Rr = recips(co, var, cv != CV[0])
                    for ms in ('M1', 'M2'):
                        W = with_m[(co, ms)]
                        nR, wR = len(Rr), len(W & Rr)
                        nO, wO = 533 - nR, len(W - Rr)
                        sR = 100 * wR / nR if nR else float('nan')
                        sO = 100 * wO / nO if nO else float('nan')
                        mk = [t for t, c in (('cannot move: recipients over 426', nR > 426), ('cannot move: recipients under 20', nR < 20),
                                             ('cannot move: members with employee money under 20', len(W) < 20),
                                             ('cannot move: members with employee money over 426', len(W) > 426)) if c]
                        cells[(co, cv, var, ms)] = (sR - sO, '; '.join(mk) or '-')
                        rows.append(f'{co}\t{cv}\t{var}\t{ms}\t{nR}\t{wR}\t{sR:.2f}\t{nO}\t{wO}\t{sO:.2f}\t{sR - sO:.2f}\t{"; ".join(mk) or "-"}')
        return rows, cells

    def verdict(cells, cv=CV[0]):
        def rank(ms, var):
            return sorted([(cells[(co, cv, var, ms)][0], co) for co in WITH_PAC if cells[(co, cv, var, ms)][1] == '-'], reverse=True)

        def apart(ms):
            ok, ten = True, 0
            for var in 'ABC':
                rk = rank(ms, var)
                if not rk or rk[0][1] != 'anthropic':
                    ok = False
                elif len(rk) == 1 or rk[0][0] - rk[1][0] >= 10:
                    ten += 1
            return ok and ten >= 2
        lineup = 0
        for var in 'ABC':
            rk = rank('M1', var)
            ag = dict((c, g) for g, c in rk).get('anthropic')
            if ag is not None and (rk[0][1] != 'anthropic' or sum(1 for g, c in rk if c != 'anthropic' and abs(g - ag) <= 10) >= 3):
                lineup += 1
        v = 'STANDS APART' if apart('M1') and apart('M2') else ('THE OTHERS LINE UP TOO' if lineup >= 2 else 'MIXED')
        nxt = '; '.join(f'{ms} {var}: ' + ', '.join(f'{c} {g:+.2f}' for g, c in rank(ms, var)[:3]) for ms in ('M1', 'M2') for var in 'ABC')
        return v, nxt

    p87 = recips('anthropic', 'A')
    w = with_raw[('anthropic', 'M1')]
    check("AnthroPAC: the study's count, 87 recipients; Anthropic on M1 (raw lines) 74 of 87 and 134 of 446",
          (len(w & p87), len(p87), len(w - p87), len(M - p87)) == (74, 87, 134, 446), f'{len(w & p87)} of {len(p87)}, {len(w - p87)} of {len(M - p87)}')
    for name, with_m in (('per_company.tsv', with_raw), ('per_company_corrected.tsv', with_cor)):
        rows, cells = table(with_m)
        (out / name).write_text('\n'.join(rows) + '\n', encoding='utf-8')
        if (E / 'record' / name).exists():
            check(f'{name} equals record/{name} byte for byte', (out / name).read_bytes() == (E / 'record' / name).read_bytes(), f'{len(rows) - 1} rows')
        v, nxt = verdict(cells)
        check(f'verdict of rule 9 on {name}: {v}', v == 'STANDS APART', nxt)
    # sensitivity: AnthroPAC from its own reports alone (the two refunds that stand only in the recipients' reports left out)
    own = [ln for ln in pl if not (ln['company'] == 'anthropic' and ln['how_bound'] == 'APG1 record')]
    p88 = recips('anthropic', 'A', lines=own)
    usd = sum(ln['amount'] for ln in own if ln['company'] == 'anthropic')
    for name, with_m in (('raw', with_raw), ('corrected', with_cor)):
        w = with_m[('anthropic', 'M1')]
        g = 100 * len(w & p88) / len(p88) - 100 * len(w - p88) / (533 - len(p88))
        check(f"AnthroPAC from its own reports alone, {name} employee lines: {len(p88)} recipients, ${usd:,.2f}; added {sorted(p88 - p87)}",
              len(p88) == 88, f'{len(w & p88)} of {len(p88)} against {len(w - p88)} of {533 - len(p88)}, gap {g:+.2f}')
    (out / 'checks.txt').write_text(''.join('\t'.join(c) + '\n' for c in checks), encoding='utf-8')
    for c in checks:
        print('\t'.join(c))
    ok = all(c[1] == 'PASS' for c in checks)
    print('own_pac: PASS' if ok else 'own_pac: FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
