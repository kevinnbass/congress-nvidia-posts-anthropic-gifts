"""Checks the entry this file stands in. Reads only; writes nothing; removes nothing.
Tests (each prints its count of items and faults):
  inputs     every file of record/ has the sha256 that sources.tsv gives it
  recount    record.tsv and elements.tsv made again by build/make_card.py logic in memory equal the files held (byte for byte)
  numbers    every number of a drawn text of elements.tsv is a value (or a share or sum) of a record row it rests on
  names      each of the members of record/who_spoke.tsv is drawn exactly once as a row name, in that order
  none       the speakers with no gift on any line are drawn by name, all of them, in against.none
  red        in figure.html every red row is a member who spoke with a gift, and every such member is red
  exact      the two p-values of record.tsv counted again in floating point (log-gamma), each within 5e-7; control: 24 of 24 beside 10 of 76 gives p < 0.001
  words      no refused word (paths, tool names, pronouns for a person) in a text file of the entry outside record/
  figure     the texts of figure.html equal the drawn rows of elements.tsv; figure.png is 3000 by 3000 pixels
  manifest   MANIFEST.tsv and MANIFEST.sha256 list every file but the two manifests, with its sha256
Usage: python3 -I -B build/check.py [--entry <folder>]   Last line: check: PASS or check: FAIL."""
import argparse
import hashlib
import importlib.util
import io
import re
import struct
import sys
from contextlib import redirect_stdout
from html import unescape
from math import exp, lgamma
from pathlib import Path

HERE = Path(__file__).resolve().parent


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# each refused pattern is held reversed, so that this file holds none of the words; 1 marks a pattern matched without regard to case
BAD = [(s[::-1], c) for s, c in [
    ('/emoh/', 0),
    ('/tnm/', 0),
    ('/pmt/', 0),
    ('sdaolnwoD', 0),
    ('stuoyap_x', 0),
    ('daphctarcs', 0),
    ('rosivrepus', 0),
    ('ksed eht', 0),
    ('b\\?senalb\\', 0),
    ('edualC', 0),
    ('supO', 0),
    ('xedoC', 0),
    ('TPGb\\', 0),
    ('elbaF', 0),
    ('tidua', 1),
    ('deifirev', 1),
    (']9-0[-Rb\\', 0),
    ('kramkoob', 0),
    ('tnenoppo', 0),
    ('},2{]z-a[.\\+]-.9-0z-aZ-A[@+]-+%_.9-0z-aZ-A[', 0),
    ('b\\)flesreh|flesmih|sreh|mih|reh|sih|ehs|eh:?(b\\', 1),
]]


