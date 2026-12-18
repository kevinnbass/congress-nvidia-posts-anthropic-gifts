"""Writes record.tsv, elements.tsv and claims.tsv of this entry from the tables in record/ (copied from the Dec. 17 set's record),
by script: no number is typed. The card's sentences keep the Dec. 3 card's form; only the hearing's facts change.
Inputs: record/who_spoke.tsv (order and who spoke), record/hearing_ties.tsv (each member's three sums), record/senators_corrected.tsv
(the other 76 senators), record/by_kind_of_committee.tsv (where the employees' gifts went, group "the 24 members").
Usage: python3 -I -B build/make_card.py [--entry <entry folder>]   (writes the three files, replacing them; nothing else)"""
import argparse
import hashlib
from fractions import Fraction
from math import comb
from pathlib import Path

ENTRY = Path(__file__).resolve().parent.parent


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cents(s):
    d, _, f = s.partition('.')
    return int(d) * 100 + int((f + '00')[:2])


def usd(c):
    return f'${c // 100:,}.{c % 100:02d}'


def pct(a, b):
    n = (Fraction(a * 1000, b) * 2 + 1) // 2
    return f'{n // 10}.{n % 10}'


def fisher_two_sided(a, n1, c, n2):
    m = a + c
    whole = comb(n1 + n2, m)
    prob = {k: Fraction(comb(n1, k) * comb(n2, m - k), whole) for k in range(max(0, m - n2), min(m, n1) + 1)}
    return sum((q for q in prob.values() if q <= prob[a]), Fraction(0))


def six(f):
    n = (f * 10 ** 6 * 2 + 1) // 2
    return f'{n // 10 ** 6}.{n % 10 ** 6:06d}'


