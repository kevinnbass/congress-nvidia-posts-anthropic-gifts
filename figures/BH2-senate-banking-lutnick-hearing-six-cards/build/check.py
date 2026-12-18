"""The build's assertions as tests of the tables under record/: the build must pass on the tables as they are, and must stop with a failed
assertion (not another error) on each planted fault below. Usage: python3 -I -B build/check.py   Prints: check: N tests, N pass."""
import csv, io, json, shutil, subprocess, sys, tempfile
from pathlib import Path

E = Path(__file__).resolve().parent.parent
CFG = json.loads((E / 'build/config.json').read_text(encoding='utf-8'))
NOHIT = CFG['no_hit_words']
LONG = CFG['card3_assert']['longest']
SPK = [r['member_key'] for r in csv.DictReader(open(E / 'record/hearing_ties.tsv', encoding='utf-8'), delimiter='\t') if r['spoke'] == 'yes']


def edit_tsv(path, fn):
    rows = list(csv.DictReader(open(path, encoding='utf-8', newline=''), delimiter='\t'))
    head = list(rows[0])
    fn(rows)
    s = io.StringIO(); w = csv.DictWriter(s, head, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    Path(path).write_text(s.getvalue(), encoding='utf-8')


def set_first(col, test, value):
    def f(rows):
        r = next(r for r in rows if test(r)); r[col] = value(r)
    return f


def drop_first(test):
    def f(rows):
        rows.pop(next(i for i, r in enumerate(rows) if test(r)))
    return f


FAULTS = [
    ('the chair\'s speaking seconds set to 0, so the two longest are no longer Scott and Warren', 'record/hearing_ties.tsv',
     set_first('senator_seconds', lambda r: r['member_key'] == LONG[0], lambda r: '0')),
    ('a senator\'s lobbyists\' sum set to 0, so a printed count moves', 'record/hearing_ties.tsv',
     set_first('lobbyist_usd', lambda r: r['spoke'] == 'yes' and float(r['lobbyist_usd'] or 0) > 0, lambda r: '0')),
    ('the times Anthropic was said, plus one (a printed count)', 'record/speakers/term_search.tsv',
     set_first('senate_hits', lambda r: r['term'] == 'Anthropic', lambda r: str(int(r['senate_hits']) + 1))),
    ('a word never said given one hit', 'record/speakers/term_search.tsv',
     set_first('senate_hits', lambda r: r['term'] == NOHIT[-1], lambda r: '1')),
    ('a bill named in the reports set to named by none (a printed count)', 'record/bills.tsv',
     set_first('reports_either', lambda r: int(r['reports_either'] or 0) > 0, lambda r: '0')),
    ('a cosponsor among the 24 removed from a named bill, so a printed count moves', 'record/db/member_named_bills.tsv',
     drop_first(lambda r: r['role'] != 'sponsor' and r['member_key'] in SPK)),
    ('a row dropped from the per-senator table, so 58 of 76 moves', 'record/senators_corrected.tsv',
     drop_first(lambda r: r['on_senate_banking'] != 'yes' and r['any_of_the_three'] == 'yes')),
    ('one senator who spoke marked as silent', 'record/hearing_ties.tsv', set_first('spoke', lambda r: r['spoke'] == 'yes', lambda r: 'no')),
    ('one senator dropped from the rankings', 'record/db/rankings.tsv', drop_first(lambda r: r['is_candidate'] == '')),
]


def run(root):
    r = subprocess.run([sys.executable, '-I', '-B', str(root / 'build/build_cards.py'), str(root / 'build/config.json'), str(root / 'made')], capture_output=True, text=True)
    return r.returncode, r.stderr


def main():
    n, ok = 0, 0
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / 'clean'; shutil.copytree(E / 'build', base / 'build'); shutil.copytree(E / 'record', base / 'record')
        rc, err = run(base); n += 1; ok += rc == 0
        print(('OK   ' if rc == 0 else 'FAIL ') + 'the build passes on the tables as they are' + ('' if rc == 0 else ' | ' + err[-300:]))
        for i, (what, f, fn) in enumerate(FAULTS):
            root = Path(td) / f'f{i}'; shutil.copytree(base / 'build', root / 'build'); shutil.copytree(base / 'record', root / 'record')
            edit_tsv(root / f, fn)
            rc, err = run(root); good = rc != 0 and 'AssertionError' in err; n += 1; ok += good
            print(('OK   ' if good else 'FAIL ') + f'planted fault refused by an assertion: {what}' + ('' if good else f' | exit {rc} ' + err[-200:]))
    print(f'check: {n} tests, {ok} pass; faults refused {ok - 1 if ok else 0} of {len(FAULTS)}')
    return 0 if ok == n else 1


if __name__ == '__main__':
    sys.exit(main())
