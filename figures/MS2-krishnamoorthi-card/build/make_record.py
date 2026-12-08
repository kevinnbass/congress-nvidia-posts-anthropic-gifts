"""Makes record.tsv from the tables in record/: every name, amount, count and date the card draws or a sentence of claims.tsv
cites, and the words copied from a source, each with its source and the words or rule it was taken by. The labels and the
joining words typed in record/card.tsv are not rows of it. The same file serves the five member cards of the repository.

Counted here from record/members.tsv (the gifts study's rows for the members this card counts), for each member named in
record/named.tsv: the name as drawn, the amount in the column named there, party, state, committee and title; where the
table holds more than one member in the study, the committee's counts and sum in that column, each named member's place
by it, and the posts counted as critical where the table has that column. Copied from record/fixed_rows.tsv: the quoted
words, dates and fixed words of this figure, each with its source.

Usage: python3 -I -B build/make_record.py --out <dir>/record.tsv
Writes only the new file named by --out (it refuses a file that exists) and removes nothing.
"""
import argparse
import csv
import io
from decimal import Decimal
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
PARTY = {'R': 'Republican', 'D': 'Democrat', 'I': 'independent'}


def read_plain(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def money(v):
    v = Decimal(v)
    return f'${v:,.0f}' if v == v.to_integral_value() else f'${v:,.2f}'


def fisher_two_sided(a, b, c, d):
    """Fisher's exact test, two-sided, on the 2 by 2 table [[a, b], [c, d]]: the sum of the probabilities, with the margins fixed,
    of every table no more likely than the one observed. Exact fractions; returns a float."""
    from fractions import Fraction
    from math import comb
    r1, c1, n = a + b, a + c, a + b + c + d
    def prob(x):
        return Fraction(comb(c1, x) * comb(n - c1, r1 - x), comb(n, r1))
    p0 = prob(a)
    return float(sum(prob(x) for x in range(max(0, r1 - (n - c1)), min(r1, c1) + 1) if prob(x) <= p0))


def half_up(x, places):
    """x to the given number of decimals, halves going up."""
    import math
    q = Decimal(10) ** places
    return (Decimal(math.floor(x * q + Decimal('0.5'))) / q).quantize(Decimal(1) / q)


def pct(k, n):
    return half_up(Decimal(100 * k) / Decimal(n), 1)


def drawn_form(name):
    """The table's name without middle initials (a word of one letter and a full stop) and without a nickname in quotation marks."""
    words = [w for w in name.split() if not (len(w) == 2 and w[1] == '.' and w[0].isalpha()) and not w.startswith('"')]
    return ' '.join(words)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    members = read_plain(FOLDER / 'record' / 'members.tsv')
    named = read_plain(FOLDER / 'record' / 'named.tsv')
    fixed = read_plain(FOLDER / 'record' / 'fixed_rows.tsv')
    by_id = {m['bioguide']: m for m in members}
    src = 'record/members.tsv'
    rows = []

    def add(i, kind, value, printed, what, source, words):
        rows.append([i, kind, value, printed, what, source, words])

    study = [m for m in members if m['in_study'] == 'yes']
    columns = sorted({n['column'] for n in named})
    multi = len(study) > 1
    if multi and len(columns) != 1:
        raise SystemExit('make_record: a committee table needs one amount column for every named member')
    for n in named:
        m = by_id[n['bioguide']]
        k, col = n['key'], n['column']
        if drawn_form(m['name']) != n['drawn_name']:
            raise SystemExit(f"make_record: {n['drawn_name']!r} is not the table's name {m['name']!r} without its initials")
        add(f'{k}.name', 'name', m['name'], n['drawn_name'], "the member's name as drawn: the table's name without middle initials",
            src, f"name={m['name']}")
        add(f'{k}.amount', 'amount', m[col], money(m[col]), f"the member's amount in the study's column {col}", src, f'{col}={m[col]}')
        add(f'{k}.party', 'party', m['party'], PARTY[m['party']], "the member's party letter in the study's members table", src,
            f"party={m['party']}")
        add(f'{k}.state', 'state', m['state'], m['state'], "the member's state in the study's members table", src, f"state={m['state']}")
        add(f'{k}.committee', 'committee', m['committee'], m['committee'], "the committee of the member's row in the study's roster table",
            src, f"committee={m['committee']}")
        add(f'{k}.title', 'title', m['title'], m['title'], "the member's title on that committee in the study's roster table (empty: none)",
            src, f"title={m['title']}")
        if multi:
            v = Decimal(m[col])
            higher = sum(1 for o in study if Decimal(o[col]) > v)
            tied = sum(1 for o in study if Decimal(o[col]) == v) - 1
            add(f'{k}.place', 'number', str(higher + 1), str(higher + 1),
                f"the member's place by {col} among the {len(study)} members in the study ({tied} others at the same amount)", src,
                f'1 + count of rows with in_study = yes and {col} above {m[col]}')
            strict = all(Decimal(o[col]) < v for o in study if o['bioguide'] != m['bioguide'])
            add(f'{k}.most', 'rank', 'yes' if strict else 'no', 'MOST' if strict else '',
                f"whether the member's {col} is above that of each other member in the study", src,
                f'{col} above every other row with in_study = yes')
            if 'critical_posts' in m:
                add(f'{k}.critical', 'number', m['critical_posts'], m['critical_posts'],
                    "the member's posts the study counts as critical of or hostile to Nvidia or Jensen Huang, Oct. 27 to Dec. 4, 2026", src,
                    f"critical_posts={m['critical_posts']}")
    if multi:
        col = columns[0]
        withm = [m for m in study if Decimal(m[col]) > 0]
        without = [m for m in study if Decimal(m[col]) <= 0]
        total = sum((Decimal(m[col]) for m in study), Decimal('0'))
        com = study[0]['committee']
        add('COM.n_listed', 'number', str(len(members)), str(len(members)), f'rows of the study\'s roster for {com}', src, 'count of rows')
        add('COM.n_study', 'number', str(len(study)), str(len(study)), "of those, members in the gifts study", src,
            'count of rows with in_study = yes')
        add('COM.n_outside', 'number', str(len(members) - len(study)), str(len(members) - len(study)),
            "rows of the roster with no member in the gifts study", src, 'count of rows with in_study = no')
        add('COM.n_with', 'number', str(len(withm)), str(len(withm)), f'members in the study with {col} above 0', src,
            f'count of rows with in_study = yes and {col} > 0')
        add('COM.n_without', 'number', str(len(without)), str(len(without)), f'members in the study with {col} of 0', src,
            f'count of rows with in_study = yes and {col} = 0')
        add('COM.sum', 'amount', f'{total:.2f}', money(total), f'{col} of the {len(study)} members in the study, summed', src,
            f'sum of {col} over rows with in_study = yes')
        if 'critical_posts' in study[0]:
            cw = sum(1 for m in withm if int(m['critical_posts']) > 0)
            cn = sum(1 for m in without if int(m['critical_posts']) > 0)
            add('COM.crit_with', 'number', str(cw), str(cw), f'of the {len(withm)} with an amount, members with a post counted as critical',
                src, f'count of rows with {col} > 0 and critical_posts > 0')
            add('COM.crit_without', 'number', str(cn), str(cn), f'of the {len(without)} without, members with a post counted as critical',
                src, f'count of rows with in_study = yes, {col} = 0 and critical_posts > 0')
            nw, nn = len(withm), len(without)
            sw, sn = pct(cw, nw), pct(cn, nn)
            gap = half_up(Decimal(100 * cw) / nw - Decimal(100 * cn) / nn, 1)
            p = fisher_two_sided(cw, nw - cw, cn, nn - cn)
            odds = half_up(Decimal(cw * (nn - cn)) / Decimal((nw - cw) * cn), 2)
            add('COM.share_with', 'share', str(sw), f'{sw}%', f'COM.crit_with of COM.n_with, in per cent, to one decimal', 'COM.crit_with; COM.n_with',
                f'100 x {cw} / {nw}')
            add('COM.share_without', 'share', str(sn), f'{sn}%', f'COM.crit_without of COM.n_without, in per cent, to one decimal',
                'COM.crit_without; COM.n_without', f'100 x {cn} / {nn}')
            add('COM.gap_points', 'number', str(gap), f'{gap} points', 'the two shares apart, in points, from the unrounded shares',
                'COM.crit_with; COM.n_with; COM.crit_without; COM.n_without', f'100 x {cw} / {nw} - 100 x {cn} / {nn}')
            add('COM.odds_ratio', 'number', str(odds), str(odds), 'odds ratio of the 2 by 2 table (posted criticism or not, by gift or none)',
                'COM.crit_with; COM.n_with; COM.crit_without; COM.n_without', f'({cw} x {nn - cn}) / ({nw - cw} x {cn})')
            add('COM.fisher_p', 'number', f'{p:.3f}', f'p = {p:.3f}', "Fisher's exact test, two-sided, on that table (build/make_record.py, plain Python)",
                'COM.crit_with; COM.n_with; COM.crit_without; COM.n_without', f'table [[{cw}, {nw - cw}], [{cn}, {nn - cn}]]')
    for f in fixed:
        add(f['id'], f['kind'], f['value'], f['printed'], f['what'], f['source'], f['source_words'])
    ids = [r[0] for r in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit('make_record: an id stands twice')
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(['id', 'kind', 'value', 'printed', 'what', 'source', 'source_words'])
    w.writerows(rows)
    with open(a.out, 'x', encoding='utf-8', newline='') as f:
        f.write(buf.getvalue())
    line = f'make_record: record.tsv {len(rows)} rows; members in the study {len(study)}'
    for n in named:
        line += f"; {n['key']} {money(by_id[n['bioguide']][n['column']])}"
    if multi:
        line += f'; with an amount {len(withm)} of {len(study)}; sum {money(total)}'
    print(line)


if __name__ == '__main__':
    main()
