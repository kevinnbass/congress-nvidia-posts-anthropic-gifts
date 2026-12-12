"""Tests this folder. It reads the tables of record/ with its own reader (not the build's) and tests:
 1. each table copied into record/ has the sha256 and size record/sources.tsv gives;
 2. the tables agree with themselves: in each month of the company PAC table and of the super PAC table the four together are the
    sum of the four; row 1's totals are the sums of its months; the super PAC table's months sum to its committees, per employer;
    picture B's months are the sums of its lines, and its six filed lines are the super PAC table's Public First line;
 3. figure.html, figure_b.html, elements.tsv and elements_b.tsv are what build/build.py makes from record/ and settings.tsv, byte for
    byte;
 4. every bar and every line part of elements.tsv and elements_b.tsv carries the value of the table cell it names (read again here),
    and its height (a line part: its level) on the picture equals that value on its row's one scale within one pixel; every bar of a
    row starts at the same zero line; each quarter's bar spans its three months and each line part its quarter;
 5. every dollar amount and per cent sign in a drawn text is one this reader makes from the tables (an amount, a row's total or a
    share), and none is a sum of two rows or of the two kinds of picture B;
 6. no drawn text says a sum or carries a word refused here (listed in REFUSED); "more than" stands only in row 1's title, which is
    the headline of the entry EM11;
 7. every dollar amount in LIMITS.md and REPRODUCE.md is one this reader makes from the tables;
 8. the tables agree with their lines: each month of row 2 (the super PAC table) and of the companies' PACs is the sum of the lines
    of its line table; each quarter of row 3 is the one report version with latest_version yes in the reports table; the table by
    committee holds one row an employer and committee id, each the sum of its lines;
 9. LIMITS.md gives what political committees report receiving from Public First Action (lines, committees, days, the line to the
    super PAC Public First, the part dated before Anthropic's first announcement) as this reader counts it in
    record/public_first_action_gave.tsv, twice, and the two lines from an organization named for a company as
    record/row5_lines_from_an_organization_named_for_a_company.tsv holds them.
Usage: python3 -I -B build/check.py [--folder <a copy of this folder>]. Reads only. Its last line is PASS or FAIL."""
import argparse
import csv
import hashlib
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
MONTHS = [f'{y}-{m:02d}' for y in (2025, 2026) for m in range(1, 13) if (y, m) <= (2026, 11)]
QUARTERS = ['2025 Q1', '2025 Q2', '2025 Q3', '2025 Q4', '2026 Q1', '2026 Q2', '2026 Q3']
FOUR = ['google', 'microsoft', 'goldman_sachs', 'amazon']
REFUSED = ['combined', 'altogether', 'all told', 'in all', 'sum of', 'grand total', 'Anthropic gave', 'from Anthropic', 'Anthropic spent',
           'bought', 'in return', 'unprecedented', 'hired', 'went to candidates', 'Sacks,', 'David Sacks', 'gave nothing', 'the largest',
           'the top ', 'biggest', 'outspent', 'more than any', 'every channel', 'across the board', 'everywhere',
           'all of its political money', 'PAC funding', 'PAC money', "Anthropic's PACs", 'Anthropic put', "Anthropic's super PAC money",
           'ten times', 'by far']
MONEY = re.compile(r'\$[0-9][0-9,]*(?:\.[0-9]+)?(?:M|K| million)?|[0-9]+(?:\.[0-9]+)?%')


