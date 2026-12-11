"""Draws the three cards of this entry from its record: figure_1.html (AMARYLLIS FOX KENNEDY), figure_2.html (MICAH KETCHEL),
figure_3.html (Ballard Partners for Anthropic, the filings in order) and elements.tsv (every drawn text and mark, its kind, its words,
its red words, what each red word rests on, and the record row it rests on). Reads record.tsv, record/ballard_anthropic.tsv, record/positions.tsv,
record/chip_clients.tsv, record/firm_side.tsv, record/issue_terms.tsv, quotes.tsv, build/issue_terms.tsv and build/required_lines.tsv;
types no fact of its own.
With --measure or --render it opens each page in Chrome through Playwright for Python and tests the layout; with --render it also writes
figure_N.png (3000 by 3000 pixels: a 1500 by 1500 page at scale 2), only for a page that passes.
Layout tests: every text at least 22 px on the page (44 at full size), every name at least 36; no text or mark outside the margin; no two
text boxes overlapping; no break inside a date, a span of years, a dollar amount or a part in brackets; every text read back equal to
elements.tsv; the red words equal the column red_words, in order, and no other type is red; no free band over 90 px above the foot.
Usage: python3 -I -B build/build_cards.py --outdir <new folder> [--measure | --render] [--chrome <path>] [--plant small|overlap|text|wide|band|red]
--plant puts one layout fault in (the tests must then fail). Writes only into the new folder, refuses a file that exists, removes nothing.
Exit: 0 done; 1 a test failed; 3 no browser."""
import argparse
import os
import re
import sys
from base64 import b64encode
from datetime import date
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
sys.path.insert(0, str(HERE))
import make_record as M  # noqa: E402

PAGE, MARGIN = 1500, 30
FLOOR, NAME_FLOOR = 22.0, 36.0
BAND = 90  # the most free height, on the 1500 page, between the last element above the foot and the top line of the foot
PAPER, INK, MUTED, RED, RULE = '#f7f4ed', '#1c211f', '#565d59', '#c8321f', '#cfcabd'
FILED, LISTED = '#8a4300', '#1f3f6e'      # the filed side and the listed side of the one comparison, on every card
MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
NB = re.compile(r'(?:' + '|'.join(MONTH) + r') [0-9]{1,2}, [0-9]{4}|[0-9]{4}-[0-9]{4}|\$[0-9,.]+|\([^()]{1,24}\)|[0-9]+ of [0-9]+')
SAVED = 'As filed through the third quarter of 2026; pages saved December 10 and 11, 2026 (UTC).'
KICKER = "ANTHROPIC'S LOBBYISTS, PERSON BY PERSON, AND ONE FIRM"
NOT_FOUND = 'Official dates of service: not found. The post is printed as filed.'
NOT_FOUND_2 = 'Official dates of service: not found. The posts are printed as filed.'


def day(iso):
    d = date.fromisoformat(iso[:10])
    return f'{MONTH[d.month - 1]} {d.day}, {d.year}'


def tsv(p):
    return M.tsv(p)


def load():
    D = {'R': {r['id']: r for r in tsv(F / 'record.tsv')}, 'B': tsv(F / 'record' / 'ballard_anthropic.tsv'),
         'P': tsv(F / 'record' / 'positions.tsv'), 'C': tsv(F / 'record' / 'chip_clients.tsv'),
         'Q': {q['quote_id']: q for q in tsv(F / 'quotes.tsv')}, 'F': [r['sentence'] for r in tsv(HERE / 'required_lines.tsv')],
         'S': tsv(F / 'record' / 'firm_side.tsv'), 'I': tsv(F / 'record' / 'issue_terms.tsv'), 'T': tsv(HERE / 'issue_terms.tsv')}
    assert len(D['F']) == 2
    return D


class Card:
    def __init__(self, n):
        self.n, self.els = n, []

    def t(self, eid, text, size, rests, kind='label', red='', cls='', tag='div', style='', draw=None, basis=''):
        eid = f'{self.n}.{eid}'
        assert bool(red) == bool(basis), eid
        self.els.append({'element_id': eid, 'kind': kind, 'size_px_on_1500': str(size), 'text': text, 'red_words': red, 'red_basis': basis,
                         'rests_on': rests})
        return (f'<{tag} class="t {cls}" id="{escape(eid)}" data-el="{escape(eid)}" style="font-size:{size}px;{style}">'
                f'{txt(text if draw is None else draw, red)}</{tag}>')

    def dot(self, eid, size, rests):
        eid = f'{self.n}.{eid}'
        self.els.append({'element_id': eid, 'kind': 'mark', 'size_px_on_1500': str(size), 'text': 'dot', 'red_words': '', 'red_basis': '', 'rests_on': rests})
        return f'<span class="dot" id="{escape(eid)}" data-dot="{escape(eid)}" style="width:{size}px;height:{size}px"></span>'


