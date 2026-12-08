#!/usr/bin/env python3
"""A second route for the House Intelligence grid and its amounts picture. It does not read record.tsv: it reads the seat
table record/hpsci_panel_dec10.tsv itself, recounts each amount, total and count it compares in whole cents (not the days, the
event number, the page mark or the vacant seat's number), and compares the result with the two
HTML pages the pictures are rendered from (each visible text is a <span data-el>, each badge a box whose class says whether
it is filled) and with elements.tsv and elements_amounts.tsv, both ways. Where the folder stands in the gifts study's
repository tree, it also compares each member's three amounts with the study's own table, ../../data/money/member_totals.tsv
(columns anthropic_employee_all, anthropic_pac, anthropic_lobbyist), matched by bioguide id; it prints whether it did.
It does not look at the PNG pictures. Then planted faults, each of which changes a number or a name the figure prints, must be
rejected for their own reason (the one planted in the study's table only where that table is in the tree); a planted fault
that makes this script crash is counted as not caught.

Usage: python3 -I -B build/check.py [--dir DIR]      (DIR holds figure.html, figure_amounts.html and the two elements tables;
default this folder)
Last line: 'check: PASS (real-run problems 0; planted faults rejected N of N; the study's table compared: yes|no)' (exit 0)
or 'check: FAIL ...' (exit 1)."""
import argparse, copy, csv, sys
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT.parent.parent / 'data' / 'money' / 'member_totals.tsv'
CH = (('E', 'E_employees_usd', 'anthropic_employee_all'), ('P', 'P_anthropac_usd', 'anthropic_pac'), ('L', 'L_lobbyists_usd', 'anthropic_lobbyist'))
C = lambda s: int((Decimal(s or '0') * 100).to_integral_value())


def plain(p):
    lines = Path(p).read_text(encoding='utf-8').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]


def usd(c):
    return f'${c // 100:,}' if c % 100 == 0 else f'${c // 100:,}.{c % 100:02d}'


class Page(HTMLParser):
    """Collects every <span data-el> text, the class of the box around each badge, and text outside any span."""
    def __init__(self):
        super().__init__()
        self.stack, self.spans, self.badge, self.loose, self.in_style = [], {}, {}, [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'style':
            self.in_style = True
        if tag in ('br', 'meta'):
            return
        self.stack.append((tag, a))
        if tag == 'span' and 'data-el' in a:
            self.spans[a['data-el']] = ''

    def handle_endtag(self, tag):
        if tag == 'style':
            self.in_style = False
        while self.stack:
            t, _a = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, d):
        if self.in_style or not d.strip():
            return
        el = [a['data-el'] for t, a in self.stack if t == 'span' and 'data-el' in a]
        if el:
            self.spans[el[-1]] += d
            box = [a for t, a in self.stack if t == 'div' and 'data-badge' in a]
            if box:
                self.badge[el[-1]] = 'f' in box[-1].get('class', '').split()
        else:
            self.loose.append(d.strip())


def page(text):
    p = Page(); p.feed(text); return p


def load(d):
    D = dict(seat=plain(ROOT / 'record' / 'hpsci_panel_dec10.tsv'), study=None)
    for k, f in (('grid', 'figure.html'), ('amounts', 'figure_amounts.html')):
        D[k] = (d / f).read_text(encoding='utf-8')
    for k, f in (('el_grid', 'elements.tsv'), ('el_amounts', 'elements_amounts.tsv')):
        with open(d / f, encoding='utf-8', newline='') as fh:
            D[k] = list(csv.DictReader(fh, delimiter='\t'))
    if STUDY.is_file():
        D['study'] = {r['bioguide']: r for r in plain(STUDY)}
    return D


