"""Draws the figure: writes figure.html (the page the picture is rendered from, laid out by build/layout.py from elements.tsv and
record.tsv, the fonts written into it) and figure.png (3000 by 3000 pixels: the 1500 by 1500 page at device scale 2).
Before it renders, it opens the page in Chrome (headless, --dump-dom; the page's own script writes where each line of each text and each
mark stands) and tests the layout; a fault stops it with no picture written. The tests (tests() below):
  the page is 1500 by 1500 (3000 by 3000 pixels); the headline takes at most 3 lines and the sub-head at most 3; the foot at most 4 lines;
  the rows (both panels and the medians' row) take at least 60% of the height; the headline's type is at least 2.4 times the smallest
  type; every text at least 8.5 pixels high when the picture is shown 560 pixels wide; every text of a row on one line; nothing above the
  rows but the headline, the sub-head, the key and the panel heads; no line out of its box, its row or the page; no two lines' boxes
  overlapping (boxes, not ink); no dollar amount, "X of Y", date, bill number or quarter broken across two lines.
Usage: python3 -I -B build/build.py --outdir <dir> [--measure | --html-only] [--chrome <path>] [--no-sandbox]
  --measure     tests the layout in the browser and writes figure.html only
  --html-only   writes figure.html only; needs no browser
  --no-sandbox  passed to Chrome, for a host where its own sandbox cannot start (a container)
Writes only new files in --outdir (it refuses a file that exists) and removes nothing; with a browser it also makes a folder browser_home
in --outdir (the browser's own settings). Exit codes: 0 done; 1 a layout test failed; 3 no browser."""
import argparse
import html as H
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout  # noqa: E402

NO_BROWSER = 'no browser on this host: name one with --chrome, or run where Chrome is installed'
S560, MIN560 = 560 / 1500, 8.5
ABOVE_OK = ('h1', 'sub', 'key.', 'panel.')
MAX_LINES = {'h1': 3, 'sub': 3}
FOOT_LINES, MARKS_SHARE, HEAD_RATIO = 4, 0.60, 2.4


def marks_box(m):
    r = [k for k in m['marks'] if k['id'] in ('rows.H', 'rows.S')]
    return min(k['top'] for k in r), max(k['top'] + k['height'] for k in r)


def tests(m):
    """Every layout fault of a measured page (the JSON the page's script writes)."""
    f = []
    if m['width'] != 1500 or m['height'] != 1500:
        f.append(f"the page is {m['width'] * 2} by {m['height'] * 2} pixels, not 3000 by 3000")
    S = {s['id']: s for s in m['strings']}
    body = min(s['font'] for s in m['strings'] if s['id'] != 'h1')
    if S['h1']['font'] < HEAD_RATIO * body - 1e-9:
        f.append(f"headline type {S['h1']['font']} px is under {HEAD_RATIO} times the smallest type, {body} px")
    for i, n in MAX_LINES.items():
        if len(S[i]['lines']) > n:
            f.append(f"{i}: {len(S[i]['lines'])} lines, more than {n}")
    top, bottom = marks_box(m)
    if (bottom - top) / m['height'] < MARKS_SHARE - 1e-9:
        f.append(f"the rows take {(bottom - top) / m['height']:.1%} of the height, under {MARKS_SHARE:.0%}")
    keys = [s for s in m['strings'] if s['id'].startswith('key.')]
    if any(len(s['lines']) > 1 for s in keys) or max(ln['top'] for s in keys for ln in s['lines']) - min(ln['top'] for s in keys for ln in s['lines']) > 4:
        f.append('the key is not one line')
    for s in m['strings']:
        if s['lines'] and max(ln['bottom'] for ln in s['lines']) <= top + 1 and not s['id'].startswith(ABOVE_OK):
            f.append(f"{s['id']}: stands above the rows and is not the headline, sub-head, key or a panel head")
    feet = [s for s in m['strings'] if s['lines'] and min(ln['top'] for ln in s['lines']) >= bottom - 1]
    nf = len({round(ln['top']) for s in feet for ln in s['lines']})
    if nf > FOOT_LINES:
        f.append(f'the foot has {nf} lines, more than {FOOT_LINES}')
    for s in m['strings']:
        if s['id'].startswith('r.') and len(s['lines']) > 1:
            f.append(f"{s['id']}: a text of a row on {len(s['lines'])} lines")
        if s['font'] * S560 < MIN560 - 1e-9:
            f.append(f"{s['id']}: {s['font'] * S560:.2f} px at 560, under {MIN560}")
        for w in s.get('whole', []):
            if w['lines'] != 1:
                f.append(f"{s['id']}: {w['text']!r} broken across {w['lines']} lines")
        b, c = s['box'], s['cell']
        for ln in s['lines']:
            if ln['right'] > b['right'] + 1 or ln['left'] < b['left'] - 1:
                f.append(f"{s['id']}: a line runs out of its box sideways")
            if c and (ln['bottom'] > c['bottom'] + 1 or ln['top'] < c['top'] - 1):
                f.append(f"{s['id']}: a line runs out of its row")
            if ln['bottom'] > m['height'] or ln['right'] > m['width'] - 30:
                f.append(f"{s['id']}: runs off the page or into its right margin")
    lines = [(s['id'], ln) for s in m['strings'] for ln in s['lines']]
    for i in range(len(lines)):
        a = lines[i][1]
        for j in range(i + 1, len(lines)):
            if lines[i][0] == lines[j][0]:
                continue
            b = lines[j][1]
            # the boxes of glyphs run about 1.5 px past their line boxes; 3 px is a collision
            if a['left'] < b['right'] - 3 and b['left'] < a['right'] - 3 and a['top'] < b['bottom'] - 3 and b['top'] < a['bottom'] - 3:
                f.append(f'{lines[i][0]} overlaps {lines[j][0]}')
    return f


