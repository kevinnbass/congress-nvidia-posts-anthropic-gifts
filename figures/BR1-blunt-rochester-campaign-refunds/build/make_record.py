"""Cuts the lines the card rests on out of the saved FEC filings and writes the tables of record/ (all but the base rate's, which
build/base_rate.py writes) and record.tsv (every number of the card, with how it is computed).
Inputs (each a saved copy of a public file; REPRODUCE.md says how to get each by its filing number):
  --campaign <folder of the campaign's reports, C00843391: <filing number>.fec>   the card's lines: FEC-2023503
  --pac <folder of the PAC's reports, C00946111>        the PAC's line of Aug. 6, 2026 (FEC-2013792)
  --leadership <folder of the leadership PAC's reports, C00633156>   its line of Feb. 17, 2026 (FEC-1966374)
  --limits-page <the FEC's contribution limits page, saved as text>
  --limits-body <the same page as saved (HTML), for its sha256>
  --conduit-lines <the lines of the conduit's report FEC-2033365 that name this committee, as "<line number>:<line>">
  --conduit-other <the lines of the conduit's three reports for Sept. 1 to Nov. 23, 2026 that name the givers, one file per report,
                   named <filing number>.txt, joined by commas>
  --base-rate <folder written by build/base_rate.py>
  --out <new folder>
Writes only into the new folder (refuses one that exists); removes nothing. Reads only."""
import argparse
import collections
import datetime
import hashlib
import re
import sys
from pathlib import Path

FS = '\x1c'
CAMPAIGN, PAC, LPAC = 'C00843391', 'C00946111', 'C00633156'
REPORT = '2023503'
REF = re.compile(r'SB(20|28)[ABC]$')
ELEC = {'P2030': 'primary', 'G2030': 'general'}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def lines(p):
    with open(p, 'rb') as fh:
        for n, raw in enumerate(fh, 1):
            yield n, raw.decode('utf-8', errors='replace').rstrip('\r\n').split(FS)


def cover(p):
    """The form type and the days the report covers, from the cover line: fields 14 and 15 of a Form 3X, 16 and 17 of a Form 3."""
    for n, c in lines(p):
        if n == 2:
            i = 13 if c[0].startswith('F3X') else 15
            return c[0], c[i], c[i + 1]
    return '', '', ''


def cover_name(folder):
    """The committee's name cell as its own reports' cover lines print it (field 3 of the cover line), from its first report."""
    for p in sorted(Path(folder).glob('*.fec')):
        for n, c in lines(p):
            if n == 2:
                return c[2]
    return ''


def iso(d):
    return f'{d[:4]}-{d[4:6]}-{d[6:8]}'


def days(a, b):
    f = lambda s: datetime.date(int(s[:4]), int(s[4:6]), int(s[6:8]))  # noqa: E731
    return (f(b) - f(a)).days


