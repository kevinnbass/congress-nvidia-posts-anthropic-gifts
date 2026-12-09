"""Counts and tests this folder. 1 RECOUNT: every row of record.tsv that a table of record/ can make is made again from that table and
compared. 2 ROWS: each of the card's 12 rows equals its line of record/lines_first_filed_and_amended.tsv (date, amount, election, occupation,
employer as first filed and as amended). 3 STRINGS: every number in a drawn text of elements.tsv is a value of a record.tsv row it rests on.
4 QUOTES: every quoted piece of three words or more in elements.tsv, LIMITS.md and claims.tsv stands in a row of quotes.tsv. 5 WORDS: no
refused word in the drawn texts, LIMITS.md or claims.tsv. 6 FIGURE: the texts of figure.html equal the drawn texts of elements.tsv; figure.png
is 3000 by 3000 pixels. 7 RULES: the two rules as LIMITS.md point 9 states them are the rules build/count_filings.py states and applies: its
sentences stand in LIMITS.md word for word, its list of words is LIMITS.md's, and every cell of LIMITS.md's table is decided by the code as the
table says, and the fixed list of near cells and the examples LIMITS.md point 11 names are the code's. 8 RULE TABLES: every row of the two rule
tables of record/ (rule_a1_cells.tsv, rule_a2_cells.tsv) carries the decision the code makes of its cell; the lines the A1 table counts IN add up
to the base rate's count; the A2 table has its four groups, its examples group holds only the code's examples, and its note names the code's
fixed list of near cells. 9 SHARES: each joint gift equals the sum of its memo receipts in record/jfc_shares.tsv, and
the shares by committee are the record's. 10 SEARCHES: every negative of record/searches.tsv found nothing and its control found something.
11 ONLY THE EMPLOYER: on each of the 16 lines, every cell as printed but the employer is the same in the amendment. 12 NUMBERS: every number
of LIMITS.md, REPRODUCE.md and CHECKS.md listed in NUMBERS below stands in its phrase in that file, and is a value of the record.tsv row (made
again from its table by test 1) or of the table it is tied to. 13 PATTERN: REPRODUCE.md prints the pattern NOBREAK of build/build.py whole.
Then it plants one fault for each test, and each must be refused by its own test.
Usage: python3 -I -B build/check.py      (reads this folder; writes nothing; last line PASS or FAIL)"""
import importlib.util
import re
import struct
import sys
from decimal import Decimal
from html import unescape
from pathlib import Path

E = Path(__file__).resolve().parent.parent
IR = 'INFORMATION REQUESTED'
MONTHS = {1: 'Jan.', 2: 'Feb.', 3: 'March', 4: 'April', 5: 'May', 6: 'June', 7: 'July', 8: 'Aug.', 9: 'Sept.', 10: 'Oct.', 11: 'Nov.', 12: 'Dec.'}
REFUSED = ['targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because', 'coordinated', 'concerted', 'organised', 'orchestrated', 'directed',
           'bundled', 'in lockstep', 'on cue', 'from anthropic', 'scrubbed', 'erased', 'removed', 'hid', 'concealed', 'deleted', 'wiped', 'purged',
           'quietly', 'disappeared', 'vanished', 'hidden from', 'after', 'at the request of', 'returned']


