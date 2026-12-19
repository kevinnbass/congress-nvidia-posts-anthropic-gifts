#!/usr/bin/env python3
"""Write MANIFEST.sha256: every file of the entry but itself.  python3 -I -B build/make_manifest.py"""
import hashlib, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
out = []
for dp, dn, fn in os.walk(ROOT):
    dn.sort()
    for f in sorted(fn):
        rel = os.path.relpath(os.path.join(dp, f), ROOT)
        if rel != 'MANIFEST.sha256':
            out.append(f"{hashlib.sha256(open(os.path.join(dp, f), 'rb').read()).hexdigest()}  {rel}")
open(os.path.join(ROOT, 'MANIFEST.sha256'), 'w').write('\n'.join(sorted(out, key=lambda s: s[66:])) + '\n')
print(len(out), 'files')
