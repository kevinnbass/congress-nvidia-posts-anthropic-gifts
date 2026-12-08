#!/usr/bin/env python3
"""Who received the gifts, by kind of committee: sums the study's dated gift lines (data/money/frozen_employee_gifts.tsv) by its
column kind over the table's lines, and counts the members with a gift who have no line of a campaign committee. LIMITS.md gives
these figures; build/check.py recounts them on its own.

Usage: python3 -I -B build/gifts_by_kind.py [--root DIR]      (the repository root; default two folders above this folder)
Prints one line per kind, then one line: gifts_by_kind: lines N; members with a gift N; with no line of a campaign committee N."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=str(FOLDER.parent.parent))
    a = ap.parse_args()
    with open(Path(a.root) / 'data/money/frozen_employee_gifts.tsv', encoding='utf-8', newline='') as fh:
        lines = list(csv.DictReader(fh, delimiter='\t'))
    by_kind, per_member, kinds_of = defaultdict(Decimal), defaultdict(Decimal), defaultdict(set)
    for r in lines:
        by_kind[r['kind']] += Decimal(r['usd'])
        per_member[r['bioguide']] += Decimal(r['usd'])
        kinds_of[r['bioguide']].add(r['kind'])
    for k in sorted(by_kind):
        print(f'kind {k}: ${by_kind[k]:,.2f}')
    print(f'together: ${sum(by_kind.values(), Decimal(0)):,.2f}')
    with_gift = [b for b, v in per_member.items() if v > 0]
    no_campaign = [b for b in with_gift if 'campaign committee' not in kinds_of[b]]
    print(f'gifts_by_kind: lines {len(lines)}; members with a gift {len(with_gift)}; with no line of a campaign committee {len(no_campaign)}')


if __name__ == '__main__':
    main()
