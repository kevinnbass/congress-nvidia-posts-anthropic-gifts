"""Tests of the tables behind the three cards, each with a planted fault it must refuse. Standard library only. Run from anywhere:
python3 -I -B build/check.py      Exit 0 when every test passes and every plant is refused."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent


def run(*extra):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'make_record.py'), '--out', str(Path(d) / 'x')] + list(extra), capture_output=True, text=True)
        el = (Path(d) / 'x' / 'elements.tsv').read_bytes() if (Path(d) / 'x' / 'elements.tsv').exists() else None
    return r.returncode, r.stdout.strip().split('\n')[-1], el


def main():
    bad = 0
    code, last, el = run()
    same = el == (E / 'elements.tsv').read_bytes()
    print(f'check: make_record.py from record/ alone: exit {code} ({last}); elements.tsv made again {"equal" if same else "NOT equal"} to the entry\'s, byte for byte')
    bad += code != 0 or not same
    for plant, what in (('number', 'a printed number that is not the table\'s (+43 for +42 on row 2 of card 1)'), ('place', 'a printed place that is not the table\'s (third for second)')):
        c, last, _ = run('--plant', plant)
        print(f'check: plant {plant}, {what}: exit {c} ({"refused" if c == 1 else "NOT refused"}; {last})')
        bad += c != 1
    man = [x.split('\t') for x in (E / 'record/pages/manifest.tsv').read_text().rstrip('\n').split('\n')]
    import hashlib
    ok = sum(hashlib.sha256((E / 'record/pages' / m[0]).read_bytes()).hexdigest() == m[3] for m in man)
    print(f'check: record/pages: {ok} of {len(man)} saved lda.gov answers match their sha256 in manifest.tsv')
    bad += ok != len(man) or len(man) != 311
    print('check: PASS' if not bad else f'check: FAIL ({bad})')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
