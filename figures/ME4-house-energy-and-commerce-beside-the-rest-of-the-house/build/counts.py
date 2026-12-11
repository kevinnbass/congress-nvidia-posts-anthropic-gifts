"""Every count of the figure, from the tables in record/ only. Read by build/make_record.py; writes nothing.
Rules (each named where it is used):
 C1 the House as counted: the House rows of members.tsv, less every member chamber_changes.tsv names as moved to the Senate or
    resigned from the House; the Senate: its rows, less one not on the Senate's page, with one moved to it.
 C2 the roster: the voting members of code IF00 in seats.tsv, in the page's order, matched by study_bioguide.
 C3 a gift: anthropic_employee_all of members.tsv above 0, after the refunds of C4.
 C4 the refunds: each row of take_backs_with_their_filings.tsv whose member is in the House as counted is taken off that
    member's figure, but only when its line is found in the report held in record/ (the line number, the transaction id,
    the date and the amount, read from the report itself). A row for a member outside the House is not applied.
 C5 the exact test: Fisher's two-sided test on the two-by-two table (the group with and without a gift; the rest of its
    chamber with and without), in exact fractions: the sum of the probabilities of every table with the same margins
    that is no more probable than the one observed.
 C6 the 42: every row of gifts_by_committee.tsv, its count beside the rest of its own chamber (C1), by C5.
 C8 the shuffle test (shuffle_test below).
 C9 givers: the names as filed, upper case, hyphens dropped (one name is filed with and without its hyphen).
 C10 the gap in points: a committee's share with a gift less the share of the rest of its own chamber, in exact fractions,
    its members counted from the voting seats of seats.tsv (C2's matching, one seat per member) and the marks of C3 after C4,
    printed to 0.1 point, half up; the counts must equal the committee's row of gifts_by_committee.tsv.
 C7 places: competition ranking of the House as counted by the figure after C4; the marks stop at the most places,
    up to 15, that no two members share."""
from decimal import Decimal
from fractions import Fraction
from math import comb
from common import *

# ---- C5
def fisher_two_sided(a, b, c, d):
    n, K, N = a + b, a + c, a + b + c + d
    den = comb(N, n)
    def pr(x):
        return Fraction(comb(K, x) * comb(N - K, n - x), den)
    lo, hi = max(0, n - (N - K)), min(n, K)
    po = pr(a)
    return sum((p for p in (pr(x) for x in range(lo, hi + 1)) if p <= po), Fraction(0))


def fmt_p(p, digits=6):
    return f'{float(p):.{digits}f}'


def read_fec_line(path, line_no):
    with open(path, encoding='utf-8', errors='replace', newline='') as fh:
        for i, ln in enumerate(fh, 1):
            if i == line_no:
                return ln.rstrip('\r\n').split('\x1c')
    return None