def browser(chrome, home, no_sandbox):
    env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / '.config'), XDG_CACHE_HOME=str(home / '.cache'))
    base = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
            '--disable-crash-reporter', '--disable-breakpad', f'--user-data-dir={home}', '--virtual-time-budget=8000']
    return base + (['--no-sandbox'] if no_sandbox else []), env


def measure(html, chrome, home, no_sandbox):
    base, env = browser(chrome, home, no_sandbox)
    r = subprocess.run(base + ['--window-size=1500,1500', '--dump-dom', html.as_uri()], capture_output=True, text=True, env=env, timeout=300)
    m = re.search(r'<pre id="measured"[^>]*>(.*?)</pre>', r.stdout, re.S)
    if not m:
        sys.exit(f'the page wrote no measures (browser exit {r.returncode})')
    return json.loads(H.unescape(m.group(1)))


def png_size(p):
    b = Path(p).read_bytes()[:24]
    return struct.unpack('>II', b[16:24])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--chrome')
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--html-only', action='store_true')
    ap.add_argument('--no-sandbox', action='store_true')
    a = ap.parse_args()
    out = Path(a.outdir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    html, png = out / 'figure.html', out / 'figure.png'
    for p in (html,) + (() if a.html_only or a.measure else (png,)):
        if p.exists():
            sys.exit(f'refused: {p.name} exists in --outdir')
    html.write_text(layout.page(HERE.parent, HERE / 'fonts'))
    if a.html_only:
        print('build: wrote figure.html')
        return
    chrome = a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
    if not chrome or not os.access(chrome, os.X_OK):
        print(NO_BROWSER)
        sys.exit(3)
    home = out / 'browser_home'
    home.mkdir(exist_ok=True)
    m = measure(html, chrome, home, a.no_sandbox)
    faults = tests(m)
    ver = subprocess.run([chrome, '--version'], capture_output=True, text=True).stdout.strip()
    print(f"build: wrote figure.html ({len(m['strings'])} texts, {len(m['marks'])} marks); {ver}; layout: {len(faults)} faults")
    for x in faults:
        print('  LAYOUT', x)
    if faults:
        sys.exit(1)
    if a.measure:
        print('build: PASS (measured; no picture written)')
        return
    base, env = browser(chrome, home, a.no_sandbox)
    subprocess.run(base + ['--window-size=1500,1500', '--force-device-scale-factor=2', f'--screenshot={png}', html.as_uri()],
                   check=True, capture_output=True, env=env, timeout=300)
    w, h = png_size(png)
    if (w, h) != (3000, 3000):
        sys.exit(f'refused: figure.png is {w} by {h}, not 3000 by 3000')
    print('build: wrote figure.png, 3000 by 3000 pixels')
    print('build: PASS')


if __name__ == '__main__':
    main()