def two(s):
    return f'{float(s):.2f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--entry', default=str(ENTRY))
    a = ap.parse_args()
    E = Path(a.entry)
    rec = E / 'record'
    ws, ht, sc, bk = (rec / 'who_spoke.tsv', rec / 'hearing_ties.tsv', rec / 'senators_corrected.tsv', rec / 'by_kind_of_committee.tsv')
    who = tsv(ws)
    ties = {r['senator']: r for r in tsv(ht)}
    sen = tsv(sc)
    R = []

    def put(k, v, what, how, *src):
        R.append((k, str(v), what, how, ' | '.join(sha(s) for s in src)))

    put('H.date', '2026-12-17', 'the hearing\'s day', 'record/who_spoke.tsv belongs to the committee\'s webcast of this day', ws)
    put('H.witness', 'Howard Lutnick', 'the one witness, the Secretary of Commerce', 'the committee\'s hearing page (the Dec. 17 set\'s record)', ws)
    members = []
    for i, w in enumerate(who, 1):
        t = ties[w['senator']]
        e, p, l = cents(t['employees_usd']), cents(t['anthropac_usd']), cents(t['lobbyist_usd'])
        spoke = 1 if w['spoke'] == 'yes' else 0
        anyg = 1 if (e or p or l) else 0
        members.append((w['senator'], spoke, e, p, l, anyg))
        put(f'M{i}.name', w['senator'], f'member {i} of the card, in the order of record/who_spoke.tsv', 'record/who_spoke.tsv, column senator', ws)
        put(f'M{i}.spoke', spoke, f'member {i}: 1 when the member spoke', 'record/who_spoke.tsv, column spoke', ws)
        put(f'M{i}.emp_cents', e, f'member {i}: gifts from people who list Anthropic as their employer', 'record/hearing_ties.tsv, employees_usd', ht)
        put(f'M{i}.pac_cents', p, f'member {i}: gifts from AnthroPAC', 'record/hearing_ties.tsv, anthropac_usd', ht)
        put(f'M{i}.lob_cents', l, f'member {i}: gifts from lobbyists named on filings for Anthropic', 'record/hearing_ties.tsv, lobbyist_usd', ht)
        put(f'M{i}.any', anyg, f'member {i}: 1 when a gift stands on any of the three lines', 'from the three rows above', ht)
    sp = [m for m in members if m[1]]
    n_sp, n_m = len(sp), len(members)
    n_any = sum(m[5] for m in sp)
    emp_n, pac_n, lob_n = (sum(1 for m in sp if m[j]) for j in (2, 3, 4))
    emp_c, pac_c, lob_c = (sum(m[j] for m in sp) for j in (2, 3, 4))
    none_names = [m[0] for m in sp if not m[5]]
    rest = [r for r in sen if r['on_senate_banking'] == 'no']
    r_any = sum(1 for r in rest if r['any_of_the_three'] == 'yes')
    r_emp = sum(1 for r in rest if cents(r['employees_usd']) > 0)
    put('N.members', n_m, 'members of the committee', 'rows of record/who_spoke.tsv', ws)
    put('N.spoke', n_sp, 'members who spoke', 'record/who_spoke.tsv, spoke = yes', ws)
    put('N.nospeak', n_m - n_sp, 'members who did not speak', 'record/who_spoke.tsv, spoke != yes', ws)
    put('N.any', n_any, 'speakers with a gift on any of the three lines', 'M<k>.any over the speakers', ws, ht)
    put('N.none', len(none_names), 'speakers with no gift on any line', 'M<k>.any = 0 over the speakers', ws, ht)
    put('N.none_names', '; '.join(none_names), 'their names, in speaking order', 'as above', ws, ht)
    for k, n, c in (('emp', emp_n, emp_c), ('pac', pac_n, pac_c), ('lob', lob_n, lob_c)):
        put(f'L.{k}_cents', c, f'sum on the {k} line over the speakers', 'record/hearing_ties.tsv', ht)
        put(f'L.{k}_n', n, f'speakers with a gift on the {k} line', 'record/hearing_ties.tsv', ht)
    put('R.rest_n', len(rest), 'senators not on the committee', 'record/senators_corrected.tsv, on_senate_banking = no', sc)
    put('R.rest_any', r_any, 'of them, with a gift on any of the three lines', 'any_of_the_three = yes', sc)
    put('R.rest_emp', r_emp, 'of them, with a gift from people who list Anthropic as their employer', 'employees_usd > 0', sc)
    put('R.com_any_pct', pct(n_any, n_sp), 'share, speakers with any', 'N.any / N.spoke', ws, ht)
    put('R.com_emp_pct', pct(emp_n, n_sp), 'share, speakers with employees\' gifts', 'L.emp_n / N.spoke', ws, ht)
    put('R.rest_any_pct', pct(r_any, len(rest)), 'share, other senators with any', 'R.rest_any / R.rest_n', sc)
    put('R.rest_emp_pct', pct(r_emp, len(rest)), 'share, other senators with employees\' gifts', 'R.rest_emp / R.rest_n', sc)
    p_any = six(fisher_two_sided(n_any, n_sp, r_any, len(rest)))
    p_emp = six(fisher_two_sided(emp_n, n_sp, r_emp, len(rest)))
    put('T.p_any', p_any, 'Fisher\'s exact test, two-sided, any line: speakers beside the other senators', 'exact fractions (make_card.py)', ws, ht, sc)
    put('T.p_emp', p_emp, 'the same test on the employees\' line', 'exact fractions (make_card.py)', ws, ht, sc)
    kinds = [r for r in tsv(bk) if r['group'] == 'the 24 members' and r['line'] == "employees'"]
    for i, r in enumerate(kinds, 1):
        put(f'K{i}.kind', r['kind_of_committee_the_gift_was_made_to'], 'kind of committee', 'record/by_kind_of_committee.tsv', bk)
        put(f'K{i}.cents', cents(r['usd']), 'employees\' gifts to that kind', 'record/by_kind_of_committee.tsv, usd', bk)
        put(f'K{i}.n', r['senators'], 'senators with such gifts', 'record/by_kind_of_committee.tsv, senators', bk)
    ktot = sum(cents(r['usd']) for r in kinds)
    put('K.total_cents', ktot, 'sum of the kinds; equals L.emp_cents', 'record/by_kind_of_committee.tsv', bk)
    assert ktot == emp_c, (ktot, emp_c)
    # the card's own keys, under the Dec. 3 build's names
    alias = {'N.any23': n_any, 'L.emp_n23': emp_n}
    for k, v in alias.items():
        put(k, v, 'the same value under the name build.py reads', 'see N.any and L.emp_n', ws, ht)
    V = {r[0]: r[1] for r in R}
    (E / 'record.tsv').write_text('id\tvalue\twhat\thow\tread_from_sha256\n' + ''.join('\t'.join(r) + '\n' for r in R), encoding='utf-8')

    N, M, RN = n_sp, n_m, len(rest)
    sp_txt = f'the {N} who spoke'
    big_label = (f'senators who spoke (all of the committee\'s {M} members)' if N == M
                 else f'senators who spoke ({sum(m[5] for m in members)} of the committee\'s {M} members)')
    pvs = (Fraction(p_any), Fraction(p_emp))
    test = (f'Neither gap sets the {N} apart: with {N} senators, differences this size are within chance '
            f'(exact test: p = {float(p_any):.2f} and p = {float(p_emp):.2f}).') if min(pvs) >= Fraction(1, 20) else ''
    el = [
        ('kicker', 'kicker', 'SENATE BANKING COMMITTEE · HEARING OF DEC. 17, 2026 · THE WITNESS: HOWARD LUTNICK', 'H.date; H.witness'),
        ('title', 'title', f'{n_any} of the {N} senators who spoke at the Senate Banking hearing of Dec. 17 have a gift on any of three lines. So do {r_any} of the other {RN}.', 'N.any; N.spoke; H.date; R.rest_any; R.rest_n'),
        ('big.num', 'big', f'{n_any} of {N}', 'N.any; N.spoke'),
        ('big.label', 'big', big_label, 'N.members; N.spoke'),
        ('cmp.head', 'cmp', f'The same measures: {sp_txt} beside the {RN} senators not on the committee', 'N.spoke; R.rest_n'),
        ('cmp.any.label', 'cmp', 'A gift on any of the three lines', 'N.any; R.rest_any'),
        ('cmp.any.com.who', 'cmp', f'The {N} who spoke', 'N.spoke'),
        ('cmp.any.com.value', 'cmp', f'{n_any} of {N} ({V["R.com_any_pct"]}%)', 'N.any; N.spoke; R.com_any_pct'),
        ('cmp.any.rest.who', 'cmp', f'The other {RN} senators', 'R.rest_n'),
        ('cmp.any.rest.value', 'cmp', f'{r_any} of {RN} ({V["R.rest_any_pct"]}%)', 'R.rest_any; R.rest_n; R.rest_any_pct'),
        ('cmp.emp.label', 'cmp', 'A gift from people who list Anthropic, PBC as their employer', 'L.emp_n; R.rest_emp'),
        ('cmp.emp.com.who', 'cmp', f'The {N} who spoke', 'N.spoke'),
        ('cmp.emp.com.value', 'cmp', f'{emp_n} of {N} ({V["R.com_emp_pct"]}%)', 'L.emp_n; N.spoke; R.com_emp_pct'),
        ('cmp.emp.rest.who', 'cmp', f'The other {RN} senators', 'R.rest_n'),
        ('cmp.emp.rest.value', 'cmp', f'{r_emp} of {RN} ({V["R.rest_emp_pct"]}%)', 'R.rest_emp; R.rest_n; R.rest_emp_pct'),
        ('cmp.test', 'cmp', test, 'N.spoke; T.p_any; T.p_emp'),
        ('line.emp.what', 'line', 'From people who list Anthropic, PBC as their employer', 'L.emp_cents'),
        ('line.emp.sum', 'line', usd(emp_c), 'L.emp_cents'),
        ('line.emp.count', 'line', f'to {emp_n} of {sp_txt}', 'L.emp_n; N.spoke'),
        ('line.pac.what', 'line', 'From its PAC, Anthropic PBC Political Action Committee', 'L.pac_cents'),
        ('line.pac.sum', 'line', usd(pac_c), 'L.pac_cents'),
        ('line.pac.count', 'line', f'to {pac_n} of the {N}', 'L.pac_n; N.spoke'),
        ('line.lob.what', 'line', 'From lobbyists of outside firms, in the quarters when a filing for Anthropic names them', 'L.lob_cents'),
        ('line.lob.sum', 'line', usd(lob_c), 'L.lob_cents'),
        ('line.lob.count', 'line', f'to {lob_n} of the {N}', 'L.lob_n; N.spoke'),
        ('tbl.cap', 'tbl', f'The {N} who spoke, in the order of each one\'s first speaker label in the committee\'s webcast captions; each line\'s sum', 'N.spoke'),
    ]
    for p in ('hd', 'hd2'):
        el += [(f'{p}.name', p, 'Senator', ''), (f'{p}.emp', p, "Employees' gifts", 'L.emp_cents'),
               (f'{p}.pac', p, 'The PAC', 'L.pac_cents'), (f'{p}.lob', p, 'Lobbyists', 'L.lob_cents')]
    for i, m in enumerate(members, 1):
        el.append((f'row.{i}.name', 'row', m[0], f'M{i}.name; M{i}.spoke; M{i}.any'))
        for j, k in ((2, 'emp'), (3, 'pac'), (4, 'lob')):
            el.append((f'row.{i}.{k}', 'row', usd(m[j]) if m[j] else 'none', f'M{i}.{k}_cents'))
    nospeak = [m[0] for m in members if not m[1]]
    el.append(('tbl.nospeak', 'tbl', f'The {M}th member: no speaker label and no name in the webcast captions' if nospeak else '', 'N.nospeak'))
    el.append(('against.head', 'against', "Where the employees' gifts went, by kind of committee: sum, and senators", 'K.total_cents'))
    lab = {'campaign committee': "The senators' campaign committees", 'joint fundraising committee': 'Joint fundraising committees',
           'leadership PAC': 'Leadership PACs'}
    for i, r in enumerate(kinds, 1):
        el.append((f'kind.{i}.label', 'against', lab[r['kind_of_committee_the_gift_was_made_to']], f'K{i}.kind'))
        el.append((f'kind.{i}.value', 'against', f'{usd(cents(r["usd"]))} to {r["senators"]}', f'K{i}.cents; K{i}.n'))
    el.append(('against.none', 'against', f'{len(none_names)} of the {N} with no gift on any of the three lines: {", ".join(none_names)}.', 'N.none; N.none_names; N.spoke'))
    el.append(('against.why', 'against', 'A record of gifts shows who received them, not why anyone asked what they asked.', ''))
    el.append(('foot.dates', 'foot', "Filings on file Nov. 26, 2026; refunds and voids read in reports filed through Dec. 9, 2026. Gifts go to the senators' campaign committees, their joint fundraising committees and their leadership PACs; a gift to a joint fundraising committee is counted whole.", ''))
    el.append(('foot.src', 'foot', "Sources: FEC filings and LD-203 reports, in the repository's tables after two corrections; the committee's webcast captions and roster.", ''))
    out = ['element_id\tpart\tdrawn\ttext\trests_on']
    for k, part, text, ro in el:
        out.append(f'{k}\t{part}\t{"yes" if text else "no"}\t{text}\t{ro}')
    (E / 'elements.tsv').write_text('\n'.join(out) + '\n', encoding='utf-8')
    cl = [('CARD', f'{n_any} of the {N} senators who spoke at the Senate Banking hearing of Dec. 17 have a gift on any of three lines.', 'N.any; N.spoke; H.date'),
          ('CARD', f'So do {r_any} of the other {RN}.', 'R.rest_any; R.rest_n'),
          ('CARD', f'From people who list Anthropic, PBC as their employer: {usd(emp_c)} to {emp_n} of the {N} who spoke.', 'L.emp_cents; L.emp_n; N.spoke'),
          ('CARD', f'From its PAC: {usd(pac_c)} to {pac_n} of the {N}.', 'L.pac_cents; L.pac_n; N.spoke'),
          ('CARD', f'From lobbyists named on filings for Anthropic: {usd(lob_c)} to {lob_n} of the {N}.', 'L.lob_cents; L.lob_n; N.spoke'),
          ('CARD', f'No gift on any of the three lines: {", ".join(none_names)}.', 'N.none_names')]
    (E / 'claims.tsv').write_text('n\twhere\tsentence\trests_on\n' + ''.join(f'{i}\t{w}\t{s}\t{r}\n' for i, (w, s, r) in enumerate(cl, 1)), encoding='utf-8')
    print(f'make_card: {len(R)} record rows, {len(el)} elements ({sum(1 for e in el if e[2])} drawn), {len(cl)} claims; '
          f'{n_any} of {N}; p_any {p_any}, p_emp {p_emp}')


if __name__ == '__main__':
    main()
