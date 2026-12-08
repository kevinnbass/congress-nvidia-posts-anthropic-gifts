#!/usr/bin/env python3
"""A second route for the Senate Banking figure. It does not read record.tsv: it reads the four tables in record/ itself
(the members' table, totals.tsv, the pairs and, for the four role lines whose table cell holds a committee code,
fixed_rows.tsv), recounts in whole cents the amounts, totals and counts it compares, and compares them with what was drawn:
the texts in elements.tsv, the bars and marks in render_log.tsv, and the bars in figure.png itself (the colour inside each
bar's end and just past it). It prints which drawn strings it compared and which rows of totals.tsv it recounted. It then
runs planted faults, each of which changes a number or a name the figure prints, or the table cell behind one, and must be
rejected for its own reason; a planted fault that makes this script crash is counted as not caught.

Usage: python3 -I -B build/check.py [--dir DIR]      (DIR holds elements.tsv, render_log.tsv and figure.png; default this folder)
Last line: 'check: PASS (real-run problems 0; planted faults rejected N of N)' (exit 0) or 'check: FAIL ...' (exit 1)."""
import argparse, copy, re, sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
X0, X1, SCALE_MAX = 1340, 2600, 900000
OWN, ANT = (0x3A, 0x6E, 0xA5), (0xC8, 0x64, 0x3B)
C = lambda s: int((Decimal(s) * 100).to_integral_value())          # dollars as text -> whole cents


def table(p):
    lines = Path(p).read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]


def dollars(cents, whole=False):
    if whole:
        return f"${int((Decimal(cents) / 100).quantize(Decimal('1'), rounding=ROUND_HALF_UP)):,}"
    return f'${cents // 100:,}.{cents % 100:02d}'


MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def load(d):
    return dict(fig=table(ROOT / 'record' / 'fig_24_senators_anthropic_beside_owners.tsv'),
                fixed={r['id']: r for r in table(ROOT / 'record' / 'fixed_rows.tsv')},
                tot={r['what']: r['value'] for r in table(ROOT / 'record' / 'totals.tsv')},
                pairs=table(ROOT / 'record' / 'idea_named_pairs.tsv'),
                el={r['element_id']: r for r in table_csv(d / 'elements.tsv')},
                log=table_csv(d / 'render_log.tsv'),
                img=Image.open(d / 'figure.png').convert('RGB'))


def table_csv(p):
    import csv
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def under_name(r, fixed, common):
    """the line under a member's name, from the members' table: party letter, the role in words, the filings-through day
    where it differs from the most common one. A role cell that holds a committee code is read from fixed_rows.tsv, whose
    row must name that cell."""
    keep = [x.strip() for x in r['banking_role'].split(';') if x.strip() and not re.search(r'SSBK\d+', x) and 'Ex Officio' not in x]
    if keep:
        role = keep[0]
    else:
        f = [x for x in fixed.values() if x['id'].endswith('.role') and x['source_words'].endswith("the table's cell: " + r['banking_role']) and r['senator'] in x['source_row']]
        role = f[0]['value'] if len(f) == 1 else '(no role row in fixed_rows.tsv)'
    line = r['party'] + ('  ·  ' + role if role else '')
    if r['filings_through'] != common:
        y, mo, d = r['filings_through'].split('-')
        line += f'  ·  filings through {MON[int(mo) - 1]} {int(d)}, {y}'
    return line


SEEN = set()


