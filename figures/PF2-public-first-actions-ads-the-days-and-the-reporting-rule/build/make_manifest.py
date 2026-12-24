#!/usr/bin/env python3
"""Writes MANIFEST.sha256 and MANIFEST.tsv: every file of the entry but these two.   python3 -I -B build/make_manifest.py"""
import hashlib, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
out = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = sorted(x for x in dn if x != '__pycache__')
    for f in sorted(fn):
        rel = os.path.relpath(os.path.join(dp, f), ROOT)
        if rel not in ('MANIFEST.sha256', 'MANIFEST.tsv'):
            b = open(os.path.join(dp, f), 'rb').read()
            out.append((rel, hashlib.sha256(b).hexdigest(), len(b)))
out.sort()
open(os.path.join(ROOT, 'MANIFEST.sha256'), 'w').write(''.join(f'{h}  {p}\n' for p, h, n in out))
open(os.path.join(ROOT, 'MANIFEST.tsv'), 'w').write('path\tsha256\tbytes\n' + ''.join(f'{p}\t{h}\t{n}\n' for p, h, n in out))
print(len(out), 'files')