def pval(a, n1, c, n2):
    lc = lambda n, k: lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)  # noqa: E731
    m = a + c
    lw = lc(n1 + n2, m)
    pr = {k: exp(lc(n1, k) + lc(n2, m - k) - lw) for k in range(max(0, m - n2), min(m, n1) + 1)}
    return sum(q for q in pr.values() if q <= pr[a] * (1 + 1e-7))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--entry', default=str(HERE.parent))
    E = Path(ap.parse_args().entry)
    out = {}

    def res(name, n, faults):
        out[name] = faults
        print(f'{name}: {n} items, {len(faults)} faults' + ''.join(f'\n  FAULT {f}' for f in faults[:8]))

    src = {r['held_here']: r['sha256_of_the_saved_copy_read'] for r in tsv(E / 'sources.tsv')}
    rec_files = sorted(str(p.relative_to(E)) for p in (E / 'record').rglob('*') if p.is_file())
    F = [f'{p}: no sha256 in sources.tsv' for p in rec_files if p not in src]
    F += [f'{p}: sha256 differs' for p, h in src.items() if not (E / p).is_file() or sha(E / p) != h]
    res('inputs', len(rec_files), F)

    # recount: run make_card's main against a copy in memory by pointing it at the entry and comparing what it would write
    spec = importlib.util.spec_from_file_location('mc', E / 'build' / 'make_card.py')
    mc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mc)
    held = {n: (E / n).read_bytes() for n in ('record.tsv', 'elements.tsv', 'claims.tsv')}
    written = {}
    real_write = Path.write_text

    def fake(self, data, encoding=None):
        written[self.name] = data.encode('utf-8')
    Path.write_text = fake
    try:
        sys.argv = ['make_card.py', '--entry', str(E)]
        with redirect_stdout(io.StringIO()):
            mc.main()
    finally:
        Path.write_text = real_write
    F = [f'{n}: made again, differs from the file held' for n in held if written.get(n) != held[n]]
    res('recount', len(held), F)

    R = {r['id']: r['value'] for r in tsv(E / 'record.tsv')}
    els = [e for e in tsv(E / 'elements.tsv') if e['drawn'] == 'yes']
    F = []
    n = 0
    for e in els:
        keys = [k.strip() for k in e['rests_on'].split(';') if k.strip()]
        vals = set()
        for k in keys:
            v = R.get(k)
            if v is None:
                F.append(f'{e["element_id"]}: rests on {k}, not a record row')
                continue
            vals |= {v, v.replace('.', '')}
            if re.fullmatch(r'-?[0-9]+', v) and k.endswith('cents'):
                c = int(v)
                vals |= {f'{c // 100:,}.{c % 100:02d}'}
            if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', v):
                vals |= {str(int(v[8:])), v[:4]}
            if re.fullmatch(r'0\.[0-9]+', v):
                vals.add(f'{float(v):.2f}')
        for num in re.findall(r'[0-9][0-9,]*(?:\.[0-9]+)?', e['text']):
            n += 1
            if keys and num not in vals and num.replace(',', '') not in vals:
                F.append(f'{e["element_id"]}: "{num}" is not a value of {keys}')
    res('numbers', n, F)

    who = tsv(E / 'record' / 'who_spoke.tsv')
    S = {e['element_id']: e['text'] for e in els}
    drawn = [S.get(f'row.{i}.name') for i in range(1, len(who) + 1)]
    F = [f'row {i}: {d!r}, the record has {w["senator"]!r}' for i, (d, w) in enumerate(zip(drawn, who), 1) if d != w['senator']]
    allnames = [v for k, v in S.items() if re.fullmatch(r'row\.[0-9]+\.name', k)]
    F += [f'{w["senator"]} drawn {allnames.count(w["senator"])} times' for w in who if allnames.count(w['senator']) != 1]
    res('names', len(who), F)

    nn = [x for x in R.get('N.none_names', '').split('; ') if x]
    F = [f'{x} not in against.none' for x in nn if x not in S.get('against.none', '')]
    res('none', len(nn), F)

    html = (E / 'figure.html').read_text(encoding='utf-8')
    F = []
    rows = re.findall(r'<div class="(row[^"]*)" data-row="(M[0-9]+)"', html)
    for cls, m in rows:
        want = R[f'{m}.any'] == '1' and R[f'{m}.spoke'] == '1'
        if ('red' in cls.split()) != want:
            F.append(f'{m}: drawn {"red" if "red" in cls else "plain"}, record says {want}')
    res('red', len(rows), F)

    N, RN = int(R['N.spoke']), int(R['R.rest_n'])
    F = []
    for key, a, c in (('T.p_any', int(R['N.any']), int(R['R.rest_any'])), ('T.p_emp', int(R['L.emp_n']), int(R['R.rest_emp']))):
        if abs(pval(a, N, c, RN) - float(R[key])) > 5e-7:
            F.append(f'{key}: {R[key]}, counted again {pval(a, N, c, RN):.6f}')
    if not pval(24, 24, 10, 76) < 0.001:
        F.append('control 24 of 24 beside 10 of 76 not below 0.001')
    res('exact', 3, F)

    texts = [p for p in E.rglob('*') if p.is_file() and p.suffix in ('.md', '.tsv', '.py', '.txt', '.sha256', '.html')
             and 'record' not in p.relative_to(E).parts and p.name != 'check.py']
    F = []
    for p in texts:
        t = p.read_text(encoding='utf-8', errors='replace')
        if p.name == 'figure.html':
            t = unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'url\(data:[^)]*\)', '', t)))
        for b, caseless in BAD:
            for mm in re.finditer(b, t, flags=re.I if caseless else 0):
                F.append(f'{p.relative_to(E)}: "{mm.group(0)}"')
    res('words', len(texts), F)

    got = {}
    for k, v in re.findall(r'data-el="([^"]+)">(.*?)</div>', html):
        got[k] = unescape(re.sub(r'<[^>]+>', '', v))
    F = [f'{k}: figure.html differs from elements.tsv' for k in S if got.get(k) != S[k]]
    F += [f'{k}: drawn but not a drawn row' for k in got if k not in S]
    png = (E / 'figure.png').read_bytes()
    w, h = struct.unpack('>II', png[16:24])
    if (w, h) != (3000, 3000):
        F.append(f'figure.png {w} by {h}')
    res('figure', len(S) + 1, F)

    files = sorted(str(p.relative_to(E)) for p in E.rglob('*') if p.is_file() and p.name not in ('MANIFEST.tsv', 'MANIFEST.sha256')
                   and '__pycache__' not in p.parts)
    m1 = {r['path']: r['sha256'] for r in tsv(E / 'MANIFEST.tsv')}
    m2 = dict(reversed(ln.split('  ', 1)) for ln in (E / 'MANIFEST.sha256').read_text().strip().split('\n'))
    F = []
    for f in files:
        h = sha(E / f)
        if m1.get(f) != h or m2.get(f) != h:
            F.append(f'{f}: not listed with its sha256')
    F += [f'{f}: listed, not a file' for f in set(m1) | set(m2) if f not in files]
    res('manifest', len(files), F)

    bad = sum(len(v) for v in out.values())
    print(f'check: {"PASS" if not bad else "FAIL"} ({len(out)} tests, {bad} faults)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
