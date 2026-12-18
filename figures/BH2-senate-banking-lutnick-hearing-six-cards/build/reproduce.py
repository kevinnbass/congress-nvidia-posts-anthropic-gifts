"""Draws the six pages and pictures again in a new folder from this entry's own files and compares them with this folder's, byte for byte.
Usage: python3 -I -B build/reproduce.py --out <new folder>   (refuses a folder that exists; removes nothing). Exit 0 when all 12 files are equal."""
import argparse, hashlib, shutil, subprocess, sys
from pathlib import Path

E = Path(__file__).resolve().parent.parent
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
out = Path(a.out).resolve()
if out.exists():
    sys.exit(f'reproduce: {out} exists')
out.mkdir(parents=True)
shutil.copytree(E / 'build', out / 'build', ignore=shutil.ignore_patterns('__pycache__'))
shutil.copytree(E / 'record', out / 'record')
for step in (['build/build_cards.py', 'build/config.json', 'made'], ['build/capture.py', 'made']):
    r = subprocess.run([sys.executable, '-I', '-B'] + [str(out / step[0])] + [str(out / x) for x in step[1:]], capture_output=True, text=True)
    if r.returncode:
        print((r.stdout + r.stderr).strip()); sys.exit(f'reproduce: {step[0]} failed (exit {r.returncode})')
names = [f'hearing-{i}.{x}' for i in range(1, 7) for x in ('html', 'png')]
bad = [n for n in names if sha(out / 'made' / n) != sha(E / n)]
print(f'reproduce: {len(names) - len(bad)} of {len(names)} files equal byte for byte' + (f'; differing {bad}' if bad else ''))
sys.exit(1 if bad else 0)
