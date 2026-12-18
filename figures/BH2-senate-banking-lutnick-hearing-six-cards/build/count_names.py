"""Counts the names of card 5 again from the committee's captions held in this folder, and compares with the table the cards read.
Run: python3 -I -B build/count_names.py     (from the entry folder; prints one line a name and exits 1 on a difference)

The captions are live captions: a line stays on the screen while the next ones are written, and some stretches are painted word by word
with the finished line above shown again in every cue. A name is counted once for each time it was captioned, so repeats of the display
are taken out first. The rule, over the cues in order. A caption line is a repeat, and is dropped, when (1) a kept line that began within
the last 30 seconds has the same text (looked for first), or (2) a kept line that began within the last 5 seconds starts with it (a
shorter painting of the same line). (3) A line that starts with one of the last three kept lines, begun within the last 5 seconds,
replaces it (the same line painted further). The kept lines must equal record/speakers/lines.tsv, line for line.
The control: a narrower rule (a line is dropped only when one of the last three kept lines holds it) keeps some finished lines two or
three times and must give higher counts for Megaspeed and Huang; it was the first rule of this count, and a second count made apart
showed it wrong."""
import csv, re, sys
from pathlib import Path
E = Path(__file__).resolve().parent.parent
sec = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + float(t[6:])
TIME = re.compile(r'^(\d\d:\d\d:\d\d\.\d\d\d) --> (\d\d:\d\d:\d\d\.\d\d\d)')
cues, cur = [], None
for l in (E / 'record/hearing/webcast_captions_text_1.vtt').read_text(encoding='utf-8', errors='replace').split('\n'):
    m = TIME.match(l)
    if m: cur = [m.group(1), m.group(2), []]; cues.append(cur); continue
    if not l.strip() or l.startswith('WEBVTT') or l.startswith('X-TIMESTAMP-MAP'): cur = None; continue
    if cur is not None: cur[2].append(l)

def kept_lines(same_s, part_s):
    com = []
    for s, e, lines in cues:
        ts = sec(s)
        for l in lines:
            near = []
            for c in reversed(com):
                if ts - sec(c[0]) > same_s: break
                near.append(c)
            same = next((c for c in near if c[1] == l), None)
            if same is None: same = next((c for c in near if ts - sec(c[0]) <= part_s and c[1].startswith(l)), None)
            if same is not None: continue
            grow = next((c for c in near[:3] if ts - sec(c[0]) <= part_s and l.startswith(c[1])), None)
            if grow is not None: grow[1] = l; continue
            com.append([s, l])
    return [c[1] for c in com]

def first_rule():
    com = []
    for s, e, lines in cues:
        for l in lines:
            if com and com[-1] == l: continue
            if com and l.startswith(com[-1]): com[-1] = l; continue
            if any(c == l or c.startswith(l) for c in com[-3:]): continue
            com.append(l)
    return com

count = lambda lines, pat: len(re.findall(pat, ' '.join(lines) + ' '))
K = kept_lines(30, 5)
with open(E / 'record/speakers/lines.tsv', encoding='utf-8', newline='') as f:
    held = [r['text'] for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]
ok = K == held
print(f'cues {len(cues)}; lines kept {len(K)}; record/speakers/lines.tsv {len(held)}: ' + ('equal line for line' if ok else 'DIFFERENT'))
with open(E / 'record/speakers/term_search.tsv', encoding='utf-8', newline='') as f:
    T = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
F = first_rule()
for r in T:
    m = re.search(r'regex (\S.*?) over lines\.tsv', r['rule'])
    if not m: continue
    n = count(K, m.group(1)); same = n == int(r['senate_hits']); ok = ok and same
    print(f"{r['term']:24s} counted {n:4d}  table {r['senate_hits']:>4}  {'equal' if same else 'DIFFERENT'}   (the narrower rule: {count(F, m.group(1))})")
ctl = count(F, r'\bMEGA ?SPEED\b') > count(K, r'\bMEGA ?SPEED\b') and count(F, r'\bHUANG\b') > count(K, r'\bHUANG\b')
print('control, the narrower rule counts more for Megaspeed and Huang:', 'yes' if ctl else 'NO')
print('windows (same line s, part line s): Nvidia, Megaspeed, Huang')
for a, b in ((30, 5), (30, 6), (30, 8), (30, 10), (30, 15), (60, 5)):
    k = kept_lines(a, b); print(f'  {a:3d} {b:2d}  {count(k, chr(92) + "bNVIDIA" + chr(92) + "b")}, {count(k, chr(92) + "bMEGA ?SPEED" + chr(92) + "b")}, {count(k, chr(92) + "bHUANG" + chr(92) + "b")}')
print('names: ' + ('PASS' if ok and ctl else 'FAIL'))
sys.exit(0 if ok and ctl else 1)