def marks(s, red):
    R, at = [], 0
    for w in [w for w in red.split(' | ') if w]:
        i = s.index(w, at)
        R.append((i, i + len(w), 'red'))
        at = i + len(w)
    for m in NB.finditer(s):
        if not any(a < m.end() and m.start() < b for a, b, _ in R):
            R.append((m.start(), m.end(), 'nb'))
    return sorted(R)


def txt(s, red=''):
    out, i = [], 0
    for a, b, c in marks(s, red):
        out += [escape(s[i:a], False), f'<span class="{c}">' + escape(s[a:b], False) + '</span>']
        i = b
    return ''.join(out) + escape(s[i:], False)


def fonts():
    return '\n'.join('@font-face{font-family:"Card Inter";font-weight:%d;src:url(data:font/otf;base64,%s) format("opentype");font-display:block}'
                     % (w, b64encode((HERE / 'fonts' / n).read_bytes()).decode())
                     for w, n in ((400, 'Inter-Regular.otf'), (700, 'Inter-Bold.otf'), (800, 'Inter-ExtraBold.otf')))


BASE = f'''*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1500px;height:1500px;background:{PAPER};color:{INK};font-family:"Card Inter";overflow:hidden}}
.wrap{{width:1500px;height:1500px;padding:30px 44px 26px;display:flex;flex-direction:column}}.t{{line-height:1.14}}.nb{{white-space:nowrap}}
.red{{color:{RED};font-weight:800;white-space:nowrap}}.top{{display:flex;justify-content:space-between;align-items:baseline;color:{MUTED};font-weight:700}}
.set{{color:{INK};font-weight:800;letter-spacing:1px}}.kick{{color:{MUTED};font-weight:800;letter-spacing:1.5px;margin-top:10px}}
.h1{{font-weight:800;line-height:1.02;letter-spacing:-1.5px;margin-top:4px}}.sub{{font-weight:700;color:{INK};margin-top:8px;line-height:1.18}}
.foot{{border-top:2px solid {RULE};padding-top:8px;color:{MUTED};margin-top:auto;display:flex;flex-direction:column;gap:4px}}.foot .t{{line-height:1.18}}
.fi{{color:{FILED}}}.li{{color:{LISTED}}}.lab{{font-weight:800;letter-spacing:1px}}
.two{{display:grid;grid-template-columns:1fr 1fr;column-gap:40px;margin-top:20px;border-top:6px solid {INK};padding-top:16px}}
.side{{display:flex;flex-direction:column;gap:10px}}.side.l{{border-left:10px solid {FILED};padding-left:20px}}.side.r{{border-left:10px solid {LISTED};padding-left:20px}}
.big{{font-weight:800;line-height:1.08;letter-spacing:-0.6px}}.mid{{font-weight:700;line-height:1.2}}.note{{color:{MUTED};font-weight:700;line-height:1.2}}
.dot{{display:inline-block;border-radius:50%;background:{LISTED}}}'''


def top(c, D, title, title_rests, title_size, sub, sub_rests, sub_size=30, title_kind='name'):
    s = '<div class="top">' + c.t('set', f'{c.n} of 3', 24, "the card's place in the set", cls='set') + c.t('date', SAVED, 22, 'sources.tsv (saved_utc)') + '</div>'
    s += c.t('kick', KICKER, 24, 'the set', cls='kick')
    s += c.t('h1', title, title_size, title_rests, kind=title_kind, cls='h1')
    s += c.t('sub', sub, sub_size, sub_rests, kind='record', cls='sub')
    return s


def foot(c, D, sources, sources_rests):
    s = '<div class="foot">'
    for i, line in enumerate(D['F'], 1):
        s += c.t(f'f{i}', line, 22, f'build/required_lines.tsv row {i}', kind='required')
    s += c.t('src', sources, 22, sources_rests, kind='source') + '</div>'
    return s


WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 9: 'nine', 10: 'ten'}


def num(v):
    return format(int(v), ',')


def side(D, key, body):
    return [x for x in D['S'] if x['lobbyist'] == key and x['house_or_agency'] == body][0]


