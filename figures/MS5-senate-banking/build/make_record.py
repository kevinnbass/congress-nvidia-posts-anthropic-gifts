#!/usr/bin/env python3
"""Makes record.tsv for the Senate Banking figure from the tables in record/.

Every amount, label, count, total, name and pair is copied or computed here from record/fig_24_senators_anthropic_beside_owners.tsv,
record/totals.tsv and record/idea_named_pairs.tsv; the recomputed totals must equal totals.tsv or the script stops. The rows
whose source is a written note or the Senate's committee list (the figure's fixed words, NVIDIA's dates, four role lines) are
copied from record/fixed_rows.tsv, each with its source. The figure's own labels are written below (FRAME).

Usage: python3 -I -B build/make_record.py --out FILE      (refuses an existing FILE)
Prints one line: rows, members, more-from-owners, no-Anthropic, the two totals, the ratio and the members where Anthropic's is larger."""
import argparse, csv, re, sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / 'record' / 'fig_24_senators_anthropic_beside_owners.tsv'
TOT = ROOT / 'record' / 'totals.tsv'
PAIRS = ROOT / 'record' / 'idea_named_pairs.tsv'
FIXED = ROOT / 'record' / 'fixed_rows.tsv'
NOT_DRAWN = 'lenders_only_usd_NOT_DRAWN'
COLS = ['id', 'value', 'kind', 'source_file', 'source_row', 'source_column', 'source_words']


def T(p):
    """record/ tables are plain tab-separated text: no quoting."""
    lines = p.read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]


def usd(x, cents=True):
    if not cents:  # bar labels: a half rounds up
        return f"${int(Decimal(str(x)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)):,}"
    return f'${float(x):,.2f}'


