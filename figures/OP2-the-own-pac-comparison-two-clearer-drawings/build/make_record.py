"""Makes the tables of this entry and every text and mark of its two cards from the two tables copied from the OP1 entry
(record/per_company_corrected.tsv and record/card_rows.tsv, named with their sha256 in record/copied_from_OP1.tsv).
Writes into --out: record/middle_company.tsv (the 15 companies after Anthropic, by gap, and the middle one), record/pooled_other_15.tsv
(what the 15 give when pooled, for LIMITS.md; not drawn), and elements.tsv (every text and mark of figure_a and figure_b, each bound to a table).
First it checks that every row of card_rows.tsv equals its cell of per_company_corrected.tsv (all tied committees, variant A, measure M1).
Usage: python3 -I -B build/make_record.py --out <new folder>      Refuses a folder that exists; removes nothing. Exit 0 done, 1 a check failed."""
import argparse
import sys
from fractions import Fraction
from pathlib import Path

E = Path(__file__).resolve().parent.parent
NAMES = {'anthropic': 'Anthropic', 'qualcomm': 'Qualcomm', 'microsoft': 'Microsoft', 'meta': 'Meta', 'google': 'Google', 'goldman_sachs': 'Goldman Sachs',
         'comcast': 'Comcast', 'broadcom': 'Broadcom', 'amazon': 'Amazon', 'jpmorgan_chase': 'JPMorgan Chase', 'intel': 'Intel',
         'lockheed_martin': 'Lockheed Martin', 'boeing': 'Boeing', 'att': 'AT&T', 'pfizer': 'Pfizer', 'walmart': 'Walmart',
         'amd': 'AMD', 'micron': 'Micron', 'nvidia': 'Nvidia'}
KICKER = "Each company's employees and its own PAC"
COUNTED = "Share of members whose committees received at least $1,000 in total from that company's employees"
FOOT = ("533 members serving Nov. 26, 2026; committees tied to members (campaign committees, leadership PACs, joint fundraisers); each PAC's payments "
        "Jan. 1, 2025 to Nov. 23, 2026, net of voids and refunds (the study counts 87 recipients for AnthroPAC); matched filings since Jan. 1, 2025, "
        "archive through Dec. 3, 2026, coverage varies; source FEC.")
CR = 'record/card_rows.tsv'
OP1 = 'figures/OP1-each-companys-employees-beside-its-own-pac/'
READ = {CR: OP1 + 'record/card_rows.tsv (published OP1 record, copied byte for byte)',
        'record/per_company_corrected.tsv': OP1 + 'record/per_company_corrected.tsv (published OP1 record, copied byte for byte)'}


def rf(src):
    for k, v in READ.items():
        if src.startswith(k):
            return v
    return OP1 + ' (the OP1 entry)' if 'OP1' in src else '-'


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def half_up(x):
    q = Fraction(x)
    s = -1 if q < 0 else 1
    return s * int(abs(q) + Fraction(1, 2))


def signed(n):
    return f'+{n}' if n > 0 else (f'\u2212{-n}' if n < 0 else '0')


def pct(x):
    return f'{half_up(x)}%'


def check_rows(rows, cells):
    F = []
    for r in rows:
        c = cells.get(r['company'])
        if c is None:
            F.append(f'{r["company"]}: no cell in per_company_corrected.tsv')
            continue
        want = [c['recipients'], c['with'], c['others'], c['with2']]
        got = [r['pac_recipients'], r['with_1000_or_more'], r['other_members'], r['with_1000_or_more_others']]
        if want != got:
            F.append(f'{r["company"]}: counts {got} are not the cell {want}')
        if r['shown_as'] == 'ranked':
            a, b = Fraction(int(got[1]), int(got[0])), Fraction(int(got[3]), int(got[2]))
            if abs(float(a * 100) - float(r['share_own_pac_recipients'])) > 6e-5 or abs(float(b * 100) - float(r['share_other_members'])) > 6e-5:
                F.append(f'{r["company"]}: a share is not its counts')
            if abs(float((a - b) * 100) - float(r['gap_points'])) > 6e-5:
                F.append(f'{r["company"]}: the gap is not its shares')
    ranked = [r for r in rows if r['shown_as'] == 'ranked']
    if [r['company'] for r in ranked] != [r['company'] for r in sorted(ranked, key=lambda r: -float(r['gap_points']))]:
        F.append('ranked rows not sorted by gap')
    return F


