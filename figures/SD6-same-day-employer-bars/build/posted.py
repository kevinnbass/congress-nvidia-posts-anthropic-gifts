#!/usr/bin/env python3
"""Writes record/posted_picture_strings.tsv: each string or value the posted card draws, as posted and as in this folder's picture.

The posted card is figures/employer-same-day-bars of the public repository github.com/kevinnbass/nvidia-doj-letter-network. Its
values are read from that folder's table of drawn values, study_table_every_gift.tsv, and written as its build_v2.py draws them (the
ratio as the table prints it; same-day gifts and gifts with a thousands comma; the average shuffle to one place under 100 and to no
place from 100 on; the shuffles that reached the real count); its fixed strings are those build_v2.py draws. This folder's side is
read from elements.tsv. A value one picture does not draw is left empty. The rows headline.sentence1 and headline.sentence2 test the
posted headline's two sentences on this folder's numbers (record/bars.tsv).

    python3 -I -B build/posted.py --posted <the posted card's folder> [--folder <this folder>] [--check]

--check writes nothing: it makes the table again and exits 1 unless it equals record/posted_picture_strings.tsv byte for byte.
Prints the largest change of a ratio between the two pictures.
"""
import argparse
import csv
import hashlib
import io
import re
import sys
from decimal import Decimal
from pathlib import Path

LABEL = {'amazon': 'Amazon', 'amd': 'AMD', 'anthropic': 'Anthropic', 'apple': 'Apple', 'att': 'AT&T', 'boeing': 'Boeing',
         'broadcom': 'Broadcom', 'comcast': 'Comcast', 'goldman_sachs': 'Goldman Sachs', 'google': 'Google', 'intel': 'Intel',
         'jpmorgan_chase': 'JPMorgan Chase', 'lockheed_martin': 'Lockheed Martin', 'meta': 'Meta', 'micron': 'Micron',
         'microsoft': 'Microsoft', 'nvidia': 'Nvidia', 'openai': 'OpenAI', 'pfizer': 'Pfizer', 'qualcomm': 'Qualcomm',
         'walmart': 'Walmart'}
RED = ('anthropic', 'openai')
POSTED_HEAD = ["Gifts from OpenAI's and Anthropic's employees land on",
               "the same member of Congress on the same day about twice",
               "as often as the average shuffle of the days gives.",
               "The other {n} employers stand between {lo} and {hi}."]
POSTED_SUB = ["Each bar: an employer's employees' gifts dated the same day as another of its employees' gifts to the",
              "same member, divided by the average of 1,000 shuffles of each month's days. 1.0 = the same as the average",
              "shuffle. The test is a permutation test: the last column counts the shuffles that reached the real count."]
