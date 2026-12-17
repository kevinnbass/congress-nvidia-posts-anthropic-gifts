"""Compares record/gifts_as_filed.tsv (study_usd) with the repository's own table of counted gifts. That table holds serving members only, so the
entries of the candidate are not in it, and the rank of 124 donors cannot be made from it. Compares record/frozen_nov26_givers_by_dollars.tsv
(study_usd_to_serving_members) with the same table's sums by donor too. Reads only; standard library only.
Usage: python3 -I -B build/compare_with_study.py --table <data/money/frozen_employee_gifts.tsv of the repository>"""
import argparse
import sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

E = Path(__file__).resolve().parent.parent
KEY = 'LIN,TAO'   # the study's key for the donor (column name_on_cards)


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--table', required=True)
    a = ap.parse_args()
    k = lambda m, d, u, c, f, t: (m, d, f'{D(u):.2f}', c, f, t)  # noqa: E731
    S = Counter(k(r['bioguide'], r['date'], r['usd'], r['committee'], r['donor_filing_file'], r['donor_filing_tran']) for r in tsv(a.table) if r['name_on_cards'] == KEY)
    G = tsv(E / 'record' / 'gifts_as_filed.tsv')
    M = Counter(k(g['bioguide'], g['date'], g['study_usd'], g['committee'], g['filing_number'], g['transaction_id'] + g['study_split'].replace('none', '')) for g in G if g['standing'] == 'member')
    cand = sum(g['standing'] == 'candidate' for g in G)
    ok = S == M
    T = {}
    for r in tsv(a.table):
        T[r['name_on_cards']] = T.get(r['name_on_cards'], D(0)) + D(r['usd'])
    V = {r['giver_key']: D(r['study_usd_to_serving_members']) for r in tsv(E / 'record' / 'frozen_nov26_givers_by_dollars.tsv') if D(r['study_usd_to_serving_members'])}
    ok = ok and T == V
    print(f'compare: {sum((S & M).values())} of {sum(M.values())} entries for members stand in the study\'s table with the same member, date, study dollars, '
          f'committee, filing and transaction; {sum((S - M).values())} of its rows are not here; {cand} entries for a candidate are outside it')
    print(f'compare: {sum(T.get(x) == v for x, v in V.items())} of {len(T)} donors of that table have the same study dollars for members in record/frozen_nov26_givers_by_dollars.tsv')
    print('compare:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
