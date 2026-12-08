#!/usr/bin/env python3
"""Makes record.tsv: every count, sum, share, date, name and text the figure draws, each with the table, rows and column it
comes from, or the fixed wording it fills.

Reads, from the repository root (two folders above this folder, or --root): data/members/members.tsv,
data/members/committee_rosters.tsv, data/money/member_totals.tsv, METHODS.md and
data/committees/MA1-all-committees/chamber_changes.tsv; and this folder's record/fixed_words.tsv.

Usage: python3 -I -B build/make_record.py --out FILE [--root DIR]      (refuses a FILE that exists)
Prints one line: the number of rows and the seven groups' counts."""
import argparse
import csv
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
# The seven lines of the figure, in drawn order: key, kind, chamber of a committee, the roster table's committee name
GROUPS = [('all', 'all', None, None), ('senate', 'chamber', None, None), ('banking', 'committee', 'senate', 'Senate Banking'),
          ('house', 'chamber', None, None), ('intel', 'committee', 'house', 'House Intelligence'),
          ('hfa', 'committee', 'house', 'House Foreign Affairs'), ('ccp', 'committee', 'house', 'House Select Committee on the CCP')]
K10 = Decimal('10000')      # the cut of the column "with $10,000 or more"
MOVERS = {'HERN': 'H001082', 'ARMSTRONG': 'A000383', 'GOMEZ': 'G000585'}


def read_csv(path):
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def read_plain(path):
    """A table of this folder's record/: plain tab-separated text, no cell quoted (a quotation mark stands as itself)."""
    lines = path.read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]


def day(iso, year=True):
    y, m, d = (int(x) for x in iso.split('-'))
    return f'{MONTHS[m - 1]} {d}, {y}' if year else f'{MONTHS[m - 1]} {d}'


def share(n, m):
    return f"{(Decimal(n) * 100 / Decimal(m)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)}%"


def whole_pct(n, m):
    return f"{(Decimal(n) * 100 / Decimal(m)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)}%"


