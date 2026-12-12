"""Runs the title rule again on every measure of the 119th Congress from this folder alone: both titles of every row of
record/all_bills.tsv (bills and joint resolutions) and of record/all_resolutions.tsv (simple and concurrent resolutions).
1. DECIDES, the words of the rule written out in LIMITS.md, The rule: a row with one of them in either title is in. The bills and joint
   resolutions it finds must be the rows of record/ai_bills.tsv, and the other resolutions those marked as resolutions in
   record/read_and_left_out.tsv. No ruling of either table is used to find them.
2. BROUGHT TO THE READING, the wider search (RULE in from_the_source.py: also a bot of any kind, synthetic, frontier and digital forgery in
   any sense): what it finds beyond 1 was read and is out; each such row must stand in record/read_and_left_out.tsv with its reason.
3. Plants faults in the titles, each of which must be rejected.
Usage: python3 -I -B build/run_the_rule.py [--list]   --list prints the bills of 2 beyond 1. Reads only; its last line is PASS or FAIL.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from from_the_source import F, RULE, tsv  # noqa: E402

DECIDES = re.compile(r'(?i:artificial[\s-]+intelligen|machine[\s-]+learning|deep[\s-]+learning|neural net|language model|foundation(?:al)? model|frontier (?:\w+ )?model|\bgenerative'
                     r'|super-?\s?intelligen|chat\s?-?bot|companion bot|deep\s?-?fake|digital(?:ly)? replicas?\b|\bsynthetic (?:\w+ )?(?:media|content)|automated[\s-]+(?:employment[\s-]+)?decision)'
                     r'|(?<![A-Za-z])A\.?I\.?(?!/AN)(?![A-Za-z])')


def run(bills, others, ai, left):
    """What the rule finds in the titles, and every row where that is not what the two tables say."""
    two = lambda r: r['title'] + ' | ' + r['official_title']
    found = {r['bill'] for r in bills if DECIDES.search(two(r))}
    apart = {r['bill'] for r in others if DECIDES.search(two(r))}
    read_out = {r['bill'] for r in bills + others if RULE.search(two(r))} - found - apart
    marked = {b for b, r in left.items() if r['ruling'].startswith('resolution')}
    bad = [f'{b}: the rule finds it, ai_bills.tsv lacks it' for b in sorted(found - set(ai))] + [f'{b}: in ai_bills.tsv, and the rule does not find it' for b in sorted(set(ai) - found)]
    bad += [f'{b}: the resolutions found and those marked do not agree' for b in sorted(apart ^ marked)]
    bad += [f'{b}: brought to the reading, and not listed with a reason' for b in sorted(b for b in read_out if b not in left or not left[b]['why'])]
    T = {r['bill']: (r['title'], r['official_title'], r['introduced'], r['party']) for r in bills + others}
    bad += [f"{b}: its titles, day or party are not those of the table of all measures" for b, r in {**left, **ai}.items() if T.get(b) != (r['title'], r['official_title'], r['introduced'], r['party'])]
    return found, read_out, apart, bad


def main():
    rec = F / 'record'
    bills, others = tsv(rec / 'all_bills.tsv'), tsv(rec / 'all_resolutions.tsv')
    ai, left = {r['bill']: r for r in tsv(rec / 'ai_bills.tsv')}, {r['bill']: r for r in tsv(rec / 'read_and_left_out.tsv')}
    found, read_out, apart, bad = run(bills, others, ai, left)
    for b in bad[:40]:
        print('  DIFFERS', b)
    if '--list' in sys.argv:
        for b in sorted(read_out):
            print(f"  {b}: {left[b]['title']}: {left[b]['why']}")
    print(f'run_the_rule: {len(bills)} bills and joint resolutions, {len(others)} other resolutions, two titles each: {len(found)} AI bills, {len(read_out)} read and out (a word in another sense, or one that does not decide), {len(apart)} resolutions apart; {len(bad)} differences')

    def titled(table, bill, col, new):
        assert sum(r['bill'] == bill for r in table) == 1
        return [dict(r, **{col: new(r[col])}) if r['bill'] == bill else r for r in table]
    plants = {'a bill in no table given a title that names artificial intelligence': lambda: run(titled(bills, 'H.R. 1', 'title', lambda t: t + ' and Artificial Intelligence Act'), others, ai, left),
              'an AI bill whose two titles no longer name it': lambda: run(titled(titled(bills, 'H.R. 193', 'official_title', lambda t: 'For other purposes.'), 'H.R. 193', 'title', lambda t: 'An Act'), others, ai, left),
              'a resolution given a title that names a deepfake': lambda: run(bills, titled(others, 'H.Res. 1', 'title', lambda t: 'On deepfakes'), ai, left),
              'a bill given a title with a synthetic drug, not listed': lambda: run(titled(bills, 'H.R. 1', 'title', lambda t: 'On synthetic opioids'), others, ai, left),
              'one AI bill missing from the table of all bills': lambda: run([r for r in bills if r['bill'] != 'H.R. 193'], others, ai, left)}
    missed = [k for k, f in plants.items() if not f()[3]]
    for m in missed:
        print('  PLANT NOT REJECTED', m)
    print(f'planted titles: {len(plants) - len(missed)} of {len(plants)} rejected')
    good = not bad and not missed
    print('run_the_rule:', 'PASS' if good else 'FAIL')
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