def check(D):
    probs = []
    err = lambda code, msg: probs.append((code, msg))
    seat = D['seat']
    vot = [r for r in seat if r['in_study'] == 'yes']
    G, A = page(D['grid']), page(D['amounts'])
    for name, pg, el in (('figure', G, D['el_grid']), ('figure_amounts', A, D['el_amounts'])):
        rows = {r['element_id']: r['text'] for r in el}
        if set(rows) != set(pg.spans):
            err('ELEMENT', f'{name}: drawn but not in its table {sorted(set(pg.spans) - set(rows))[:3]}; in the table but not drawn {sorted(set(rows) - set(pg.spans))[:3]}')
        for i in set(rows) & set(pg.spans):
            if rows[i] != pg.spans[i]:
                err('ELEMENT', f'{name}: {i}: drawn {pg.spans[i]!r}, its table {rows[i]!r}')
        if pg.loose:
            err('ELEMENT', f'{name}: text outside any element: {pg.loose[:3]}')
    S = lambda pg, i: pg.spans.get(i, '')
    for r in seat:
        tid = f"{'maj' if r['side'] == 'majority' else 'min'}{int(r['seat_on_clerk_page']):02d}"
        for nm, pg in (('figure', G), ('figure_amounts', A)):
            if r['member'].startswith('Vacancy'):
                if S(pg, tid + '.nm') != 'Vacancy':
                    err('SEAT', f'{nm}: {tid}: the vacancy is not drawn as such')
                continue
            if (S(pg, tid + '.gv') + ' ' + S(pg, tid + '.nm')) != r['member'] or S(pg, tid + '.o') != f"{r['seat_on_clerk_page']} · {r['party']}-{r['state']}" or S(pg, tid + '.tt') != r['title']:
                err('NAME', f"{nm}: {tid}: drawn {S(pg, tid + '.gv')!r} {S(pg, tid + '.nm')!r} {S(pg, tid + '.o')!r}, table {r['member']!r}")
            if r['in_study'] != 'yes':
                if any(tid + '.' + k in pg.spans for k, _c, _s in CH):
                    err('SEAT', f'{nm}: {tid}: the delegate carries badges')
                continue
            for k, col, _s in CH:
                c = C(r[col])
                if G.badge.get(f'{tid}.{k}') != (c > 0) and nm == 'figure':
                    err('FILL', f'figure: {tid}.{k}: badge {"filled" if G.badge.get(tid + "." + k) else "empty"}, amount {usd(c)}')
                if nm == 'figure_amounts':
                    if A.badge.get(f'{tid}.{k}') != (c > 0):
                        err('FILL', f'figure_amounts: {tid}.{k}: badge {"filled" if A.badge.get(tid + "." + k) else "empty"}, amount {usd(c)}')
                    if S(A, f'{tid}.{k}$') != usd(c):
                        err('AMOUNT', f'figure_amounts: {tid}.{k}: drawn {S(A, tid + "." + k + "$")!r}, table {usd(c)}')
            if D['study'] is not None:
                st = D['study'].get(r['bioguide'])
                for k, col, scol in CH:
                    if st is None or C(st[scol]) != C(r[col]):
                        err('STUDY', f"{tid}.{k}: seat table {r[col]}, the study's member_totals.tsv {st and st[scol]}")
    # counts and totals
    anyn = sum(1 for r in vot if any(C(r[c]) > 0 for _k, c, _s in CH))
    for nm, pg in (('figure', G), ('figure_amounts', A)):
        for k, col, _s in CH:
            tot, n = sum(C(r[col]) for r in vot), sum(1 for r in vot if C(r[col]) > 0)
            if S(pg, f'tri.{k}.v') != usd(tot):
                err('TOTAL', f'{nm}: {k} total drawn {S(pg, "tri." + k + ".v")!r}, recounted {usd(tot)}')
            if S(pg, f'tri.{k}.to') != f'to {n} of the {len(vot)}':
                err('COUNT', f'{nm}: {k} count drawn {S(pg, "tri." + k + ".to")!r}, recounted to {n} of the {len(vot)}')
        maj = sum(1 for r in vot if r['side'] == 'majority')
        if not S(pg, 'side_maj').startswith(f'Majority · {maj} ') or not S(pg, 'side_min').startswith(f'Minority · {len(vot) - maj} '):
            err('COUNT', f'{nm}: side labels {S(pg, "side_maj")!r} {S(pg, "side_min")!r}')
    if not S(G, 'headline').startswith(f'{anyn} of the {len(vot)} members'):
        err('COUNT', f'figure: headline {S(G, "headline")[:30]!r}, recounted {anyn} of the {len(vot)}')
    if f'The same {len(vot)} members' not in S(A, 'sub'):
        err('COUNT', f'figure_amounts: subtitle {S(A, "sub")[:30]!r}')
    none = ', '.join(r['member'] for r in vot if not any(C(r[c]) > 0 for _k, c, _s in CH)) + '.'
    if S(G, 'none.names') != none:
        err('NONE', f'figure: the list of members with none drawn {S(G, "none.names")[:40]!r}')
    return probs