def load():
    M = read_tsv(MEMBERS)
    T = {r['bioguide']: r for r in read_tsv(TOTALS)}
    ch = read_tsv(CHANGES)
    moved = {r['study_bioguide'] for r in ch if r['change'] == 'moved_to_senate'}
    gone = {r['study_bioguide'] for r in ch if r['change'] in ('resigned_house', 'not_on_senate_page')}
    # C1
    house = [r for r in M if r['chamber'] == 'House' and r['bioguide'] not in moved | gone]
    senate = [r for r in M if (r['chamber'] == 'Senate' and r['bioguide'] not in gone) or r['bioguide'] in moved]
    pub = {r['bioguide']: Decimal(r['anthropic_employee_all']) for r in M}
    # C4
    refunds = []
    hb = {r['bioguide'] for r in house}
    for r in read_tsv(REFUNDS):
        f = OWN / r['filing_copy_in_this_folder']
        row = dict(r, applied='no', why='')
        if r['bioguide'] not in hb:
            row['why'] = 'not a member of the House as counted'
        elif not f.exists():
            row['why'] = 'report not held'
        elif sha256(f) != r['filing_copy_sha256']:
            row['why'] = 'report differs from its sha256'
        else:
            ln = read_fec_line(f, int(r['line_number_in_the_filing']))
            ok = (ln is not None and ln[0] == r['form_type'] and ln[1] == r['committee_id'] and ln[2] == r['transaction_id']
                  and r['date'].replace('-', '') in ln and r['amount'] in ln)
            if ok:
                row['applied'] = 'yes'
                row['why'] = f"line {r['line_number_in_the_filing']} of {f.name}: {ln[0]}, {ln[2]}, {r['date'].replace('-', '')}, {r['amount']}"
            else:
                row['why'] = 'line not found in the report'
        refunds.append(row)
    usd = dict(pub)
    for r in refunds:
        if r['applied'] == 'yes':
            usd[r['bioguide']] -= Decimal(r['amount'])
    # C2
    seats = [r for r in read_tsv(SEATS) if r['committee_code'] == CODE and r['seat_kind'] == 'voting member']
    mem = {r['bioguide']: r for r in M}
    roster = []
    for i, s in enumerate(seats, 1):
        b = s['study_bioguide']
        assert b in hb, (b, 'not in the House as counted')
        t = T[b]
        roster.append(dict(seat=i, name=s['member_name_as_printed'], party=mem[b]['party'], state=s['state'] or mem[b]['state'],
                           side=s['side'], title=s['title_as_printed'], bioguide=b, name_in_the_study=mem[b]['name'],
                           usd_published=pub[b], usd=usd[b], since_2025=Decimal(t['anthropic_employee_since_2025']),
                           since_2026=Decimal(t['anthropic_employee_since_2026']), pac=Decimal(t['anthropic_pac']),
                           lobbyist=Decimal(t['anthropic_lobbyist']), replay=Decimal(t['anthropic_employee_replay_all'])))
    rb = {r['bioguide'] for r in roster}
    other = [r for r in house if r['bioguide'] not in rb]
    gift = lambda b: usd[b] > 0
    k = sum(1 for r in roster if r['usd'] > 0); n = len(roster)
    K = sum(1 for r in house if gift(r['bioguide'])); N = len(house)
    p = fisher_two_sided(k, n - k, K - k, (N - n) - (K - k))
    out = dict(moved={b: (mem[b]['name'], mem[b]['state']) for b in moved}, house=house, senate=senate, roster=roster, other=other, refunds=refunds, usd=usd, pub=pub, k=k, n=n, K=K, N=N,
               other_gift=K - k, other_n=N - n, p=p)
    # parties
    for party in ('D', 'R'):
        rk = [r for r in roster if r['party'] == party]
        ro = [r for r in other if r['party'] == party]
        a = sum(1 for r in rk if r['usd'] > 0); c = sum(1 for r in ro if gift(r['bioguide']))
        out[f'party_{party}'] = dict(k=a, n=len(rk), ok=c, on=len(ro), p=fisher_two_sided(a, len(rk) - a, c, len(ro) - c))
    # C6: the 42, each beside the rest of its own chamber (counts as published: the figure's refunds move no member's mark)
    cham = {'House': (N, K), 'Senate': (len(senate), sum(1 for r in senate if usd[r['bioguide']] > 0))}
    tests = []
    for r in read_tsv(ALLC):
        cn, ck = cham[r['chamber']]
        a, nn = int(r['with_any_gift']), int(r['members_counted'])
        tests.append(dict(code=r['code'], chamber=r['chamber'], name=r['committee_as_printed'], k=a, n=nn, ok=ck - a, on=cn - nn,
                          p=fisher_two_sided(a, nn - a, ck - a, (cn - nn) - (ck - a))))
    tests.sort(key=lambda t: (t['p'], t['code']))
    out['tests'] = tests
    out['chambers'] = cham
    # dollars
    hsum_pub = sum(pub[r['bioguide']] for r in house); hsum = sum(usd[r['bioguide']] for r in house)
    csum_pub = sum(r['usd_published'] for r in roster); csum = sum(r['usd'] for r in roster)
    out.update(hsum_pub=hsum_pub, hsum=hsum, csum_pub=csum_pub, csum=csum)
    # C7
    order = sorted(house, key=lambda r: -usd[r['bioguide']])
    place = {}
    for r in order:
        place[r['bioguide']] = 1 + sum(1 for x in house if usd[x['bioguide']] > usd[r['bioguide']])
    cnt = {}
    for v in place.values():
        cnt[v] = cnt.get(v, 0) + 1
    cut = 0
    for c in range(1, 16):
        if all(cnt.get(j, 0) == 1 for j in range(1, c + 1)):
            cut = c
        else:
            break
    out.update(place=place, cut=cut, ties_after_cut=[(x['name'], x['state'], usd[x['bioguide']]) for x in order if place[x['bioguide']] == cut + 1])
    out['largest'] = [(place[x['bioguide']], x['name'], x['state'], usd[x['bioguide']], x['bioguide']) for x in order if place[x['bioguide']] <= 15]
    # by date (frozen gift rows; the refunds of C4 are dated 2026 and are taken off the 2026 dollars)
    G = read_tsv(GIFTS)
    def by_date(bs):
        tot = sum(Decimal(g['usd']) for g in G if g['bioguide'] in bs)
        y26 = sum(Decimal(g['usd']) for g in G if g['bioguide'] in bs and g['date'].startswith('2026'))
        rows = sum(1 for g in G if g['bioguide'] in bs); r26 = sum(1 for g in G if g['bioguide'] in bs and g['date'].startswith('2026'))
        ref = sum(Decimal(r['amount']) for r in refunds if r['applied'] == 'yes' and r['bioguide'] in bs and r['date'].startswith('2026'))
        return dict(tot=tot, y26=y26, rows=rows, r26=r26, ref=ref)
    ob = {r['bioguide'] for r in other}
    out['date_comm'] = by_date(rb); out['date_other'] = by_date(ob)
    out['newest_gift'] = max(g['date'] for g in G)
    out['gift_rows_match_totals'] = all(
        sum((Decimal(g['usd']) for g in G if g['bioguide'] == b), Decimal(0)) == pub[b] for b in rb)
    gu = [g for g in G if g['bioguide'] == roster[0]['bioguide']]
    out['chair_rows'] = len(gu); out['chair_givers'] = len({g['name_as_filed'].replace('-', '').upper() for g in gu})
    out['chair_dates'] = (min(g['date'] for g in gu), max(g['date'] for g in gu)) if gu else ('', '')
    # the other lines (not drawn) and the replay count, each beside the rest of the House
    Tb = T
    for key, col in (('pac', 'anthropic_pac'), ('lobbyist', 'anthropic_lobbyist'), ('replay', 'anthropic_employee_replay_all')):
        a = sum(1 for r in roster if Decimal(Tb[r['bioguide']][col]) > 0)
        c = sum(1 for r in other if Decimal(Tb[r['bioguide']][col]) > 0)
        out[f'line_{key}'] = dict(k=a, n=n, ok=c, on=N - n, p=fisher_two_sided(a, n - a, c, (N - n) - c))
    return out


