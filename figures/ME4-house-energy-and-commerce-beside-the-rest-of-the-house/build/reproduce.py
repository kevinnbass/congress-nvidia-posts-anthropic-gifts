#!/usr/bin/env python3
"""Rebuilds this figure from the files of this folder alone and compares the result with the files here.
Usage: python3 -I -B build/reproduce.py --out DIR      (DIR must not exist; nothing is removed or overwritten; the check alters only its own planted copies)
Steps: build/make_record.py -> DIR/record.tsv (without the line on the 42 when record.tsv here has none); build/build.py -> DIR/figure.png, DIR/elements.tsv, DIR/render_log.tsv;
build/derive_tables.py -> DIR/rows.tsv, DIR/facts.tsv; build/check.py (the second route, with its planted faults);
build/check_claims.py (the claims against the rebuilt record).
Then record.tsv, elements.tsv, render_log.tsv, rows.tsv and facts.tsv must equal the files here byte for byte, and
figure.png must equal the picture here byte for byte or, with other fonts or another Pillow, stay within the
tolerance below. The last line is REPRODUCED (exit 0) or NOT REPRODUCED (exit 1)."""
import hashlib, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # this folder
B = ROOT / 'build'
TABLES = ['record.tsv', 'elements.tsv', 'render_log.tsv', 'rows.tsv', 'facts.tsv']
TOL_CHANNEL = 48       # a pixel counts as different when any channel differs by more than this
TOL_SHARE = 0.01       # at most this share of pixels may differ (only when the bytes are not identical)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def step(args, log):
    r = subprocess.run([sys.executable, '-I', '-B'] + args, capture_output=True, text=True)
    with open(log, 'x', encoding='utf-8') as fh:
        fh.write(r.stdout + r.stderr)
    last = (r.stdout.strip().splitlines() or [''])[-1]
    print(f'  {Path(args[0]).name}: exit {r.returncode}; {last[:150]}')
    return r.returncode


def figure_within_tolerance(a, b):
    from PIL import Image, ImageChops
    ia, ib = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    if ia.size != ib.size:
        return False, f'size {ia.size} against {ib.size}'
    over = [ch.point(lambda v: 255 if v > TOL_CHANNEL else 0) for ch in ImageChops.difference(ia, ib).split()]
    n = ImageChops.lighter(ImageChops.lighter(over[0], over[1]), over[2]).histogram()[255]
    share = n / (ia.size[0] * ia.size[1])
    return share <= TOL_SHARE, f'{n} pixels ({share:.4%}) differ by more than {TOL_CHANNEL} in a channel'


def main():
    a = sys.argv[1:]
    if len(a) != 2 or a[0] != '--out':
        sys.exit('usage: python3 -I -B build/reproduce.py --out DIR')
    out = Path(a[a.index('--out') + 1]).resolve()
    out.mkdir(parents=True)          # refuses an existing folder
    logs = out / 'logs'
    logs.mkdir()
    rec = str(out / 'record.tsv')
    print('reproduce: the figure of this folder')
    bad = []
    form = [] if any(ln.startswith('F.line42\t') for ln in (ROOT / 'record.tsv').read_text(encoding='utf-8').splitlines()) else ['--no-line-on-the-42']
    if step([str(B / 'make_record.py'), '--out', rec] + form, logs / 'make_record.txt'):
        bad.append('make_record.py')
    if step([str(B / 'build.py'), '--record', rec, '--outdir', str(out)], logs / 'build.txt'):
        bad.append('build.py')
    if step([str(B / 'derive_tables.py'), '--record', rec, '--outdir', str(out)], logs / 'derive_tables.txt'):
        bad.append('derive_tables.py')
    if step([str(B / 'check.py'), '--dir', str(out), '--outdir', str(out / 'check')], logs / 'check.txt'):
        bad.append('check.py')
    if step([str(B / 'check_claims.py'), '--dir', str(out)], logs / 'check_claims.txt'):
        bad.append('check_claims.py')
    for t in TABLES:
        p = out / t
        same = p.exists() and p.read_bytes() == (ROOT / t).read_bytes()
        print(f'  {t}: {"identical" if same else "DIFFERENT"} (sha256 {sha(p)[:16] if p.exists() else "missing"})')
        if not same:
            bad.append(t)
    f = out / 'figure.png'
    if not f.exists():
        bad.append('figure.png'); print('  figure.png: missing')
    elif sha(f) == sha(ROOT / 'figure.png'):
        print(f'  figure.png: identical bytes (sha256 {sha(f)[:16]})')
    else:
        ok, why = figure_within_tolerance(f, ROOT / 'figure.png')
        print(f'  figure.png: bytes differ; {why}: {"within" if ok else "OUTSIDE"} tolerance')
        if not ok:
            bad.append('figure.png')
    if bad:
        print('NOT REPRODUCED: ' + ', '.join(bad))
        sys.exit(1)
    print('REPRODUCED')


if __name__ == '__main__':
    main()
