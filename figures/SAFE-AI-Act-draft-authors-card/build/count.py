"""Counts the authors' figures from the two tables of record/ (made by build/make_record.py from the repository's tables).
Used by build/check.py; run alone it prints each count. Places are counted as one more than the number of House members with a larger
amount; members with the same amount share a place. Also: the share of all sets of three House members of which two or more hold
such a gift (hypergeometric, from the House count and the count with a gift); each author's lines that give Anthropic as occupation and
another employer; the three authors' lines, first and last date; each author's gifts from people who list Nvidia as employer.
Usage: python3 -I -B build/count.py [--record <folder>]"""
import argparse
from decimal import Decimal
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IDS = {'BEYER': 'B001292', 'MALOY': 'M001228', 'JACOBS': 'J000305'}
WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine'}
KINDS = (('campaign', 'campaign committee'), ('jfc', 'joint fundraising committee'), ('lpac', 'leadership PAC'))


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def ordinal(n):
    suf = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f'{n}{suf}'


def money(x):
    return '%.2f' % (Decimal(x))


def counts(rec):
    rec = Path(rec)
    hm = tsv(rec / 'house_members_dec7.tsv')
    lines = tsv(rec / 'authors_lines_main_count.tsv')
    amt = {r['bioguide']: Decimal(r['anthropic_employee_all']) for r in hm}
    by = {r['bioguide']: r for r in hm}
    C = {'H.n': str(len(hm)), 'H.with': str(sum(1 for v in amt.values() if v > 0))}
    n, k = int(C['H.n']), int(C['H.with'])
    C['H.two_of_three'] = '%.4f' % ((comb(k, 2) * comb(n - k, 1) + comb(k, 3)) / comb(n, 3))
    C['AUTH.lines'] = str(len(lines))
    C['AUTH.first'] = min(r['date'] for r in lines)
    C['AUTH.last'] = max(r['date'] for r in lines)
    for k, b in IDS.items():
        v = amt[b]
        C[f'{k}.all'] = money(v)
        C[f'{k}.place'] = ordinal(1 + sum(1 for x in amt.values() if x > v))
        C[f'{k}.tied'] = str(sum(1 for x in amt.values() if x == v))
        C[f'{k}.pac'] = money(by[b]['anthropic_pac'])
        C[f'{k}.lobbyist'] = money(by[b]['anthropic_lobbyist'])
        C[f'{k}.any_channel'] = by[b]['anthropic_any_channel']
        mine = [r for r in lines if r['bioguide'] == b]
        C[f'{k}.lines'] = str(len(mine))
        C[f'{k}.lines_sum'] = money(sum((Decimal(r['usd']) for r in mine), Decimal(0)))
        for short, kind in KINDS:
            got = [r for r in mine if r['kind'] == kind]
            C[f'{k}.{short}_n'] = str(len(got))
            C[f'{k}.{short}'] = money(sum((Decimal(r['usd']) for r in got), Decimal(0)))
        C[f'{k}.kinds_other'] = str(sum(1 for r in mine if r['kind'] not in dict((v, s) for s, v in KINDS)))
        occ = [r for r in mine if r['occupation_as_filed'] == 'Anthropic' and r['employer_as_filed'] != 'Anthropic']
        C[f'{k}.occ_n'] = str(len(occ))
        C[f'{k}.occ'] = money(sum((Decimal(r['usd']) for r in occ), Decimal(0)))
        C[f'{k}.occ_dates'] = '; '.join(sorted({r['date'] for r in occ})) or 'none'
        C[f'{k}.occ_employers'] = '; '.join(sorted({r['employer_as_filed'] for r in occ})) or 'none'
        C[f'{k}.nvidia'] = money(by[b]['nvidia_employee_all'])
    return C


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--record', default=str(ROOT / 'record'))
    a = ap.parse_args()
    for k, v in counts(a.record).items():
        print(f'{k}\t{v}')