def card1(D, plant=''):
    c = Card(1)
    R, Q = D['R'], D['Q']
    b = [x for x in D['B'] if x['filing_uuid'] == R['A.odni_filing']['value']][0]
    p = [x for x in D['P'] if x['lobbyist_id'] == '155100' and x['filing_uuid'] == b['filing_uuid']][0]
    assert p['marked_new'] == 'yes' and R['X.fox_new']['value'] == 'yes'
    s = top(c, D, p['name_as_filed'].upper(), f'record/positions.tsv lobbyist {p["lobbyist_id"]}', 96,
            f"Ballard Partners' report for {b['client_as_filed']}, {b['months']}, posted {day(b['posted_day'])}. Marked new on this report, as the filing marks it.",
            f'record/ballard_anthropic.tsv {b["filing_uuid"]}; record/positions.tsv marked_new')
    ents = b['houses_and_agencies_listed'].split(' | ')
    odni = M.ODNI
    assert odni in ents
    filed = '"' + p['drawn_cut'] + '"'
    draw = filed.replace('Deputy', 'Assistant') if plant == 'text' else None
    both = 'both sides: 1.filed (the filed post) / 1.odni (listed on the same report)'
    s += '<div class="two"><div class="side l">' + c.t('lab.f', 'FILED AS', 28, 'the covered position as filed', cls='lab fi')
    s += c.t('filed', filed, 66, f'record/positions.tsv {p["filing_uuid"]} drawn_cut; quotes.tsv POS.155100', kind='filed',
             red='National Intelligence', cls='big', draw=draw, basis=both)
    s += c.t('filed.n', 'The covered position, in the filing\'s words, cut to the part that names the post; "..." marks words left out.', 28,
             'record/positions.tsv parts_kept_holding', cls='note')
    s += '</div><div class="side r">' + c.t('lab.l', 'THE SAME REPORT LISTS', 28, 'the houses and agencies listed on the same report', cls='lab li')
    s += c.t('odni', '"' + odni + '"', 66, f'record/ballard_anthropic.tsv {b["filing_uuid"]} houses_and_agencies_listed; quotes.tsv ENT', kind='listed',
             red='National Intelligence', cls='big', basis=both)
    rest = [e for e in ents if e != odni]
    s += c.t('also', 'With: ' + '; '.join(rest) + '.', 30, f'record/ballard_anthropic.tsv {b["filing_uuid"]} houses_and_agencies_listed', kind='listed', cls='mid li')
    s += '</div></div>'
    n68, nreg = R['A.reports']['value'], R['A.registrants']['value']
    words = WORDS.get(int(nreg), nreg)
    one = f'{R["A.reports_odni"]["value"]} of {n68}'
    s += ('<div class="band">' + c.t('one', one, 150, 'record.tsv A.reports_odni, A.reports', kind='count', cls='onen', red=one,
                                     basis='a count: record.tsv A.reports_odni of A.reports')
          + c.t('one.t', f'The only report of {n68} that lists the Director of National Intelligence (ODNI): the quarterly reports filed for '
                f'Anthropic since 2023 by {words} registrants, one per registrant and quarter, the amended one where there is one, '
                f'as the register stood on December 10, 2026.', 32, 'record.tsv A.reports, A.registrants, A.reports_odni; record/reports.tsv',
                kind='count', cls='mid') + '</div>')
    # the firm's side of the count (condition m)
    qs = [M.MONTHS[q.split()[1]] for q in R['F.odni_other_quarters']['value'].split(' | ')]
    assert R['F.odni_other_name_fox']['value'] == '0'
    s += c.t('firm', f"The same firm's 2026 reports list the Director of National Intelligence for {WORDS[int(R['F.odni_other_clients']['value'])]} other client, "
             f"{R['F.odni_other_client']['value']}, for {' and '.join(qs)}, on reports that do not name this lobbyist. The firm names this lobbyist "
             f"on {R['F.FOX.filings']['value']} of its {num(R['F.filings']['value'])} filings of 2026, for {R['F.FOX.clients']['value']} clients.",
             30, 'record.tsv F.odni_other_clients, F.odni_other_client, F.odni_other_quarters, F.odni_other_name_fox, F.FOX.filings, F.filings, F.FOX.clients; '
             'record/firm_reports.tsv; record/firm_side.tsv', kind='firm_side', cls='firmside')
    s += c.t('dates', NOT_FOUND, 30, 'LIMITS.md (dates of service)', kind='dates', cls='note2')
    ic = Q['ICIJ.0519']
    s += c.t('press', f'The press on the departure (ICIJ, May 19, 2026): "{ic["quotation"]}"', 30, 'quotes.tsv ICIJ.0519; sources.tsv ICIJ-0519',
             kind='press', cls='note2')
    s += foot(c, D, f'Source: lda.gov, filing {b["filing_uuid"]}; the 68 reports and the firm\'s 2026 filings in the entry\'s record; ICIJ, May 19, 2026.',
              'record/ballard_anthropic.tsv; record/reports.tsv; record/firm_reports.tsv; sources.tsv')
    css = f'''.band{{display:grid;grid-template-columns:500px 1fr;column-gap:30px;align-items:center;margin-top:30px;border-top:3px solid {RULE};padding-top:24px}}
.onen{{font-weight:800;letter-spacing:-3px;line-height:1;white-space:nowrap}}.note2{{color:{MUTED};font-weight:700;margin-top:18px;line-height:1.2}}.two{{margin-top:26px;padding-top:22px}}.side{{gap:16px}}
.firmside{{font-weight:700;color:{INK};margin-top:26px;line-height:1.2;border-left:10px solid {MUTED};padding-left:20px}}'''
    css += plant_css(plant)
    return c, s, css