def check(D):
    probs = []
    err = lambda code, msg: probs.append((code, msg))
    fig, tot, el, img = D['fig'], D['tot'], D['el'], D['img']

    def txt(i):
        SEEN.add(i)
        return el[i]['text'] if i in el else err('MISSING', f'{i} not drawn') or ''
    A = [C(r['anthropic_usd']) for r in fig]
    O = [C(r['owners_usd']) for r in fig]
    bars = {r['element_id']: r for r in D['log'] if r['kind'] == 'bar'}
    marks = {r['element_id'] for r in D['log'] if r['kind'] == 'mark'}
    pxd = (X1 - X0) / SCALE_MAX
    common = Counter(r['filings_through'] for r in fig).most_common(1)[0][0]
    for n, r in enumerate(fig, 1):
        s = f'S{n:02d}'
        if txt(f'{s}.name') != r['senator']:
            err('NAME', f'{s}: drawn {txt(s + ".name")!r}, table {r["senator"]!r}')
        if txt(f'{s}.sub') != under_name(r, D['fixed'], common):
            err('SUB', f'{s}: the line under the name drawn {txt(s + ".sub")!r}, from the tables {under_name(r, D["fixed"], common)!r}')
        for key, cents, col in (('owners', O[n - 1], OWN), ('anthropic', A[n - 1], ANT)):
            want = dollars(cents, whole=True)
            if txt(f'{s}.{key}_label') != want:
                err('LABEL', f'{s} {key}: drawn {txt(s + "." + key + "_label")!r}, recounted {want}')
            b = bars.get(f'{s}.{key}_bar')
            if not b or C(b['text']) != cents or abs(float(b['extra'].split('=')[1]) - cents / 100 * pxd) > 0.001:
                err('BAR', f'{s} {key}: logged bar {b and (b["text"], b["extra"])}, recounted {cents / 100:.2f}')
                continue
            by = int(float(b['y'])) + 15
            end = X0 + max(cents / 100 * pxd, 6) if cents else X0 + 5
            inside = img.getpixel((int(end) - 3, by))
            past = img.getpixel((int(end) + 8, by))
            if inside != col or past == col:
                err('PIXEL', f'{s} {key}: in the picture the bar does not end at x {end:.1f} (inside {inside}, past {past})')
        flip = A[n - 1] > O[n - 1]
        if flip != (f'{s}.flip_mark' in marks):
            err('FLIP', f'{s}: the mark for "Anthropic is the larger" is {"missing" if flip else "drawn but not due"}')
    # the committee's counts and totals, against totals.tsv and against what was drawn
    more = sum(o > a for a, o in zip(A, O))
    zero = [r['senator'] for r, a in zip(fig, A) if a == 0]
    flips = [r['senator'] for r, a, o in zip(fig, A, O) if a > o]
    ratio = (Decimal(sum(O)) / Decimal(sum(A))).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    mine = {'members': str(len(fig)), 'anthropic_usd': f'{sum(A) / 100:.2f}', 'owners_usd': f'{sum(O) / 100:.2f}', 'owners_times_anthropic': str(ratio),
            'members_with_more_from_owners_than_from_anthropic': str(more), 'members_with_no_anthropic_money': str(len(zero)),
            'anthropic_employees_usd': f"{sum(C(r['anthropic_employees_usd']) for r in fig) / 100:.2f}"}
    D['recounted'] = sorted(mine)
    for k, v in mine.items():
        if tot.get(k) != v:
            err('SUMS', f'totals.tsv {k} {tot.get(k)!r}, recounted {v}')
    if txt('T.owners_label') != dollars(sum(O)) or txt('T.anthropic_label') != dollars(sum(A)):
        err('TOTAL', f'drawn totals {txt("T.owners_label")!r} {txt("T.anthropic_label")!r}, recounted {dollars(sum(O))} {dollars(sum(A))}')
    if txt('F.times') != f'{ratio} times':
        err('TOTAL', f'drawn ratio {txt("F.times")!r}, recounted {ratio}')
    if not txt('H.headline').startswith(f'{more} of the {len(fig)} Senate Banking members received more'):
        err('COUNT', f'headline {txt("H.headline")[:40]!r}, recounted {more} of the {len(fig)}')
    if txt('F.zero_line') != f'{len(zero)} of the {len(fig)} have no Anthropic money: ' + ', '.join(zero) + '.':
        err('COUNT', f'zero line {txt("F.zero_line")[:60]!r}, recounted {len(zero)}')
    if txt('F.flip_line') != f"Anthropic's is the larger for {len(flips)}: " + ', '.join(flips) + '.':
        err('COUNT', f'flip line {txt("F.flip_line")[:60]!r}, recounted {len(flips)}')
    for n, p in enumerate(D['pairs'][:5], 1):
        if txt(f'P{n}.text') != f"{p['organisation']} to {p['senator']}" or txt(f'P{n}.usd_label') != dollars(C(p['usd'])):
            err('PAIR', f'pair {n}: drawn {txt(f"P{n}.text")!r} {txt(f"P{n}.usd_label")!r}, table {p["organisation"]} {p["senator"]} {p["usd"]}')
    ae = sum(C(r['anthropic_employees_usd']) for r in fig)          # recounted from the members' table, not read from totals.tsv
    nv = (f"Its employees gave the 24 {dollars(C(tot['nvidia_employees_usd']))}; its PAC column is {dollars(C(tot['nvidia_pac_usd']))}. "
          f"Anthropic's employees gave {dollars(ae)}, "
          f"{(Decimal(ae) / Decimal(C(tot['nvidia_employees_usd']))).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)} times as much.")
    if txt('NV.line2') != nv:
        err('NVIDIA', f'drawn {txt("NV.line2")!r}, recounted {nv!r}')
    for v in range(0, SCALE_MAX + 1, 200000):
        if txt(f'AX.{v}') != f'${v:,}':
            err('AXIS', f'axis tick {v}')
    return probs