def role_words(cell):
    """Role only where the cell is in words: drop segments with a committee code and the Ex Officio lists."""
    keep = [s.strip() for s in cell.split(';') if s.strip() and not re.search(r'SSBK\d+', s) and 'Ex Officio' not in s]
    return keep[0] if keep else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    out_path = Path(ap.parse_args().out)
    rows = T(FIG)
    tot = {r['what']: r['value'] for r in T(TOT)}
    pairs = T(PAIRS)
    fixed = {r['id']: r for r in T(FIXED)}
    rec = []

    def add(i, v, k, f, r, c, w):
        rec.append([i, str(v), k, str(f), str(r), c, str(w)])

    def copy(i):
        r = fixed[i]
        rec.append([r[c] for c in COLS])

    # --- 24 senators, table order ---
    for n, r in enumerate(rows, 1):
        sid = f'S{n:02d}'
        rown = f"data row {n} ({r['senator']})"
        add(f'{sid}.name', r['senator'], 'senator name', FIG.name, rown, 'senator', r['senator'])
        add(f'{sid}.party', r['party'], 'party letter', FIG.name, rown, 'party', r['party'])
        rw = role_words(r['banking_role'])
        if rw:
            add(f'{sid}.role', rw, 'role in words (code segments and Ex Officio lists dropped)', FIG.name, rown, 'banking_role', r['banking_role'])
        else:
            copy(f'{sid}.role')
            if not fixed[f'{sid}.role']['source_words'].endswith('the table\'s cell: ' + r['banking_role']):
                sys.exit(f'STOP: {sid}.role: the fixed row does not name the table cell {r["banking_role"]!r}')
        add(f'{sid}.anthropic_usd', r['anthropic_usd'], "amount drawn: Anthropic's employees and PAC", FIG.name, rown, 'anthropic_usd', r['anthropic_usd'])
        add(f'{sid}.owners_usd', r['owners_usd'], "amount drawn: employees and PACs of Anthropic's owners", FIG.name, rown, 'owners_usd', r['owners_usd'])
        add(f'{sid}.anthropic_label', usd(r['anthropic_usd'], False), 'bar label, rounded to the dollar', FIG.name, rown, 'anthropic_usd', r['anthropic_usd'])
        add(f'{sid}.owners_label', usd(r['owners_usd'], False), 'bar label, rounded to the dollar', FIG.name, rown, 'owners_usd', r['owners_usd'])
        add(f'{sid}.anthropic_larger', '1' if float(r['anthropic_usd']) > float(r['owners_usd']) else '0', "mark: Anthropic's is the larger", FIG.name, rown, 'anthropic_usd>owners_usd', f"{r['anthropic_usd']} vs {r['owners_usd']}")

    # --- recompute and compare with totals.tsv ---
    A = sum(float(r['anthropic_usd']) for r in rows)
    O = sum(float(r['owners_usd']) for r in rows)
    more = sum(1 for r in rows if float(r['owners_usd']) > float(r['anthropic_usd']))
    zero = [r['senator'] for r in rows if float(r['anthropic_usd']) == 0]
    flip = [r['senator'] for r in rows if float(r['anthropic_usd']) > float(r['owners_usd'])]
    mine = {'members': str(len(rows)), 'anthropic_usd': f'{A:.2f}', 'owners_usd': f'{O:.2f}', 'owners_times_anthropic': f'{O / A:.2f}',
            'members_with_more_from_owners_than_from_anthropic': str(more), 'members_with_no_anthropic_money': str(len(zero))}
    bad = [(k, v, tot[k]) for k, v in mine.items() if tot[k] != v]
    if bad:
        sys.exit(f'STOP: recomputed totals differ from totals.tsv: {bad}')
    for k, v in mine.items():
        add(f'T.{k}', v, 'total recomputed from the 24 rows; equals totals.tsv', TOT.name, k, 'value', tot[k])
    add('T.anthropic_label', usd(A), 'total, printed', TOT.name, 'anthropic_usd', 'value', tot['anthropic_usd'])
    add('T.owners_label', usd(O), 'total, printed', TOT.name, 'owners_usd', 'value', tot['owners_usd'])
    add('T.zero_names', '; '.join(zero), 'members with no Anthropic money (anthropic_usd 0.00), table order', FIG.name, 'rows with anthropic_usd 0.00', 'senator', '; '.join(zero))
    add('T.flip_names', '; '.join(flip), "members where Anthropic's is the larger, table order", FIG.name, 'rows with anthropic_usd > owners_usd', 'senator', '; '.join(flip))
    add('T.max_usd', f"{max(max(float(r['anthropic_usd']), float(r['owners_usd'])) for r in rows):.2f}", 'largest amount drawn (the axis ends at $900,000, typed in build/build.py)', FIG.name, 'max of both drawn columns', 'anthropic_usd, owners_usd', '')

    # --- named pairs (first five rows of idea_named_pairs.tsv) ---
    for n, p in enumerate(pairs[:5], 1):
        add(f'P{n}.organisation', p['organisation'], 'named pair: organisation', PAIRS.name, f'data row {n}', 'organisation', p['organisation'])
        add(f'P{n}.senator', p['senator'], 'named pair: senator', PAIRS.name, f'data row {n}', 'senator', p['senator'])
        add(f'P{n}.usd', p['usd'], 'named pair: amount', PAIRS.name, f'data row {n}', 'usd', p['usd'])
        add(f'P{n}.usd_label', usd(p['usd']), 'named pair: amount, printed', PAIRS.name, f'data row {n}', 'usd', p['usd'])

    # --- NVIDIA ---
    for k in ('nvidia_employees_usd', 'nvidia_pac_usd', 'anthropic_employees_usd', 'anthropic_employees_times_nvidia_employees'):
        add(f'NV.{k}', tot[k], 'NVIDIA line, from totals.tsv', TOT.name, k, 'value', tot[k])
        if k != 'anthropic_employees_times_nvidia_employees':
            add(f'NV.{k}_label', usd(tot[k]), 'NVIDIA line, printed', TOT.name, k, 'value', tot[k])
    copy('NV.dates')
    # --- the figure's fixed words (copied rows) and the recommended roster line ---
    for i in ('REQ.period', 'REQ.owners', 'REQ.employees', 'REQ.why', 'REQ.sources', 'REQ.roster'):
        copy(i)

    # --- filings-through note where a row differs from the most common date ---
    common = Counter(r['filings_through'] for r in rows).most_common(1)[0][0]
    MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
    for n, r in enumerate(rows, 1):
        if r['filings_through'] != common:
            y, mo, d = r['filings_through'].split('-')
            add(f'S{n:02d}.through_note', f'filings through {MON[int(mo) - 1]} {int(d)}, {y}', 'filings-through date where it differs from the most common', FIG.name, f"data row {n} ({r['senator']})", 'filings_through', r['filings_through'])

    # --- headline and strip lines (every number in them is a value above) ---
    add('H.headline', f"{more} of the {len(rows)} Senate Banking members received more from the employees and PACs of Anthropic's owners than from Anthropic itself",
        'headline, composed', TOT.name, 'members_with_more_from_owners_than_from_anthropic; members', 'value', f"{tot['members_with_more_from_owners_than_from_anthropic']}; {tot['members']}")
    add('F.times', f"{tot['owners_times_anthropic']} times", 'strip: ratio, printed', TOT.name, 'owners_times_anthropic', 'value', tot['owners_times_anthropic'])
    add('F.zero_line', f'{len(zero)} of the {len(rows)} have no Anthropic money: ' + ', '.join(zero) + '.', 'strip line, composed', FIG.name, 'rows with anthropic_usd 0.00', 'senator', '; '.join(zero))
    add('F.flip_line', f"Anthropic's is the larger for {len(flip)}: " + ', '.join(flip) + '.', 'strip line, composed', FIG.name, 'rows with anthropic_usd > owners_usd', 'senator', '; '.join(flip))
    for n, p in enumerate(pairs[:5], 1):
        add(f'P{n}.text', f"{p['organisation']} to {p['senator']}", 'named pair, composed', PAIRS.name, f'data row {n}', 'organisation; senator', f"{p['organisation']}; {p['senator']}")
    copy('NV.line1')
    add('NV.line2', f"Its employees gave the 24 {usd(tot['nvidia_employees_usd'])}; its PAC column is {usd(tot['nvidia_pac_usd'])}. Anthropic's employees gave {usd(tot['anthropic_employees_usd'])}, {tot['anthropic_employees_times_nvidia_employees']} times as much.",
        'NVIDIA line, composed from totals.tsv', TOT.name, 'nvidia_employees_usd; nvidia_pac_usd; anthropic_employees_usd; anthropic_employees_times_nvidia_employees', 'value',
        f"{tot['nvidia_employees_usd']}; {tot['nvidia_pac_usd']}; {tot['anthropic_employees_usd']}; {tot['anthropic_employees_times_nvidia_employees']}")
    copy('F.source_tail')
    FRAME = {
        'F.kicker': 'SENATE BANKING · ANTHROPIC AND ITS OWNERS',
        'F.subtitle': "Gifts reported to the FEC: from Anthropic's employees and PAC, and from the employees and PACs of Anthropic's owners. All 24 members, largest owners' amount first.",
        'F.stat_owners_cap': "from the employees and PACs of Anthropic's owners, to the 24",
        'F.stat_anth_cap': "from Anthropic's employees and PAC, to the 24",
        'F.times_cap': "the owners' total, against Anthropic's",
        'F.pairs_head': 'Largest single pairs, owner to member:',
        'F.leg_owners': "Employees and PACs of Anthropic's owners",
        'F.leg_anth': "Anthropic's employees and PAC",
        'F.leg_flip': "Anthropic's is the larger",
        'F.leg_scale': 'One scale for every member. Bar labels rounded to the dollar.',
        'F.source_head': 'Sources: ',
    }
    for k, v in FRAME.items():
        add(k, v, "frame wording (this figure's own label)", 'make_record.py', 'FRAME', '', '')
    for r in rec:
        for v in r:
            if NOT_DRAWN in v and r[5] != 'anthropic_usd>owners_usd':
                sys.exit('STOP: the column that is not drawn reached the record')
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(COLS)
        w.writerows(rec)
    print(f'record.tsv: {len(rec)} rows; members {len(rows)}; more-from-owners {more}; no-Anthropic {len(zero)}; anthropic {A:.2f}; owners {O:.2f}; times {O / A:.2f}; flip {flip}')


if __name__ == '__main__':
    main()
