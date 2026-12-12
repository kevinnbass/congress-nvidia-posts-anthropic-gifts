"""Builds record.tsv (one row per cell the picture, LIMITS, REPRODUCE or the texts rest on) from the tables of record/. Every value is
computed here from those tables (and the times the reports were searched from sources.tsv); nothing is typed but the names of the cells and
the words of RULES below. The record keeps UTC; a cell whose name ends in _washington is the day in Washington (UTC less 5 hours in December).
Usage: python3 -I -B build/make_record.py [--print]   writes record.tsv (or prints it with --print). Removes nothing."""
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
R = FOLDER / 'record'
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
HEAD = ['id', 'kind', 'value', 'printed', 'what', 'source']
# words that would make a naming a statement of a position (none is in any naming; LIMITS says so)
POSITION = re.compile(r'\b(support|supports|supporting|oppose|opposes|opposing|opposition|in favor|against)\b', re.I)


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def day(d):
    y, m, dd = d[:10].split('-')
    return f'{MON[int(m) - 1]} {int(dd)}, {y}'


def clerk_day(d):
    """the Clerk's form 10-Dec-2026 as Dec. 10, 2026"""
    dd, mm, y = d.split('-')
    return f'{MON[[x[:3] for x in MON].index(mm[:3])]} {int(dd)}, {y}'


def washington(t):
    """the day in Washington of a UTC time like 2026-12-09T04:38:47Z (Eastern Standard Time, five hours behind, as in every December)"""
    return (datetime.strptime(t, '%Y-%m-%dT%H:%M:%SZ') - timedelta(hours=5)).strftime('%Y-%m-%d')


def bid(label):
    return label.replace('.', '').replace(' ', '').lower()