def card2(D, plant=''):
    c = Card(2)
    R, Q = D['R'], D['Q']
    B = D['B']
    P = [x for x in D['P'] if x['lobbyist_id'] == '152173']
    assert [x['filing_uuid'] for x in P] == [x['filing_uuid'] for x in B] and str(len(P)) == R['K.filings']['value']
    reg = [x for x in B if x['filing_type'] == 'RR'][0]
    reps = [x for x in B if x['filing_type'] != 'RR']
    mon = [x['months'].replace(' 2026', '') for x in reps]
    s = top(c, D, P[0]['name_as_filed'].upper(), 'record/positions.tsv lobbyist 152173', 96,
            f"On every Ballard Partners filing for {reg['client_as_filed']} from the registration on: the registration, posted "
            f"{day(reg['posted_day'])}, and the reports for {mon[0]}, {mon[1]} and {mon[2]} 2026.",
            'record/ballard_anthropic.tsv (all four rows); record/positions.tsv; record.tsv K.filings', sub_size=28)
    cuts = {x['drawn_cut'] for x in P}
    assert len(cuts) == 1
    filed = '"' + cuts.pop() + '"'
    draw = filed.replace('the NSA', 'the National Security Advisor') if plant == 'text' else None
    # the rows: every house or agency in the order first listed, then as the report prints them (record/ballard_anthropic.tsv)
    rows = []
    for x in reps:
        for e in x['houses_and_agencies_listed'].split(' | '):
            if e not in rows:
                rows.append(e)
    WH = 'White House'
    who = [j for j, e in enumerate(rows) if e.startswith(WH)]
    assert len(who) == 1 and WH in filed
    both = f'both sides: 2.filed (the filed post) / 2.e{who[0] + 1} (listed on the same reports)'
    s += '<div class="two2"><div class="side l">' + c.t('lab.f', 'FILED AS', 28, 'the covered position as filed', cls='lab fi')
    s += c.t('filed', filed, 50, 'record/positions.tsv drawn_cut (152173, four filings); quotes.tsv POS.152173', kind='filed',
             red=WH, cls='big', draw=draw, basis=both)
    s += c.t('filed.n', 'The covered position, in the filing\'s words, cut to the two posts dated 2025; "..." marks words left out.', 24,
             'record/positions.tsv parts_kept_holding', cls='note')
    state = any('State' in x['houses_and_agencies_listed'] for x in reps)
    assert not state
    s += c.t('state', 'The State Department, in the filed words, is on none of the three reports.', 30,
             'record/ballard_anthropic.tsv houses_and_agencies_listed (three reports; no State Department)', kind='limits', cls='lim')
    fq = Q['FIRM.KETCHEL.TEAM']
    s += c.t('nsa', f'"NSA", as filed. The firm\'s own page words that post "{fq["quotation"]}".', 30,
             'quotes.tsv FIRM.KETCHEL.TEAM; sources.tsv BP-WEB-TEAM', kind='firm_page', cls='lim')
    s += '</div><div class="side r">' + c.t('lab.l', 'THE SAME REPORTS LIST', 28, 'the houses and agencies listed on the same reports', cls='lab li')
    g = '<div class="grid"><div></div>'
    for i, x in enumerate(reps):
        g += c.t(f'q{i + 1}', x['months'].replace(' 2026', ''), 24, f'record/ballard_anthropic.tsv {x["filing_uuid"]}', kind='record', cls='qh')
    for j, e in enumerate(rows):
        g += c.t(f'e{j + 1}', e, 28, 'record/ballard_anthropic.tsv houses_and_agencies_listed', kind='listed', cls='en',
                 red=WH if j in who else '', basis=both if j in who else '')
        for i, x in enumerate(reps):
            on = e in x['houses_and_agencies_listed'].split(' | ')
            g += '<div class="cell">' + (c.dot(f'e{j + 1}.q{i + 1}', 30, f'record/ballard_anthropic.tsv {x["filing_uuid"]}: "{e}" listed') if on else '') + '</div>'
    g += '</div>'
    s += g + c.t('order', 'Rows: in the order first listed, then in the order the report prints.', 22,
                 'record/ballard_anthropic.tsv houses_and_agencies_listed (the order as printed)', kind='record', cls='note')
    s += c.t('reg', f'The registration, posted {day(reg["posted_day"])}, lists no house or agency.', 24,
             f'record/ballard_anthropic.tsv {reg["filing_uuid"]} houses_and_agencies_listed (empty)', kind='record', cls='note')
    s += '</div></div>'
    w = side(D, 'MICAH KETCHEL', 'White House Office')
    s += c.t('firm', f"The firm's side: of its {num(R['F.reports']['value'])} reports of 2026 (one per client and quarter), the White House Office is on "
             f"{w['reports_naming_the_lobbyist_that_list_it']} of the {w['reports_naming_the_lobbyist']} that name this lobbyist and on "
             f"{w['other_reports_that_list_it']} of the {w['other_reports']} that do not. The firm names this lobbyist for {R['F.KETCHEL.clients']['value']} clients.",
             30, 'record/firm_side.tsv MICAH KETCHEL, White House Office; record.tsv F.reports, F.KETCHEL.clients; record/firm_reports.tsv',
             kind='firm_side', cls='firmside')
    s += c.t('dates', NOT_FOUND_2, 28, 'LIMITS.md (dates of service)', kind='dates', cls='note2')
    s += foot(c, D, 'Source: lda.gov, filings ' + ', '.join(x['filing_uuid'][:8] for x in B) + " and the firm's 2026 filings (full numbers in the entry's record); "
              "the firm's own page.", 'record/ballard_anthropic.tsv; record/firm_reports.tsv; sources.tsv')
    css = f'''.two2{{display:grid;grid-template-columns:600px 1fr;column-gap:36px;margin-top:18px;border-top:6px solid {INK};padding-top:14px}}
.grid{{display:grid;grid-template-columns:1fr repeat(3,140px);align-items:center;row-gap:0;margin-top:4px}}
.qh{{font-weight:800;color:{LISTED};text-align:center;line-height:1.1;padding-bottom:8px;border-bottom:3px solid {INK};align-self:stretch;display:flex;align-items:flex-end;justify-content:center}}
.en{{color:{LISTED};font-weight:700;line-height:1.12;padding:14px 10px 14px 0;border-top:1px solid {RULE}}}
.cell{{display:flex;justify-content:center;align-items:center;align-self:stretch;border-top:1px solid {RULE};border-left:1px solid {RULE}}}
.lim{{font-weight:700;color:{INK};line-height:1.2;margin-top:6px}}
.firmside{{font-weight:700;color:{INK};margin-top:22px;line-height:1.2;border-left:10px solid {MUTED};padding-left:20px}}
.note2{{color:{MUTED};font-weight:700;margin-top:16px;line-height:1.2}}'''
    css += plant_css(plant)
    return c, s, css


