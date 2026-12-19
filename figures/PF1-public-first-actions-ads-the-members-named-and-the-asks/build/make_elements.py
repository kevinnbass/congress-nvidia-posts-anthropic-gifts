#!/usr/bin/env python3
"""Write elements.tsv: every string and picture the four cards hold, from tables/elements_card1.tsv to elements_card4.tsv.
  python3 -I -B build/make_elements.py"""
import csv
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
out = ['card\tid\tkind\ttext\tsource']
for n in (1, 2, 3, 4):
    with open(os.path.join(ROOT, 'tables', f'elements_card{n}.tsv'), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            out.append('\t'.join([str(n), r['id'], r['kind'], r['text'], r['source']]))
open(os.path.join(ROOT, 'elements.tsv'), 'w', encoding='utf-8', newline='').write('\n'.join(out) + '\n')
print('elements', len(out) - 1)
