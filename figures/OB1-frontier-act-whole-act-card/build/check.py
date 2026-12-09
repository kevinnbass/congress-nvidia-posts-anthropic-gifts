"""Tests this folder by its own code, then plants faults, each of which must be refused.
- recount: counts every counted row of record.tsv from the tables of record/ (the House members of Dec. 7, 2026 with any gift, his
  amount and place, the first and his amount; his lines by kind of committee and the memo receipts of the joint fundraising committee;
  the cosponsors, the clients' reports, the bills and issue areas of Anthropic's report; the Covered Subject Areas drawn) and compares;
- strings: tests the drawn texts of elements.tsv against record.tsv (the amount, the place, "149 of the 431", the clients' line, the
  report's line, the sub-head's numbers and dates, the exponent as the XML prints it, the penalties, the 72 hours) and the labels'
  conditions (row 4: the Secretary of Commerce and the finding in the order's line; row 5: Sec. 9(b) opening with its exception and
  the line on what 9(c) keeps); the headline's number of areas; row 4's last line opening with its section; the foot's sentence on
  lobbying reports; the sums by kind of committee in LIMITS.md; The Record's words inside the marks at most 14;
- quotes: every piece of three words or more between quotation marks in a drawn text equals a row of quotes.tsv, byte for byte; every
  piece in LIMITS.md and claims.tsv stands in a row; of The Record quotes.tsv holds one row;
- words: elements.tsv, LIMITS.md and claims.tsv hold no gift said to be "from Anthropic" and none of: targeted, chosen, courted,
  rewarded, bought, because;
- figure: the texts of figure.html equal the drawn texts of elements.tsv, with no raised or lowered numeral; figure.png is 3000 by 3000.
Usage: python3 -I -B build/check.py   (reads only; prints a last line PASS or FAIL)"""
import re
from decimal import Decimal
import struct
import sys
from html import unescape
from pathlib import Path

F = Path(__file__).resolve().parent.parent
REFUSED = ('targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because')


def tsv(text):
    lines = text.rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln]


def load():
    d = {n: (F / n).read_text() for n in ('elements.tsv', 'record.tsv', 'quotes.tsv', 'LIMITS.md', 'claims.tsv', 'figure.html')}
    for n in ('house_members_dec7.tsv', 'bill_cosponsors.tsv', 'clients_naming.tsv', 'positions.tsv', 'lobbying_q3_own_bills.tsv', 'lobbying_reports_2026_q3.tsv',
              'sponsor_lines_main_count.tsv', 'jfc_memo_receipts.tsv'):
        d['record/' + n] = (F / 'record' / n).read_text()
    d['png'] = (F / 'figure.png').read_bytes()[:24]
    return d