def plant(D, key):
    E = copy.deepcopy(D)
    crawford = [r for r in E['seat'] if r['bioguide'] == 'C001087'][0]
    if key == 'table':
        crawford['E_employees_usd'] = '45501.00'
        if E['study'] is not None:
            E['study']['C001087']['anthropic_employee_all'] = '45501.00'
    elif key == 'fill':
        r = [r for r in E['seat'] if r['in_study'] == 'yes' and C(r['E_employees_usd']) > 0 and C(r['P_anthropac_usd']) == 0][0]
        r['P_anthropac_usd'] = '500.00'
        if E['study'] is not None:
            E['study'][r['bioguide']]['anthropic_pac'] = '500.00'
    elif key == 'total':
        E['grid'] = E['grid'].replace('<span data-el="tri.E.v">$261,892.14</span>', '<span data-el="tri.E.v">$261,892.15</span>', 1)
        for r in E['el_grid']:
            if r['element_id'] == 'tri.E.v':
                r['text'] = '$261,892.15'
    elif key == 'headline':
        E['grid'] = E['grid'].replace('<span data-el="headline">14 of the 25', '<span data-el="headline">15 of the 25', 1)
        for r in E['el_grid']:
            if r['element_id'] == 'headline':
                r['text'] = r['text'].replace('14 of the 25', '15 of the 25', 1)
    elif key == 'count':
        E['amounts'] = E['amounts'].replace('<span data-el="tri.P.to">to 5 of the 25</span>', '<span data-el="tri.P.to">to 6 of the 25</span>', 1)
        for r in E['el_amounts']:
            if r['element_id'] == 'tri.P.to':
                r['text'] = 'to 6 of the 25'
    elif key == 'element':
        for r in E['el_amounts']:
            if r['element_id'] == 'maj01.E$':
                r['text'] = '$45,600'
    elif key == 'name':
        E['grid'] = E['grid'].replace('<span data-el="maj01.nm">Crawford</span>', '<span data-el="maj01.nm">Crawfurd</span>', 1)
        for r in E['el_grid']:
            if r['element_id'] == 'maj01.nm':
                r['text'] = 'Crawfurd'
    elif key == 'study':
        if E['study'] is None:
            raise RuntimeError("the study's table is not in this tree")
        crawford['E_employees_usd'] = '45600.00'
    return E


PLANTS = [
    ('table', "Eric A. \"Rick\" Crawford's amount from Anthropic's employees raised by $1 in the seat table (and in the study's table)", 'AMOUNT'),
    ('fill', "a member with $0 from Anthropic's PAC given $500 in the seat table (and in the study's table): the P total and count change, the badge stays empty", 'FILL'),
    ('total', "the drawn total from Anthropic's employees changed ($261,892.14 to $261,892.15) in the page and its table", 'TOTAL'),
    ('headline', 'the count in the headline changed (14 of the 25 to 15 of the 25) in the page and its table', 'COUNT'),
    ('count', 'a drawn count changed on the amounts picture (5 of the 25 to 6 of the 25) in the page and its table', 'COUNT'),
    ('element', "Crawford's drawn amount changed in elements_amounts.tsv only ($45,500 to $45,600)", 'ELEMENT'),
    ('name', "the chairman's drawn surname changed (Crawford to Crawfurd) in the page and its table", 'NAME'),
    ('study', "Crawford's amount from Anthropic's employees changed in the seat table only ($45,500.00 to $45,600.00), the study's member_totals.tsv left as it is", 'STUDY'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default=str(ROOT))
    d = Path(ap.parse_args().dir)
    D = load(d)
    real = check(D)
    for code, msg in real:
        print(f'  problem: {code}: {msg}')
    print(f"real run: problems {len(real)}; the study's table {'compared, ' + str(len([r for r in D['seat'] if r['in_study'] == 'yes'])) + ' members' if D['study'] is not None else 'not found at ../../data/money/member_totals.tsv: not compared'}")
    caught, plants = 0, [p for p in PLANTS if p[0] != 'study' or D['study'] is not None]
    if len(plants) < len(PLANTS):
        print("  planted fault on the study's table: not run (the study's table is not in this tree)")
    for key, what, want in plants:
        try:
            codes = sorted({c for c, _m in check(plant(D, key))})
            ok = want in codes
            print(f'  planted fault: {what}: {"rejected" if ok else "NOT REJECTED"} (wanted {want}; codes seen {codes})')
        except Exception as ex:
            ok = False
            print(f'  planted fault: {what}: CRASHED or not run, not counted ({type(ex).__name__}: {ex})')
        caught += ok
    good = not real and caught == len(plants)
    print(f"check: {'PASS' if good else 'FAIL'} (real-run problems {len(real)}; planted faults rejected {caught} of {len(plants)}; the study's table compared: {'yes' if D['study'] is not None else 'no'})")
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