def cells_of(pc):
    out = {}
    for ln in Path(pc).read_text(encoding='utf-8').rstrip('\n').split('\n')[1:]:
        r = ln.split('\t')
        if r[1:4] == ['all tied committees', 'A', 'M1']:
            out[r[0]] = {'recipients': r[4], 'with': r[5], 'others': r[7], 'with2': r[8], 'gap': r[10]}
    return out


def make(E):
    rows = tsv(E / CR)
    cells = cells_of(E / 'record/per_company_corrected.tsv')
    F = check_rows(rows, cells)
    ranked = [r for r in rows if r['shown_as'] == 'ranked']
    shown = [r for r in rows if r['shown_as'] != 'ranked']
    a = ranked[0]
    others = ranked[1:]
    n = len(others)
    mid_i = (n - 1) // 2 if n % 2 else None
    if a['company'] != 'anthropic' or n != 15 or mid_i is None:
        F.append(f'expected Anthropic first and 15 others with one middle, got {a["company"]} and {n}')
    m = others[mid_i]
    # middle_company.tsv
    mc = ['rank_among_other_15\tcompany\tgap_points\tlarger_gaps_among_the_15\tsmaller_gaps_among_the_15\tmiddle\tread_from']
    for i, r in enumerate(others):
        g = float(r['gap_points'])
        larger = sum(1 for o in others if float(o['gap_points']) > g)
        smaller = sum(1 for o in others if float(o['gap_points']) < g)
        mc.append(f'{i + 1}\t{r["company"]}\t{r["gap_points"]}\t{larger}\t{smaller}\t{"yes" if i == mid_i else "no"}\t{READ[CR]}')
    # pooled_other_15.tsv: company-member pairs, not members
    sr = sum(int(r['pac_recipients']) for r in others)
    sw = sum(int(r['with_1000_or_more']) for r in others)
    so = sum(int(r['other_members']) for r in others)
    swo = sum(int(r['with_1000_or_more_others']) for r in others)
    pa, pb = Fraction(sw, sr) * 100, Fraction(swo, so) * 100
    po = ['what\trecipient_pairs\twith_1000_or_more\tshare_own_pac_recipients\tother_pairs\twith_1000_or_more_others\tshare_other_members\tgap_points\tread_from',
          f'the 15 companies after Anthropic, pooled (a pair is one company and one member; a member can count for several companies)\t{sr}\t{sw}\t{float(pa):.4f}\t{so}\t{swo}\t{float(pb):.4f}\t{float(pa - pb):.4f}\t{READ[CR]}']
    # elements
    el = ['figure\telement_id\tkind\ttext\tvalue\trests_on\tread_from']

    def T(fig, k, text, src):
        el.append(f'{fig}\t{k}\ttext\t{text}\t-\t{src}\t{rf(src)}')

    def M(fig, k, kind, col, v, src):
        el.append(f'{fig}\t{k}\t{kind}\t-\t{col} {float(v):.4f}\t{src}\t{rf(src)}')
    an = NAMES[a['company']]
    a85, a30 = pct(a['share_own_pac_recipients']), pct(a['share_other_members'])
    gap_a = signed(half_up(a['gap_points']))
    src_a = f'{CR} place 1 {a["company"]}'
    # figure a
    T('a', 'kicker', KICKER, f'{CR} shown_as ranked')
    T('a', 'title', f"{a85} of the members AnthroPAC gave to also got $1,000 or more from {an}'s employees. Of other members: {a30}.",
      f'{src_a} share_own_pac_recipients, share_other_members')
    T('a', 'deck', f'A {half_up(a["gap_points"])}-point gap, the largest among {len(ranked)} companies.', f'{CR} place 1 {a["company"]} gap_points; count of ranked rows')
    T('a', 'counted', COUNTED, 'record/per_company_corrected.tsv measure M1')
    T('a', 'read', "Dots far apart: the members a company's PAC gave to were far more likely than other members to have $1,000 or more from its employees. Dots together: about as likely.",
      f'{CR} share_own_pac_recipients, share_other_members')
    T('a', 'key.own', "members that company's own PAC gave to", f'{CR} share_own_pac_recipients')
    T('a', 'key.other', 'other members', f'{CR} share_other_members')
    T('a', 'key.gap', 'gap', f'{CR} gap_printed')
    for i, r in enumerate(ranked, 1):
        k, s = f'r{i:02d}', f'{CR} place {i} {r["company"]}'
        if r['gap_printed'] != signed(half_up(r['gap_points'])):
            F.append(f'{r["company"]}: gap_printed {r["gap_printed"]} is not the rounded gap')
        T('a', k + '.name', NAMES[r['company']], s)
        T('a', k + '.gap', r['gap_printed'] + (' points' if i == 1 else ''), s + ' gap_printed')
        if i == 1:
            T('a', k + '.own.num', a85, s + ' share_own_pac_recipients')
            T('a', k + '.own.lab', 'of the members its own PAC gave to', s + ' share_own_pac_recipients')
            T('a', k + '.oth.num', a30, s + ' share_other_members')
            T('a', k + '.oth.lab', 'of all other members', s + ' share_other_members')
        M('a', k + '.mown', 'dot', 'red' if i == 1 else 'ink', r['share_own_pac_recipients'], s + ' share_own_pac_recipients')
        M('a', k + '.moth', 'dot', 'red' if i == 1 else 'grey', r['share_other_members'], s + ' share_other_members')
    for x in (0, 25, 50, 75, 100):
        T('a', f'axis.{x}', f'{x}%', 'axis')
    T('a', 'nr.label', 'Shown, not ranked: too few to compare', f'{CR} shown_as, mark')
    notes = {'amd': f'PAC gave to {{r}} members', 'micron': 'employees gave $1,000 or more to {w} members', 'nvidia': 'No PAC payment to a member in this period'}
    for j, r in enumerate(shown, 1):
        k, s = f'u{j:02d}', f'{CR} {r["company"]}'
        T('a', k + '.name', NAMES[r['company']], s)
        if r['company'] != 'nvidia':
            M('a', k + '.mown', 'dot', 'muted', r['share_own_pac_recipients'], s + ' share_own_pac_recipients')
            M('a', k + '.moth', 'dot', 'grey', r['share_other_members'], s + ' share_other_members')
        w = int(r['with_1000_or_more']) + int(r['with_1000_or_more_others'])
        T('a', k + '.note', notes[r['company']].format(r=r['pac_recipients'], w=w), s + ' mark')
    T('a', 'nopac', 'No company PAC found for Apple or OpenAI in the FEC file.', 'record/copied_from_OP1.tsv (the OP1 entry, record/company_search.tsv)')
    T('a', 'foot', FOOT, 'the OP1 entry: record/pacs.tsv, record/pac_reports.tsv, record/rules.md')
    # figure b
    mn = NAMES[m['company']]
    m25, m17 = pct(m['share_own_pac_recipients']), pct(m['share_other_members'])
    src_m = f'{CR} place {mid_i + 2} {m["company"]}; record/middle_company.tsv middle yes'
    sm = lambda f: f'{CR} place {mid_i + 2} {m["company"]} {f}; record/middle_company.tsv middle yes'  # noqa: E731
    T('b', 'kicker', KICKER, f'{CR} shown_as ranked')
    T('b', 'title', f"Members AnthroPAC gave to: {a85} also got $1,000 or more from {an}'s employees. Other members: {a30}.",
      f'{src_a} share_own_pac_recipients, share_other_members')
    T('b', 'title2', f'{mn}, the middle of the {n} other companies by gap: {m25} of the members its PAC gave to, {m17} of other members.', sm('share_own_pac_recipients, share_other_members'))
    T('b', 'counted', COUNTED, 'record/per_company_corrected.tsv measure M1')
    T('b', 'b1.name', an, src_a)
    T('b', 'b1.gap', gap_a + ' points', src_a + ' gap_printed')
    T('b', 'b1.own.num', a85, src_a + ' share_own_pac_recipients')
    T('b', 'b1.own.lab', 'of the members AnthroPAC gave to', src_a + ' share_own_pac_recipients')
    T('b', 'b1.oth.num', a30, src_a + ' share_other_members')
    T('b', 'b1.oth.lab', 'of all other members', src_a + ' share_other_members')
    M('b', 'b1.own', 'bar', 'red', a['share_own_pac_recipients'], src_a + ' share_own_pac_recipients')
    M('b', 'b1.oth', 'bar', 'rose', a['share_other_members'], src_a + ' share_other_members')
    T('b', 'b2.name', mn, src_m)
    T('b', 'b2.note', f'the middle of the {n} other companies by gap: {mid_i} larger gaps, {n - 1 - mid_i} smaller', 'record/middle_company.tsv')
    T('b', 'b2.gap', signed(half_up(m['gap_points'])) + ' points', sm('gap_printed'))
    T('b', 'b2.own.num', m25, sm('share_own_pac_recipients'))
    T('b', 'b2.own.lab', f"of the members {mn}'s PAC gave to", sm('share_own_pac_recipients'))
    T('b', 'b2.oth.num', m17, sm('share_other_members'))
    T('b', 'b2.oth.lab', 'of all other members', sm('share_other_members'))
    M('b', 'b2.own', 'bar', 'ink', m['share_own_pac_recipients'], sm('share_own_pac_recipients'))
    M('b', 'b2.oth', 'bar', 'grey', m['share_other_members'], sm('share_other_members'))
    for x in (0, 25, 50, 75, 100):
        T('b', f'axis.{x}', f'{x}%', 'axis')
    T('b', 's.title', f'The gap in points, each of the {len(ranked)} companies', f'{CR} gap_points, places 1 to {len(ranked)}')
    for i, r in enumerate(ranked, 1):
        col = 'red' if i == 1 else ('ink' if r is m else 'grey')
        M('b', f's{i:02d}', 'tick', col, r['gap_points'], f'{CR} place {i} {r["company"]} gap_points')
    q = others[0]
    lo = ranked[-1]
    T('b', 's.lab.first', f'{an} {gap_a}', src_a + ' gap_printed')
    T('b', 's.lab.next', f'{NAMES[q["company"]]} {q["gap_printed"]}, the largest of the other {n}', f'{CR} place 2 {q["company"]} gap_printed')
    T('b', 's.lab.mid', f'{mn} {m["gap_printed"]}', sm('gap_printed'))
    T('b', 's.lab.low', f'{NAMES[lo["company"]]} {lo["gap_printed"]}, the lowest', f'{CR} place {len(ranked)} {lo["company"]} gap_printed')
    T('b', 's.zero', '0', 'axis')
    T('b', 'foot', FOOT, 'the OP1 entry: record/pacs.tsv, record/pac_reports.tsv, record/rules.md')
    return F, '\n'.join(mc) + '\n', '\n'.join(po) + '\n', '\n'.join(el) + '\n', (a, m, mid_i, n, sr, sw, so, swo, pa, pb)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    o = Path(ap.parse_args().out)
    if o.exists():
        sys.exit(f'make_record: {o} exists')
    F, mc, po, el, info = make(E)
    for f in F:
        print('FAULT', f)
    if F:
        print('make_record: FAIL')
        return 1
    (o / 'record').mkdir(parents=True)
    (o / 'record/middle_company.tsv').write_text(mc, encoding='utf-8')
    (o / 'record/pooled_other_15.tsv').write_text(po, encoding='utf-8')
    (o / 'elements.tsv').write_text(el, encoding='utf-8')
    a, m, mid_i, n, sr, sw, so, swo, pa, pb = info
    print(f'make_record: PASS; card_rows.tsv equals per_company_corrected.tsv; middle of the other {n}: {m["company"]} (rank {mid_i + 1}, gap {m["gap_points"]}); '
          f'pooled 15: {sw} of {sr} pairs ({float(pa):.2f}%) against {swo} of {so} ({float(pb):.2f}%), gap {float(pa - pb):.2f}; {el.count(chr(10)) - 1} elements')
    return 0


if __name__ == '__main__':
    sys.exit(main())
