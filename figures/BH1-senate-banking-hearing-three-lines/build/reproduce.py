"""Makes the record and the card again in a new folder and compares them with this folder's, byte for byte: every file of record/ and
record.tsv (build/make_record.py, from the held captions, pages and input tables), then figure.html, and figure.png when a browser is
named with --chrome (build/build.py --render, from elements.tsv and the record made again). Usage:
python3 -I -B build/reproduce.py --out <a new folder: a full path, or a name for a folder next to this one> [--chrome <path to Google Chrome>]
Writes only into that new folder (it refuses one that exists) and removes nothing; prints a last line PASS or FAIL."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--chrome')
    a = ap.parse_args()
    N = Path(a.out) if Path(a.out).is_absolute() else F.parent / a.out
    if N.exists():
        sys.exit(f'refused: {N.name} exists')
    N.mkdir()
    shutil.copytree(F / 'build', N / 'build', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy(F / 'elements.tsv', N / 'elements.tsv')
    H = F / 'record' / 'hearing'
    p = subprocess.run([sys.executable, '-I', '-B', 'build/make_record.py', '--joined', str(H / 'webcast_captions_text_1.vtt'),
                        '--segments-table', str(H / 'webcast_caption_segments.tsv'), '--membership', str(H / 'committee_membership_page.html'),
                        '--hearing-page', str(H / 'committee_hearing_page.html'), '--cut', str(F / 'record' / 'cut'), '--out', str(N / 'rec')],
                       cwd=N, capture_output=True, text=True)
    print((p.stdout + p.stderr).strip().split('\n')[-1])
    if p.returncode:
        print('reproduce: FAIL')
        return 1
    mine = sorted(str(x.relative_to(F)) for x in (F / 'record').rglob('*') if x.is_file()) + ['record.tsv']
    made = sorted(str(x.relative_to(N / 'rec')) for x in (N / 'rec').rglob('*') if x.is_file())
    bad = [m for m in mine if not (N / 'rec' / m).is_file() or (N / 'rec' / m).read_bytes() != (F / m).read_bytes()]
    bad += [m for m in made if m not in mine]
    shutil.copy(N / 'rec' / 'record.tsv', N / 'record.tsv')
    cmd = [sys.executable, '-I', '-B', 'build/build.py', '--outdir', str(N / 'made')]
    pics = ['figure.html']
    if a.chrome:
        cmd += ['--render', '--chrome', a.chrome]
        pics.append('figure.png')
    else:
        cmd += ['--html-only']
    p = subprocess.run(cmd, cwd=N, capture_output=True, text=True)
    print(p.stdout.strip().split('\n')[-1] if p.stdout.strip() else p.stderr.strip()[-200:])
    if p.returncode:
        print('reproduce: FAIL')
        return 1
    bad += [m for m in pics if (N / 'made' / m).read_bytes() != (F / m).read_bytes()]
    n = len(mine) + len(pics)
    print(f'reproduce: {n - len(bad)} of {n} files made again byte for byte (record/: {len(mine) - 1}, record.tsv, '
          f'{" and ".join(pics)})' + (f'; differ: {bad[:6]}' if bad else ''))
    print('reproduce:', 'PASS' if not bad else 'FAIL')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