POSTED_FIXED = [
    ('key', "{n} employers · {total} gifts to members of Congress dated 2025 on · one count of the FEC's lines, by employer as filed", 'key'),
    ('head of the bars', '', 'head.all'),
    ('head of the counts column', 'same-day gifts of all · average shuffle', ''),
    ('head of the test column', 'shuffles of 1,000 that reached the real count', 'col.test'),
    ('label of the rule at 1', '1.0 = the same as the average shuffle', 'rule'),
    ('axis label', 'times the average shuffle', 'axis'),
    ('axis tick 0', '0', 'tick.0'), ('axis tick 1', '1', 'tick.1'), ('axis tick 2', '2', 'tick.2'),
    ('foot, first', 'A record of gifts shows who gave and who received, not why. An event, a joint fundraiser, a shared appeal or '
                    'the day a committee enters its receipts can each put several givers on one day.', 'foot1'),
    ('foot, second', "Each shuffle keeps who gave to whom and in which month, and moves only the day. A date is the day a filing gives "
                     "for the gift: the receiving committee's or a conduit's. A gift that a conduit and the committee both report is "
                     "counted once. A giver who is also in Anthropic's count is left out of the other employers (28 gifts of 5 givers). "
                     "Made by scripts and AI models; not checked by a person. Federal campaign filings (FEC) · "
                     "github.com/kevinnbass/nvidia-doj-letter-network, figures/employer-same-day-bars", 'foot2'),
]
COUNTS = re.compile(r'^(?:([0-9,]+) of )?([0-9,]+) gifts(?:; the average shuffle ([0-9.,]+))?$')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def make(posted, F):
    tab_p, fig_p = posted / 'study_table_every_gift.tsv', posted / 'figure.png'
    rows = tsv(tab_p)
    tab = sorted(rows, key=lambda r: -int(r['same_day']) / float(r['shuffle_mean']))
    for r in tab:
        if f"{int(r['same_day']) / float(r['shuffle_mean']):.2f}" != r['ratio']:
            sys.exit(f'posted table: the ratio of {r["employer"]} is not its count over its mean')
    others = [int(r['same_day']) / float(r['shuffle_mean']) for r in tab if r['employer'] not in RED]
    n, lo, hi = len(others), f'{min(others):.1f}', f'{max(others):.1f}'
    total = f"{sum(int(r['lines']) for r in tab):,}"
    el = {r['element_id']: r['text'] for r in tsv(F / 'elements.tsv')}
    bars = tsv(F / 'record' / 'bars.tsv')
    out = []

    def row(element, p, h):
        out.append((element, p, h, '' if not p or not h else ('no' if p == h else 'yes')))

    row('headline', ' '.join(POSTED_HEAD).format(n=n, lo=lo, hi=hi), el['h1'])
    row('sub-head', ' '.join(POSTED_SUB), el['sub'])
    for name, text, here in POSTED_FIXED:
        row(name, text.format(n=len(tab), total=total), el.get(here, '') if here else '')
    place_here = {b['employer']: b['place'] for b in bars}
    for i, r in enumerate(tab, 1):
        c, mean = r['employer'], float(r['shuffle_mean'])
        m = COUNTS.match(el[f'all.{c}.counts'])
        if not m:
            sys.exit(f'elements.tsv all.{c}.counts: not a count this script reads')
        row(f'{c}.place', str(i), place_here[c])
        row(f'{c}.name', LABEL[c], el[f'all.{c}.name'])
        row(f'{c}.ratio', r['ratio'], el[f'all.{c}.val'])
        row(f'{c}.same_day_gifts', f"{int(r['same_day']):,}", m.group(1) or '')
        row(f'{c}.gifts', f"{int(r['lines']):,}", m.group(2))
        row(f'{c}.average_shuffle', f'{mean:.1f}' if mean < 100 else f'{mean:,.0f}', m.group(3) or '')
        row(f'{c}.shuffles_that_reached', f"{int(r['runs_at_or_above']):,}", el[f'all.{c}.test'])
    # the posted headline's two sentences, tested on this folder's numbers
    red = {b['employer']: b for b in bars if b['employer'] in RED}
    s1 = all(Decimal(b['ratio']).quantize(Decimal('0.1')) == Decimal('2.0') for b in red.values())
    oth = [Decimal(b['same_day']) / Decimal(b['shuffle_mean']) for b in bars if b['employer'] not in RED]
    o_lo, o_hi = (f'{x.quantize(Decimal("0.1"))}' for x in (min(oth), max(oth)))
    s2 = len(oth) == n and (o_lo, o_hi) == (lo, hi)
    out.append(('headline.sentence1', ' '.join(POSTED_HEAD[:3]),
                f"OpenAI {red['openai']['ratio']} and Anthropic {red['anthropic']['ratio']}, each 2.0 to one place: "
                + ('holds' if s1 else 'does not hold'), ''))
    out.append(('headline.sentence2', POSTED_HEAD[3].format(n=n, lo=lo, hi=hi),
                f'the other {len(oth)} employers stand between {o_lo} and {o_hi}: ' + ('holds' if s2 else 'does not hold'), ''))
    moves = [(abs(Decimal(p) - Decimal(h)), e.split('.')[0]) for e, p, h, d in out if e.endswith('.ratio')]
    big = max(moves)
    buf = io.StringIO()
    buf.write(f'# as posted: the card figures/employer-same-day-bars of github.com/kevinnbass/nvidia-doj-letter-network, picture '
              f'figure.png sha256 {sha(fig_p)}; its values read from its study_table_every_gift.tsv sha256 {sha(tab_p)}, '
              f'written as its build_v2.py draws them\n')
    buf.write(f'# as here: elements.tsv of this folder, sha256 {sha(F / "elements.tsv")}; places from record/bars.tsv; '
              f'the posted card draws every gift only, no row of gifts of $1,000 or more\n')
    buf.write(f'# the largest change of a ratio: {big[0]} ({LABEL[big[1]]})\n')
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(['element', 'as_posted', 'as_here', 'differs'])
    w.writerows(out)
    return buf.getvalue(), big


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--posted', required=True)
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    F = Path(a.folder)
    text, big = make(Path(a.posted), F)
    p = F / 'record' / 'posted_picture_strings.tsv'
    print(f'posted: the largest change of a ratio {big[0]} ({LABEL[big[1]]}); rows {text.count(chr(10)) - 4}')
    if a.check:
        ok = p.exists() and p.read_text(encoding='utf-8') == text
        print('posted:', 'EQUAL' if ok else 'DIFFERS')
        return 0 if ok else 1
    p.write_text(text, encoding='utf-8')
    print('posted: written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