def card3(D, plant=''):
    c = Card(3)
    R, Q = D['R'], D['Q']
    B = D['B']
    reg = [x for x in B if x['filing_type'] == 'RR'][0]
    assert reg['client_effective_date'] == R['B.effective']['value'] and reg['posted_day'] == R['B.posted']['value']
    s = top(c, D, 'BALLARD PARTNERS FOR ANTHROPIC: THE FILINGS IN ORDER', 'record/ballard_anthropic.tsv', 52,
            f"The registration and the three reports Ballard Partners filed for {reg['client_as_filed']}, as filed.",
            'record/ballard_anthropic.tsv; record.tsv B.filings', sub_size=26, title_kind='title')
    an = Q['ANTH.0305']
    eff = f"client effective {day(reg['client_effective_date'])}, as filed {day(reg['posted_day'])}"
    if plant == 'after':
        eff = eff + ', five days after the letter'
    s += ('<div class="dd"><div class="dbox">' + c.t('d.lab1', "ANTHROPIC'S OWN PAGE, MARCH 5, 2026", 24, 'sources.tsv ANTH-0305', cls='lab')
          + c.t('d.q', '"' + an['quotation'] + '"', 28, 'quotes.tsv ANTH.0305', kind='company', cls='mid') + '</div>'
          + '<div class="dbox">' + c.t('d.lab2', "BALLARD PARTNERS' REGISTRATION", 24, f'record/ballard_anthropic.tsv {reg["filing_uuid"]}', cls='lab')
          + c.t('d.eff', eff, 38, 'record.tsv B.effective, B.posted', kind='dates_pair', cls='big') + '</div></div>')
    s += c.t('d.no', 'The filings give no reason.', 32, 'LIMITS.md (the two dates)', kind='dates_pair', cls='noreason')
    # the four filings, one row each
    H = ['FILING', 'ISSUE, AS FILED', 'INCOME, AS FILED', 'HOUSES AND AGENCIES LISTED', 'LOBBYIST MARKED NEW']
    t = '<div class="tb">' + ''.join(c.t(f'th{i}', h, 22, 'column head', cls='th') for i, h in enumerate(H))
    key = '3.key (the line under the table that says what the red marks); record.tsv A.reports_odni, A.odni_filing'
    for i, x in enumerate(B, 1):
        kind = 'Registration' if x['filing_type'] == 'RR' else 'Report, ' + x['months']
        t += c.t(f'r{i}.f', f'{kind}; posted {day(x["posted_day"])}', 22, f'record/ballard_anthropic.tsv {x["filing_uuid"]}', kind='record', cls='td b')
        t += c.t(f'r{i}.i', '"' + x['issue_words_as_filed'] + '"', 22, f'record/ballard_anthropic.tsv issue_words_as_filed; quotes.tsv ISS.{x["filing_uuid"][:8]}',
                 kind='issue', cls='td')
        t += c.t(f'r{i}.m', x['income_as_filed'] or 'none filed', 24,
                 f'record/ballard_anthropic.tsv income_as_filed {x["filing_uuid"]}', kind='income', cls='td m')
        isodni = M.ODNI in x['houses_and_agencies_listed']
        t += c.t(f'r{i}.a', '; '.join(x['houses_and_agencies_listed'].split(' | ')) if x['houses_and_agencies_listed'] else 'none filed', 22,
                 f'record/ballard_anthropic.tsv houses_and_agencies_listed {x["filing_uuid"]}', kind='listed', cls='td li',
                 red=M.ODNI if isodni else '', basis=('said in words: ' + key) if isodni else '')
        t += c.t(f'r{i}.n', ', '.join(x['lobbyists_marked_new'].split(' | ')) if x['lobbyists_marked_new'] else 'none', 22,
                 f'record/ballard_anthropic.tsv lobbyists_marked_new {x["filing_uuid"]}', kind='record', cls='td b fi')
    t += '</div>'
    s += t
    n68 = R['A.reports']['value']
    s += c.t('key', f'In red: the one report of the {n68} filed for Anthropic since 2023 (one per registrant and quarter, the amended one where there is one) '
             f'that lists the Director of National Intelligence (ODNI).', 22, 'record.tsv A.reports, A.reports_odni, A.odni_filing; record/reports.tsv',
             kind='count', cls='keyl')
    # the same firm's clients picked by the fixed terms (what cuts against, on the card)
    TT = [x['term'] for x in D['T']]
    shown = TT[:1] + [TT[1]] + TT[3:4] + TT[5:6]
    n_more = len(TT) - len(shown)
    k = ('<div class="chip">' + c.t('c.lab', f"THE SAME FIRM, THE SAME QUARTERS OF 2026: {R['F.term_clients']['value']} OF ITS {R['F.client_names']['value']} CLIENT NAMES",
                                    26, 'record.tsv F.term_clients, F.client_names; record/issue_terms.tsv', kind='record', cls='lab chl')
         + c.t('c.rule', f"The {R['F.term_clients']['value']} whose issue words, as filed, hold a term of a fixed list run over all {num(R['F.filings']['value'])} "
                         f"of the firm's 2026 filings: {', '.join(shown)} and {WORDS.get(n_more, n_more)} more (the list is in the record).", 22,
               'build/issue_terms.tsv; record/issue_terms.tsv; record.tsv F.terms, F.filings', kind='record', cls='note'))
    order = [x['client_as_filed'] for x in D['I']]
    clients = [] if plant == 'nochips' else list(dict.fromkeys(x['client_as_filed'] for x in D['C']))
    assert plant == 'nochips' or clients == order
    CUTS = {'SUPERMICRO': ['export control regulations affecting advanced computing hardware'], 'ADVANCED MICRO DEVICES, INC.': ['MI325 license applications.']}
    for i, cl in enumerate(clients, 1):
        rows = [x for x in D['C'] if x['client_as_filed'] == cl]
        words = rows[0]['issue_words_as_filed']
        assert all(r['issue_words_as_filed'] == words for r in rows)
        drawn = M.cut(words.replace('. ', '.; '), CUTS[cl]).replace('.;', '.') if cl in CUTS else words
        assert M.pieces_in_order(drawn, words)
        regs = sorted({r['posted_day'] for r in rows if r['filing_type'] == 'RR'})
        reps = sorted({(r['quarter'], r['filing_type']) for r in rows if r['filing_type'] != 'RR'})
        mons = [M.MONTHS[q.split()[1]] for q, _ in reps]
        when = ('reports for ' + ' and '.join(mons) + ' 2026') if len(mons) > 1 else f'the report for {mons[0]} 2026'
        if any(ft.endswith('T') for _, ft in reps):
            when += ', the second marked a termination'
        if regs:
            when = f'registration posted {day(regs[0])}; ' + when
        k += ('<div class="cr">' + c.t(f'c{i}.name', cl, 26, f'record/chip_clients.tsv {cl}; record/issue_terms.tsv', kind='record', cls='cn')
              + '<div class="cw">' + c.t(f'c{i}.w', '"' + drawn + '"', 25, f'record/chip_clients.tsv issue_words_as_filed; quotes.tsv CHIP', kind='issue', cls='cq')
              + c.t(f'c{i}.when', when, 22, f'record/chip_clients.tsv {cl} (posted_day, quarter, filing_type)', kind='record', cls='note') + '</div></div>')
    k += '</div>'
    s += k
    s += foot(c, D, "Source: lda.gov, Ballard Partners' filings for Anthropic and its 2026 filings for all clients; Anthropic's page of March 5, 2026.",
              'record/ballard_anthropic.tsv; record/chip_clients.tsv; record/issue_terms.tsv; sources.tsv')
    css = f'''.dd{{display:grid;grid-template-columns:1fr 1fr;column-gap:28px;margin-top:12px;border-top:6px solid {INK};padding-top:10px}}
.dbox{{display:flex;flex-direction:column;gap:6px}}.noreason{{font-weight:800;margin-top:8px}}
.tb{{display:grid;grid-template-columns:232px 236px 180px 1fr 212px;margin-top:10px;border-top:3px solid {INK}}}
.th{{font-weight:800;color:{MUTED};padding:5px 8px 5px 0;border-bottom:2px solid {INK};line-height:1.1}}
.td{{padding:5px 10px 5px 0;border-bottom:1px solid {RULE};line-height:1.12}}.td.b{{font-weight:700}}.td.m{{font-weight:800}}
.keyl{{font-weight:700;color:{MUTED};margin-top:6px;line-height:1.15}}
.chip{{margin-top:10px;border:4px solid {INK};padding:6px 14px 6px}}.chl{{color:{INK}}}
.cr{{display:grid;grid-template-columns:330px 1fr;column-gap:16px;padding:3px 0;border-top:1px solid {RULE};align-items:center}}
.cn{{font-weight:800}}.cq{{font-weight:700;line-height:1.12}}.cw{{display:flex;flex-direction:column;gap:2px}}'''
    css += plant_css(plant)
    return c, s, css