def recount(d):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    faults, n = [], 0

    def eq(rid, got):
        nonlocal n
        n += 1
        if str(R.get(rid)) != str(got):
            faults.append(f'{rid}: record.tsv {R.get(rid)}, counted {got}')
    hm = tsv(d['record/house_members_dec7.tsv'])
    vals = sorted(((float(r['anthropic_employee_all']), r['name']) for r in hm), reverse=True)
    eq('H.n', len(hm))
    eq('H.with', sum(1 for v, _ in vals if v > 0))
    eq('OB.rank', [nm for _, nm in vals].index('Jay Obernolte') + 1)
    eq('OB.all', '%.2f' % [v for v, nm in vals if nm == 'Jay Obernolte'][0])
    eq('H.first', vals[0][1] if vals[0][0] > vals[1][0] else 'a tie')
    eq('H.first_all', '%.2f' % vals[0][0])
    # his lines of the main count, summed by kind of committee (cents summed as whole numbers)
    sl = [r for r in tsv(d['record/sponsor_lines_main_count.tsv']) if r['member_key'] == 'obernolte']
    cents = lambda x: int(Decimal(x) * 100)
    eq('OB.lines', len(sl))
    eq('OB.campaign', '%.2f' % (sum(cents(r['usd']) for r in sl if r['kind'] == 'campaign committee') / 100))
    eq('OB.jfc', '%.2f' % (sum(cents(r['usd']) for r in sl if r['kind'] == 'joint fundraising committee') / 100))
    eq('OB.all', '%.2f' % (sum(cents(r['usd']) for r in sl) / 100))
    memo = tsv(d['record/jfc_memo_receipts.tsv'])
    own = sum(cents(r['share_usd']) for r in memo)
    eq('OB.memo_own', '%.2f' % (own / 100))
    eq('OB.memo_not', '%.2f' % ((sum(cents(r['usd']) for r in sl if r['kind'] == 'joint fundraising committee') - own) / 100))
    E = {r['element_id']: r['text'] for r in tsv(d['elements.tsv'])}
    eq('B.areas_n', len(re.findall(r'\([0-9]\) "', E.get('r5.areas', ''))))
    co = tsv(d['record/bill_cosponsors.tsv'])
    eq('B.cosponsors', len(co))
    eq('B.original', sum(1 for r in co if r['is_original_cosponsor'] == 'True'))
    eq('B.dems', sum(1 for r in co if '[D-' in r['cosponsor_as_the_record_prints']))
    eq('N.clients', len({r['client'] for r in tsv(d['record/clients_naming.tsv'])}))
    pos = tsv(d['record/positions.tsv'])
    eq('N.opposed', len({r['client'] for r in pos if r['what_the_words_do'] == 'opposed'}))
    eq('N.support', len({r['client'] for r in pos if 'support' in r['what_the_words_do']}))
    ob = tsv(d['record/lobbying_q3_own_bills.tsv'])
    acts = sorted({r['activity_number'] for r in ob if r['bill_as_filed'].replace(' ', '') == 'H.R.9925'})
    eq('L.areas_n', len(acts))
    per = {sum(1 for r in ob if r['activity_number'] == a) for a in acts}
    eq('L.bills_n', per.pop() if len(per) == 1 else sorted(per))
    rep = [r for r in tsv(d['record/lobbying_reports_2026_q3.tsv']) if r['in_house'] == 'yes']
    eq('L.activities', rep[0]['activities'] if len(rep) == 1 else len(rep))
    return n, faults


def day(iso):
    y, m, dd = iso.split('-')
    return ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][int(m) - 1] + f' {int(dd)}, {y}'