def m(v):
    try:
        return round(float(v or 0), 2)
    except ValueError:
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    for k in ('campaign', 'pac', 'leadership', 'limits-page', 'limits-body', 'conduit-lines', 'conduit-other', 'base-rate', 'out'):
        ap.add_argument('--' + k, required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'refused: {out} exists')
    T = {}
    R = []   # record.tsv rows: id, value, what, how

    def rec(i, v, what, how):
        R.append((i, str(v), what, how))

    # ---- the report: lines of givers who list Anthropic, and every refund line
    rp = Path(a.campaign) / f'{REPORT}.fec'
    form, c0, c1 = cover(rp)
    sa, sb_all = [], []
    for n, c in lines(rp):
        if c[0].startswith('SA') and len(c) > 24 and c[23].strip().upper().startswith('ANTHROPIC') and c[7]:
            sa.append((n, c))
        if REF.match(c[0]):
            sb_all.append((n, c))
    key = lambda c: (c[7].upper(), c[8].upper())  # noqa: E731
    gk = {key(c) for n, c in sa}
    sb = [(n, c) for n, c in sb_all if key(c) in gk]
    cut = ['kind\tfiling_number\tline_number_in_the_filing\tform_type\ttransaction_id\tback_reference\tlast_name\tfirst_name\tstreet\tcity'
           '\tstate\telection\tdate\tamount\taggregate\tpurpose\temployer\toccupation\tmemo_text']
    raw = ['filing_number\tline_number_in_the_filing\tthe_line_as_filed_fields_joined_by_bar']
    for kind, rows in (('received', sa), ('refunded', sb)):
        for n, c in sorted(rows, key=lambda x: (x[1][19], x[1][7], x[1][17])):
            g = lambda i: c[i] if len(c) > i else ''  # noqa: E731
            cut.append('\t'.join([kind, REPORT, str(n), c[0], c[2], g(3), c[7], c[8], (g(12) + ' ' + g(13)).strip(), g(14), g(15), g(17),
                                  g(19), g(20), g(21), g(22), g(23), g(24), g(43)]))
            raw.append(f'{REPORT}\t{n}\t' + '|'.join(c).replace('\t', ' '))
    T['lines_as_filed.tsv'] = cut
    T['lines_as_filed_whole.tsv'] = raw
    # givers, numbered by first receipt date, then by the receipt's transaction id
    by = collections.defaultdict(lambda: {'rec': [], 'ref': []})
    for n, c in sa:
        by[key(c)]['rec'].append(c)
    for n, c in sb:
        by[key(c)]['ref'].append(c)
    order = sorted(by, key=lambda k: (min(c[19] for c in by[k]['rec']), min(c[2] for c in by[k]['rec'])))
    gv = ['giver\tlast_name_as_filed\tfirst_name_as_filed\toccupation_as_filed\temployer_as_filed\treceived\trefunded\tdays_received_to_refunded'
          '\treceived_P2030\treceived_G2030\trefunded_P2030\trefunded_G2030\treceipt_lines\trefund_lines\tearmark_memo_on_the_receipts']
    for i, k in enumerate(order, 1):
        r, f = by[k]['rec'], by[k]['ref']
        rd, fd = sorted({c[19] for c in r}), sorted({c[19] for c in f})
        assert len(rd) == 1 and len(fd) == 1, k
        amt = lambda cs, e: f'{sum(m(c[20]) for c in cs if c[17] == e):.2f}'  # noqa: E731
        occ = sorted({c[24] for c in r})
        emp = sorted({c[23] for c in r})
        memo = 'yes' if any((c[43] if len(c) > 43 else '').startswith('* Earmarked') for c in r) else 'no'
        gv.append('\t'.join([f'giver {i}', r[0][7], r[0][8], ';'.join(occ), ';'.join(emp), iso(rd[0]), iso(fd[0]), str(days(rd[0], fd[0])),
                             amt(r, 'P2030'), amt(r, 'G2030'), amt(f, 'P2030'), amt(f, 'G2030'), str(len(r)), str(len(f)), memo]))
        rec(f'G{i}.received', iso(rd[0]), f'giver {i}: the date of both receipt lines', 'record/givers.tsv, column received')
        rec(f'G{i}.refunded', iso(fd[0]), f'giver {i}: the date of both refund lines', 'record/givers.tsv, column refunded')
        rec(f'G{i}.days', days(rd[0], fd[0]), f'giver {i}: days from the receipt date to the refund date', 'refunded minus received, in days')
        rec(f'G{i}.occupation', ';'.join(occ), f'giver {i}: the occupation cell as filed', 'record/givers.tsv, column occupation_as_filed')
        for e in ('P2030', 'G2030'):
            rec(f'G{i}.{e}', amt(r, e), f'giver {i}: received for election {e}', f'sum of the giver\'s receipt lines with election {e}')
            rec(f'G{i}.{e}.refunded', amt(f, e), f'giver {i}: refunded for election {e}', f'sum of the giver\'s refund lines with election {e}')
    T['givers.tsv'] = gv
    rec('R.report', f'FEC-{REPORT}', 'the campaign\'s report the card draws', f'{form}, {iso(c0)} to {iso(c1)}')
    rec('R.from', iso(c0), 'the first day the report covers', 'its cover line')
    rec('R.through', iso(c1), 'the last day the report covers', 'its cover line')
    rec('R.form', form, 'the report\'s form type', 'its cover line')
    rec('G.givers', len(order), 'givers with a line whose employer cell begins ANTHROPIC', 'record/givers.tsv, rows')
    rec('G.employer_cells', ';'.join(sorted({c[23] for n, c in sa})), 'the employer cells of those lines as filed', 'record/lines_as_filed.tsv')
    rec('G.receipt_lines', len(sa), 'the receipt lines of those givers', 'record/lines_as_filed.tsv, kind received')
    rec('G.receipt_forms', ';'.join(sorted({c[0] for n, c in sa})), 'form type of those lines', 'record/lines_as_filed.tsv')
    rec('G.received_usd', f'{sum(m(c[20]) for n, c in sa):.2f}', 'the sum of those receipt lines', 'sum of amount, kind received')
    rec('G.refund_lines', len(sb), 'refund lines to those givers', 'record/lines_as_filed.tsv, kind refunded')
    rec('G.refund_forms', ';'.join(sorted({c[0] for n, c in sb})), 'form type of the refund lines (SB20A: line 20(a))', 'record/lines_as_filed.tsv')
    rec('G.refund_purposes', ';'.join(sorted({c[22] for n, c in sb})), 'the purpose cell of the refund lines as filed', 'record/lines_as_filed.tsv')
    rec('G.refunded_usd', f'{sum(m(c[20]) for n, c in sb):.2f}', 'the sum of the refund lines to those givers', 'sum of amount, kind refunded')
    rec('G.refund_memo_texts', ';'.join(sorted({(c[43] if len(c) > 43 else '') for n, c in sb})) or '(empty)', 'memo text on the refund lines', 'record/lines_as_filed.tsv, column memo_text')
    dd = [days(min(x[19] for x in by[k]['rec']), min(x[19] for x in by[k]['ref'])) for k in order]
    alld = sorted({c[19] for n, c in sa + sb})
    rec('A.from', iso(alld[0][:6] + '01'), 'the first day of the axis: the first day of the month of the 20 lines', 'month of the earliest date')
    last = {'02': '28', '04': '30', '06': '30', '09': '30', '11': '30'}.get(alld[-1][4:6], '31')
    rec('A.through', iso(alld[-1][:6] + last), 'the last day of the axis: the last day of the month of the 20 lines', 'month of the latest date')
    rec('A.months', len({d[:6] for d in alld}), 'months the 20 lines fall in', 'count of distinct months')
    rec('G.days_min', min(dd), 'fewest days from receipt to refund', 'minimum of G1.days to G5.days')
    rec('G.days_max', max(dd), 'most days from receipt to refund', 'maximum of G1.days to G5.days')
    rec('G.largest_line', f'{max(m(c[20]) for n, c in sa + sb):.2f}', 'the largest of the 20 lines', 'maximum of amount')
    rec('G.smallest_line', f'{min(m(c[20]) for n, c in sa + sb):.2f}', 'the smallest of the 20 lines', 'minimum of amount')
    pe = collections.Counter((key(c), c[17]) for n, c in sa)
    rec('G.lines_per_giver_and_election', ';'.join(str(x) for x in sorted(set(pe.values()))), 'receipt lines per giver and election', 'count by (giver, election)')
    rec('G.elections', ';'.join(sorted({c[17] for n, c in sa + sb})), 'the election cells of the 20 lines', 'record/lines_as_filed.tsv, column election')
    rec('G.earmark_memo_givers', sum(1 for k in order if any((c[43] if len(c) > 43 else '').startswith('* Earmarked') for c in by[k]['rec'])),
        'givers whose receipt lines carry the earmark memo', 'record/givers.tsv, column earmark_memo_on_the_receipts')
    al = ['line_number_in_the_filing\tform_type\ttransaction_id\tpayee_organization_as_filed\tpayee_last_name_as_filed\tpayee_first_name_as_filed'
          '\tdate\tamount\tpurpose\tto_a_giver_of_the_card']
    for n, c in sb_all:
        al.append('\t'.join([str(n), c[0], c[2], c[6], c[7], c[8], iso(c[19]), c[20], c[22], 'yes' if key(c) in gk else 'no']))
    T['report_refund_lines.tsv'] = al
    rec('R.refund_lines_all', len(sb_all), 'every refund line of the report (SB20A to SB20C, SB28A to SB28C)', 'record/report_refund_lines.tsv, rows')
    rec('R.refund_usd_all', f'{sum(m(c[20]) for n, c in sb_all):.2f}', 'the sum of those lines', 'sum of amount')
    rec('R.largest_line_any', f'{max(m(c[20]) for n, c in lines(rp) if c[0].startswith(("SA11", "SA12", "SB20")) and len(c) > 20):.2f}',
        'the largest receipt or refund line of the report (SA11, SA12, SB20)', 'maximum of amount over those lines')
    # ---- every saved report of the campaign
    cr = ['filing_number\tform\tcovers_from\tcovers_through\tsha256\tlines_of_the_five_givers\trefund_lines_any_payee\trefund_lines_to_the_five'
          '\trefund_lines_to_a_payee_whose_name_holds_ANTHROPIC\tlines_naming_the_PAC_C00946111\tschedule_a_lines_from_a_committee']
    sum5 = collections.Counter()
    for p in sorted(Path(a.campaign).glob('*.fec')):
        fm, x0, x1 = cover(p)
        n5 = rf = r5 = ra = pac = sac = 0
        for n, c in lines(p):
            if c[0].startswith('SA') and len(c) > 8 and key(c) in gk:
                n5 += 1
                sum5[(key(c), c[17] if len(c) > 17 else '')] += m(c[20]) if len(c) > 20 else 0
            if REF.match(c[0]):
                rf += 1
                r5 += key(c) in gk
                ra += 'ANTHROPIC' in ((c[6] if len(c) > 6 else '') + ' ' + c[7]).upper()
            pac += PAC in '|'.join(c)
            sac += c[0] == 'SA11C'
        cr.append('\t'.join(map(str, [p.stem, fm, iso(x0) if x0 else '', iso(x1) if x1 else '', sha(p), n5, rf, r5, ra, pac, sac])))
    T['campaign_reports.tsv'] = cr
    rec('C.reports', len(cr) - 1, 'saved reports of the campaign read', 'record/campaign_reports.tsv, rows')
    rec('C.reports_before', sum(1 for r in cr[1:] if r.split('\t')[3] < iso(c0)), 'saved reports of the campaign that end before this report begins', 'record/campaign_reports.tsv')
    rec('C.reports_through', max(r.split('\t')[3] for r in cr[1:]), 'the last day any of those reports covers', 'record/campaign_reports.tsv')
    rec('C.lines_of_the_five_all_reports', sum(int(r.split('\t')[5]) for r in cr[1:]), 'Schedule A lines of the five givers in all saved reports', 'record/campaign_reports.tsv')
    rec('C.most_per_giver_and_election', f'{max(sum5.values()):.2f}', 'most any of the five gave for one election, all saved reports', 'sum by giver and election')
    rec('C.refunds_to_anthropic_named_payee', sum(int(r.split('\t')[8]) for r in cr[1:]), 'refund lines to a payee whose name holds ANTHROPIC, all saved reports', 'record/campaign_reports.tsv')
    rec('C.lines_naming_the_pac', sum(int(r.split('\t')[9]) for r in cr[1:]), 'lines naming the PAC\'s id C00946111, all saved reports', 'record/campaign_reports.tsv')
    rec('C.sa11c_lines', sum(int(r.split('\t')[10]) for r in cr[1:]), 'control: SA11C lines (from other committees), all saved reports', 'record/campaign_reports.tsv')
    # ---- not shown refunded
    ns = ['what\tfiling_number\tline_number_in_the_filing\tform_type\ttransaction_id\tpayer\tpayee\tdate\tamount\temployer_as_filed'
          '\treports_of_the_receiving_committee_read\tthe_reports_cover_through\trefund_lines_to_the_payer_there\tcontrol_refund_lines_of_any_payee_there']
    pac_lines, lpac_line = [], None
    pac_through = ''
    for p in sorted(Path(a.pac).glob('*.fec')):
        pac_through = max(pac_through, iso(cover(p)[2]))
        for n, c in lines(p):
            if c[0] == 'SB23' and len(c) > 24 and c[24] == CAMPAIGN:
                pac_lines.append((p.stem, n, c))
    pac_line = [x for x in pac_lines if m(x[2][20]) > 0][0]
    pac_void = [x for x in pac_lines if m(x[2][20]) < 0]
    for p in sorted(Path(a.leadership).glob('*.fec')):
        for n, c in lines(p):
            if c[0].startswith('SA') and len(c) > 24 and c[23].strip().upper().startswith('ANTHROPIC') and c[7]:
                lpac_line = (p.stem, n, c)
    pac_back = 0
    for p in sorted(Path(a.pac).glob('*.fec')):
        for n, c in lines(p):
            if c[0].startswith('SA16') and CAMPAIGN in '|'.join(c):
                pac_back += 1
    f, n, c = pac_line
    pac_name, lpac_name = cover_name(a.pac), cover_name(a.leadership)
    cr_rows = cr[1:]
    ns.append('\t'.join(map(str, ['the PAC to the campaign', f, n, c[0], c[2], f'{pac_name} ({PAC})', c[6], iso(c[19]), c[20], '',
                                  len(cr_rows), max(r.split('\t')[3] for r in cr_rows),
                                  sum(int(r.split('\t')[8]) for r in cr_rows), sum(int(r.split('\t')[6]) for r in cr_rows)])))
    lf, ln, lc = lpac_line
    lrep = sorted(Path(a.leadership).glob('*.fec'))
    lref = lany = 0
    lthrough = ''
    for p in lrep:
        lthrough = max(lthrough, iso(cover(p)[2]) if cover(p)[2] else '')
        for n2, c2 in lines(p):
            if REF.match(c2[0]):
                lany += 1
                lref += key(c2) == key(lc)
    ns.append('\t'.join(map(str, ['a giver to the leadership PAC', lf, ln, lc[0], lc[2], f'{lc[7]}, {lc[8]}', f'{lpac_name} ({LPAC})', iso(lc[19]),
                                  lc[20], lc[23], len(lrep), lthrough, lref, lany])))
    T['not_shown_refunded.tsv'] = ns
    for vf, vn, vc in pac_void:
        ns.append('\t'.join(map(str, ['the PAC\'s later line to the campaign, a negative amount', vf, vn, vc[0], vc[2],
                                      f'{pac_name} ({PAC})', vc[6], iso(vc[19]), vc[20], '', '', '', '', ''])))
    rec('N.pac_lines', len(pac_lines), 'the PAC\'s lines to the campaign (SB23), all its saved reports', 'its saved reports')
    rec('N.pac_through', pac_through, 'the last day the PAC\'s saved reports cover', 'cover lines')
    vf, vn, vc = pac_void[0]
    rec('N.pac_void_usd', vc[20], 'the PAC\'s later line to the campaign: its amount as filed', f'FEC-{vf}, line {vn}')
    rec('N.pac_void_date', iso(vc[19]), 'its date', f'FEC-{vf}, line {vn}')
    rec('N.pac_void_purpose', vc[22], 'its purpose cell as filed', f'FEC-{vf}, line {vn}')
    vcov = cover(Path(a.pac) / (vf + '.fec'))
    rec('N.pac_void_report', f'FEC-{vf}', 'the PAC\'s report that holds it', 'the filing that holds the line')
    rec('N.pac_void_from', iso(vcov[1]), 'the first day that report covers', 'its cover line')
    rec('N.pac_void_through', iso(vcov[2]), 'the last day that report covers', 'its cover line')
    rec('N.pac_report', f'FEC-{f}', 'the PAC\'s report that holds its line of Aug. 6, 2026', 'the filing that holds the line')
    rec('N.lpac_report', f'FEC-{lf}', 'the leadership PAC\'s report that holds the line', 'the filing that holds the line')
    rec('N.pac_usd', f'{m(c[20]):.2f}', 'the PAC\'s line to the campaign, as the PAC reports it', f'FEC-{f}, line {n}')
    rec('N.pac_date', iso(c[19]), 'its date', f'FEC-{f}, line {n}')
    rec('N.pac_refund_lines', sum(int(r.split('\t')[8]) for r in cr_rows), 'refund lines of the campaign to a payee whose name holds ANTHROPIC', 'record/not_shown_refunded.tsv')
    rec('N.pac_sa16_lines', pac_back, 'the PAC\'s lines of refunds received (SA16) naming the campaign, all its saved reports', 'its saved reports')
    rec('N.lpac_usd', f'{m(lc[20]):.2f}', 'the leadership PAC\'s line of a giver who lists Anthropic PBC', f'FEC-{lf}, line {ln}')
    rec('N.lpac_date', iso(lc[19]), 'its date', f'FEC-{lf}, line {ln}')
    rec('N.lpac_employer', lc[23], 'its employer cell as filed', f'FEC-{lf}, line {ln}')
    rec('N.lpac_refund_lines', lref, 'the leadership PAC\'s refund lines to that giver, all its saved reports', 'record/not_shown_refunded.tsv')
    rec('N.lpac_through', lthrough, 'the last day its saved reports cover', 'cover lines')
    # ---- the limit page
    lp = Path(a.limits_page).read_text(encoding='utf-8').split('\n')
    keep = [i for i, t in enumerate(lp, 1) if re.search(r'Contribution limits for 2025-2026|^Individual$|^Candidate committee$|\$3,500\* per election'
                                                         r'|regardless of the year in which the election is held', t)]
    T['limit_page_lines.tsv'] = ['line_number_in_the_saved_text\ttext'] + [f'{i}\t{lp[i - 1]}' for i in keep]
    rec('L.page_sha256', sha(a.limits_body), 'the saved copy of the FEC\'s contribution limits page', 'sha256 of the saved page')
    lim = None
    for i, t in enumerate(lp):
        if t.strip() == 'Individual':
            for t2 in lp[i + 1:i + 4]:
                mm = re.match(r'\$([0-9,]+)\* per election', t2)
                if mm:
                    lim = mm.group(1).replace(',', '')
                    break
            if lim:
                break
    rec('L.limit', f'{float(lim):.2f}', 'the limit for an individual to a candidate committee, 2025-2026, per election', 'the page, first amount under Individual')
    rec('L.over', sum(1 for n, c in sa + sb if m(c[20]) > float(lim)), 'lines of the 20 over that limit', 'count of amount > L.limit')
    # ---- the conduit's lines naming the committee
    cl = ['line_number_in_the_filing\tform_type\ttransaction_id\torganization_name_as_filed\tlast_name_as_filed\tfirst_name_as_filed'
          '\tgiver_of_the_card\tdate\tamount\telection_as_filed\tmemo_or_purpose']
    cells = lambda c: [c[6], c[7], c[8]]  # noqa: E731   the filing's name cells, as filed
    nm = {f'{k[0]}|{k[1]}': f'giver {i}' for i, k in enumerate(order, 1)}
    sb28 = []
    for t in Path(a.conduit_lines).read_text(encoding='utf-8', errors='replace').split('\n'):
        if ':' not in t:
            continue
        num, _, rest = t.partition(':')
        c = rest.split(FS)
        if CAMPAIGN not in rest:
            continue
        if c[0] == 'SB28A':
            sb28.append((num, c, abs(m(c[20]))))
        if c[0] in ('SA11AI', 'SB23', 'SB28A') and len(c) > 20:
            who = c[7].upper() + '|' + c[8].upper()
            if c[0] == 'SB23':
                mm = re.search(r'Earmark of ([A-Z .\'-]+), ([A-Z]+)', '|'.join(c))
                who = f'{mm.group(1).upper()}|{mm.group(2).upper()}' if mm else ''
            g = nm.get(who, '')
            if c[0] in ('SA11AI', 'SB23') and not g:
                continue
            if c[0] == 'SA11AI':
                cl.append('\t'.join([num, c[0], c[2]] + cells(c) + [g, iso(c[19]), c[20], c[17], c[43] if len(c) > 43 else '']))
            elif c[0] == 'SB23':
                cl.append('\t'.join([num, c[0], c[2]] + cells(c) + [g, iso(c[19]), c[20], c[17], c[22]]))
    for num, c, amt in sb28:
        cl.append('\t'.join([num, c[0], c[2]] + cells(c) + [nm.get(c[7].upper() + '|' + c[8].upper(), 'a sixth giver, not of the card' if amt >= 100 else 'a giver not of the card'), iso(c[19]), f'{amt:.2f}', c[17],
                             (c[22] + ' | ' + (c[43] if len(c) > 43 else '')).strip(' |')]))
    T['conduit_lines.tsv'] = cl
    rec('K.report', 'FEC-2033365', 'the conduit\'s report for Sept. 1 to 30, 2026', 'its saved lines that name the committee')
    rec('K.sb28a_lines', len(sb28), 'its refund lines (SB28A) of gifts earmarked for this committee', 'record/conduit_lines.tsv, form SB28A')
    rec('K.sb28a_usd', f'{sum(x[2] for x in sb28):.2f}', 'the sum of those lines (the size of each line)', 'sum of the amount cell, as a size')
    rec('K.sb28a_under_100', sum(1 for x in sb28 if x[2] < 100), 'of those lines, lines under $100', 'count')
    rec('K.sb28a_largest', f'{max(x[2] for x in sb28):.2f}', 'the largest of those lines', 'maximum')
    big = [x for x in sb28 if x[2] >= 100][0]
    rec('K.sixth_refund_line', big[0], 'the line number of that largest line in the report', 'record/conduit_lines.tsv')
    rec('K.sixth_refund_date', iso(big[1][19]), 'its date', 'record/conduit_lines.tsv')
    six_rec = None
    for t in Path(a.conduit_lines).read_text(encoding='utf-8', errors='replace').split('\n'):
        num, _, rest = t.partition(':')
        c = rest.split(FS)
        if c[0] == 'SA11AI' and CAMPAIGN in rest and len(c) > 20 and c[7].upper() == big[1][7].upper() and c[8].upper() == big[1][8].upper():
            six_rec = (num, c)
    rec('K.sixth_receipt_line', six_rec[0], 'the line number of the sixth giver\'s receipt line (earmarked for this committee)', 'record/conduit_lines.tsv')
    rec('K.sixth_receipt_date', iso(six_rec[1][19]), 'its date', 'record/conduit_lines.tsv')
    rec('K.sixth_receipt_usd', six_rec[1][20], 'its amount', 'record/conduit_lines.tsv')
    cl.append('\t'.join([six_rec[0], 'SA11AI', six_rec[1][2]] + cells(six_rec[1]) + ['a sixth giver, not of the card', iso(six_rec[1][19]), six_rec[1][20], six_rec[1][17],
                         six_rec[1][43] if len(six_rec[1]) > 43 else '']))
    sixth_key = (big[1][7].upper(), big[1][8].upper())
    rec('K.sixth_lines_in_the_campaigns_reports', sum(1 for p in Path(a.campaign).glob('*.fec') for n, c in lines(p) if len(c) > 8 and key(c) == sixth_key),
        'lines of the sixth giver in the campaign\'s saved reports', 'count by name')
    CL = [dict(zip(cl[0].split('\t'), x.split('\t'))) for x in cl[1:]]
    fw = sorted({x['date'] for x in CL if x['form_type'] == 'SB23'})
    rec('K.forwarded', ';'.join(fw), 'the dates of the conduit\'s forwarding lines (SB23) of the givers\' gifts', 'record/conduit_lines.tsv, form SB23')
    rec('K.forwarded_givers', len({x['giver_of_the_card'] for x in CL if x['form_type'] == 'SB23'}), 'givers of the card with a forwarding line', 'record/conduit_lines.tsv')
    rec('K.forwarded_each', ';'.join(sorted({x['amount'] for x in CL if x['form_type'] == 'SB23'})), 'the amount of each forwarding line', 'record/conduit_lines.tsv')
    # ---- the givers' other lines at the conduit, Sept. 1 to Nov. 23, 2026
    ge = ['giver\tlast_name_as_filed_in_FEC-2023503\tfirst_name_as_filed_in_FEC-2023503\tfiling_number\tearmark_lines_for_other_committees\tother_committees\tfirst_date\tlast_date\tlines_for_this_committee\trefund_lines_SB28A_of_the_giver']
    tot = collections.Counter()
    # each giver's name cells as the campaign's report prints each (record/givers.tsv; giver 5 has no line at the conduit)
    gcell = {f'giver {i}': (by[k]['rec'][0][7], by[k]['rec'][0][8]) for i, k in enumerate(order, 1)}
    for fpath in a.conduit_other.split(','):
        fp = Path(fpath)
        per = collections.defaultdict(lambda: {'n': 0, 'com': set(), 'd': [], 'this': 0, 'ref': 0})
        for t in fp.read_text(encoding='utf-8', errors='replace').split('\n'):
            num, _, rest = t.partition(':')
            c = rest.split(FS)
            if len(c) < 21 or c[0] not in ('SA11AI', 'SB28A'):
                continue
            g = nm.get(c[7].upper() + '|' + c[8].upper())
            if not g:
                continue
            if c[0] == 'SB28A':
                per[g]['ref'] += 1
            elif CAMPAIGN in rest:
                per[g]['this'] += 1
            else:
                per[g]['n'] += 1
                mm = re.search(r'\((C\d{8})\)', rest)
                per[g]['com'].add(mm.group(1) if mm else rest[-40:])
                per[g]['d'].append(c[19])
        for g in sorted(nm.values()):
            x = per[g]
            ge.append('\t'.join(map(str, [g, *gcell.get(g, ('', '')), fp.stem.split('.')[0], x['n'], len(x['com']), iso(min(x['d'])) if x['d'] else '',
                                          iso(max(x['d'])) if x['d'] else '', x['this'], x['ref']])))
            tot[(g, 'n')] += x['n']
            tot[(g, 'ref')] += x['ref']
    T['conduit_givers_elsewhere.tsv'] = ge
    with_lines = [g for g in nm.values() if tot[(g, 'n')] > 0]
    rec('E.givers_with_other_lines', len(with_lines), 'givers of the card with earmark lines for other committees in the conduit\'s three reports', 'record/conduit_givers_elsewhere.tsv')
    rec('E.fewest_other_lines', min(tot[(g, 'n')] for g in with_lines), 'the fewest such lines of one giver', 'record/conduit_givers_elsewhere.tsv')
    rec('E.most_other_lines', max(tot[(g, 'n')] for g in with_lines), 'the most such lines of one giver', 'record/conduit_givers_elsewhere.tsv')
    rec('E.refund_lines', sum(tot[(g, 'ref')] for g in nm.values()), 'refund lines (SB28A) of the givers of the card in those reports', 'record/conduit_givers_elsewhere.tsv')
    # ---- the base rate
    br = dict(t.split('\t') for t in (Path(a.base_rate) / 'base_rate_summary.tsv').read_text(encoding='utf-8').split('\n')[1:] if t)
    for k, i in (('committees_listed', 'B.committees'), ('filings_read', 'B.filings'), ('committees_with_a_giver_who_lists_anthropic', 'B.with_giver'),
                 ('committees_with_a_refund_line_to_such_a_giver', 'B.with_refund'), ('refund_lines_to_such_givers', 'B.lines'),
                 ('refund_usd_to_such_givers', 'B.usd'), ('committees_with_a_whole_gift_refunded', 'B.whole_committees'),
                 ('givers_with_the_whole_gift_refunded', 'B.whole_givers'), ('committees_with_five_or_more_whole_gifts_refunded', 'B.five'),
                 ('those_committees', 'B.five_which')):
        rec(i, br[k], k.replace('_', ' '), f'record/base_rate_summary.tsv, row {k}')
    for fn in ('base_rate_files_read.tsv', 'base_rate_by_committee.tsv', 'base_rate_refund_lines.tsv', 'base_rate_whole_gifts.tsv', 'base_rate_summary.tsv'):
        T[fn] = (Path(a.base_rate) / fn).read_text(encoding='utf-8').rstrip('\n').split('\n')
    bc = [t.split('\t') for t in T['base_rate_by_committee.tsv'][1:]]
    rec('B.this_lines', [r[5] for r in bc if r[0] == CAMPAIGN][0], 'this campaign\'s refund lines to such givers, in the base rate', 'record/base_rate_by_committee.tsv')
    rl = [t.split('\t') for t in T['base_rate_refund_lines.tsv'][1:]]
    five_names = {f'{k[0]}, {k[1]}' for k in order}
    el = [r for r in rl if r[0] != CAMPAIGN and r[5] in five_names]
    rec('B.card_givers_refund_lines_elsewhere', len(el), 'refund lines to givers of the card at other committees, in the base rate', 'record/base_rate_refund_lines.tsv')
    rec('B.card_givers_refund_usd_elsewhere', f'{sum(float(r[7]) for r in el):.2f}', 'the sum of those lines', 'record/base_rate_refund_lines.tsv')
    rec('B.card_givers_with_refunds_elsewhere', len({r[5] for r in el}), 'givers of the card with such a line', 'record/base_rate_refund_lines.tsv')
    rec('B.this_whole', [r[7] for r in bc if r[0] == CAMPAIGN][0], 'givers at this campaign with the whole gift refunded', 'record/base_rate_by_committee.tsv')
    rec('B.whole_elsewhere', ';'.join(f'{r[0]}:{r[7]}' for r in bc if r[0] != CAMPAIGN and int(r[7]) > 0), 'other committees with a whole gift refunded, and how many givers', 'record/base_rate_by_committee.tsv')
    rec('B.most_lines_elsewhere', max(int(r[5]) for r in bc if r[0] != CAMPAIGN), 'the most refund lines to such givers at any other committee', 'record/base_rate_by_committee.tsv')
    rec('B.lpac_listed', 'yes' if any(r[0] == LPAC for r in bc) else 'no', 'the leadership PAC is among the committees of the base rate', 'record/base_rate_by_committee.tsv')
    out.mkdir(parents=True)
    for fn, rows in T.items():
        (out / fn).write_text('\n'.join(rows) + '\n', encoding='utf-8')
    with open(out / 'record.tsv', 'w', encoding='utf-8') as f:
        f.write('id\tvalue\twhat\thow\n')
        for r in R:
            f.write('\t'.join(x.replace('\t', ' ') for x in r) + '\n')
    print(f'make_record: {len(T)} tables, {len(R)} rows of record.tsv')


if __name__ == '__main__':
    main()