def plant_css(plant):
    if plant == 'small':
        return '.foot .t{font-size:17px !important}'
    if plant == 'overlap':
        return '.foot{position:relative;top:-420px}'
    if plant == 'band':
        return '.big{font-size:40px !important}'
    if plant == 'wide':
        return '.h1{margin-right:-160px;white-space:nowrap}'
    if plant == 'red':
        return f'.lab{{color:{RED} !important}}'
    return ''


def page(c, s, css):
    title = next(e['text'] for e in c.els if e['element_id'].endswith('.h1'))
    return f'<!doctype html><meta charset="utf-8"><title>{escape(title)}</title><style>{fonts()}\n{BASE}\n{css}</style>\n<div class="wrap">{s}</div>\n'


JS = r"""() => {const o={t:[],dots:[],nb:[],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight]};
const w=document.querySelector('.wrap');o.wrap=w.scrollHeight;
for(const el of document.querySelectorAll('[data-el]')){const r=document.createRange();r.selectNodeContents(el);const L=[];
 const cs=getComputedStyle(el);const lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.2;
 for(const q of [...r.getClientRects()].filter(q=>q.width>.5)){const c=q.top+q.height/2;let l=L.find(l=>Math.abs(l.c-c)<q.height*.4);
  if(!l){l={c:c,x0:1e9,x1:-1e9,y0:1e9,y1:-1e9};L.push(l)} l.x0=Math.min(l.x0,q.left);l.x1=Math.max(l.x1,q.right);
  l.y0=Math.min(l.y0,c-lh/2);l.y1=Math.max(l.y1,c+lh/2)}
 o.t.push({el:el.dataset.el,fs:parseFloat(cs.fontSize),text:el.textContent,L:L,color:cs.color,
  red:[...el.querySelectorAll('.red')].map(s=>s.textContent),redcolor:[...el.querySelectorAll('.red')].map(s=>getComputedStyle(s).color)})}
for(const d of document.querySelectorAll('[data-dot]')){const q=d.getBoundingClientRect();const cs=getComputedStyle(d);
 o.dots.push({el:d.dataset.dot,x0:q.left,x1:q.right,y0:q.top,y1:q.bottom,color:cs.backgroundColor})}
for(const s of document.querySelectorAll('.nb,.red'))o.nb.push([s.textContent,[...s.getClientRects()].filter(q=>q.width>.5).length]);
return o}"""