def seat_bioguide(s, O):
    """The seat's study_bioguide; for a Senate seat the study could not match, the member chamber_changes.tsv names as moved
    to the Senate, when the page's "Last, First" and state are that member's (Kevin Hern, rule 1 of the committee tables)."""
    if s['study_bioguide']:
        return s['study_bioguide']
    for b, (nm, st) in O['moved'].items():
        if s['chamber'] == 'Senate' and s['state'] == st and s['member_name_as_printed'] == f"{nm.split()[-1]}, {' '.join(nm.split()[:-1])}":
            return b
    return ''


def shuffle_test(O, seed=20261211, draws=100000):
    """Rule C8: a test that keeps each member's seats on several committees. Inside each chamber the gift marks (rule C3) are
    shuffled among its members as counted (C1), with Python's random.Random(seed); each draw counts every committee of the 42
    from the voting members of seats.tsv and takes the smallest p (C5, each beside the rest of its own chamber). The result is
    the share of draws whose smallest p is at or below the smallest p observed."""
    import random
    seats = read_tsv(SEATS)
    chamber_of = {r['bioguide']: 'House' for r in O['house']}
    chamber_of.update({r['bioguide']: 'Senate' for r in O['senate']})
    members = {c: [r['bioguide'] for r in O[c.lower()]] for c in ('House', 'Senate')}
    idx = {c: {b: i for i, b in enumerate(members[c])} for c in members}
    comms = []
    for t in O['tests']:
        bs = sorted({seat_bioguide(s, O) for s in seats if s['committee_code'] == t['code'] and s['seat_kind'] == 'voting member'
                     and chamber_of.get(seat_bioguide(s, O)) == t['chamber']})
        assert len(bs) == t['n'], (t['code'], len(bs), t['n'])
        assert sum(1 for b in bs if O['usd'][b] > 0) == t['k'], t['code']
        cn, ck = O['chambers'][t['chamber']]
        nn = t['n']
        table = [float(fisher_two_sided(a, nn - a, ck - a, (cn - nn) - (ck - a))) if max(0, nn - (cn - ck)) <= a <= min(nn, ck) else 1.0
                 for a in range(nn + 1)]
        comms.append((t['chamber'], [idx[t['chamber']][b] for b in bs], table))
    obs = float(O['tests'][0]['p'])
    rng = random.Random(seed)
    marks = {c: [1 if O['usd'][b] > 0 else 0 for b in members[c]] for c in members}
    hit = 0
    for _ in range(draws):
        for c in marks:
            rng.shuffle(marks[c])
        best = min(tab[sum(marks[c][i] for i in ix)] for c, ix, tab in comms)
        if best <= obs * (1 + 1e-9):
            hit += 1
    return dict(seed=seed, draws=draws, hits=hit, share=Fraction(hit, draws))


def gap_points(O, code):
    """Rule C10."""
    from decimal import Decimal, ROUND_HALF_UP
    t = [x for x in O['tests'] if x['code'] == code][0]
    chamber_of = {r['bioguide']: 'House' for r in O['house']}
    chamber_of.update({r['bioguide']: 'Senate' for r in O['senate']})
    bs = sorted({seat_bioguide(s, O) for s in read_tsv(SEATS) if s['committee_code'] == code and s['seat_kind'] == 'voting member'
                 and chamber_of.get(seat_bioguide(s, O)) == t['chamber']})
    k = sum(1 for b in bs if O['usd'][b] > 0)
    cn, ck = O['chambers'][t['chamber']]
    assert (len(bs), k) == (t['n'], t['k']), (code, len(bs), k, t['n'], t['k'])
    pts = Fraction(k, len(bs)) * 100 - Fraction(ck - k, cn - len(bs)) * 100
    printed = str((Decimal(abs(pts.numerator)) / Decimal(pts.denominator)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
    return dict(code=code, name=f"{t['chamber']} {t['name']}", chamber=t['chamber'], k=k, n=len(bs), ok=ck - k, on=cn - len(bs),
                points=f"{float(pts):.4f}", printed=printed, dir='above' if pts > 0 else 'below')