def strings(d):
    R = {r['id']: r['value'] for r in tsv(d['record.tsv'])}
    E = {r['element_id']: r['text'] for r in tsv(d['elements.tsv']) if r['drawn'] == 'yes'}
    faults, tests = [], []

    def t(ok, what):
        tests.append(what)
        if not ok:
            faults.append(what)
    t(E.get('r1.num') == '$' + f"{int(float(R['OB.all'])):,}", 'r1.num is the amount in whole dollars')
    t(E.get('r1.rank') == ('second among House members' if R['OB.rank'] == '2' else ''), 'r1.rank is his place')
    t(E.get('r1.base') == f"{R['H.with']} of the {R['H.n']} House members have any such gift", 'r1.base is the count of the House list')
    t(E.get('r2.clients') == f"{R['N.clients']} clients' third-quarter reports name the bill; none says it supports it, {R['N.opposed']} say they opposed it."
      and R['N.support'] == '0', 'r2.clients is the clients\' count')
    t(E.get('r2.where') == f"one of {R['L.bills_n']} bills named under each of {R['L.areas_n']} of the report's {R['L.activities']} issue areas (Computer Industry; Science/Technology)", 'r2.where')
    t(day(R['L.filed']) in E.get('r2.lda', ''), 'r2.lda carries the day filed')
    t(day(R['R.date']) in E.get('r2.record', ''), 'r2.record carries the article\'s day')
    sub = E.get('sub', '')
    t(R['B.num'] in sub and day(R['B.introduced']) in sub and f"{R['B.cosponsors']} cosponsors" in sub and day(R['B.read_to']) in sub, 'sub: number, day, cosponsors, day read to')
    t('Dec. 7, 2026' in E.get('foot2', ''), 'foot2 names the list of Dec. 7, 2026')
    t(R['B.fm'] in E.get('r3.fm', '') and '10<' not in E.get('r3.fm', ''), 'r3.fm: the exponent as the XML prints it')
    t(f"{int(R['P.order_civil']):,}" in E.get('r4.civil', '') and f"{int(R['P.s4_civil']):,}" in E.get('r4.civil', ''), 'r4.civil: both penalties')
    t(f"${int(R['P.crim_fine']):,}" in E.get('r4.crim', '') and f"{R['P.prison']} years" in E.get('r4.crim', '') and 'willfully violates' in E.get('r4.crim', ''), 'r4.crim: the fine, the years, the state of mind')
    t(f"{R['I.hours']} hours" in E.get('r4.incident', '') and 'Under Secretary' in E.get('r4.incident', ''), 'r4.incident: of what and to whom')
    t('WASHINGTON' not in E.get('r4.label', '') or ('Secretary of Commerce' in E.get('r4.order', '') and 'imminent catastrophic risk' in E.get('r4.order', '')
                                                   and 'written statement' in E.get('r4.order', '')), 'label 4 with its two conditions')
    t('STATES LOSE' not in E.get('r5.label', '') or (E.get('r5.bar', '').startswith('Sec. 9(b): "Except as provided in subsection (c), no State') and 'r5.keeps' in E),
      'label 5 with its two conditions')
    t(f"{ {'2': 'two', '3': 'three', '4': 'four'}.get(R['B.areas_n'], '?') } areas" in E.get('h1', ''), 'h1: the number of areas is the count of Sec. 9(a)')
    t(E.get('r4.incident', '').startswith('Sec. 4(h): a critical safety incident is reported to the Under Secretary "'), 'r4.incident begins with its own section')
    t('Naming a bill in a lobbying report is not a position on it.' in E.get('foot1', '') and 'names an issue or a bill' not in E.get('foot1', ''),
      'foot1: naming a bill is not a position (row 2 prints two reports that state one)')
    lim = d['LIMITS.md']
    kinds = {m.group(1): m.group(2).replace(',', '').rstrip('.') for m in re.finditer(r'(Jay Obernolte for Congress|Obernolte Victory Fund) \(C[0-9]+\), [0-9]+ lines, \$([0-9,.]+)', lim)}
    t(kinds == {'Jay Obernolte for Congress': R['OB.campaign'], 'Obernolte Victory Fund': R['OB.jfc']}
      and all(f"${float(R[k]):,.2f}" in lim for k in ('OB.memo_own', 'OB.memo_not', 'H.first_all')) and f"his {R['OB.lines']} lines" in lim,
      'LIMITS.md carries the amounts by kind of committee, the memo receipts and the first place')
    rq = re.findall(r'"([^"]*)"', E.get('r2.record', ''))
    t(len(rq) == 1 and len(rq[0].replace('...', ' ').split()) <= 14, 'The Record: at most 14 words inside the marks')
    return len(tests), faults


def pieces(text):
    out = []
    for span in re.findall(r'"([^"]*)"', text):
        for p in span.split('...'):
            p = p.strip(' ;,')
            if len(p.split()) >= 3:
                out.append(p)
    return out


def quotes(d):
    Q = tsv(d['quotes.tsv'])
    rows = {r['quotation'] for r in Q}
    faults, n = [], 0
    for r in tsv(d['elements.tsv']):
        if r['drawn'] != 'yes':
            continue
        for p in pieces(r['text']):
            n += 1
            if p not in rows:
                faults.append(f"drawn quotation not a row of quotes.tsv: {r['element_id']}: {p[:60]}")
    for name in ('LIMITS.md', 'claims.tsv'):
        for p in pieces(d[name].replace('’', "'")):
            n += 1
            if not any(p in q for q in rows):
                faults.append(f'quotation of {name} in no row of quotes.tsv: {p[:60]}')
    if sum(1 for r in Q if r['source_id'] == 'R1') != 1:
        faults.append('quotes.tsv holds of The Record more than the drawn words')
    return n, faults