def read(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def hu(v, q='1'):
    return Decimal(str(v)).quantize(Decimal(q), rounding=ROUND_HALF_UP)


def forms(v):
    """Every printed form of an amount the pictures and pages may use."""
    v = Decimal(str(v))
    out = {f'${int(hu(v)):,}', f'${v:,.2f}', f'${hu(v / 1000000, "0.1")} million'}
    if v == int(v) and int(v) % 1000000 == 0:
        out.add(f'${int(v) // 1000000} million')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(HERE.parent))
    a = ap.parse_args()
    F = Path(a.folder)
    bad = []
    n = {}

    # 1. the copies
    for r in read(F / 'record' / 'sources.tsv'):
        p = F / r['copy']
        b = p.read_bytes()
        if hashlib.sha256(b).hexdigest() != r['sha256'] or len(b) != int(r['bytes']):
            bad.append(f'1: {r["copy"]} is not the copy record/sources.tsv names')
    n['copies'] = len(read(F / 'record' / 'sources.tsv'))
    p3 = {r['quarter']: r for r in read(F / 'record' / 'panel3_five_by_quarter.tsv')}

    # 2. the tables agree with themselves
    p2 = {r['month']: r for r in read(F / 'record' / 'panel2_pac_gifts_by_month.tsv')}
    if sorted(p2) != MONTHS:
        bad.append('2: row 2 does not hold the 23 months')
    for m in MONTHS:
        if sum(Decimal(p2[m][c]) for c in FOUR) != Decimal(p2[m]['the_four_together']):
            bad.append(f'2: row 2, {m}: the four together are not the sum of the four')
    s5 = {r['month']: r for r in read(F / 'record' / 'row5_superpacs_by_month.tsv')}
    if sorted(s5) != MONTHS:
        bad.append('2: the super PAC table does not hold the 23 months')
    for m in MONTHS:
        if sum(Decimal(s5[m][c]) for c in FOUR) != Decimal(s5[m]['the_four_together']):
            bad.append(f'2: super PACs, {m}: the four together are not the sum of the four')
    s5c = read(F / 'record' / 'row5_superpacs_by_committee.tsv')
    for c in ['anthropic'] + FOUR:
        if sum(Decimal(s5[m][c]) for m in MONTHS) != sum((Decimal(r['dollars']) for r in s5c if r['employer'] == c), Decimal(0)):
            bad.append(f'2: super PACs, {c}: the months do not sum to the committees')
    em = [r for r in read(F / 'record' / 'EM11' / 'months.tsv') if r['basis'] == 'drawn']
    r1 = {(r['employer'], r['month']): Decimal(r['net_dollars']) for r in em}
    tot = {r['employer']: r for r in read(F / 'record' / 'EM11' / 'totals.tsv') if r['basis'] == 'drawn'}
    for who in ('anthropic', 'the_four_together'):
        if sum(r1[(who, m)] for m in MONTHS) != Decimal(tot[who]['net_dollars']):
            bad.append(f'2: row 1, {who}: the months do not sum to the total')
    r4 = read(F / 'record' / 'row4_public_first.tsv')
    ann = [r for r in r4 if r['kind'].startswith('announced')]
    filed = [r for r in r4 if r['kind'].startswith('filed line')]
    r4m = {r['month']: r for r in read(F / 'record' / 'row4_public_first_by_month.tsv')}
    for m, r in r4m.items():
        if Decimal(r['announced_by_anthropic_for_the_nonprofit']) != sum((Decimal(x['dollars']) for x in ann if x['day'][:7] == m), Decimal(0)) or \
           Decimal(r['filed_lines_into_the_super_pac_from_people_who_list_anthropic']) != sum((Decimal(x['dollars']) for x in filed if x['day'][:7] == m), Decimal(0)):
            bad.append(f'2: picture B, {m}: the month is not the sum of its lines')
    pf = [r for r in s5c if r['employer'] == 'anthropic' and r['committee_id'] == 'C00930503']
    if len(pf) != 1 or Decimal(pf[0]['dollars']) != sum((Decimal(x['dollars']) for x in filed), Decimal(0)):
        bad.append('2: picture B\'s six filed lines are not the super PAC table\'s Public First line')
    if len(ann) != 2 or len(filed) != 6:
        bad.append(f'2: picture B holds {len(ann)} announced rows and {len(filed)} filed lines, not 2 and 6')

    # 8. the tables agree with their lines
    def by(rows, k1, k2, amt):
        out = {}
        for r in rows:
            k = (r[k1], r[k2])
            out[k] = out.get(k, Decimal(0)) + Decimal(r[amt])
        return out
    s5l = by([dict(r, month=r['date'][:7]) for r in read(F / 'record' / 'row5_superpacs_lines.tsv')], 'employer', 'month', 'amount')
    p2l = by([dict(r, month=r['date'][:7]) for r in read(F / 'record' / 'panel2_pac_gifts_lines.tsv')], 'company', 'month', 'amount')
    for name, tab, lines in (('row 2 (super PACs)', s5, s5l), ("the companies' PACs", p2, p2l)):
        for m in MONTHS:
            for c in ['anthropic'] + FOUR:
                if Decimal(tab[m][c]) != lines.get((c, m), Decimal(0)):
                    bad.append(f'8: {name}, {m}, {c}: the month is not the sum of its lines')
        if {k[1] for k in lines} - set(MONTHS):
            bad.append(f'8: {name}: a line dated outside the 23 months')
    rep = read(F / 'record' / 'panel3_five_reports.tsv')
    for q in QUARTERS:
        for c in ['anthropic'] + FOUR:
            latest = [r for r in rep if r['company'] == c and r['quarter'] == q and r['latest_version'] == 'yes']
            if len(latest) != 1 or Decimal(latest[0]['expenses_as_filed']) != Decimal(p3[q][c]):
                bad.append(f'8: row 3, {q}, {c}: not the one report version with latest_version yes')
    if {(r['company'], r['quarter']) for r in rep if r['latest_version'] == 'yes'} - {(c, q) for c in ['anthropic'] + FOUR for q in QUARTERS}:
        bad.append('8: row 3: a latest version outside the seven quarters and five companies')
    pairs = [(r['employer'], r['committee_id']) for r in s5c]
    if len(pairs) != len(set(pairs)):
        bad.append('8: the table by committee holds an employer and committee id on more than one row')
    s5k = by(read(F / 'record' / 'row5_superpacs_lines.tsv'), 'employer', 'committee_id', 'amount')
    if set(s5k) != set(pairs) or any(Decimal(r['dollars']) != s5k[(r['employer'], r['committee_id'])] for r in s5c):
        bad.append('8: the table by committee is not the sums of its lines')
    n['lines'] = (len(read(F / 'record' / 'row5_superpacs_lines.tsv')), len(read(F / 'record' / 'panel2_pac_gifts_lines.tsv')), len(rep))

    # 3. the build's files, byte for byte
    sys.path.insert(0, str(HERE))
    import build
    S = build.settings(F, [])
    for p, stem, el, doc, table_, P, rows in build.make(F, S):
        if (F / f'{stem}.html').read_text(encoding='utf-8') != doc:
            bad.append(f'3: {stem}.html is not what build.py makes')
        if (F / el).read_text(encoding='utf-8') != table_:
            bad.append(f'3: {el} is not what build.py makes')
    if S['row4_place'] == 'in' and (F / 'figure_b.png').exists():
        bad.append('3: figure_b.png stands while row4_place is in')

    # the values a reader may see: every cell and the totals of each row
    vals = set()
    for (who, m), v in r1.items():
        vals.add(v)
    vals |= {Decimal(tot[w]['net_dollars']) for w in tot}
    for m in MONTHS:
        vals |= {Decimal(p2[m][c]) for c in ['anthropic', 'the_four_together'] + FOUR}
    row_tot = {'r1': Decimal(tot['anthropic']['net_dollars']), 'r1g': Decimal(tot['the_four_together']['net_dollars']),
               'r2': sum(Decimal(p2[m]['anthropic']) for m in MONTHS), 'r2g': sum(Decimal(p2[m]['the_four_together']) for m in MONTHS),
               's1': sum(Decimal(s5[m]['anthropic']) for m in MONTHS), 's1g': sum(Decimal(s5[m]['the_four_together']) for m in MONTHS)}
    for m in MONTHS:
        vals |= {Decimal(s5[m][c]) for c in ['anthropic', 'the_four_together'] + FOUR}
    for c in FOUR:
        row_tot[f's1.{c}'] = sum(Decimal(s5[m][c]) for m in MONTHS)
    for c in FOUR:
        row_tot[f'r2.{c}'] = sum(Decimal(p2[m][c]) for m in MONTHS)
    for c in ['anthropic'] + FOUR:
        row_tot[f'r3.{c}'] = sum(Decimal(p3[q][c]) for q in QUARTERS)
        vals |= {Decimal(p3[q][c]) for q in QUARTERS}
    row_tot['r3.the_four_together'] = sum(row_tot[f'r3.{c}'] for c in FOUR)
    vals |= {sum(Decimal(p3[q][c]) for c in FOUR) for q in QUARTERS}
    row_tot['b.ann'] = sum(Decimal(r['dollars']) for r in ann)
    row_tot['b.filed'] = sum(Decimal(r['dollars']) for r in filed)
    vals |= set(row_tot.values())
    vals |= {Decimal(r['dollars']) for r in r4}
    for r in r4m.values():
        vals |= {Decimal(r['announced_by_anthropic_for_the_nonprofit']), Decimal(r['filed_lines_into_the_super_pac_from_people_who_list_anthropic'])}
    ok = set()
    for v in vals:
        ok |= forms(v)
    share = f"{hu(tot['anthropic']['share_dated_2026_pct'])}%"
    ok.add('$10,000')   # the lobbying form's rounding, named in LIMITS.md
    ok.add(share)
    # sums across rows, and of the two kinds of picture B: none may be printed
    sums = set()
    keys = [k for k in row_tot if '.' not in k or k.startswith('b.') or k == 'r3.anthropic']
    for i, k1 in enumerate(keys):
        for k2 in keys[i + 1:]:
            if k1[:2] != k2[:2] or {k1, k2} == {'b.ann', 'b.filed'}:
                sums |= forms(row_tot[k1] + row_tot[k2])
    sums -= ok

    # 4. the marks
    cell = {}
    for (who, m), v in r1.items():
        cell[f'record/EM11/months.tsv: basis drawn, employer {who}, month {m}, net_dollars'] = v
    for m in MONTHS:
        for c in ['anthropic', 'the_four_together'] + FOUR:
            cell[f'record/panel2_pac_gifts_by_month.tsv: month {m}, column {c}'] = Decimal(p2[m][c])
            cell[f'record/row5_superpacs_by_month.tsv: month {m}, column {c}'] = Decimal(s5[m][c])
    for q in QUARTERS:
        for c in ['anthropic'] + FOUR:
            cell[f'record/panel3_five_by_quarter.tsv: quarter {q}, column {c}'] = Decimal(p3[q][c])
    for m, r in r4m.items():
        cell[f'record/row4_public_first_by_month.tsv: month {m}, column announced_by_anthropic_for_the_nonprofit'] = Decimal(r['announced_by_anthropic_for_the_nonprofit'])
        cell[f'record/row4_public_first_by_month.tsv: month {m}, column filed_lines_into_the_super_pac_from_people_who_list_anthropic'] = Decimal(r['filed_lines_into_the_super_pac_from_people_who_list_anthropic'])
    texts = []
    marks = 0
    for el in ('elements.tsv', 'elements_b.tsv'):
        if not (F / el).exists():
            continue
        E = read(F / el)
        rowsets = {}
        for e in E:
            if e['text']:
                texts.append((el, e['element_id'], e['text']))
                continue
            marks += 1
            v = Decimal(e['value'])
            if cell.get(e['rests_on']) != v:
                bad.append(f'4: {el} {e["element_id"]}: {v} is not the cell it names ({e["rests_on"]})')
            rowsets.setdefault(e['element_id'].split('.')[0], []).append(e)
        for rk, es in rowsets.items():
            bars = [e for e in es if e['kind'].startswith(('bar', 'filled bar')) and Decimal(e['value']) != 0]
            big = max(bars, key=lambda e: abs(float(e['value'])))   # the scale, read from the row's tallest bar
            k = float(big['h_on_3000']) / abs(float(big['value']))
            pos = [e for e in bars if Decimal(e['value']) > 0]
            base = float(pos[0]['y_on_3000']) + float(pos[0]['h_on_3000'])
            for e in es:
                v = float(e['value'])
                x, y, w, h = (float(e[c]) for c in ('x_on_3000', 'y_on_3000', 'w_on_3000', 'h_on_3000'))
                if e['kind'].startswith('outlined'):
                    exp_top, exp_bot = base - v * k + 4, base - 4      # drawn 2 page pixels (4 here) inside its value, for the stroke
                    if abs(y - exp_top) > 1 or abs(y + h - exp_bot) > 1:
                        bad.append(f'4: {e["element_id"]} does not stand at {v} on its row\'s scale')
                elif e['kind'].startswith('step'):
                    if abs(y - (base - v * k)) > 1:
                        bad.append(f'4: the line part {e["element_id"]} is not at {v} on its row\'s scale')
                else:
                    if abs(h - abs(v) * k) > 1:
                        bad.append(f'4: the bar {e["element_id"]} is not {v} high on its row\'s scale')
                    if v >= 0 and abs(y + h - base) > 1 or v < 0 and abs(y - base) > 1:
                        bad.append(f'4: the bar {e["element_id"]} does not start on the zero line')
            if rk == 'r3':
                slot = (build.PX1 - build.PX0) / len(MONTHS) * 2
                for e in es:
                    q = e['element_id'].split('.')[2]
                    i = QUARTERS.index(q) * 3
                    x, w = float(e['x_on_3000']), float(e['w_on_3000'])
                    a0, a1 = build.PX0 * 2 + i * slot, build.PX0 * 2 + (i + 1) * slot
                    c0, c1 = build.PX0 * 2 + (i + 2) * slot, build.PX0 * 2 + (i + 3) * slot
                    if not (a0 - 0.5 <= x <= a1 and c0 <= x + w <= c1 + 0.5):
                        bad.append(f'4: {e["element_id"]} does not span the three months of {q}')
                    if e['kind'].startswith('step') and (abs(x - a0) > 1 or abs(x + w - c1) > 1):
                        bad.append(f'4: the line part {e["element_id"]} is not flat across {q}')

    # 5 and 6. the drawn texts
    for el, eid, t in texts:
        for m in MONEY.finditer(t):
            s = m.group(0)
            if eid.split('.')[-2:-1] == ['y'] or '.y.' in eid:
                continue
            if s in sums:
                bad.append(f'5: {eid} prints {s}, a sum of two rows')
            elif s not in ok:
                bad.append(f'5: {eid} prints {s}, which this reader does not make from the tables')
        low = t.lower()
        for w in REFUSED:
            if w.lower() in low:
                bad.append(f'6: {eid} says "{w}"')
        if 'more than' in low and eid != 'r1.title':
            bad.append(f'6: {eid} says "more than"')
        if re.search(r'\btotal\b', low):
            bad.append(f'6: {eid} says "total"')

    # 7. the pages: also the amounts the super PAC summary prints (its lines, its committees, the wider test)
    summ = (F / 'record' / 'row5_superpacs_summary.out').read_text(encoding='utf-8')
    for t in re.findall(r'(?<![0-9-])[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]{2})?(?![0-9])', summ):
        ok |= forms(Decimal(t.replace(',', '')))
    for r in s5c:
        ok |= forms(Decimal(r['dollars']))
    pfa = read(F / 'record' / 'public_first_action_gave.tsv')
    org = read(F / 'record' / 'row5_lines_from_an_organization_named_for_a_company.tsv')
    first_ann = min(r['day'] for r in ann)
    pfa_sum = sum(Decimal(r['amount']) for r in pfa)
    pfa_before = sum((Decimal(r['amount']) for r in pfa if r['date'] < first_ann), Decimal(0))
    for v in [pfa_sum, pfa_before] + [Decimal(r['amount']) for r in pfa] + [Decimal(r['amount']) for r in org]:
        ok |= forms(v)

    # 9. the sentences of LIMITS.md on what Public First Action gave and on the two lines from an organization
    def day(dd):
        mo = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][int(dd[5:7]) - 1]
        return f'{mo} {int(dd[8:])}, {dd[:4]}'
    pf1 = [r for r in pfa if r['recipient_id'] == 'C00930503']
    if len(pf1) != 1:
        bad.append('9: the table of Public First Action\'s lines holds not one line to the super PAC Public First')
        pf1 = [{'amount': '0', 'date': '0000-01-01'}]
    gave = (f'What political committees report receiving from Public First Action is not drawn: ${pfa_sum:,.2f} in {len(pfa)} lines to '
            f'{len({r["recipient_id"] for r in pfa})} committees, {day(min(r["date"] for r in pfa))} to {day(max(r["date"] for r in pfa))}, '
            f'${int(Decimal(pf1[0]["amount"])):,} of it to the super PAC Public First on {day(pf1[0]["date"])}')
    gave2 = f'${int(pfa_before):,} of it is dated before Anthropic\'s first announcement. No filing shows whose dollars paid for what.'
    lim = (F / 'LIMITS.md').read_text(encoding='utf-8') if (F / 'LIMITS.md').exists() else ''
    if lim.count(gave) != 2 or lim.count(gave2) != 2:
        bad.append(f'9: LIMITS.md does not give twice what the table of Public First Action\'s lines holds ({gave} ... {gave2})')
    gs = sorted(org, key=lambda r: -Decimal(r['amount']))
    if len(org) != 2 or gs[0]['name_as_filed'] != 'GOOGLE CLIENT SERVICES LLC' or gs[1]['name_as_filed'] != 'MICROSOFT':
        bad.append('9: the table of lines from an organization is not the two lines LIMITS.md names')
    else:
        e_form = (f'Two lines on the contributions line come from an organization named for one of the other companies and are not counted, since row 2 counts '
                  f'individuals: Google Client Services LLC, ${int(Decimal(gs[0]["amount"])):,} to Copper State Values ({day(gs[0]["date"])}), and "MICROSOFT", '
                  f'${Decimal(gs[1]["amount"])} ({day(gs[1]["date"])}) (`record/row5_lines_from_an_organization_named_for_a_company.tsv`).')
        if gs[0]['committee_name'] != 'COPPER STATE VALUES' or any(r['counted_in_row_2'].split(':')[0] != 'no' for r in org) or lim.count(e_form) != 1:
            bad.append('9: LIMITS.md (e) does not give the two lines as the table holds them')

    for page in ('LIMITS.md', 'REPRODUCE.md'):
        if not (F / page).exists():
            bad.append(f'7: {page} is missing')
            continue
        for m in MONEY.finditer((F / page).read_text(encoding='utf-8')):
            s = m.group(0).rstrip('.,')
            if s.startswith('$') and s not in ok and not re.fullmatch(r'\$[0-9]+(?:\.[0-9])?M|\$0', s):
                bad.append(f'7: {page} gives {s}, which this reader does not make from the tables')

    print(f'check: {n["copies"]} tables of record/, lines read {n["lines"][0]} (super PACs), {n["lines"][1]} (the PACs), {n["lines"][2]} report versions (lobbying), {len(texts)} drawn texts, {marks} marks, {len(ok)} printed forms made from the tables, '
          f'{len(sums)} sums refused; settings ' + ', '.join(f'{k}={v}' for k, v in S.items()))
    for b in bad:
        print('  FAIL', b)
    print('PASS' if not bad else 'FAIL')
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