def free_band(m, els):
    footy = {e['element_id'] for e in els if e['kind'] in ('required', 'source')}
    above = [q['y1'] for t in m['t'] if t['el'] not in footy for q in t['L']] + [d['y1'] for d in m['dots']]
    below = [q['y0'] for t in m['t'] if t['el'] in footy for q in t['L']]
    return min(below) - max(above)


def faults(m, els):
    X = []
    want = {e['element_id']: e for e in els if e['kind'] != 'mark'}
    got = {t['el']: t for t in m['t']}
    X += [f'text {k}: drawn {got[k]["text"] if k in got else None!r}' for k in want if k not in got or got[k]['text'].replace(' ', ' ') != want[k]['text'].replace(' ', ' ')]
    X += [f'text {k} in no row' for k in got if k not in want]
    for t in m['t']:
        red = [w for w in want.get(t['el'], {}).get('red_words', '').split(' | ') if w]
        if t['red'] != red:
            X.append(f'red {t["el"]}: {t["red"]}')
        if any(c != 'rgb(200, 50, 31)' for c in t['redcolor']):
            X.append(f'red colour {t["el"]}')
        if t['color'] == 'rgb(200, 50, 31)':
            X.append(f'red type outside the red words {t["el"]}')
        floor = NAME_FLOOR if want.get(t['el'], {}).get('kind') == 'name' else FLOOR
        if t['fs'] < floor:
            X.append(f'size {t["el"]}: {t["fs"]:.1f} px on the page, {t["fs"] * 2:.0f} at full size')
        for q in t['L']:
            if q['x0'] < MARGIN or q['x1'] > PAGE - MARGIN or q['y0'] < 14 or q['y1'] > PAGE - 14:
                X.append(f'outside the page {t["el"]}')
    for d in m['dots']:
        if d['x0'] < MARGIN or d['x1'] > PAGE - MARGIN or d['y0'] < 14 or d['y1'] > PAGE - 14:
            X.append(f'outside the page {d["el"]}')
    A = [(t['el'], q) for t in m['t'] for q in t['L']] + [(d['el'], d) for d in m['dots']]
    for i, (a, p) in enumerate(A):
        for b, q in A[i + 1:]:
            if a != b and min(p['x1'], q['x1']) - max(p['x0'], q['x0']) > 1 and min(p['y1'], q['y1']) - max(p['y0'], q['y0']) > 1:
                X.append(f'overlap {a} / {b}')
    X += [f'break inside {s}' for s, n in m['nb'] if n != 1]
    gap = free_band(m, els)
    if gap > BAND:
        X.append(f'free band above the foot: {gap:.0f} px of {PAGE} (at most {BAND})')
    if m['page'] != [PAGE, PAGE] or m['wrap'] > PAGE:
        X.append(f'page {m["page"]} content {m["wrap"]}')
    return X