def words(d):
    faults = []
    for name in ('elements.tsv', 'LIMITS.md', 'claims.tsv'):
        t = d[name]
        for m in re.finditer(r"(?i)\b(?:gifts?|dollars|money|\$[0-9][0-9,]*)\b[^.\n]{0,60}?\bfrom Anthropic\b(?!'s)", t):
            faults.append(f'{name}: a gift said to be from Anthropic: {m.group(0)[:60]}')
        for w in REFUSED:
            if re.search(r'(?i)\b' + w + r'\b', t):
                faults.append(f'{name}: refused word: {w}')
    return 3, faults


def figure(d):
    E = {r['element_id']: r['text'] for r in tsv(d['elements.tsv']) if r['drawn'] == 'yes'}
    h = d['figure.html']
    got = {}
    for m in re.finditer(r'<div class="[a-z0-9]+" style="font-size:[0-9.]+px" data-el="([a-z0-9._]+)">(.*?)</div>', h):
        got[m.group(1)] = unescape(re.sub(r'</?span[^>]*>', '', m.group(2)))
    faults = [f'figure.html text differs: {k}' for k in E if got.get(k) != E[k]]
    faults += [f'figure.html draws a text that is not drawn in elements.tsv: {k}' for k in got if k not in E]
    if re.search(r'<su[pb]\b|vertical-align', h):
        faults.append('figure.html holds a raised or lowered numeral')
    if d['png'][:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', d['png'][16:24]) != (3000, 3000):
        faults.append('figure.png is not a 3000 by 3000 picture')
    return len(E), faults


CHECKS = (('recount', recount), ('strings', strings), ('quotes', quotes), ('words', words), ('figure', figure))


def run(d):
    out = {}
    for name, fn in CHECKS:
        out[name] = fn(d)
    return out


def sub(d, key, a, b):
    if a not in d[key]:
        raise SystemExit(f'planted fault could not be placed: {key}: {a[:40]}')
    e = dict(d)
    e[key] = d[key].replace(a, b, 1)
    return e


PLANTS = [
    ('a count of the House list moved', 'recount', lambda d: sub(d, 'record.tsv', 'H.with\t149', 'H.with\t150')),
    ('his amount moved', 'recount', lambda d: sub(d, 'record.tsv', 'OB.all\t102257.18', 'OB.all\t102257.81')),
    ('a line of the joint fundraising committee counted as the campaign committee\'s', 'recount', lambda d: sub(d, 'record/sponsor_lines_main_count.tsv', 'joint fundraising committee\tOBERNOLTE VICTORY FUND', 'campaign committee\tOBERNOLTE VICTORY FUND')),
    ('the memo receipts moved', 'recount', lambda d: sub(d, 'record.tsv', 'OB.memo_own\t25500.00', 'OB.memo_own\t25000.00')),
    ('the first place moved', 'recount', lambda d: sub(d, 'record.tsv', 'H.first_all\t147413.22', 'H.first_all\t147431.22')),
    ('a fourth area in the record', 'recount', lambda d: sub(d, 'record.tsv', 'B.areas_n\t3', 'B.areas_n\t4')),
    ('a cosponsor dropped', 'recount', lambda d: sub(d, 'record/bill_cosponsors.tsv', 'Rep. Trahan, Lori [D-MA-3]\t2026-07-23\tTrue\n', '')),
    ('the drawn amount moved', 'strings', lambda d: sub(d, 'elements.tsv', '\t$102,257\t', '\t$102,275\t')),
    ('the drawn place moved', 'strings', lambda d: sub(d, 'elements.tsv', 'second among House members', 'first among House members')),
    ('the headline counts four areas', 'strings', lambda d: sub(d, 'elements.tsv', 'barred in three areas', 'barred in four areas')),
    ('row 4\'s last line without its section', 'strings', lambda d: sub(d, 'elements.tsv', '\tSec. 4(h): a critical safety incident is reported to the Under Secretary "', '\tA critical safety incident is reported to the Under Secretary "')),
    ('the foot says a lobbying report states no position', 'strings', lambda d: sub(d, 'elements.tsv', 'Naming a bill in a lobbying report is not a position on it.', 'A lobbying report names an issue or a bill, not a position.')),
    ('LIMITS.md with another sum for the joint fundraising committee', 'strings', lambda d: sub(d, 'LIMITS.md', '3 lines, $30,000.00', '3 lines, $30,500.00')),
    ('the exponent raised', 'strings', lambda d: sub(d, 'elements.tsv', 'than 10^26 integer', 'than 10<sup>26</sup> integer')),
    ('the line on what 9(c) keeps not drawn under label 5', 'strings', lambda d: sub(d, 'elements.tsv', 'r5.keeps\trow 5\t23\tyes', 'r5.keeps\trow 5\t23\tno')),
    ('the order\'s finding cut under label 4', 'strings', lambda d: sub(d, 'elements.tsv', ' The finding "shall be set forth in a written statement".', '')),
    ('The Record quoted at more than 14 words', 'strings', lambda d: sub(d, 'elements.tsv', 'support from OpenAI, Anthropic ..."', 'support from OpenAI, Anthropic and nine more words set here to pass fourteen in all ..."')),
    ('a drawn quotation changed by one letter', 'quotes', lambda d: sub(d, 'elements.tsv', 'imminent catastrophic risk."', 'imminent catastrophic risks."')),
    ('a second row of The Record in quotes.tsv', 'quotes', lambda d: sub(d, 'quotes.tsv', 'has garnered support from OpenAI, Anthropic\tR1', 'some words that are not the article\'s\tR1\t\t\t\nhas garnered support from OpenAI, Anthropic\tR1')),
    ('a quotation of LIMITS.md held nowhere', 'quotes', lambda d: sub(d, 'LIMITS.md', '"has garnered support from OpenAI, Anthropic"', '"has garnered support from OpenAI, Anthropic and others"')),
    ('a gift said to be from Anthropic', 'words', lambda d: sub(d, 'claims.tsv', "from Anthropic's employees", "from Anthropic")),
    ('a refused word', 'words', lambda d: sub(d, 'LIMITS.md', 'Support is one reporter', 'Support, because one reporter')),
    ('a text of figure.html changed', 'figure', lambda d: sub(d, 'figure.html', 'second among House members', 'first among House members')),
    ('a text with an underscore in its id changed in figure.html', 'figure', lambda d: sub(d, 'figure.html', "OWN LOBBYING REPORT</div>", "LOBBYING REPORT</div>")),
    ('a raised numeral in figure.html', 'figure', lambda d: sub(d, 'figure.html', '10^26', '10<sup>26</sup>')),
    ('a picture of another size', 'figure', lambda d: dict(d, png=d['png'][:16] + struct.pack('>II', 3000, 2999))),
]


def main():
    d = load()
    res = run(d)
    ok = True
    for name, (n, faults) in res.items():
        print(f'{name}: {n} items, {len(faults)} faults')
        for x in faults:
            print('  FAULT', x)
        ok = ok and not faults
    refused = 0
    for what, check, plant in PLANTS:
        n, faults = dict(CHECKS)[check](plant(d))
        if faults:
            refused += 1
        else:
            print(f'  PLANTED FAULT NOT REFUSED by {check}: {what}')
    print(f'planted faults: {refused} of {len(PLANTS)} refused, each by its own test')
    ok = ok and refused == len(PLANTS)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
