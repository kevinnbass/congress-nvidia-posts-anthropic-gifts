"""Adds up each senator's speaking time again from the caption segments and compares with the table the cards read.
Run: python3 -I -B build/times_check.py     (from the entry folder; exits 1 on a difference)

A senator's time is every caption segment assigned to that senator, in any senator's stretch, each from its start to the start of the
next segment (the last one to the end of the last stretch). record/speakers/turns.tsv splits each stretch into the time of the senator
whose stretch it is, the witness's and others'; its column senator_seconds therefore leaves out what a senator said inside another
senator's stretch (the chair's calls; a senator's first words before the stretch begins). The witness's time is the column
witness_seconds over all stretches, and must equal the witness's segments added up the same way."""
import csv, sys
from pathlib import Path
E = Path(__file__).resolve().parent.parent
sec = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + float(t[6:])
def tsv(p):
    with open(E / p, encoding='utf-8', newline='') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
S, T, H = tsv('record/speakers/segments.tsv'), tsv('record/speakers/turns.tsv'), tsv('record/hearing_ties.tsv')
end = max(sec(t['end_offset']) for t in T)
tot = {}
for i, s in enumerate(S):
    tot[s['speaker']] = tot.get(s['speaker'], 0.0) + (sec(S[i + 1]['start']) if i + 1 < len(S) else end) - sec(s['start'])
last = lambda name: name.split()[-1]
by_last = {}
for k, v in tot.items(): assert last(k) not in by_last, k; by_last[last(k)] = (k, v)
own = {}
for t in T: own[last(t['speaker'])] = own.get(last(t['speaker']), 0.0) + float(t['senator_seconds'] or 0)
ok = len(H) == 24; rows = []
for h in H:
    name, v = by_last[last(h['senator'])]
    same = abs(v - float(h['senator_seconds'])) < 0.01; ok = ok and same
    rows.append((float(h['senator_seconds']), h['senator'], v, same, v - own.get(last(h['senator']), 0.0)))
for s, name, v, same, extra in sorted(rows, reverse=True):
    m = int(round(s)); print(f'{name:26s} table {s:9.3f} s = {m // 60}:{m % 60:02d}   segments {v:9.3f}  {"equal" if same else "DIFFERENT"}' + (f'   (of it {extra:.1f} s outside the own stretches)' if extra > 0.05 else ''))
w = sum(float(t['witness_seconds'] or 0) for t in T); ws = sum(v for k, (n, v) in by_last.items() if k not in {last(h['senator']) for h in H})
same = abs(w - ws) < 0.01; ok = ok and same
print(f'the witness: witness_seconds over the stretches {w:.3f} s = {w / 60:.1f} minutes; the witness\'s segments {ws:.3f}  {"equal" if same else "DIFFERENT"}')
two = sorted(rows, reverse=True)
print(f'the two longest: {two[0][1]}, {two[1][1]}; the second is {two[1][0] - two[2][0]:.1f} s ahead of the third; the third to the sixth lie within {two[2][0] - two[5][0]:.1f} s')
print('times: ' + ('PASS' if ok else 'FAIL'))
sys.exit(0 if ok else 1)