def usd(d):
    return f'${d:,.2f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--root', default=str(FOLDER.parent.parent))
    a = ap.parse_args()
    root = Path(a.root).resolve()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'{out} exists; give a new file')
    P_MEM, P_ROS, P_TOT = 'data/members/members.tsv', 'data/members/committee_rosters.tsv', 'data/money/member_totals.tsv'
    P_MET, P_CHG = 'METHODS.md', 'data/committees/MA1-all-committees/chamber_changes.tsv'
    members = read_csv(root / P_MEM)
    rosters = read_csv(root / P_ROS)
    totals = {r['bioguide']: r for r in read_csv(root / P_TOT)}
    changes = read_csv(root / P_CHG)
    methods = (root / P_MET).read_text(encoding='utf-8').split('\n')
    fixed = {r['id']: r for r in read_plain(FOLDER / 'record' / 'fixed_words.tsv')}

    rec = []          # id, kind, value, printed, what, source, rule

    def add(i, kind, value, printed, what, source, rule):
        if any(r[0] == i for r in rec):
            sys.exit(f'two rows {i}')
        rec.append([i, kind, str(value), printed, what, source, rule])

    # dates from METHODS.md
    pop_line = next(i for i, l in enumerate(methods, 1) if re.search(r'members serving on \d{4}-\d\d-\d\d', l))
    pop_iso = re.search(r'members serving on (\d{4}-\d\d-\d\d)', methods[pop_line - 1]).group(1)
    gift_line = next(i for i, l in enumerate(methods, 1) if 'Receipts dated in the employee extract span' in l)
    g_from, g_to = re.search(r'employee extract span (\d{4}-\d\d-\d\d) to (\d{4}-\d\d-\d\d)', methods[gift_line - 1]).groups()
    add('COHORT_DATE', 'date', pop_iso, day(pop_iso), 'the day the study\'s members were serving', f'{P_MET} line {pop_line}', 'the date in "members serving on ..."')
    add('MONEY_DATE', 'date', pop_iso, day(pop_iso, year=False), 'the day the figure dates its filings by (the same day, without the year)', f'{P_MET} line {pop_line}', 'the date in "members serving on ..."')
    add('GIFT_FROM', 'date', g_from, day(g_from), 'first date of the employee receipts the study holds', f'{P_MET} line {gift_line}', 'the first date in "Receipts dated in the employee extract span ..."')
    add('GIFT_TO', 'date', g_to, day(g_to), 'last date of the employee receipts the study holds', f'{P_MET} line {gift_line}', 'the second date in "Receipts dated in the employee extract span ..."')
    add('K10_CUT', 'rule', K10, f'{K10:,.0f}', 'the cut of the column of members with this amount or more', 'this figure', 'a member counts when anthropic_employee_all is at least the cut')

    # the seven groups
    bio_chamber = {m['bioguide']: m['chamber'] for m in members}
    sets = {'all': [m['bioguide'] for m in members],
            'senate': [m['bioguide'] for m in members if m['chamber'] == 'Senate'],
            'house': [m['bioguide'] for m in members if m['chamber'] == 'House']}
    src_set = {'all': f'{P_MEM}, all rows', 'senate': f'{P_MEM}, rows with chamber Senate', 'house': f'{P_MEM}, rows with chamber House'}
    for key, kind, ch, cname in GROUPS:
        if kind == 'committee':
            bios = []
            for r in rosters:
                if r['committee'] == cname and r['in_serving_cohort'] == 'yes' and r['bioguide'] not in bios:
                    bios.append(r['bioguide'])
            if any(bio_chamber.get(b) != ch.capitalize() for b in bios):
                sys.exit(f'{cname}: a member is not of its chamber')
            sets[key] = bios
            src_set[key] = f'{P_ROS}, rows with committee "{cname}" and in_serving_cohort yes'
            add(f'NAME_{key}', 'name', cname, cname, 'the committee\'s name as the roster table gives it', P_ROS, 'column committee')
    for key, kind, ch, cname in GROUPS:
        bios = sets[key]
        amts = [Decimal(totals[b]['anthropic_employee_all']) for b in bios]
        n, anyg, k10 = len(bios), sum(1 for x in amts if x > 0), sum(1 for x in amts if x >= K10)
        dollars = sum(amts, Decimal('0'))
        s = src_set[key]
        add(f'N_{key}', 'count', n, str(n), 'members', s, 'count of members')
        add(f'ANY_{key}', 'count', anyg, str(anyg), 'members with a gift of any amount',
            f'{s}; {P_TOT} column anthropic_employee_all by bioguide', 'count with anthropic_employee_all above 0')
        add(f'SHARE_{key}', 'share', f'{Decimal(anyg) / Decimal(n):.10f}', share(anyg, n), 'share of members with a gift',
            f'ANY_{key}; N_{key}', 'ANY / N, rounded half up to one decimal of a percent')
        add(f'K10_{key}', 'count', k10, str(k10), 'members with $10,000 or more',
            f'{s}; {P_TOT} column anthropic_employee_all by bioguide', 'count with anthropic_employee_all at least K10_CUT')
        add(f'USD_{key}', 'amount', f'{dollars:.2f}', usd(dollars), 'dollars to the line\'s members',
            f'{s}; {P_TOT} column anthropic_employee_all by bioguide', 'sum of anthropic_employee_all, to the cent')
        add(f'FRAC_{key}', 'layout value', f'{anyg / n:.10f}', '', 'the share as the page gives it to the browser (bar length and dashed line)',
            f'ANY_{key}; N_{key}', 'ANY / N to ten decimals')
        if kind == 'committee':
            cs, cn = 'ANY_' + ch, 'N_' + ch
            above = Decimal(anyg) / Decimal(n) > Decimal(int(rec_value(rec, cs))) / Decimal(int(rec_value(rec, cn)))
            add(f'REL_{key}', 'comparison', 'above' if above else 'below', 'above' if above else 'below',
                'the committee\'s share against its chamber\'s', f'SHARE_{key}; SHARE_{ch}', 'above when the committee\'s unrounded share is larger')
    for key in ('banking', 'senate', 'hfa', 'house'):
        add(f'KPCT_{key}', 'share', rec_value(rec, f'SHARE_{key}'), whole_pct(int(rec_value(rec, f'ANY_{key}')), int(rec_value(rec, f'N_{key}'))),
            'the share rounded to whole percent', f'ANY_{key}; N_{key}', 'ANY / N, rounded half up to whole percent')
    for a_, b_ in (('intel', 'hfa'), ('intel', 'ccp'), ('hfa', 'ccp')):
        both = sorted(set(sets[a_]) & set(sets[b_]))
        add(f'OV_{a_}_{b_}', 'count', len(both), str(len(both)), f'members on both {GROUPS_NAME[a_]} and {GROUPS_NAME[b_]}',
            f'{src_set[a_]}; {src_set[b_]}', 'count of bioguide ids in both')
    names = {m['bioguide']: m for m in members}
    for k, bio in MOVERS.items():
        m = names[bio]
        add(f'NM_{k}', 'name', m['name'], m['name'], f'name of {bio} ({m["chamber"]}, {m["party"]}-{m["state"]})', P_MEM, 'column name of the row with this bioguide')
    gom = [r for r in changes if r['study_bioguide'] == MOVERS['GOMEZ'] and r['change'] == 'resigned_house']
    if len(gom) != 1:
        sys.exit('no single resignation row for Jimmy Gomez')
    mm = re.search(r'Resigned (\w+) (\d\d), (\d{4})', gom[0]['page_words'])
    gday = f'{mm.group(3)}-{["January","February","March","April","May","June","July","August","September","October","November","December"].index(mm.group(1)) + 1:02d}-{mm.group(2)}'
    add('GOMEZ_DAY', 'date', gday, day(gday, year=False), 'the day Jimmy Gomez resigned from the House', f'{P_CHG}, row resigned_house, column page_words', 'the date after "Resigned"')

    # the texts drawn, from the fixed wording
    vals = {r[0]: r[3] for r in rec}

    def fill(tid, extra=None):
        v = dict(vals, **(extra or {}))
        text = fixed[tid]['text']
        ids = re.findall(r'\{(\w+)\}', text)
        return re.sub(r'\{(\w+)\}', lambda m_: v[m_.group(1)], text), ids

    def text_row(i, tid, kind, extra=None, cite=None):
        t, ids = fill(tid, extra)
        add(i, 'text', t, t, kind, f'record/fixed_words.tsv {tid}' + (f'; {", ".join(cite or ids)}' if (cite or ids) else ''), 'the fixed wording, filled')

    text_row('T_TITLE', 'W_TITLE', 'title')
    text_row('T_KICKER', 'W_KICKER', 'title, second line')
    text_row('T_LEGEND_1', 'W_LEGEND_1', 'legend')
    text_row('T_LEGEND_2', 'W_LEGEND_2', 'legend')
    text_row('T_COL_SHARE', 'W_COL_SHARE', 'column head')
    text_row('T_COL_K10', 'W_COL_K10', 'column head')
    text_row('T_COL_DOLLARS', 'W_COL_DOLLARS', 'column head')
    text_row('T_GHEAD_SENATE', 'W_GHEAD_SENATE', 'group head')
    text_row('T_GHEAD_HOUSE', 'W_GHEAD_HOUSE', 'group head')
    text_row('T_NAME_all', 'W_NAME_ALL', 'row name')
    text_row('T_NAME_senate', 'W_NAME_SENATE', 'row name')
    text_row('T_NAME_house', 'W_NAME_HOUSE', 'row name')
    for key, kind, ch, cname in GROUPS:
        text_row(f'T_LABEL_{key}', 'W_LABEL', 'bar label', {'ANY': vals[f'ANY_{key}'], 'N': vals[f'N_{key}'], 'SHARE': vals[f'SHARE_{key}']},
                 [f'ANY_{key}', f'N_{key}', f'SHARE_{key}'])
        if kind == 'committee':
            text_row(f'T_NOTE_{key}', 'W_NOTE_' + ch.upper(), 'comparison note', {'REL': vals[f'REL_{key}']}, [f'REL_{key}'])
    text_row('T_FOOT_WHY', 'W_FOOT_WHY', 'foot')
    text_row('T_FOOT_COUNT', 'W_FOOT_COUNT', 'foot')
    text_row('T_FOOT_OVERLAP', 'W_FOOT_OVERLAP', 'foot')
    text_row('T_FOOT_SOURCE', 'W_FOOT_SOURCE', 'foot')

    with open(out, 'x', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['id', 'kind', 'value', 'printed', 'what', 'source', 'rule'])
        w.writerows(rec)
    print(f'record.tsv rows: {len(rec)}; ' + '; '.join(f'{k} {vals["ANY_" + k]} of {vals["N_" + k]}, {vals["USD_" + k]}' for k, *_ in GROUPS))


GROUPS_NAME = {'intel': 'House Intelligence', 'hfa': 'House Foreign Affairs', 'ccp': 'House Select Committee on the CCP'}


def rec_value(rec, i):
    return next(r[2] for r in rec if r[0] == i)


if __name__ == '__main__':
    main()