def tsv(p):
    """A table of this folder; lines beginning with # (a table's note on what it lists) are not rows."""
    lines = [ln for ln in Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n') if not ln.startswith('#')]
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def money(x):
    return f'{Decimal(x):.2f}'


def recount(R, T):
    """R: record.tsv as {id: value}; T: the tables of record/. Returns faults."""
    L = T['lines_first_filed_and_amended.tsv']
    gifts = [r for r in L if r['schedule_line'] == 'SA11AI']
    memo = [r for r in L if r['memo_code'] == 'X']
    O = T['other_lines_changed.tsv']
    D = T['lines_in_the_two_reports.tsv']
    BR = {r['measure']: r['count'] for r in T['base_rate_counts.tsv']}
    SW = T['software_split.tsv']
    cm = [r for r in SW if r['software_named_by_the_newest_amendment'] == 'CAMPAIGN MANAGER 360'][0]
    al = [r for r in SW if r['software_named_by_the_newest_amendment'] == 'ALL'][0]
    other_sw = [r for r in SW if r['software_named_by_the_newest_amendment'] not in ('ALL', 'CAMPAIGN MANAGER 360')]
    TN = T['text_notes.tsv']
    Q = T['report_2025_q3_lines.tsv']
    RF = T['refunds_schedule_b.tsv']
    S = T['senators_main_count.tsv']
    banks = [r for r in S if r['bioguide'] == 'B001299'][0]
    allv = [Decimal(r['anthropic_employee_all']) for r in S]
    bills = {r['bill']: r for r in T['bills.tsv']}
    N = T['lobbying_namings.tsv']
    day = {r['report']: r['filed_day'] for r in RF}
    iso = lambda d: f'{d[:4]}-{d[4:6]}-{d[6:]}'  # noqa: E731
    NB = T['text_notes_by_report.tsv']
    KD = {r['kind']: r for r in T['amount_by_kind.tsv']}
    J = T['jfc_shares.tsv']
    SE = {r['id']: r for r in T['searches.tsv']}
    ngp = [r for r in SW if r['software_named_by_the_newest_amendment'] == 'NGP'][0]
    dd = {r['committee_id']: r for r in D}
    LWr = T['named_to_a_list_word.tsv']
    LWc = 'cell_in_the_newest_amendment_as_rule_A2_reads_it'
    JT = T['jfc_transfers.tsv']
    made = {
        'BR.other_two': int(BR['distinct: another employer cell in the newest amendment']) + int(BR['distinct: not in the newest amendment']),
        'BR.cmp_named_ir_banks': BR['comparisons: of them INFORMATION REQUESTED, at the two Banks committees'],
        'BR.cmp_named_ir_others': BR['comparisons: of them INFORMATION REQUESTED, at other committees'],
        'SW.cm_named_ir_other_committees': cm['committees_not_the_two_banks_committees_with_a_named_line_IR_in_any_amendment'],
        'SW.cm_anth_lines_others': int(cm['lines_anthropic']) - int(cm['lines_anthropic_to_IR_banks']),
        'SW.cm_anth_found': cm['lines_anthropic_found_again'],
        'SW.other_sw_named_found': str(int(al['lines_named_found_again']) - int(cm['lines_named_found_again'])),
        'SW.ngp_anth': ngp['lines_anthropic'], 'SW.ngp_committees': ngp['committees_with_an_anthropic_line'],
        'IR.bfs_first': dd['C00577999']['first_filed_with_INFORMATION_REQUESTED'], 'IR.bvf_first': dd['C00734913']['first_filed_with_INFORMATION_REQUESTED'],
        'IR.bfs_named': dd['C00577999']['of_these_a_named_employer_in_the_amendment'], 'IR.bvf_named': dd['C00734913']['of_these_a_named_employer_in_the_amendment'],
        'BK.bfs_more': int(dd['C00577999']['schedule_a_lines_amended']) - int(dd['C00577999']['schedule_a_lines_first_filed']),
        'BK.other_fields': sum(int(r['lines_in_both_with_any_field_changed']) - int(r['first_filed_with_ANTHROPIC']) for r in D),
        'NOTE.bfs_reports': sum(r['committee_id'] == 'C00577999' for r in NB), 'NOTE.bfs_best': sum(r['committee_id'] == 'C00577999' and r['a_note_on_best_efforts'] == 'yes' for r in NB),
        'NOTE.bvf_reports': sum(r['committee_id'] == 'C00734913' for r in NB), 'NOTE.bvf_best': sum(r['committee_id'] == 'C00734913' and r['a_note_on_best_efforts'] == 'yes' for r in NB),
        'KIND.cc_lines': KD['campaign committee']['lines'], 'KIND.cc_usd': KD['campaign committee']['usd'],
        'KIND.jfc_lines': KD['joint fundraising committee']['lines'], 'KIND.jfc_usd': KD['joint fundraising committee']['usd'],
        'JFC.bfs': money(sum(Decimal(r['amount']) for r in J if r['receiving_committee_id'] == 'C00577999')),
        'JFC.pac': money(sum(Decimal(r['amount']) for r in J if r['receiving_committee_id'] == 'C00832469')),
        'JFC.nrsc': money(sum(Decimal(r['amount']) for r in J if r['receiving_committee_id'] == 'C00027466')),
        'JFC.gifts': len({r['gift_line'] for r in J}), 'JFC.total': money(sum(Decimal(a) for a in {r['gift_line']: r['gift_amount'] for r in J}.values())),
        'TB.named': SE['NEG.teambanks']['items_searched'], 'TB.found': SE['NEG.teambanks']['found'],
        'NEG.sb': SE['NEG.refund.sb']['items_searched'], 'NEG.sb_g': SE['NEG.refund.sb']['found'],
        'NEG.sa_neg': SE['NEG.refund.sa']['items_searched'], 'NEG.sa_neg_g': SE['NEG.refund.sa']['found'],
        'NEG.f99': SE['NEG.why.f99']['found'], 'NEG.f99_days': SE['NEG.why.f99']['items_searched'],
        'NEG.shares_am': SE['NEG.shares.amended']['found'],
        'NEG.why_cells': SE['NEG.why.cells']['found'], 'NEG.why_cells_control': SE['NEG.why.cells']['control_found'],
        'BK.gifts': len(gifts), 'BK.gifts_usd': money(sum(Decimal(r['amount']) for r in gifts)),
        'BK.bfs_gifts': sum(r['committee_id'] == 'C00577999' for r in gifts),
        'BK.bfs_usd': money(sum(Decimal(r['amount']) for r in gifts if r['committee_id'] == 'C00577999')),
        'BK.bvf_gifts': sum(r['committee_id'] == 'C00734913' for r in gifts),
        'BK.bvf_usd': money(sum(Decimal(r['amount']) for r in gifts if r['committee_id'] == 'C00734913')),
        'BK.memo': len(memo), 'BK.memo_usd': money(sum(Decimal(r['amount']) for r in memo)),
        'BK.lines': len(L), 'BK.to_ir': sum(r['employer_amended'] == IR for r in L),
        'BK.occ_same': sum(r['occupation_first_filed'] == r['occupation_amended'] for r in L),
        'BK.givers': len({tuple(r['first_filed_line_as_printed_fields_split_by_bar'].split('|')[7:9]) for r in gifts}),
        'BK.first_day': iso(day['FEC-1994865']) if day['FEC-1994865'] == day['FEC-1994622'] else 'differ',
        'BK.amend_day': iso(day['FEC-2011599']) if day['FEC-2011599'] == day['FEC-2011598'] else 'differ',
        'BK.cov': '2026-04-01 to 2026-06-30' if all(r['coverage_from'] == '20260401' and r['coverage_through_on_the_cover'] == '20260630'
                                                   for r in RF if r['report'] in ('FEC-1994865', 'FEC-1994622', 'FEC-2011599', 'FEC-2011598')) else 'differ',
        'BK.other_to_ir': sum(r['change'] == 'to ' + IR for r in O), 'BK.other_from_ir': sum(r['change'] == 'from ' + IR for r in O),
        'BK.other_retired': sum(r['change'] == 'to ' + IR and r['employer_first_filed'].strip() == 'RETIRED' for r in O),
        'BK.other_firm': sum(r['change'] == 'to ' + IR and 'LLP' in r['employer_first_filed'] for r in O),
        'BK.named_lines': sum(int(r['first_filed_with_another_named_employer']) for r in D),
        'BK.named_to_ir': sum(int(r['of_these_named_now_INFORMATION_REQUESTED']) for r in D),
        'BK.anth_lines': sum(int(r['first_filed_with_ANTHROPIC']) for r in D), 'BK.anth_to_ir': sum(int(r['of_these_anthropic_now_INFORMATION_REQUESTED']) for r in D),
        'BR.ids': BR['committee ids of the study'], 'BR.committees': BR['committees compared'], 'BR.reports': BR['first-filed reports with an amendment compared'],
        'BR.several': BR['of them with more than one amendment'], 'BR.not_on_file': BR['amended reports whose first-filed report is not in the archive'],
        'BR.distinct': BR['distinct lines first filed with Anthropic as the employer'], 'BR.anth_committees': BR['committees with such a line'],
        'BR.kept': BR['distinct: still Anthropic in the newest amendment'], 'BR.ir': BR['distinct: INFORMATION REQUESTED in the newest amendment'],
        'BR.other': BR['distinct: another employer cell in the newest amendment'], 'BR.not_in': BR['distinct: not in the newest amendment'],
        'BR.cmp_anth': BR['comparisons: lines first filed with Anthropic found again'], 'BR.cmp_kept': BR['comparisons: of them still Anthropic'],
        'BR.cmp_named': BR['comparisons: lines first filed with another named employer'], 'BR.cmp_named_ir': BR['comparisons: of them INFORMATION REQUESTED'],
        'BR.archive_to': iso(BR['the archive runs to']),
        'SW.cm_committees': cm['committees'], 'SW.cm_anth': cm['committees_with_an_anthropic_line'], 'SW.cm_anth_others': cm['of_them_not_the_two_banks_committees'],
        'SW.cm_anth_others_changed': cm['of_those_with_an_anthropic_line_changed'], 'SW.cm_anth_ir_banks': cm['lines_anthropic_to_IR_banks'],
        'SW.cm_named_ir_banks': cm['lines_named_to_IR_banks'], 'SW.cm_named_ir_others_newest': cm['lines_named_to_IR_others'],
        'SW.cm_named_ir_others_any': cm['lines_named_to_IR_in_any_amendment_others'],
        'SW.other_sw_named': str(int(al['lines_named']) - int(cm['lines_named'])),
        'SW.other_sw_to_ir': str(sum(int(r['lines_named_to_IR']) + int(r['lines_named_to_IR_in_any_amendment_others']) + int(r['lines_anthropic_to_IR']) for r in other_sw)),
        'SW.mixed': str(sum(int(r['committees']) for r in SW if r['software_named_by_the_newest_amendment'] != 'ALL') - int(al['committees'])),
        'TN.same': 'yes' if [r['the_amendments_notes_word_for_word_the_first_filed_reports'] for r in TN if r['amended_report']] == ['yes', 'yes'] else 'no',
        'TN.names_anthropic': 'no' if all(r['a_note_names_anthropic'] == 'no' for r in TN if r['amended_report']) else 'yes',
        'TN.bfs_words': [r['amended_note_words'] for r in TN if r['amended_report'] == 'FEC-2011599'][0],
        'TN.bvf_words': [r['amended_note_words'] for r in TN if r['amended_report'] == 'FEC-2011598'][0],
        'TN.bfs_sha': [r['amended_note_sha256'][:16] for r in TN if r['amended_report'] == 'FEC-2011599' and r['amended_note_sha256'] == r['first_filed_note_sha256']][0],
        'TN.bvf_sha': [r['amended_note_sha256'][:16] for r in TN if r['amended_report'] == 'FEC-2011598' and r['amended_note_sha256'] == r['first_filed_note_sha256']][0],
        'TN.line': '; '.join(sorted({r[c] for r in TN if r['amended_report'] for c in ('first_filed_note_line', 'amended_note_line')})),
        'TN.none': sum(int(r['first_filed_text_notes']) for r in TN if r['first_filed_report'] in ('FEC-1920284', 'FEC-2025003')),
        'TN.names_line': sum(int(r['transaction_ids_of_the_reports_named_in_a_note']) for r in TN if r['amended_report']),
        'TN.names_employer': sum(int(r['named_employers_of_the_reports_named_in_a_note']) for r in TN if r['amended_report']),
        'TN.software': 'CAMPAIGN MANAGER 360' if {x for r in TN for x in (r['first_filed_software'], r['amended_software']) if x} == {'CAMPAIGN MANAGER 360'} else 'differ',
        'Q3.lines': len(Q), 'Q3.usd': money(sum(Decimal(r['amount']) for r in Q)), 'Q3.date': iso(Q[0]['date']) if len({r['date'] for r in Q}) == 1 else 'differ',
        'Q3.amendments': BR['the 2025 July to September report of Banks for Senate (FEC-1920284): amendments of it in the archive'],
        'RF.reports': len(RF), 'RF.sb_lines': sum(int(r['schedule_b_lines']) for r in RF), 'RF.to_givers': sum(int(r['lines_to_the_seven_givers']) for r in RF),
        'RF.bfs_end': iso(max(r['coverage_through_on_the_cover'] for r in RF if r['committee_id'] == 'C00577999')),
        'RF.bvf_end': iso(max(r['coverage_through_on_the_cover'] for r in RF if r['committee_id'] == 'C00734913')),
        'SEN.n': len(S), 'SEN.all': money(banks['anthropic_employee_all']), 'SEN.place': 1 + sum(v > Decimal(banks['anthropic_employee_all']) for v in allv),
        'SEN.same': sum(v == Decimal(banks['anthropic_employee_all']) for v in allv) - 1, 'SEN.latest': money(banks['anthropic_employee_replay_all']),
        'B.s3150_introduced': bills['S. 3150']['introduced'], 'B.s4456_introduced': bills['S. 4456']['introduced'],
        'B.sponsor': 'Banks' if all('Banks, Jim' in bills[b]['sponsor_as_printed'] for b in bills) else 'differ',
        'B.namings': len(N),
        'BR.archive_reports': BR['amended reports on Form 3 or Form 3X (F3A, F3XA) of them in the archive'],
        'BR.amended_compared': BR['amended reports compared'],
        'BR.kinds': BR['first-filed reports compared, by kind of report'],
        'BR.short_first': BR['Schedule A lines of fewer than 25 fields in the first-filed reports compared (not read)'],
        'BR.short_amended': BR['Schedule A lines of fewer than 25 fields in the amended reports compared (not read)'],
        'BR.short_fields': BR['the fields of those lines'],
        'BR.period_lines': sum(int(r['distinct_first_filed_lines']) for r in T['rule_a2_cells.tsv'] if r['group'] == 'near cell' and 'with a final period' in r['near_because']),
        'BR.period_cells': sum(1 for r in T['rule_a2_cells.tsv'] if r['group'] == 'near cell' and 'with a final period' in r['near_because']),
        'LW.other': sum(int(r['lines_first_filed_with_another_named_employer']) for r in LWr if r['software_named_by_the_newest_amendment'] == 'OTHER SOFTWARE' and r[LWc] != 'ALL'),
        'LW.other_words': '; '.join(f"{r[LWc]} {r['lines_first_filed_with_another_named_employer']}" for r in LWr if r['software_named_by_the_newest_amendment'] == 'OTHER SOFTWARE' and r[LWc] != 'ALL'),
        'LW.cm': sum(int(r['lines_first_filed_with_another_named_employer']) for r in LWr if r['software_named_by_the_newest_amendment'] == 'CAMPAIGN MANAGER 360' and r[LWc] != 'ALL'),
        'LW.banks': sum(int(r['of_them_at_the_two_banks_committees']) for r in LWr if r['software_named_by_the_newest_amendment'] != 'ALL' and r[LWc] != 'ALL'),
        'LW.anthropic': sum(int(r['lines_first_filed_with_anthropic']) for r in LWr if r['software_named_by_the_newest_amendment'] != 'ALL' and r[LWc] != 'ALL'),
        'JT.n': len(JT), 'JT.day': iso(JT[0]['date']) if len({r['date'] for r in JT}) == 1 else 'differ',
        'JT.lines': '; '.join(r['line_no'] for r in JT),
        'JT.first_lines': '; '.join(r['the_same_transaction_id_in_the_first_filed_report'].split()[-1] for r in JT),
        'JT.bfs': '; '.join(r['amount'] for r in JT if r['receiving_committee_id'] == 'C00577999'),
        'JT.pac': '; '.join(r['amount'] for r in JT if r['receiving_committee_id'] == 'C00832469'),
        'JT.nrsc': '; '.join(r['amount'] for r in JT if r['receiving_committee_id'] == 'C00027466'),
    }
    F = []
    for k, v in made.items():
        if k not in R:
            F.append(f'recount {k}: not in record.tsv')
        elif str(v) != R[k]:
            F.append(f'recount {k}: record.tsv {R[k]} but record/ makes {v}')
    return F, len(made)


def date_text(d):
    y, m, dd = d[:4], int(d[4:6]), int(d[6:])
    return f'{MONTHS[m]} {dd}, {y}'


def rows_check(S, T):
    L = [r for r in T['lines_first_filed_and_amended.tsv'] if r['schedule_line'] == 'SA11AI']
    F = []
    for g, cid in (('999', 'C00577999'), ('913', 'C00734913')):
        lines = [r for r in L if r['committee_id'] == cid]
        i = 1
        while f'row.{g}.{i}.gift' in S:
            i += 1
        if i - 1 != len(lines):
            F.append(f'rows {g}: {i - 1} drawn, {len(lines)} lines')
        for n, r in enumerate(lines, 1):
            el = {'P2030': '2030 primary', 'G2030': '2030 general'}.get(r['election'], '')
            want = ' · '.join(x for x in (date_text(r['date']), '$' + f'{Decimal(r["amount"]):,.0f}', el, r['occupation_first_filed']) if x)
            k = f'row.{g}.{n}'
            if S.get(k + '.gift') != want:
                F.append(f'rows {k}.gift: drawn {S.get(k + ".gift")!r}, line prints {want!r}')
            if S.get(k + '.first') != r['employer_first_filed'] or S.get(k + '.amended') != r['employer_amended']:
                F.append(f'rows {k}: employers differ from the line')
            if r['occupation_first_filed'] != r['occupation_amended']:
                F.append(f'rows {k}: occupation changed')
    return F, len(L)


def tokens(s):
    out = set()
    for t in re.findall(r'[0-9][0-9,]*(?:\.[0-9]+)?', s):
        t = t.replace(',', '')
        for p in t.split('.'):
            if p:
                out.add(str(int(p)))
    return out


def strings_check(E_rows, R):
    F = []
    n = 0
    for e in E_rows:
        if e['drawn'] != 'yes':
            continue
        n += 1
        ids = [x.strip() for x in e['rests_on'].split(';') if x.strip()]
        have = set()
        for i in ids:
            if i.startswith('record/'):
                have |= {'*'}
            elif i not in R:
                F.append(f'strings {e["element_id"]}: rests on {i}, not in record.tsv')
            else:
                have |= tokens(R[i])
        if '*' in have:
            continue
        for t in tokens(e['text']):
            if t not in have:
                F.append(f'strings {e["element_id"]}: number {t} is no value of {ids}')
    return F, n


def quoted(s):
    s = re.sub(r'`[^`]*`', '', s)  # a cell as printed, in backticks, is not a quotation
    return [m.group(1) or m.group(2) for m in re.finditer(r'"([^"]+)"|(?<![A-Za-z])\'([^\']+)\'(?![A-Za-z])', s)]


def quotes_check(texts, Qs):
    F = []
    n = 0
    for name, s in texts:
        for q in quoted(s):
            if len(q.split()) < 3:
                continue
            n += 1
            if not any(q in x for x in Qs):
                F.append(f'quotes {name}: "{q[:60]}" stands in no row of quotes.tsv')
    return F, n


def words_check(texts):
    F = []
    for name, s in texts:
        low = s.lower()
        for w in REFUSED:
            if re.search(r'(?<![a-z])' + re.escape(w) + r'(?![a-z])', low):
                F.append(f'words {name}: "{w}"')
    return F, len(texts)


def figure_check(S, html, png):
    F = []
    from html.parser import HTMLParser

    class P(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack, self.got = [], {}

        def handle_starttag(self, tag, attrs):
            el = dict(attrs).get('data-el')
            self.stack.append(el)
            if el:
                self.got[el] = ''

        def handle_endtag(self, tag):
            if self.stack:
                self.stack.pop()

        def handle_data(self, d):
            for el in self.stack:
                if el:
                    self.got[el] += d
    pp = P()
    pp.feed(html[html.find('<body'):])
    got = pp.got
    for k, v in S.items():
        if got.get(k) != v:
            F.append(f'figure {k}: figure.html does not print its drawn text')
    for k in got:
        if k not in S:
            F.append(f'figure {k}: in figure.html, not a drawn row')
    if png[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', png[16:24]) != (3000, 3000):
        F.append('figure figure.png is not 3000 by 3000 pixels')
    return F, len(S) + 1


def load_rules():
    spec = importlib.util.spec_from_file_location('count_filings', E / 'build' / 'count_filings.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def rules_check(LIM, M):
    """The code's statement of the rules (its docstring) and its word list stand in LIMITS.md; LIMITS.md's table is how the code decides."""
    F = []
    doc = M.__doc__
    block = doc[doc.index('THE TWO RULES'):doc.index('Writes:')]
    sents = [norm(x) for x in re.split(r'\n  (?=A1|A2|"INFORMATION)', block)[1:]]
    lim = norm(LIM)
    if len(sents) != 3:
        F.append(f'rules: the code states {len(sents)} rules, not 3')
    for x in sents:
        if x not in lim:
            F.append(f'rules: LIMITS.md does not state the code\'s rule "{x[:70]}"')
    read = 'outer spaces off, quotation marks at either end off and outer spaces off again, in that order; upper case'
    if read not in norm(block) or read not in lim:
        F.append('rules: how the rules read a cell differs between the code and LIMITS.md')
    m = re.search(r'is none of ([A-Z/ ,-]+)\.', lim)
    words = {w.strip() for w in m.group(1).split(',')} if m else set()
    if words != set(M.NOT_NAMED):
        F.append(f'rules: the words of rule A2 in LIMITS.md {sorted(words)} are not the code\'s {sorted(M.NOT_NAMED)}')
    p11 = norm(LIM[LIM.index('\n11. '):LIM.index('\n12. ')]) if '\n11. ' in LIM and '\n12. ' in LIM else ''
    fixed = 'is exactly ' + ', '.join(M.FIXED_NEAR[:-1]) + ' or ' + M.FIXED_NEAR[-1]
    if fixed not in p11:
        F.append('rules: LIMITS.md point 11 does not name the code\'s fixed list of near cells')
    n = 0
    for ln in LIM.split('\n'):
        t = re.match(r'\s*\| `([^`]*)` \| (yes|no) \| (yes|no) \|', ln)
        if t:
            n += 1
            cell, a1, a2 = t.group(1), t.group(2) == 'yes', t.group(3) == 'yes'
            if M.anthropic(cell) != a1 or M.named(cell) != a2:
                F.append(f'rules: LIMITS.md says `{cell}` is A1 {a1}, A2 {a2}; the code decides A1 {M.anthropic(cell)}, A2 {M.named(cell)}')
    if n < 10:
        F.append(f'rules: LIMITS.md\'s table of cells has {n} rows')
    return F, n + len(sents) + 2


def rule_tables_check(R, T, M, notes):
    F = []
    A1 = T['rule_a1_cells.tsv']
    A2 = T['rule_a2_cells.tsv']
    for r in A1:
        want = ('IN' if M.anthropic(r['cell_as_printed']) else 'OUT') if r['column'] == 'employer' else 'OUT (the rule reads the employer cell only)'
        if r['decision'] != want or r['cell_as_the_rule_reads_it'] != M.read_as_the_rules_read(r['cell_as_printed']):
            F.append(f'rule tables A1 {r["column"]} {r["cell_as_printed"]!r}: table {r["decision"]}, code {want}')
        if not M.within_two_letters(r['cell_as_printed']):
            F.append(f'rule tables A1 {r["cell_as_printed"]!r}: not near the word')
    s = sum(int(r['distinct_first_filed_lines']) for r in A1 if r['decision'] == 'IN')
    if str(s) != R.get('BR.distinct'):
        F.append(f'rule tables A1: the IN lines add up to {s}, the record\'s count is {R.get("BR.distinct")}')
    for r in A2:
        want = 'IN' if M.named(r['cell_as_printed']) else 'OUT'
        if r['decision'] != want or r['cell_as_the_rule_reads_it'] != M.without_final_period(r['cell_as_printed']):
            F.append(f'rule tables A2 {r["cell_as_printed"]!r}: table {r["decision"]}, code {want}')
        if r['group'] == 'counted as named, examples' and (M.without_final_period(r['cell_as_printed']) not in M.EXAMPLES or r['decision'] != 'IN'):
            F.append(f'rule tables A2 {r["cell_as_printed"]!r}: in the examples group, not an example the code names')
    groups = {r['group'] for r in A2}
    if groups != {'most frequent counted as named', 'most frequent counted as not named', 'near cell', 'counted as named, examples'}:
        F.append(f'rule tables A2: groups {sorted(groups)}')
    note = norm(notes.get('rule_a2_cells.tsv', ''))
    if 'is exactly ' + ', '.join(M.FIXED_NEAR[:-1]) + ' or ' + M.FIXED_NEAR[-1] not in note:
        F.append('rule tables A2: the note does not name the code\'s fixed list of near cells')
    return F, len(A1) + len(A2) + 2


def shares_check(R, T):
    F = []
    J = T['jfc_shares.tsv']
    by = {}
    for r in J:
        by.setdefault((r['gift_line'], r['gift_amount']), []).append(Decimal(r['amount']))
    for (g, amt), xs in by.items():
        if sum(xs) != Decimal(amt):
            F.append(f'shares {g}: gift {amt}, memo receipts {sum(xs)}')
    tot = {cid: sum(Decimal(r['amount']) for r in J if r['receiving_committee_id'] == cid) for cid in ('C00577999', 'C00832469', 'C00027466')}
    for k, cid in (('JFC.bfs', 'C00577999'), ('JFC.pac', 'C00832469'), ('JFC.nrsc', 'C00027466')):
        if money(tot[cid]) != R.get(k):
            F.append(f'shares {k}: record {R.get(k)}, table {money(tot[cid])}')
    if sum(tot.values()) != sum(Decimal(a) for _, a in by):
        F.append('shares: the shares do not add up to the gifts')
    return F, len(by) + 3


def searches_check(T):
    F = []
    S = T['searches.tsv']
    for r in S:
        if r['id'].startswith('NEG.') and (r['found'] != '0' or int(r['control_found']) < 1):
            F.append(f'searches {r["id"]}: found {r["found"]}, control found {r["control_found"]}')
        if r['id'].startswith('POS.') and int(r['found']) < 1:
            F.append(f'searches {r["id"]}: found {r["found"]}')
    if not any(r['id'].startswith('NEG.why') for r in S) or not any(r['id'].startswith('NEG.refund') for r in S):
        F.append('searches: a drawn negative has no search')
    return F, len(S)


def employer_only_check(T):
    F = []
    L = T['lines_first_filed_and_amended.tsv']
    for r in L:
        a, b = r['first_filed_line_as_printed_fields_split_by_bar'].split('|'), r['amended_line_as_printed_fields_split_by_bar'].split('|')
        d = [k for k in range(max(len(a), len(b))) if (a[k] if k < len(a) else None) != (b[k] if k < len(b) else None)]
        if d != [23]:
            F.append(f'only the employer {r["transaction_id"]}: fields that differ {[k + 1 for k in d]}')
    return F, len(L)


NUMBERS = []  # (file, phrase, number, source): source is R:<record id> or a key of tie_values


def _t(fn, phrase, *srcs):
    """One phrase of a file, its numbers marked {so}; one source for each marked number, in order."""
    nums = re.findall(r'\{([^}]*)\}', phrase)
    assert len(nums) == len(srcs), phrase
    plain = phrase.replace('{', '').replace('}', '')
    for n, s in zip(nums, srcs):
        NUMBERS.append((fn, plain, n, s))


L_, P_ = 'LIMITS.md', 'REPRODUCE.md'
# LIMITS.md, point 1
_t(L_, "Banks's two committees (the {16} Anthropic lines, and {3} lines of one other giver) and two other committees ({6} lines of other employers changed in at least one amendment, {3} of them still so in the newest)", 'R:SW.cm_anth_ir_banks', 'R:SW.cm_named_ir_banks', 'R:SW.cm_named_ir_others_any', 'R:SW.cm_named_ir_others_newest')
_t(L_, "There are {3,867} such lines", 'R:LW.other')
_t(L_, "NOT EMPLOYED {2,457}; SELF EMPLOYED {549}; N/A {364}; SELF-EMPLOYED {315}; RETIRED {120}; SELF {48}; NONE {11}; an empty cell {2}; HOMEMAKER {1}), {270} at committees", 'R:LW.other_words', 'R:LW.other_words', 'R:LW.other_words', 'R:LW.other_words', 'R:LW.other_words', 'R:LW.other_words', 'R:LW.other_words', 'R:LW.other_words', 'R:LW.other_words', 'R:LW.cm')
_t(L_, "none among the {271} lines first filed with Anthropic", 'R:BR.distinct')
_t(L_, "of {171,036} distinct lines first filed there", 'R:SW.other_sw_named')
_t(L_, "{169,566} were found again in an amendment", 'R:SW.other_sw_named_found')
_t(L_, "Of the {46} committees whose newest amendment names Campaign Manager 360, {16} hold a line", 'R:SW.cm_committees', 'R:SW.cm_anth')
_t(L_, "the {14} other than Banks's two changed none of theirs (each of their {49} such lines", 'R:SW.cm_anth_others', 'R:SW.cm_anth_lines_others')
_t(L_, "{3} committees' amended reports name more than one software, so the committees counted by software add up to more than {195}", 'R:SW.mixed', 'R:BR.committees')
# point 2
_t(L_, "The {16} lines are the records of {7} givers", 'R:BK.lines', 'R:BK.givers')
_t(L_, "schedule_a_lines_of_the_seven_givers: {13} and {3}), and all {16} changed", 'refund givers lines:FEC-1994865', 'refund givers lines:FEC-1994622', 'R:BK.to_ir')
_t(L_, "On the {6} other lines changed to INFORMATION REQUESTED", 'R:BK.other_to_ir')
_t(L_, "(a first name on {3}, a surname and middle initial on {3}); on the {16} only the employer", 'other to IR first name differs', 'other to IR surname and middle initial differ', 'R:BK.to_ir')
_t(L_, "holds {13} lines more than its first-filed report and changes {125} other matched lines", 'R:BK.bfs_more', 'bfs other changed')
_t(L_, "holds {1} line more and changes {4} other matched lines", 'bvf more', 'bvf other changed')
_t(L_, "of its {123} lines first filed", 'R:TB.named')
# point 3
_t(L_, "Beside the {16}, the two first-filed reports print INFORMATION REQUESTED as the employer on {35} other lines ({27} at Banks for Senate, {8} at Banks Victory Fund); the amendments give {4} of them a named employer ({2} and {2})", 'R:BK.lines', 'IR first', 'R:IR.bfs_first', 'R:IR.bvf_first', 'IR named', 'R:IR.bfs_named', 'R:IR.bvf_named')
_t(L_, "On the {16} lines the first-filed reports printed one", 'R:BK.lines')
# point 4
_t(L_, "line {3} of the filing", 'R:TN.line')
_t(L_, "note has {204} words, Banks Victory Fund's {205})", 'R:TN.bfs_words', 'R:TN.bvf_words')
_t(L_, "in {3} of Banks for Senate's {9} reports", 'R:NOTE.bfs_best', 'R:NOTE.bfs_reports')
_t(L_, "in {8} of Banks Victory Fund's {12}", 'R:NOTE.bvf_best', 'R:NOTE.bvf_reports')
_t(L_, "no transaction id of the {16} lines", 'R:BK.lines')
_t(L_, "On these {16} lines the first-filed reports gave an employer", 'R:BK.lines')
# point 5
_t(L_, "every cell of the {16} lines but the employer", 'R:BK.lines')
_t(L_, "on each of the {10} other changed lines", 'R:NEG.why_cells_control')
_t(L_, "each of the {89} days", 'R:NEG.f99_days')
# point 6
_t(L_, "The shares of the {3} joint gifts", 'R:JFC.gifts')
_t(L_, "(lines {63} to {67}): to Banks for Senate ${22,345.82} and ${10,514.34}; to the PAC ${14,734.41}; to the NRSC ${3,000.00} and ${4,772.52}", 'R:JT.lines', 'R:JT.lines', 'transfer amount:63', 'transfer amount:64', 'transfer amount:65', 'transfer amount:66', 'transfer amount:67')
_t(L_, "lines {61} to {65})", 'R:JT.first_lines', 'R:JT.first_lines')
_t(L_, "Of the ${25,000.00} of the {3} gifts, Banks for Senate's report itemises ${14,000.00} (the {4} memo lines", 'R:JFC.total', 'R:JFC.gifts', 'R:JFC.bfs', 'R:BK.memo')
_t(L_, "itemises ${8,000.00} on {3} memo receipts (lines {34}, {37} and {38})", 'R:JFC.pac', 'share rows:FEC-2000379', 'share line:FEC-2000379:34', 'share line:FEC-2000379:37', 'share line:FEC-2000379:38')
_t(L_, "itemises ${3,000.00} on {1} memo receipt (line {64833})", 'R:JFC.nrsc', 'share rows:FEC-2000421', 'share line:FEC-2000421:64833')
_t(L_, "{14,000} + {8,000} + {3,000} = {25,000}", 'R:JFC.bfs', 'R:JFC.pac', 'R:JFC.nrsc', 'R:JFC.total')
_t(L_, "none of the PAC's {16} filings", 'search items:NEG.shares.pac_amendments')
# point 7
_t(L_, "on {2} lines of Sept. 4, 2025, ${3,500.00} each", 'R:Q3.lines', 'q3 amounts')
_t(L_, "a line of ${1,500.00} dated Aug. 19, 2026", 'refund outside:FEC-2025003')
_t(L_, "(line {468};", 'refund outside:FEC-2025003')
# point 10
_t(L_, "NATIONAL PHILANTHROPIC TRUST ({6} lines", 'a1:employer:National Philanthropic Trust')
_t(L_, "LANTHROPIC ({1} line at", 'a1:employer:Lanthropic')
_t(L_, "ANTRHOPIC ({1} line at FIRST IN TEXAS PAC, FEC-2013102, and {1} printed in quotation marks", 'a1:employer:ANTRHOPIC', 'a1:employer:"ANTRHOPIC"')
_t(L_, "these {9} lines count", 'a1 out employer lines')
_t(L_, "{6} at MAST FOR CONGRESS", 'a1:occupation:"ANTHROPIC"')
_t(L_, "{1} at Mad 4 PA PAC (Anthropic) and {1} at GETTING", 'a1:occupation:Anthropic', 'a1:occupation:Antropic')
_t(L_, "the table lists too {10} lines whose occupation holds the word Philanthropic", 'a1 occupation philanthropic lines')
# point 11
_t(L_, "the {60} most frequent cells counted as named and the {60} most frequent counted as not named", 'a2 rows:most frequent counted as named', 'a2 rows:most frequent counted as not named')
_t(L_, "No Employer ({83} lines in {3} cells), Best Efforts Made ({84} lines in {2} cells), N.A. ({10} lines in {2} cells", 'a2 example lines:NO EMPLOYER', 'a2 example cells:NO EMPLOYER', 'a2 example lines:BEST EFFORTS MADE', 'a2 example cells:BEST EFFORTS MADE', 'a2 example lines:N.A', 'a2 example cells:N.A')
_t(L_, "none-- ({14} lines in {2} cells)", 'a2 example lines:NONE--', 'a2 example cells:NONE--')
_t(L_, "alone takes {26} lines in {5} cells", 'R:BR.period_lines', 'R:BR.period_cells')
_t(L_, "the empty cell ({574,145} distinct first-filed lines), Not Employed ({306,750}), \"RETIRED\" in quotation marks ({206,934}), Retired ({66,119}), RETIRED ({36,672}), N/A ({22,088})", 'a2 empty', 'a2:most frequent counted as not named:Not Employed', 'a2:most frequent counted as not named:"RETIRED"', 'a2:most frequent counted as not named:Retired', 'a2:most frequent counted as not named:RETIRED', 'a2:most frequent counted as not named:N/A')
_t(L_, "\"DISABLED\" in quotation marks ({659} lines), Not-Employed ({352})", 'a2:near cell:"DISABLED"', 'a2:near cell:Not-Employed')
_t(L_, "of the {318} lines of point 15: SELF. PSSI ({22} lines), MYSELF ({3}), RETIRED ELEC. ENGINEER ({1})", 'R:BK.named_lines', 'a2 two reports:near cell:SELF.   PSSI', 'a2 two reports:near cell:MYSELF', 'a2 two reports:near cell:RETIRED ELEC. ENGINEER')
_t(L_, "the same {9} lines changed to INFORMATION REQUESTED", 'named to IR in any amendment')
# points 12 to 15
_t(L_, "in pairs of ${3,500} for one giver", 'card amounts:BANKS FOR SENATE')
_t(L_, "The {12} lines are of {7} givers", 'R:BK.gifts', 'R:BK.givers')
_t(L_, "The {4} memo lines (${14,000.00}", 'R:BK.memo', 'R:BK.memo_usd')
_t(L_, "not in the {12} or the ${56,500.00}", 'R:BK.gifts', 'R:BK.gifts_usd')
_t(L_, "unchanged on all {16} lines", 'R:BK.occ_same')
_t(L_, "MEMBER OF TECHNICAL STAFF ({5}, of them {2} memo lines), MTS ({3}, of them {2} memo lines), TECHNICAL STAFF ({3}), MACHINE LEARNING RESEARCHER ({2}), RESEARCHER ({2}), RESEARCH ENGINEER ({1})", 'occ:MEMBER OF TECHNICAL STAFF', 'occ memo:MEMBER OF TECHNICAL STAFF', 'occ:MTS', 'occ memo:MTS', 'occ:TECHNICAL STAFF', 'occ:MACHINE LEARNING RESEARCHER', 'occ:RESEARCHER', 'occ:RESEARCH ENGINEER')
_t(L_, "{6} other lines changed to INFORMATION REQUESTED ({3} small gifts of one giver first filed as RETIRED; {3} lines of one giver first filed with LEWIS AND WILKINS LLP) and {4} lines changed from", 'R:BK.other_to_ir', 'R:BK.other_retired', 'R:BK.other_firm', 'R:BK.other_from_ir')
_t(L_, "Of the {318} lines of the two reports first filed with another named employer (rule A2; {304} and {14}) and found again in the amendment, {3} changed to those words", 'R:BK.named_lines', 'named first:BANKS FOR SENATE', 'named first:BANKS VICTORY FUND', 'R:BK.named_to_ir')
_t(L_, "of the {16} first filed with Anthropic, {16} (", 'R:BK.anth_lines', 'R:BK.anth_to_ir')
# point 16
_t(L_, "Of its {335} committee ids, {195} have an amended report compared", 'R:BR.ids', 'R:BR.committees')
_t(L_, "{932} amended reports in the archive, of which {632} were compared, amending {508} first-filed reports", 'R:BR.archive_reports', 'R:BR.amended_compared', 'R:BR.reports')
_t(L_, "quarterly or year-end {383}, pre-election {68}, monthly {37}, mid-year {14}, post-election {6})", 'R:BR.kinds', 'R:BR.kinds', 'R:BR.kinds', 'R:BR.kinds', 'R:BR.kinds')
_t(L_, "{6} such lines in the first-filed reports compared and {6} in their amendments, each of {23} fields", 'R:BR.short_first', 'R:BR.short_amended', 'R:BR.short_fields')
_t(L_, "by rule A1: {271} lines were first filed with Anthropic as the employer, at {57} of the {195} committees; {253} still name Anthropic and {16} read INFORMATION REQUESTED ({13} at Banks for Senate, {3} at Banks Victory Fund). The other {2}", 'R:BR.distinct', 'R:BR.anth_committees', 'R:BR.committees', 'R:BR.kept', 'R:BR.ir', 'anth IR:BANKS FOR SENATE', 'anth IR:BANKS VICTORY FUND', 'R:BR.other_two')
_t(L_, "draw: {1} prints the occupation", 'R:BR.other')
_t(L_, "and {1} is not in the newest amendment ({271} = {253} + {16} + {1} + {1})", 'R:BR.not_in', 'R:BR.distinct', 'R:BR.kept', 'R:BR.ir', 'R:BR.other', 'R:BR.not_in')
_t(L_, "{298} were found again and {281} still name Anthropic; {77} of the {508} first-filed reports", 'R:BR.cmp_anth', 'R:BR.cmp_kept', 'R:BR.several', 'R:BR.reports')
_t(L_, "{300} amended reports whose first-filed report is not in the archive", 'R:BR.not_on_file')
_t(L_, "By rule A2, {186,149} distinct lines", 'sw:ALL:lines_named')
_t(L_, "of {207,244} comparisons of such lines, {16} read INFORMATION REQUESTED in an amendment: {3} at Banks's two committees, {13} at two other committees", 'R:BR.cmp_named', 'R:BR.cmp_named_ir', 'R:BR.cmp_named_ir_banks', 'R:BR.cmp_named_ir_others')
# point 17
_t(L_, "all {8} reports of the two committees", 'R:RF.reports')
_t(L_, "({847} lines)", 'R:NEG.sb')
_t(L_, "below $0 ({337}, {337}, {485}, {1} and {1}, and none in the other three reports: {1,161})", 'refund below zero', 'refund below zero', 'refund below zero', 'refund below zero', 'refund below zero', 'R:NEG.sa_neg')
_t(L_, "{4} refunds of contributions to other givers", 'refund lines:FEC-1994865')
_t(L_, "and {5} expense lines", 'refund lines:FEC-2025003')
_t(L_, "the givers' own {33} Schedule A lines", 'search control:NEG.refund.sa')
_t(L_, "The PAC's {8} reports from April 2026 on", 'search items:NEG.shares.pac_refund')
# point 18
_t(L_, "Jim Banks ${67,000.00}, place {22} of {100} senators", 'R:SEN.all', 'R:SEN.place', 'R:SEN.n')
_t(L_, "campaign committee, {12} lines, ${42,000.00}; joint fundraising committee, {3} lines, ${25,000.00}", 'R:KIND.cc_lines', 'R:KIND.cc_usd', 'R:KIND.jfc_lines', 'R:KIND.jfc_usd')
_t(L_, "Of the joint committee's ${25,000.00}", 'R:JFC.total')
_t(L_, "he stands at ${10,500.00}", 'R:SEN.latest')
_t(L_, "The {12} contribution lines on the card are the ${56,500.00} by which ${67,000.00} stands above ${10,500.00}", 'R:BK.gifts', 'R:BK.gifts_usd', 'R:SEN.all', 'R:SEN.latest')
# REPRODUCE.md
_t(P_, "holds the {100} senators", 'senators')
_t(P_, "the {100} senators of the study", 'senators')
_t(P_, "the {16} lines first filed with Anthropic", 'R:BK.lines')
_t(P_, "the {3} joint gifts", 'R:JFC.gifts')
# CHECKS.md (its prose)
_t('CHECKS.md', "the {16} lines, the {12} gifts and their sums by committee", 'R:BK.lines', 'R:BK.gifts')
_t('CHECKS.md', "that on each of the {16} lines every cell but the employer", 'R:BK.lines')
_t('CHECKS.md', "each of the card's {12} rows", 'R:BK.gifts')


def tie_values(T):
    """Values the tables of record/ make directly, for the NUMBERS test."""
    A1, A2 = T['rule_a1_cells.tsv'], T['rule_a2_cells.tsv']
    a1 = lambda col, cell: sum(int(r['distinct_first_filed_lines']) for r in A1 if r['column'] == col and r['cell_as_the_rule_reads_it'] == cell)  # noqa: E731
    a2 = lambda grp, cell: sum(int(r['distinct_first_filed_lines']) for r in A2 if r['group'] == grp and r['cell_as_printed'] == cell)  # noqa: E731
    a2r = lambda grp, read: [r for r in A2 if r['group'] == grp and r['cell_as_the_rule_reads_it'] == read]  # noqa: E731
    v = {}
    for r in A1:
        v[f'a1:{r["column"]}:{r["cell_as_printed"]}'] = r['distinct_first_filed_lines']
        v[f'a1 committees:{r["column"]}:{r["cell_as_printed"]}'] = r['committees']
    for r in A2:
        v[f'a2:{r["group"]}:{r["cell_as_printed"]}'] = r['distinct_first_filed_lines']
        v[f'a2 two reports:{r["group"]}:{r["cell_as_printed"]}'] = r['lines_in_the_two_reports_of_the_card']
    v['a1 out employer lines'] = sum(int(r['distinct_first_filed_lines']) for r in A1 if r['column'] == 'employer' and r['decision'] == 'OUT')
    v['a1 occupation philanthropic lines'] = sum(int(r['distinct_first_filed_lines']) for r in A1 if r['column'] == 'occupation' and 'PHILANTHROPIC' in r['cell_as_the_rule_reads_it'])
    v['a1 occupation anthropic lines'] = a1('occupation', 'ANTHROPIC')
    v['a1 out lines changed'] = sum(int(r['lines_whose_employer_or_occupation_cell_as_printed_differs_in_an_amendment']) for r in A1 if r['decision'] != 'IN')
    v['a1 out lines not found again'] = sum(int(r['distinct_first_filed_lines']) - int(r['lines_found_again_in_an_amendment']) for r in A1 if r['decision'] != 'IN')
    for ex in ('NO EMPLOYER', 'BEST EFFORTS MADE', 'N.A', 'NONE--'):
        rr = a2r('counted as named, examples', ex)
        v[f'a2 example lines:{ex}'] = sum(int(r['distinct_first_filed_lines']) for r in rr)
        v[f'a2 example cells:{ex}'] = len(rr)
    v['a2 empty'] = a2('most frequent counted as not named', '')
    for r in T['jfc_transfers.tsv']:
        v[f'transfer line:{r["line_no"]}'] = r['line_no']
        v[f'transfer amount:{r["line_no"]}'] = r['amount']
    for r in T['jfc_shares.tsv']:
        v[f'share line:{r["report"]}:{r["line_no"]}'] = r['line_no']
    for g in ('most frequent counted as named', 'most frequent counted as not named', 'near cell', 'counted as named, examples'):
        v[f'a2 rows:{g}'] = sum(1 for r in A2 if r['group'] == g)
    RF = T['refunds_schedule_b.tsv']
    for r in RF:
        v[f'refund lines:{r["report"]}'] = r['refund_lines']
        v[f'refund givers lines:{r["report"]}'] = r['schedule_a_lines_of_the_seven_givers']
        v[f'refund outside:{r["report"]}'] = r['those_lines_outside_the_two_reports_and_their_amendments']
    v['refund below zero'] = '; '.join(r['schedule_a_lines_below_zero'] for r in RF if r['schedule_a_lines_below_zero'] != '0')
    for r in T['searches.tsv']:
        v[f'search items:{r["id"]}'] = r['items_searched']
        v[f'search control:{r["id"]}'] = r['control_found']
    for r in T['software_split.tsv']:
        for k, x in r.items():
            v[f'sw:{r["software_named_by_the_newest_amendment"]}:{k}'] = x
    ALL = [r for r in T['software_split.tsv'] if r['software_named_by_the_newest_amendment'] == 'ALL'][0]
    v['named to IR in any amendment'] = int(ALL['lines_named_to_IR_in_any_amendment_banks']) + int(ALL['lines_named_to_IR_in_any_amendment_others'])
    LT = {r['committee']: r for r in T['lines_in_the_two_reports.tsv']}
    for c, r in LT.items():
        v[f'named first:{c}'] = r['first_filed_with_another_named_employer']
        v[f'anth IR:{c}'] = r['of_these_anthropic_now_INFORMATION_REQUESTED']
    b, f = LT['BANKS FOR SENATE'], LT['BANKS VICTORY FUND']
    v['bfs other changed'] = int(b['lines_in_both_with_any_field_changed']) - int(b['of_these_anthropic_now_INFORMATION_REQUESTED'])
    v['bvf more'] = int(f['schedule_a_lines_amended']) - int(f['schedule_a_lines_first_filed'])
    v['bvf other changed'] = int(f['lines_in_both_with_any_field_changed']) - int(f['of_these_anthropic_now_INFORMATION_REQUESTED'])
    v['IR first'] = int(b['first_filed_with_INFORMATION_REQUESTED']) + int(f['first_filed_with_INFORMATION_REQUESTED'])
    v['IR named'] = int(b['of_these_a_named_employer_in_the_amendment']) + int(f['of_these_a_named_employer_in_the_amendment'])
    O = [r for r in T['other_lines_changed.tsv'] if r['change'].startswith('to I')]
    sp = lambda r: (r['first_filed_line_as_printed_fields_split_by_bar'].split('|'), r['amended_line_as_printed_fields_split_by_bar'].split('|'))  # noqa: E731
    v['other to IR first name differs'] = sum(1 for r in O if (lambda a, c: a[8] != c[8] and a[7] == c[7])(*sp(r)))
    v['other to IR surname and middle initial differ'] = sum(1 for r in O if (lambda a, c: a[7] != c[7] and a[9] != c[9] and a[8] == c[8])(*sp(r)))
    for r in T['jfc_shares.tsv']:
        v[f'share rows:{r["report"]}'] = v.get(f'share rows:{r["report"]}', 0) + 1
    v['q3 amounts'] = '; '.join(sorted({r['amount'] for r in T['report_2025_q3_lines.tsv']}))
    LF = T['lines_first_filed_and_amended.tsv']
    for c in {r['committee'] for r in LF}:
        v[f'card amounts:{c}'] = '; '.join(sorted({r['amount'] for r in LF if r['committee'] == c and r['memo_code'] != 'X'}))
    for o in {r['occupation_first_filed'] for r in LF}:
        v[f'occ:{o}'] = sum(1 for r in LF if r['occupation_first_filed'] == o)
        v[f'occ memo:{o}'] = sum(1 for r in LF if r['occupation_first_filed'] == o and r['memo_code'] == 'X')
    v['senators'] = len(T['senators_main_count.tsv'])
    v['lobbying reports'] = len(T['lobbying_namings.tsv'])
    return v


def numbers_check(R, T, DOCS):
    """12 NUMBERS: each listed number stands in its phrase in its file and is a value of its record row or table."""
    F = []
    V = tie_values(T)
    for fn, phrase, num, src in NUMBERS:
        doc = norm(DOCS.get(fn, ''))
        if norm(phrase) not in doc:
            F.append(f'numbers {fn}: the phrase "{phrase[:60]}" is not in it')
            continue
        if num not in phrase:
            F.append(f'numbers {fn}: {num} is not in its phrase')
            continue
        if src.startswith('R:'):
            have = tokens(R.get(src[2:], ''))
        else:
            have = tokens(str(V.get(src, '')))
        if not tokens(num) or not tokens(num) <= have:
            F.append(f'numbers {fn}: {num} in "{phrase[:50]}" is not a value of {src}')
    return F, len(NUMBERS)


def nobreak_source():
    src = (E / 'build' / 'build.py').read_text(encoding='utf-8')
    m = re.search(r"NOBREAK = re\.compile\((r'.*?')\)\n", src, re.S)
    return ''.join(re.findall(r"r'((?:[^'\\]|\\.)*)'", m.group(1))) if m else ''


def pattern_check(DOCS):
    """13 PATTERN: REPRODUCE.md holds the pattern NOBREAK of build/build.py whole, on a line of its own."""
    pat = nobreak_source()
    lines = [ln.strip() for ln in DOCS.get('REPRODUCE.md', '').split('\n')]
    return ([] if pat and pat in lines else ['pattern: REPRODUCE.md does not print the pattern NOBREAK of build/build.py whole']), 1


def docs_from_files():
    return {n: (E / n).read_text(encoding='utf-8') if (E / n).exists() else '' for n in ('REPRODUCE.md', 'CHECKS.md')}


def notes_from_files():
    out = {}
    for n in ('rule_a1_cells.tsv', 'rule_a2_cells.tsv'):
        out[n] = ' '.join(ln[2:] for ln in (E / 'record' / n).read_text(encoding='utf-8').split('\n') if ln.startswith('# '))
    return out


def run(R, T, E_rows, LIM, CL, Qs, html, png, M=None, DOCS=None, NOTES=None):
    S = {e['element_id']: e['text'] for e in E_rows if e['drawn'] == 'yes'}
    claims_text = '\n'.join(c['sentence'] for c in CL)
    texts = [('elements.tsv', '\n'.join(S.values())), ('LIMITS.md', LIM), ('claims.tsv', claims_text)]
    out = {}
    out['recount'] = recount(R, T)
    out['rows'] = rows_check(S, T)
    out['strings'] = strings_check(E_rows, R)
    out['quotes'] = quotes_check(texts, Qs)
    out['words'] = words_check(texts)
    out['figure'] = figure_check(S, html, png)
    M = M or load_rules()
    out['rules'] = rules_check(LIM, M)
    out['rule tables'] = rule_tables_check(R, T, M, NOTES if NOTES is not None else notes_from_files())
    out['shares'] = shares_check(R, T)
    out['searches'] = searches_check(T)
    out['only the employer'] = employer_only_check(T)
    D = dict(DOCS if DOCS is not None else docs_from_files())
    D['LIMITS.md'] = LIM
    out['numbers'] = numbers_check(R, T, D)
    out['pattern'] = pattern_check(D)
    return out


def main():
    R = {r['id']: r['value'] for r in tsv(E / 'record.tsv')}
    T = {p.name: tsv(p) for p in sorted((E / 'record').glob('*.tsv'))}
    T['senators_main_count.tsv'] = T.get('senators_main_count.tsv', [])
    E_rows = tsv(E / 'elements.tsv')
    LIM = (E / 'LIMITS.md').read_text(encoding='utf-8')
    CL = tsv(E / 'claims.tsv')
    Qs = [q['quotation'] for q in tsv(E / 'quotes.tsv')]
    html = (E / 'figure.html').read_text(encoding='utf-8')
    png = (E / 'figure.png').read_bytes()
    out = run(R, T, E_rows, LIM, CL, Qs, html, png)
    bad = 0
    for k, (F, n) in out.items():
        for f in F:
            print('FAULT', f)
        bad += len(F)
        print(f'{k}: {n} items, {len(F)} faults')
    # planted faults: each must be refused by its own test
    import copy
    plants = []
    R2 = dict(R); R2['BR.distinct'] = str(int(R['BR.distinct']) + 1); plants.append(('recount', (R2, T, E_rows, LIM, CL, Qs, html, png)))
    T2 = copy.deepcopy(T); T2['lines_first_filed_and_amended.tsv'][0]['amount'] = '3600.00'; plants.append(('rows', (R, T2, E_rows, LIM, CL, Qs, html, png)))
    E2 = copy.deepcopy(E_rows); [e.update(text=e['text'].replace('271', '272')) for e in E2 if e['element_id'] == 'band.base']
    plants.append(('strings', (R, T, E2, LIM, CL, Qs, html.replace('271 lines', '272 lines'), png)))
    plants.append(('quotes', (R, T, E_rows, LIM + '\nThe page says "committees must amend every report".', CL, Qs, html, png)))
    plants.append(('rules', (R, T, E_rows, LIM.replace('| `Lanthropic` | no | yes |', '| `Lanthropic` | yes | no |'), CL, Qs, html, png)))
    plants.append(('rules', (R, T, E_rows, LIM.replace('UNEMPLOYED, HOMEMAKER.', 'UNEMPLOYED, HOMEMAKER, DISABLED.'), CL, Qs, html, png)))
    M2 = load_rules(); M2.NOT_NAMED = set(M2.NOT_NAMED) - {'HOMEMAKER'}
    plants.append(('rules', (R, T, E_rows, LIM, CL, Qs, html, png, M2)))
    M3 = load_rules(); M3.__doc__ = M3.__doc__.replace('with no letter directly on either side of it', 'anywhere')
    plants.append(('rules', (R, T, E_rows, LIM, CL, Qs, html, png, M3)))
    T3 = copy.deepcopy(T); [r.update(decision='IN') for r in T3['rule_a1_cells.tsv'] if r['cell_as_printed'] == 'National Philanthropic Trust']
    plants.append(('rule tables', (R, T3, E_rows, LIM, CL, Qs, html, png)))
    T4 = copy.deepcopy(T); [r.update(decision='IN') for r in T4['rule_a2_cells.tsv'] if r['cell_as_printed'] == '"RETIRED"']
    plants.append(('rule tables', (R, T4, E_rows, LIM, CL, Qs, html, png)))
    T4b = copy.deepcopy(T); T4b['rule_a1_cells.tsv'].append(dict(T4b['rule_a1_cells.tsv'][0], cell_as_printed='PHILANTHROPIC', cell_as_the_rule_reads_it='PHILANTHROPIC', decision='IN'))
    plants.append(('rule tables', (R, T4b, E_rows, LIM, CL, Qs, html, png)))
    T4c = copy.deepcopy(T); T4c['rule_a2_cells.tsv'].append(dict(T4c['rule_a2_cells.tsv'][0], group='counted as named, examples'))
    plants.append(('rule tables', (R, T4c, E_rows, LIM, CL, Qs, html, png)))
    N4 = notes_from_files(); N4['rule_a2_cells.tsv'] = N4['rule_a2_cells.tsv'].replace('HOME MAKER, ', '')
    plants.append(('rule tables', (R, T, E_rows, LIM, CL, Qs, html, png, None, None, N4)))
    plants.append(('rules', (R, T, E_rows, LIM.replace('HOME MAKER, DISABLED', 'DISABLED'), CL, Qs, html, png)))
    plants.append(('numbers', (R, T, E_rows, LIM.replace('10 lines whose occupation holds the word Philanthropic', '11 lines whose occupation holds the word Philanthropic'), CL, Qs, html, png)))
    T9 = copy.deepcopy(T); T9['jfc_transfers.tsv'][0]['amount'] = '22345.83'
    plants.append(('numbers', (R, T9, E_rows, LIM, CL, Qs, html, png)))
    D9 = docs_from_files(); D9['REPRODUCE.md'] = D9['REPRODUCE.md'].replace('the 100 senators', 'the 101 senators')
    plants.append(('numbers', (R, T, E_rows, LIM, CL, Qs, html, png, None, D9)))
    D10 = docs_from_files(); D10['REPRODUCE.md'] = D10['REPRODUCE.md'].replace('|figures/[a-z-]+', '')
    plants.append(('pattern', (R, T, E_rows, LIM, CL, Qs, html, png, None, D10)))
    T5 = copy.deepcopy(T); T5['jfc_shares.tsv'][0]['amount'] = '3400.00'
    plants.append(('shares', (R, T5, E_rows, LIM, CL, Qs, html, png)))
    T6 = copy.deepcopy(T); [r.update(found='1') for r in T6['searches.tsv'] if r['id'] == 'NEG.why.cells']
    plants.append(('searches', (R, T6, E_rows, LIM, CL, Qs, html, png)))
    T7 = copy.deepcopy(T); [r.update(control_found='0') for r in T7['searches.tsv'] if r['id'] == 'NEG.refund.sa']
    plants.append(('searches', (R, T7, E_rows, LIM, CL, Qs, html, png)))
    T8 = copy.deepcopy(T); r8 = T8['lines_first_filed_and_amended.tsv'][0]; b8 = r8['amended_line_as_printed_fields_split_by_bar'].split('|'); b8[43] = b8[43] + ' X'
    r8['amended_line_as_printed_fields_split_by_bar'] = '|'.join(b8)
    plants.append(('only the employer', (R, T8, E_rows, LIM, CL, Qs, html, png)))
    plants.append(('words', (R, T, E_rows, LIM + '\nThe employer was quietly changed.', CL, Qs, html, png)))
    plants.append(('figure', (R, T, E_rows, LIM, CL, Qs, html.replace('INFORMATION REQUESTED', 'INFORMATION REQUESTE', 1), png)))
    plants.append(('figure', (R, T, E_rows, LIM, CL, Qs, html, png[:16] + struct.pack('>II', 2999, 3000) + png[24:])))
    refused = 0
    by_test = {}
    for test, args in plants:
        o = run(*args)
        by_test.setdefault(test, [0, 0])[1] += 1
        if o[test][0]:
            refused += 1
            by_test[test][0] += 1
        else:
            print(f'PLANT NOT REFUSED: {test}')
    print('planted faults by test: ' + '; '.join(f'{t} {a} of {b}' for t, (a, b) in by_test.items()))
    print(f'planted faults: {refused} of {len(plants)} refused, each by its own test')
    ok = bad == 0 and refused == len(plants)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