def cards(D, plant=''):
    return [('figure_1', card1(D, plant)), ('figure_2', card2(D, plant)), ('figure_3', card3(D, plant))]


HEAD = ['element_id', 'kind', 'size_px_on_1500', 'text', 'red_words', 'red_basis', 'rests_on']


def elements_table(C):
    rows = [e for _, (c, _s, _css) in C for e in c.els]
    return M.table(HEAD, [[e[h] for h in HEAD] for e in rows])


def measure(C, out, chrome, render):
    from playwright.sync_api import sync_playwright
    bad, R = 0, {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=['--font-render-hinting=none', '--disable-lcd-text', '--force-color-profile=srgb'])
        v = b.version
        for n, (c, s, css) in C:
            p = b.new_page(viewport={'width': PAGE, 'height': PAGE}, device_scale_factor=2)
            p.goto((out / f'{n}.html').resolve().as_uri())
            p.evaluate('document.fonts.ready.then(() => true)')
            m = p.evaluate(JS)
            X = faults(m, c.els)
            if render and not X:
                p.screenshot(path=str(out / f'{n}.png'))
            p.close()
            for x in X:
                print('  FAULT', n, x)
            small = min(t['fs'] for t in m['t'])
            print(f'build_cards: {n}: {len(m["t"])} texts and {len(m["dots"])} marks measured; content height {m["wrap"]} of {PAGE}; smallest text '
                  f'{small:.0f} px on the page ({small * 2:.0f} at full size, {small * 430 / 1500:.1f} at 430 wide); free band above the foot {free_band(m, c.els):.0f} px; {len(X)} faults'
                  + (f'; {n}.png 3000 by 3000' if render and not X else ''))
            bad += len(X)
            R[n] = m
        b.close()
    print(f'build_cards: browser {v}')
    return bad, R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--chrome', default='/usr/bin/google-chrome')
    ap.add_argument('--plant', default='', choices=['', 'small', 'overlap', 'text', 'wide', 'band', 'red'])
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    C = cards(load(), a.plant)
    names = ['elements.tsv'] + [f'{n}.{x}' for n, _ in C for x in ('html', 'png')]
    for p in names:
        if (out / p).exists():
            sys.exit(f'refused: {p} exists')
    with open(out / 'elements.tsv', 'x', encoding='utf-8') as fh:
        fh.write(elements_table(C))
    for n, (c, s, css) in C:
        with open(out / f'{n}.html', 'x', encoding='utf-8') as fh:
            fh.write(page(c, s, css))
    if not (a.measure or a.render):
        print(f'build_cards: wrote elements.tsv and {len(C)} pages')
        return 0
    try:
        import playwright  # noqa: F401
    except ImportError:
        print('build_cards: Playwright for Python is not installed')
        return 3
    if not os.path.exists(a.chrome):
        print('build_cards: no browser at the path named')
        return 3
    bad, _ = measure(C, out, a.chrome, a.render)
    print('build_cards:', 'PASS' if not bad else 'FAIL')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
