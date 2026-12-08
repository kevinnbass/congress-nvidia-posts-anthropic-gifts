#!/usr/bin/env python3
"""Makes record.tsv for the House Intelligence grid from the tables in record/.

Every count and sum, the delegate, the vacancy and the list of members with none is recomputed here from the seat table
record/hpsci_panel_dec10.tsv. The other rows (the hearing's words, the fixed words of the figure, the wordings it follows and
the figure's own sentences) are copied from record/fixed_rows.tsv, each with its source. The row T_BUILT, the day printed in
the foot after "Built", is copied from record/fixed_rows.tsv too, so that the record rebuilds byte for byte; with --built-now
it is read instead from this computer's clock, in UTC, and the day printed is the UTC day (the step that draws new pictures;
the row it writes is then the one to keep in record/fixed_rows.tsv).

Usage: python3 -I -B build/make_record.py --out FILE [--built-now]      (refuses an existing FILE)
Prints one line: record.tsv rows, then each count and sum."""
import argparse, csv, datetime as dt, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / 'record' / 'hpsci_panel_dec10.tsv'
FIXED = ROOT / 'record' / 'fixed_rows.tsv'
SRC = 'D1 record/hpsci_panel_dec10.tsv'
COLS = ['id', 'kind', 'value', 'printed', 'what', 'source', 'source_words']


def plain_tsv(p):
    """record/ tables are plain tab-separated text: no quoting."""
    lines = p.read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]


def usd(v):
    """Whole dollars without cents, otherwise two decimals."""
    v = float(v or 0)
    return f'${v:,.0f}' if abs(v - round(v)) < 0.005 else f'${v:,.2f}'


def numbers(rows):
    f = lambda x: float(x or 0)
    vot = [r for r in rows if r['in_study'] == 'yes']
    ch = (('E', 'E_employees_usd'), ('P', 'P_anthropac_usd'), ('L', 'L_lobbyists_usd'))
    anyr = [r for r in vot if any(f(r[c]) > 0 for _k, c in ch)]
    out = {
        'N_VOTING': (len(vot), 'Representatives on the Clerk roster in the table, the members the gifts study covers (in_study = yes)', 'count of rows with in_study = yes'),
        'N_MAJ': (sum(r['side'] == 'majority' for r in vot), 'majority Representatives', 'count of rows with in_study = yes and side = majority'),
        'N_MIN': (sum(r['side'] == 'minority' for r in vot), 'minority Representatives', 'count of rows with in_study = yes and side = minority'),
        'N_ANY': (len(anyr), 'members with money from at least one of the three', 'count of rows with in_study = yes and E_employees_usd or P_anthropac_usd or L_lobbyists_usd > 0'),
        'N_NONE': (len(vot) - len(anyr), 'members with none from any of the three', 'N_VOTING minus N_ANY'),
    }
    for k, c in ch:
        out[f'{k}_SUM'] = (round(sum(f(r[c]) for r in vot), 2), f'{k} channel: dollars to the Representatives', f'sum of {c} over rows with in_study = yes')
        out[f'{k}_N'] = (sum(f(r[c]) > 0 for r in vot), f'{k} channel: members with more than $0', f'count of rows with in_study = yes and {c} > 0')
    return out, vot, anyr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--built-now', action='store_true')
    a = ap.parse_args()
    out_path = Path(a.out)
    rows = plain_tsv(TABLE)
    nums, vot, anyr = numbers(rows)
    out = []

    def add(i, kind, value, printed, what, source, words=''):
        out.append([i, kind, str(value), printed, what, source, words])
    for k, (v, what, rule) in nums.items():
        add(k, 'number', f'{v:.2f}' if isinstance(v, float) else v, usd(v) if k.endswith('_SUM') else str(v), what, SRC, rule)
    deleg = [r for r in rows if r['in_study'].startswith('no')]
    vac = [r for r in rows if r['member'].startswith('Vacancy')]
    assert len(deleg) == 1 and len(vac) == 1
    d, v = deleg[0], vac[0]
    add('DELEGATE', 'name', d['member'], d['member'], f"the delegate, minority seat {d['seat_on_clerk_page']}", SRC, d['in_study'])
    add('DELEGATE_PS', 'text', f"{d['party']}-{d['state']}", f"{d['party']}-{d['state']}", "the delegate's party and state", SRC, f"{d['member']} {d['party']} {d['state']}")
    m = re.match(r"Vacancy \((.+?), by the Clerk's page\)$", v['member'])
    assert m, v['member']
    add('VACANCY', 'text', v['member'], m.group(1), f"minority seat {v['seat_on_clerk_page']}", SRC, v['member'])
    add('NONE_NAMES', 'names', '; '.join(r['member'] for r in vot if r not in anyr), ', '.join(r['member'] for r in vot if r not in anyr),
        'members with none from any of the three, in seat order (majority, then minority)', SRC, 'rows with in_study = yes and all three dollar cells 0.00')
    fixed = plain_tsv(FIXED)
    assert list(fixed[0].keys()) == COLS
    MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
    for r in fixed:
        if r['id'] == 'T_BUILT' and a.built_now:
            t = dt.datetime.now(dt.timezone.utc)
            r = dict(r, value=t.strftime('%Y-%m-%dT%H:%M:%SZ'), printed=f'{MON[t.month - 1]} {t.day}, {t.year}')
        out.append([r[c] for c in COLS])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
        w.writerow(COLS)
        w.writerows(out)
    print(f'record.tsv rows: {len(out)}; ' + '; '.join(f'{k} {v[0]}' for k, v in nums.items()))


if __name__ == '__main__':
    main()