def cells(R=R):
    out = []

    def add(i, kind, value, printed, what, source):
        out.append({'id': i, 'kind': kind, 'value': str(value), 'printed': str(printed), 'what': what, 'source': source})
    bills = tsv(R / 'bills.tsv')
    BR = 'the bill record of the 119th Congress (govinfo.gov BILLSTATUS), record/bills.tsv'
    for b in bills:
        k = bid(b['bill'])
        add(f'{k}.number', 'text', b['bill'], b['bill'], "the bill's number", BR)
        add(f'{k}.short_title', 'text', b['short_title_as_printed'], b['short_title_as_printed'], 'the short title as the record prints it', BR)
        add(f'{k}.sponsor', 'text', b['sponsor_as_printed'], b['sponsor_as_printed'], 'the sponsor as the record prints it', BR)
        add(f'{k}.surname', 'text', b['sponsor_as_printed'], b['sponsor_as_printed'].split(',')[0].split()[-1], "the sponsor's surname", BR)
        add(f'{k}.introduced', 'date', b['introduced'], day(b['introduced']), 'introduced', BR)
        add(f'{k}.furthest', 'text', b['furthest_station'], b['furthest_station'], 'the furthest station of its own record', BR)
        add(f'{k}.furthest_date', 'date', b['furthest_station_date'], day(b['furthest_station_date']), 'the day of that station', BR)
    # the reports filed for Anthropic (its own, and those filed for it by outside firms) that name each bill by number
    fil = tsv(R / 'filings.tsv')
    nm = tsv(R / 'namings.tsv')
    FS = 'record/filings.tsv and record/namings.tsv (the reports filed for Anthropic that name one of the nine by number)'
    firm = {'ANTHROPIC': 'Anthropic (in-house)', 'AQUIA GROUP INC.': 'Aquia Group Inc.', 'FIERCE GOVERNMENT RELATIONS': 'Fierce Government Relations'}
    for b in bills:
        k = bid(b['bill'])
        fs = [f for f in fil if b['bill'] in [x.strip() for x in f['bills_of_the_nine_it_names'].split(';')]]
        q = sorted({f['quarter'] for f in fs})
        assert {(f['quarter'], f['filer_as_filed']) for f in fs} == {(n['quarter'], n['filer_as_filed']) for n in nm if n['bill'] == b['bill']}, b['bill']
        add(f'AF.{k}.reports', 'number', len(fs), len(fs), 'reports filed for Anthropic that name the bill by number', FS)
        add(f'AF.{k}.quarters', 'quarter', f'{q[0]} to {q[-1]}', q[0] if q[0] == q[-1] else f'{q[0]} to {q[-1]}', 'the quarters of the first and the last of those reports', FS)
        add(f'AF.{k}.first_q', 'quarter', q[0], q[0], 'the quarter of the first of those reports', FS)
        add(f'AF.{k}.last_q', 'quarter', q[-1], q[-1], 'the quarter of the last of those reports', FS)
        by = {}
        for f in fs:
            by.setdefault(f['filer_as_filed'], []).append(f['quarter'])
        order = sorted(by, key=lambda x: (x != 'ANTHROPIC', x))
        parts = []
        for x in order:
            qs = sorted(by[x])
            yrs = {}
            for qq in qs:
                yrs.setdefault(qq[:4], []).append(qq[5:])
            parts.append(f"{firm[x]} " + ', '.join(f"{y} {', '.join(v)}" for y, v in yrs.items()))
        add(f'AF.{k}.filers', 'text', '; '.join(f"{x}: {' '.join(sorted(by[x]))}" for x in order), '; '.join(parts),
            'the filers of those reports, Anthropic in-house first, with the quarters of each', FS)
        add(f'AF.{k}.in_house', 'text', 'yes' if 'ANTHROPIC' in by else 'no', 'yes' if 'ANTHROPIC' in by else 'no', 'named in an in-house report', FS)
    qa = sorted({f['quarter'] for f in fil})
    add('AF.n', 'number', len(fil), len(fil), 'reports filed for Anthropic that name one of the nine by number', FS)
    add('AF.own_n', 'number', sum(f['filer_as_filed'] == 'ANTHROPIC' for f in fil), sum(f['filer_as_filed'] == 'ANTHROPIC' for f in fil), 'of them filed by Anthropic in-house', FS)
    add('AF.outside_n', 'number', sum(f['filer_as_filed'] != 'ANTHROPIC' for f in fil), sum(f['filer_as_filed'] != 'ANTHROPIC' for f in fil), 'of them filed by outside firms', FS)
    add('AF.firms_n', 'number', len({f['filer_as_filed'] for f in fil} - {'ANTHROPIC'}), len({f['filer_as_filed'] for f in fil} - {'ANTHROPIC'}), 'outside firms among the filers', FS)
    add('AF.quarters', 'quarter', f'{qa[0]} to {qa[-1]}', f'{qa[0]} to {qa[-1]}', 'the quarters of the first and the last of those reports', FS)
    outside_only = [b['bill'] for b in bills if not any(n['bill'] == b['bill'] and n['filer_as_filed'] == 'ANTHROPIC' for n in nm)]
    add('AF.outside_only', 'text', '; '.join(outside_only), '; '.join(outside_only), 'bills of the nine named only in an outside firm\'s report', FS)
    add('AF.outside_only_n', 'number', len(outside_only), len(outside_only), 'how many', FS)
    add('N.n', 'number', len(nm), len(nm), 'namings (bill, report, activity) in the reports filed for Anthropic', 'record/namings.tsv')
    pos = sum(bool(POSITION.search(n['words_as_filed'])) for n in nm)
    add('N.position_words', 'number', pos, pos, 'namings whose words as filed carry a word of support or opposition', 'record/namings.tsv, column words_as_filed')
    rr = tsv(R / 'reports_read.tsv')
    rq = sorted({r['quarter'] for r in rr})
    add('RR.first', 'quarter', rq[0], rq[0], 'the first quarter of the reports read', 'record/reports_read.tsv')
    add('RR.last', 'quarter', rq[-1], rq[-1], 'the last quarter of the reports read (reports of 2026 Q4 not on file when read)', 'record/reports_read.tsv')
    add('BR.to', 'date', '2026-12-04', 'Dec. 4, 2026', 'the newest action in the bill record as fetched (the day the bills\' own steps reach)',
        'the bill record of the 119th Congress, fetched 2026-12-08 (the entry MB1 records the same day)')
    add('RR.searched', 'date', '2026-12-09', 'Dec. 9, 2026', 'the day the reports were searched (UTC)', 'record/clients_by_bill.tsv (lda.gov searches of 2026-12-09)')
    # the times of the searches and of the saved reports: every time of the sources A* (the lists of filings), P* (the reports) and K1 (the searches by number)
    tt = sorted(t for r in tsv(FOLDER / 'sources.tsv') if re.match(r'(A2|P[0-9a-f]{8}$|K1$)', r['source_id'])
                for t in re.findall(r'\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d)?Z', r['day_or_time_read']))
    tt = [t if len(t) == 20 else t[:16] + ':00Z' for t in tt]
    TS = 'sources.tsv, column day_or_time_read, the sources A*, P* and K1'
    wd = {washington(t) for t in tt}
    assert len(wd) == 1, 'the searches run over more than one day in Washington'
    add('RR.from_utc', 'time', min(tt), min(tt)[:16] + 'Z', 'the first time of the searches and the saved reports (UTC)', TS)
    add('RR.to_utc', 'time', max(tt), max(tt)[:16] + 'Z', 'the last time of the searches and the saved reports (UTC)', TS)
    add('RR.searched_washington', 'date', wd.copy().pop(), day(wd.pop()), 'the day the reports were searched, in Washington', TS)
    # the clients whose reports name each bill (Anthropic among them)
    cb = tsv(R / 'clients_by_bill.tsv')
    cl = {}
    for b in bills:
        k = bid(b['bill'])
        n = len({x['counted_as'] for x in cb if x['bill'] == b['bill']})
        cl[b['bill']] = n
        add(f'K.{k}.clients', 'number', n, n, 'clients whose reports name the bill by number, Anthropic among them', 'record/clients_by_bill.tsv')
    add('K.min', 'number', min(cl.values()), min(cl.values()), 'fewest clients a bill', 'record/clients_by_bill.tsv')
    add('K.max', 'number', max(cl.values()), max(cl.values()), 'most clients a bill', 'record/clients_by_bill.tsv')
    # the denominators
    den = tsv(R / 'denominator.tsv')
    l34 = tsv(R / 'list_of_34.tsv')
    named = sum(r['named_by_number_in_the_reports'] == 'yes' for r in den)
    add('D.n', 'number', len(den), len(den), "this Congress's chip and AI trade measures (bills and resolutions)", 'record/denominator.tsv')
    add('D.named', 'number', named, named, 'of them named by number in the reports', 'record/denominator.tsv')
    add('D.other', 'number', len(den) - named, len(den) - named, 'of them not named by number in the reports', 'record/denominator.tsv')
    add('L.n', 'number', len(l34), len(l34), 'bills the reports filed for Anthropic name by number, 2025 Q1 to 2026 Q3', 'record/list_of_34.tsv')
    add('L.has_hr11244', 'text', 'no' if not any(r['bill'] == 'H.R. 11244' for r in l34) else 'yes', 'no' if not any(r['bill'] == 'H.R. 11244' for r in l34) else 'yes',
        'H.R. 11244 among the bills the reports name', 'record/list_of_34.tsv')
    # the other direction: the 14, by title (the title scan of record/title_scan_of_the_23.tsv) and by their own steps
    sc = tsv(R / 'title_scan_of_the_23.tsv')
    oth = [r for r in sc if r['one_of_the_nine'] == 'no']
    tested = [r for r in oth if int(r['title_forms_tested']) > 0]
    found = [r for r in oth if r['titles_found_in_the_dec_8_text'] != '(none)']
    add('O.n', 'number', len(oth), len(oth), 'measures of the 23 that the reports do not name', 'record/title_scan_of_the_23.tsv')
    add('O.forms', 'number', sum(int(r['title_forms_tested']) for r in oth), sum(int(r['title_forms_tested']) for r in oth), 'title forms tested on the text for them', 'record/title_scan_of_the_23.tsv')
    add('O.tested', 'number', len(tested), len(tested), 'of them with a title tested', 'record/title_scan_of_the_23.tsv')
    add('O.found', 'number', len(found), len(found), 'of them with a title found in the text', 'record/title_scan_of_the_23.tsv')
    ds = tsv(R / 'denominator_steps.tsv')
    anyo = lambda r: r['ordered_to_be_reported_by_either'] != 'no' or r['ordered_to_be_reported_by_another_committee'] != 'no'
    nn = [r for r in ds if r['named_by_number_in_the_reports'] == 'no']
    yy = [r for r in ds if r['named_by_number_in_the_reports'] == 'yes']
    add('O.ordered', 'number', sum(anyo(r) for r in nn), sum(anyo(r) for r in nn), 'of the 14, ordered to be reported by a committee', 'record/denominator_steps.tsv')
    pa = [r for r in nn if r['passed_a_chamber'] != 'no']
    add('O.passed', 'text', '; '.join(f"{r['bill']} {r['passed_a_chamber'][:10]}" for r in pa), '; '.join(f"{r['bill']}, {day(r['passed_a_chamber'][:10])}" for r in pa),
        'of the 14, passed a chamber', 'record/denominator_steps.tsv')
    add('NN.ordered', 'number', sum(anyo(r) for r in yy), sum(anyo(r) for r in yy), 'of the nine, ordered to be reported by a committee', 'record/denominator_steps.tsv')
    add('NN.passed', 'number', sum(r['passed_a_chamber'] != 'no' for r in yy), sum(r['passed_a_chamber'] != 'no' for r in yy), 'of the nine, passed a chamber', 'record/denominator_steps.tsv')
    nt = tsv(R / 'near_title.tsv')[0]
    add('NT.number', 'text', nt['bill'], nt['bill'], 'a House bill that carries the official title of one of the nine but for one word', 'record/near_title.tsv')
    add('NT.of_the_nine', 'text', nt['the_bill_of_the_nine'], nt['the_bill_of_the_nine'], 'the bill of the nine', 'record/near_title.tsv')
    add('NT.named_by_number', 'text', 'no' if nt['on_the_list_of_34'] == 'no' and nt['its_number_in_the_lists_of_anthropics_filings'] == '0' else 'yes',
        'no' if nt['on_the_list_of_34'] == 'no' and nt['its_number_in_the_lists_of_anthropics_filings'] == '0' else 'yes', 'named by number in the reports read', 'record/near_title.tsv')
    # the other direction, read after the card was drawn: the 14 by class (record/the_14.tsv), their title forms (record/title_forms_of_the_14.tsv), the
    # share rows (record/second_comparison_shares.tsv) and the filings of the reports read (record/reports_read.tsv)
    f14 = tsv(R / 'the_14.tsv')
    F14 = 'record/the_14.tsv'
    add('O2.n', 'number', len(f14), len(f14), 'the measures of the 23 the reports do not name', F14)
    tf = [r for r in tsv(R / 'title_forms_of_the_14.tsv') if r['bill'] != '(control)']
    assert sum(int(r['title_forms_searched']) for r in f14) == len(tf)
    add('O2.forms', 'number', len(tf), len(tf), 'title forms of the 14 searched in the text', 'record/title_forms_of_the_14.tsv')
    nf = sum(int(r['times_found']) > 0 for r in tf)
    add('O2.forms_found', 'number', nf, nf, 'of them found in the text', 'record/title_forms_of_the_14.tsv')
    classes = []
    for r in f14:
        if r['class'] not in classes:
            classes.append(r['class'])
    for k, c in zip('abcd', classes):
        bs = [r['bill'] for r in f14 if r['class'] == c]
        add(f'O2.class_{k}', 'text', c, c, 'a class of the 14, as the check of the rows names it', F14)
        add(f'O2.class_{k}_n', 'number', len(bs), len(bs), 'how many of the 14 are in it', F14)
        add(f'O2.class_{k}_bills', 'text', '; '.join(bs), ', '.join(bs), 'which', F14)
    acts = {r['act_of_the_14'] for r in f14}
    add('O2.acts_n', 'number', len(acts), len(acts), 'acts the 14 make (bills that share a title are one act)', F14)
    ain = {r['act_of_the_14'] for r in f14 if r['class'] == classes[0]}
    add('O2.acts_in', 'number', len(ain), len(ain), f'of them in the class "{classes[0]}"', F14)
    h87 = [r for r in f14 if r['class'] == classes[0]]
    assert len(h87) == 1
    add('O2.in.title', 'text', h87[0]['title'], h87[0]['title'], 'its title', F14)
    SHS = 'record/second_comparison_shares.tsv'
    for r in tsv(R / 'second_comparison_shares.tsv'):
        k = bid(r['bill']) + ('.committee' if 'Committee' in r['version'] else '') + ('.enumerators_off' if 'enumerators' in r['note'] else '')
        add(f'SH.{k}.part', 'text', r['part_of_the_text'], r['part_of_the_text'], 'the part of the text', SHS)
        add(f'SH.{k}.version', 'text', r['version'], r['version'], 'the version of the bill', SHS)
        add(f'SH.{k}.part_runs', 'number', r['runs_of_the_part'], r['runs_of_the_part'], 'runs of 8 words of the part', SHS)
        add(f'SH.{k}.in_bill', 'number', r['of_them_in_the_bill'], r['of_them_in_the_bill'], 'of them in the bill', SHS)
        add(f'SH.{k}.pct', 'number', r['share_of_the_part_pct'], r['share_of_the_part_pct'] + '%', 'the share of the part', SHS)
    # the rows of the second comparison for S. 5252, H.R. 8170 and H.R. 5885 (record/second_comparison_rows_of_the_three_bills.tsv): the ranges LIMITS
    # names, by bill and, for H.R. 8170, by the text read (the committee's text of the markup of April 22, 2026; the bill as introduced)
    S3 = 'record/second_comparison_rows_of_the_three_bills.tsv'
    t3 = tsv(R / 'second_comparison_rows_of_the_three_bills.tsv')
    num = lambda r: int(r['row'][1:])
    for k, sel in (('s5252', lambda r: r['bill'] == 'S. 5252'),
                   ('hr8170.committee', lambda r: r['bill'] == 'H.R. 8170' and 'markup of 2026-04-22' in r['standalone_text_as_saved']),
                   ('hr8170.introduced', lambda r: r['bill'] == 'H.R. 8170' and r['standalone_text_as_saved'].endswith('as introduced in the House')),
                   ('hr5885', lambda r: r['bill'] == 'H.R. 5885')):
        rs = [r for r in t3 if sel(r)]
        assert [num(r) for r in rs] == list(range(num(rs[0]), num(rs[-1]) + 1))
        add(f'SC.{k}.rows', 'text', f"{rs[0]['row']}-{rs[-1]['row']}", f"{rs[0]['row']} to {rs[-1]['row']}", 'its rows in the second comparison', S3)
        add(f'SC.{k}.n', 'number', len(rs), len(rs), 'how many', S3)
    mk = {r['standalone_text_as_saved'].split('markup of ')[1] for r in t3 if 'markup of ' in r['standalone_text_as_saved']}
    assert len(mk) == 1
    add('SC.hr8170.committee.day', 'date', mk.copy().pop(), day(mk.pop()), "the day of the House Foreign Affairs markup whose text was read", S3)
    for r in t3:      # the provisions of S. 5252 the second comparison does not find in the subtitle
        if r['bill'] == 'S. 5252' and r['status'] == 'NOT IN IT':
            add(f"SC.s5252.{r['row']}", 'text', f"{r['provision']} ({r['status']})", r['provision'], 'a provision of S. 5252 not in the subtitle', S3)
    rr = tsv(R / 'reports_read.tsv')
    add('RR.filings', 'number', sum(int(r['filings']) for r in rr), sum(int(r['filings']) for r in rr), 'filings among the reports read, by and for Anthropic', 'record/reports_read.tsv, column filings')
    # the defense bill text the House posted on Dec. 8, 2026
    DX = {r['item']: r['value'] for r in tsv(R / 'defense_bill_text.tsv')}
    DT = 'record/defense_bill_text.tsv'
    add('DB.text_day', 'date', DX['day'], day(DX['day']), 'the day printed on every page of the defense bill text the House posted', DT)
    add('DB.text_stamp', 'text', DX['stamp_as_printed_on_each_page'], DX['stamp_as_printed_on_each_page'], 'the stamp as printed on each page', DT)
    add('DB.pages', 'number', DX['pages'], '{:,}'.format(int(DX['pages'])), 'pages of the text', DT)
    for sub in ('A', 'B'):
        ss = DX[f'subtitle_{sub}_sections'].split()
        add(f'DB.subtitle_{sub}', 'text', ' '.join(ss), f'Subtitle {sub}, Secs. {ss[0]} to {ss[-1]}', f'the sections of Subtitle {sub} of Title CIII', DT)
    DS_ = tsv(R / 'defense_bill_sections.tsv')
    DSS = 'record/defense_bill_sections.tsv (from the comparison tables and the text)'
    for r in DS_:
        k = bid(r['bill'])
        add(f'DB.{k}.title_printed', 'quotation', r['short_title_as_the_text_prints_it'], r['short_title_as_the_text_prints_it'], 'the sentence of the text that gives the short title', 'record/defense_bill_titles.tsv')
        add(f'DB.{k}.where', 'text', r['where_in_the_text'], r['where_in_the_text'], 'where in the text', DSS)
        add(f'DB.{k}.relation', 'text', r['relation_in_the_comparisons_words'], r['relation_in_the_comparisons_words'], "the relation, in the comparison's words", DSS)
        add(f'DB.{k}.summary', 'text', r['comparison_summary_words'], r['comparison_summary_words'], "the comparison's summary line, whole", DSS)
    # the five acts (record/acts.tsv) and the counts of the headline and the sentence under it
    AC = tsv(R / 'acts.tsv')
    nine = tsv(R / 'nine_bills_on_dec_8.tsv')
    for a in AC:
        k = a['act']
        add(f'A.{k}.name', 'text', a['act_name'], a['act_name'], 'the act', 'record/acts.tsv')
        add(f'A.{k}.bills', 'text', a['bills'], a['bills'], 'its bills', 'record/acts.tsv')
        add(f'A.{k}.kind', 'text', a['in_the_dec_8_text_by'], a['kind_word'], 'how it is in the text of Dec. 8 (the word drawn)', 'record/acts.tsv, from record/nine_bills_on_dec_8.tsv column in_the_dec_8_text_by')
        add(f'A.{k}.red', 'text', a['red'], a['red'], 'drawn in red: in the text by title or in a version', 'record/acts.tsv')
        add(f'A.{k}.where', 'text', a['where_in_the_text'], a['where_in_the_text'], 'where in the text', 'record/acts.tsv')
        add(f'A.{k}.words', 'text', a['row_words'], a['row_words'], "the row's words: the comparison's, or those of the sentence under the headline", 'record/acts.tsv')
    cr = [r for r in tsv(R / 'defense_bill_comparison_rows.tsv') if r['row'].startswith('C') and r['standalone_source'] == 's3150']
    ins = [r for r in cr if r['status'].startswith('IN ')]
    add('A.gain_ai.provisions_in', 'number', len(ins), len(ins), 'provisions of S. 3150 the comparison finds in the text (' + '; '.join(f"{r['row']} {r['status']}" for r in ins) + ')',
        'record/defense_bill_comparison_rows.tsv')
    add('A.gain_ai.provisions_compared', 'number', len(cr), len(cr), 'provisions of S. 3150 compared', 'record/defense_bill_comparison_rows.tsv')
    by = lambda s: [r for r in nine if r['in_the_dec_8_text_by'].startswith(s)]
    for i, v, w in (('B.in', len(nine) - len(by('not by name')), 'bills of the nine in the text by title or in a compared version'),
                    ('B.title', len(by('its title')), 'bills of the nine with their title in the text'),
                    ('B.noname', len(by('a compared version')), 'bills of the nine in the text in a compared version, without the name'),
                    ('B.not', len(by('not by name')), 'bills of the nine not in the text by name'),
                    ('A.n', len(AC), 'acts the nine bills make'),
                    ('A.in', sum(a['red'] == 'yes' for a in AC), 'acts in the text by title or in a version'),
                    ('A.title', sum(a['kind_word'] == 'By title' for a in AC), 'acts in the text by title'),
                    ('A.noname', sum(a['kind_word'] == 'Without its name' for a in AC), 'acts in the text without the name'),
                    ('A.not', sum(a['kind_word'] == 'Not by name' for a in AC), 'acts not in the text by name')):
        add(i, 'number', v, v, w, 'record/nine_bills_on_dec_8.tsv and record/acts.tsv')
    # where H.R. 11244 stands: the House's own pages
    H = {r['item']: r['value'] for r in tsv(R / 'house_status.tsv')}
    HS = 'record/house_status.tsv (the Clerk of the House, roll call XML; the House floor page of the week of Dec. 7, 2026)'
    add('H.bill', 'text', H['floor.bill'], H['floor.bill'], 'the number of the defense bill text on the House floor page', HS)
    add('H.bill_title', 'text', H['floor.title'], H['floor.title'], 'its title on that page', HS)
    u = H['floor.updated']        # the floor page's form 12/08/2026 06:49 PM
    add('H.numbered', 'date', f'{u[6:10]}-{u[:2]}-{u[3:5]}', day(f'{u[6:10]}-{u[:2]}-{u[3:5]}'),
        f"the day of the floor page's update '{H['floor.note']}'", HS)
    for n in ('351', '350'):
        add(f'H.r{n}.roll', 'number', H[f'roll{n}.rollcall'], H[f'roll{n}.rollcall'], 'roll call', HS)
        add(f'H.r{n}.day', 'date', H[f'roll{n}.action_date'], clerk_day(H[f'roll{n}.action_date']), 'the day of the vote', HS)
        add(f'H.r{n}.legis', 'text', H[f'roll{n}.legis_num'], H[f'roll{n}.legis_num'].replace('H RES ', 'H. Res. '), 'the measure voted on', HS)
        add(f'H.r{n}.question', 'text', H[f'roll{n}.question'], H[f'roll{n}.question'], 'the question', HS)
        add(f'H.r{n}.result', 'text', H[f'roll{n}.result'], H[f'roll{n}.result'], 'the result', HS)
        add(f'H.r{n}.yeas', 'number', H[f'roll{n}.yeas'], H[f'roll{n}.yeas'], 'yeas', HS)
        add(f'H.r{n}.nays', 'number', H[f'roll{n}.nays'], H[f'roll{n}.nays'], 'nays', HS)
        add(f'H.r{n}.read', 'date', H[f'roll{n}.read_utc'], day(H[f'roll{n}.read_utc']), 'the day the page was read (UTC)', HS)
    add('H.votes_on_it', 'text', H['index.votes_naming_hr11244_or_hres1691'], H['index.votes_naming_hr11244_or_hres1691'], "the Clerk's list of 2026 votes: every vote on H.R. 11244 or H. Res. 1691", HS)
    add('H.newest_roll', 'number', H['index.newest_roll'], H['index.newest_roll'], "the newest roll call on the Clerk's list when read", HS)
    ol = H['index.days'].split('; ')
    assert all(x.endswith('-Dec') for x in ol)
    add('H.oldest_roll', 'number', H['index.oldest_roll'], H['index.oldest_roll'], "the oldest roll call on the Clerk's list as read", HS)
    add('H.list_days', 'text', H['index.days'], 'Dec. ' + ' and '.join(str(int(x[:-4])) for x in ol) + ', 2026', "the days of the votes on the Clerk's list as read", HS)
    ht = sorted(v for k, v in H.items() if k.endswith('.read_utc'))
    hw = {washington(t) for t in ht}
    assert len(hw) == 1, "the House's pages were read on more than one day in Washington"
    add('H.from_utc', 'time', ht[0], ht[0][:16] + 'Z', "the first time the House's pages were read (UTC)", HS)
    add('H.to_utc', 'time', ht[-1], ht[-1][:16] + 'Z', "the last time the House's pages were read (UTC)", HS)
    add('H.read_washington', 'date', hw.copy().pop(), day(hw.pop()), "the day the House's pages were read, in Washington", HS)
    add('H.index_read', 'date', H['index.read_utc'], day(H['index.read_utc']), "the day the Clerk's list was read (UTC)", HS)
    # the post the long text is quoted under (2130818534032670996): the three acts it names, as the notes name_three names them
    post = ['Chip Security Act', 'AI OVERWATCH Act', 'MATCH Act']
    inn = [a['act_name'] for a in AC if a['act_name'] in post and a['red'] == 'yes']
    add('Q.post_acts', 'text', '; '.join(post), '; '.join(post), 'the acts the post the long text is quoted under names',
        'x.com post 2130818534032670996 (its own words)')
    add('Q.post_acts_n', 'number', len(post), len(post), 'how many', 'the same')
    add('Q.post_acts_in', 'number', len(inn), len(inn), 'of them in the text by title or in a version', 'the same, with record/acts.tsv')
    return out


def text(rows):
    return '\t'.join(HEAD) + '\n' + ''.join('\t'.join(r[h] for h in HEAD) + '\n' for r in rows)


def main():
    t = text(cells())
    if '--print' in sys.argv:
        print(t, end='')
        return
    (FOLDER / 'record.tsv').write_text(t)
    print(f'make_record: wrote record.tsv ({t.count(chr(10)) - 1} cells)')


if __name__ == '__main__':
    main()