def plant(D, what):
    E = copy.deepcopy({k: v for k, v in D.items() if k != 'img'})
    E['img'] = D['img'].copy()
    fig, el, tot = E['fig'], E['el'], E['tot']
    if what == 'table':        # a member's amount in the members' table raised by $1,000
        fig[0]['owners_usd'] = f"{Decimal(fig[0]['owners_usd']) + 1000:.2f}"
    elif what == 'label':
        el['S01.owners_label']['text'] = '$861,209'
    elif what == 'total':
        el['T.owners_label']['text'] = '$3,501,841.12'
    elif what == 'ratio':
        el['F.times']['text'] = '3.11 times'
    elif what == 'headline':
        el['H.headline']['text'] = el['H.headline']['text'].replace('21 of the 24', '22 of the 24', 1)
    elif what == 'zero':
        el['F.zero_line']['text'] = el['F.zero_line']['text'].replace('7 of the 24', '6 of the 24', 1)
    elif what == 'pair':
        el['P1.usd_label']['text'] = '$137,343.57'
    elif what == 'nvidia':
        el['NV.line2']['text'] = el['NV.line2']['text'].replace('91.0 times', '91.5 times')
    elif what == 'picture':    # the amount lowered in the table and in every drawn text and log: only the picture disagrees
        fig[0]['owners_usd'] = '561208.00'
        el['S01.owners_label']['text'] = '$561,208'
        for r in E['log']:
            if r['element_id'] == 'S01.owners_bar':
                r['text'] = '561208.00'; r['extra'] = f'px={561208 * (X1 - X0) / SCALE_MAX:.4f}'
        tot['owners_usd'] = f"{Decimal(tot['owners_usd']) - 300000:.2f}"
    elif what == 'flip':       # Kevin Cramer's Anthropic amount lowered below his owners' amount in the table
        i = [r['senator'] for r in fig].index('Kevin Cramer')
        fig[i]['anthropic_usd'] = '30000.00'
    elif what == 'totals_file':
        tot['nvidia_employees_usd'] = '12183.29'
    elif what == 'name':
        el['S05.name']['text'] = 'Pete Rickets'
    elif what == 'party':
        el['S01.sub']['text'] = 'R' + el['S01.sub']['text'][1:]
    elif what == 'employees':
        fig[0]['anthropic_employees_usd'] = f"{Decimal(fig[0]['anthropic_employees_usd']) + 100:.2f}"
        tot['anthropic_employees_usd'] = f"{Decimal(tot['anthropic_employees_usd']) + 100:.2f}"
    return E


PLANTS = [  # (key, what is planted, the code that must reject it)
    ('table', "Mark R. Warner's owners' amount in the members' table raised by $1,000 ($861,208.00 to $862,208.00)", 'LABEL'),
    ('label', "Mark R. Warner's drawn owners' label changed ($861,208 to $861,209)", 'LABEL'),
    ('total', "the drawn owners' total changed ($3,501,841.11 to $3,501,841.12)", 'TOTAL'),
    ('ratio', 'the drawn ratio changed (3.10 times to 3.11 times)', 'TOTAL'),
    ('headline', 'the count in the headline changed (21 of the 24 to 22 of the 24)', 'COUNT'),
    ('zero', 'the count of members with no Anthropic money changed in its drawn line (7 to 6)', 'COUNT'),
    ('pair', 'a drawn pair amount changed ($137,343.56 to $137,343.57)', 'PAIR'),
    ('nvidia', 'the drawn NVIDIA ratio changed (91.0 times to 91.5 times)', 'NVIDIA'),
    ('picture', "Mark R. Warner's owners' amount lowered to $561,208.00 in the table, his drawn label and the render log alike: only the picture's bar is left as drawn", 'PIXEL'),
    ('flip', "Kevin Cramer's Anthropic amount in the members' table lowered to $30,000.00 (his drawn label and his mark stay)", 'FLIP'),
    ('totals_file', "NVIDIA's employees' amount changed in totals.tsv ($12,182.29 to $12,183.29), the drawn line left as it is", 'NVIDIA'),
    ('name', "Pete Ricketts's drawn name changed in elements.tsv (Ricketts to Rickets)", 'NAME'),
    ('party', "Mark R. Warner's party letter changed in the drawn line under his name (D to R)", 'SUB'),
    ('employees', "Mark R. Warner's amount from Anthropic's employees raised by $100 in the members' table ($133,100.00 to $133,200.00) and Anthropic's employees' total with it in totals.tsv ($1,108,700.00 to $1,108,800.00), the drawn NVIDIA line left as it is", 'NVIDIA'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default=str(ROOT))
    d = Path(ap.parse_args().dir)
    D = load(d)
    real = check(D)
    for code, msg in real:
        print(f'  problem: {code}: {msg}')
    drawn = [r['element_id'] for r in table_csv(d / 'elements.tsv')]
    unseen = [i for i in drawn if i not in SEEN]
    print(f'compared drawn strings: {len(drawn) - len(unseen)} of {len(drawn)} in elements.tsv; not compared: {", ".join(unseen)}')
    print(f"rows of totals.tsv recounted: {len(D['recounted'])} of {len(D['tot'])} ({', '.join(D['recounted'])})")
    print(f'real run: problems {len(real)}')
    caught = 0
    for key, what, want in PLANTS:
        try:
            codes = sorted({c for c, _m in check(plant(D, key))})
            ok = want in codes
            print(f'  planted fault: {what}: {"rejected" if ok else "NOT REJECTED"} (wanted {want}; codes seen {codes})')
        except Exception as ex:          # a crash is not a fault caught
            ok = False
            print(f'  planted fault: {what}: CRASHED, not counted ({type(ex).__name__}: {ex})')
        caught += ok
    good = not real and caught == len(PLANTS)
    print(f'check: {"PASS" if good else "FAIL"} (real-run problems {len(real)}; planted faults rejected {caught} of {len(PLANTS)})')
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
