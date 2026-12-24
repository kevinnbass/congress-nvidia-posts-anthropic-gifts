#!/usr/bin/env python3
"""Reads the spots of each station invoice, one row a spot. A reader does not need it: the result stands in record/stations/spots_read.tsv.
    python3 -I -B build/read_spots.py FOLDER_OF_PDF_FILES OUTPUT_FOLDER       (needs pdftotext; each file is named DOCUMENT_ID.pdf, from the address in tables/tv_documents.tsv)
First count: the lines of the page (pdftotext -layout), one pattern for each kind of invoice. A line with a day and no clock time did not run and is no spot; it is counted apart.
Second count: the words in reading order (pdftotext -raw), no lines and no patterns: every ad code with a clock time near it is one spot, its day is the last day printed before it.
Five invoices are scans without text; their spots were read by eye and stand in build/spots_read_by_eye.txt."""
import csv, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
DATE = r'(\d{1,2})[/-](\d{1,2})[/-](?:20)?26'
CLK = r'(\d{1,2}):(\d\d)(?::\d\d)?\s*([AaPp])\.?[Mm]\.?'
WD = r'(M|Tu|W|Th|F|Sa|Su)'
SP = re.compile(r'\s+')
A = re.compile(r'^(.*?)\s' + WD + r'\s+' + DATE + r'\s+:(\d\d)\s+' + CLK + r'\s+(PFA\w+)\s+\$([\d,]+\.\d\d)')
B = re.compile(r'^\s*(\d+)\s+(\S+)\s+' + WD + r'\s+' + DATE + r'\s+' + CLK + r'\s+(\S.*)$')
C = re.compile(DATE + r'\s+' + CLK + r'\s+\(\w\w\)\s+00:(\d\d)\s+(.*?)\s*(PFA\w+)\s+\$([\d,]+\.\d\d)')
AFF = re.compile(r'^' + DATE + r'\s+\w+day\s+(\S+)\s+(.*?)\s{2,}(.*?)\s+(\d\d):(\d\d)([ap])m\s+(PFA\w+).*?00:(\d\d)\s+\d+\s+(\w+)\s+\$([\d,]+\.\d\d)')
COM = re.compile(r'^\s*' + DATE + r'\s+(\S+)\s+(.*?)\s+' + CLK + r'\s+(PFA\w+)\s+(\d+)\s+(\d+)\s+\$([\d,]+\.\d\d)\s*(.*)$')
SPE = re.compile(r'^\s*(\d+)\s+(BR[A-Z]{2}\S*.*?)\s+(\d{4})\s+([A-Z0-9]{2,5})\s+' + DATE + r'\s+(\d\d:\d\d)\s*([AP]M)?\s+(PFA\w+)\s+(.*)$')
ORDER_LINE = re.compile(r'^\s*' + DATE + r'\s+' + DATE + r'\s+(\d+)\s.*?\s([A-Z0-9]{2,5})\s+(BR\w\w)\s+(\d{4})\s+\d+\s+\d+\s+([\d,.]+)\s+([\d,.]+)\s*$')
WEEK = re.compile(r'^\s*(?:Weeks:\s+)?' + DATE + r'\s+' + DATE + r'\s+\S{7}\s+\d+\s+\$([\d,.]+)')
NOT_RUN = re.compile(r'\d\d/\d\d/26(?!.*\d:\d\d [AP]M\s+PFA).*\s:00\s.*\$|\spreempt\s', re.I)
sq = lambda s: SP.sub(' ', s).strip()


def t24(h, m, a):
    return f'{int(h) % 12 + (12 if a.lower() == "p" else 0):02d}:{m}'


def text(pdf, how):
    t = subprocess.run(['pdftotext', how, pdf, '-'], capture_output=True).stdout.decode('utf-8', 'replace')
    return re.sub('[\ue000-\uf8ff]', '', t).replace('\f', '\n')


def first(t):
    L, out, prog, week, per_line = t.split('\n'), [], '', '', {}
    day = lambda a, b: f'2026-{int(a):02d}-{int(b):02d}'
    for i, l in enumerate(L):
        m = A.match(l)
        if m:
            pre, wd, a, b, n, h, mi, ap, code, rate = m.groups()
            w = [x for x in re.split(r'\s{2,}', pre.strip()) if x]
            out.append((day(a, b), t24(h, mi, ap), ' '.join(w[1:2]) or prog, rate, code, w[0] if w else '', re.sub(r'\s*\d+$', '', sq(l[m.end():]))))
            continue
        m = B.match(l)
        if m:
            _, ch, wd, a, b, h, mi, ap, rest = m.groups()
            block = rest
            for x in L[i + 1:i + 5]:
                if B.match(x) or re.search(r'Weeks:|Spots:|^\s*\d+\s+' + DATE, x):
                    break
                block += '   ' + x.strip()
            rate = re.search(r'\$([\d,]+\.\d\d)', rest) or re.search(r'\$([\d,]+\.\d\d)', block)
            out.append((day(a, b), t24(h, mi, ap), sq(re.split(r'\s{2,}|\s+:30', rest.strip())[0]), rate[1] if rate else week, re.search(r'PFA\w+', block)[0], ch, '' if rate else 'rate taken from the line of the week'))
            continue
        m = WEEK.match(l)
        if m:
            week = m.groups()[-1]
        m = C.search(l)
        if m:
            a, b, h, mi, ap, n, p, code, rate = m.groups()
            out.append((day(a, b), t24(h, mi, ap), sq(p), rate, code, '', sq(l[m.end():])))
            continue
        m = AFF.match(l)
        if m:
            a, b, net, zone, p, h, mi, ap, code, n, st, rate = m.groups()
            out.append((day(a, b), t24(h, mi, ap), sq(p), rate, code, net + ' / ' + sq(zone), st))
            continue
        m = COM.match(l)
        if m:
            a, b, net, zone, h, mi, ap, code, n, line, rate, flag = m.groups()
            out.append((day(a, b), t24(h, mi, ap), 'no program printed; line ' + line, rate, code, net + ' / ' + sq(zone), sq(flag)))
            continue
        m = SPE.match(l)
        if m:
            line, reg, sysc, net, a, b, hm, ap, code, rest = m.groups()
            ap = ap or re.search(r'\b([AP]M)\b', L[i + 1])[1]
            c = re.search(r'^(.*?)\s{2,}30\s+([\d,]+\.\d\d)\s*$', rest)
            assert not c or c[2] == per_line[line], (line, c[2], per_line[line])
            out.append((day(a, b), t24(hm[:2], hm[3:], ap), sq(c[1]) if c else sq(re.sub(r'\s{2,}30\s*$', '', rest)), per_line[line], code, net + ' / ' + sq(reg) + ' ' + sysc, 'line ' + line + ('' if c else '; charge taken from the order line, none stands beside the row')))
            continue
        m = ORDER_LINE.match(l)
        if m:
            per_line[m.groups()[4]] = m.groups()[-2]
        m = re.match(r'^\s*\d+\s+\S+(?: \S+)?\s{2,}(\S.*?)\s{2,}\S.*$', l)
        if m and not re.search(r'\d\d/\d\d/\d\d', l):
            prog = sq(m[1])
    return out, sum(bool(NOT_RUN.search(l)) for l in L)


def second(t):
    w, n, days, d = t.split(), 0, [], None
    for i, x in enumerate(w):
        m = re.fullmatch(r'(\d\d?)[/-](\d\d?)[/-](?:20)?26', x)
        if m:
            d = f'2026-{int(m[1]):02d}-{int(m[2]):02d}'
        if re.match(r'PFA(?:26)?[A-Z]+\d*TV01H?$', x) and any(re.match(r'\d\d?:\d\d', y) for y in w[max(0, i - 22):i + 12]):
            n += 1
            days.append(d)
    return n, min(days, default=''), max(days, default='')


def printed(t):
    g = lambda p: (re.search(p, t) or ['', ''])[1]
    n = g(r'(?:Aired Spots|Total Spots|Grand Total)\s+(\d+)\b') or g(r'EY\d+\s+New York\s+TV\s+\$[\d,.]+\s+\d+\s+(\d+)') or g(r'Order FL\d+ Sub Total \((\d+)\)')
    if not n and 'Total Spots' in t:  # the number stands one line lower
        n = g(r'Total Spots\s*\n.*?\)\s+(\d+)\s*\n')
    gross = g(r'Gross Total\s+\$([\d,]+\.\d\d)') or g(r'Gross Regular Price if paying by credit card:\s+\$([\d,]+\.\d\d)') or g(r'Gross Advertising Total\s+\$([\d,]+\.\d\d)') or g(r'Advertising Total\s+([\d,]+\.\d\d)') or g(r'Grand Total\s+\d+\s+\$([\d,]+\.\d\d)')
    return n, gross, g(r'Gross Cash Discount Price[^$]*\$([\d,]+\.\d\d)'), g(r'(?:Invoice|Inv) #\s+([A-Z]{0,2}\d\S+)') or g(r'INVOICE NO\..*\n+\s*(EY\d+)') or g(r'INVOICE NUMBER\s+(\d+)')


def main(pdfs, out):
    with open(os.path.join(ROOT, 'tables', 'tv_documents.tsv'), encoding='utf-8', newline='') as f:
        docs = [r for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE) if r['kind'] == 'invoice' or 'affidavit' in r['kind']]
    eye, seen = {}, {}
    for l in open(os.path.join(HERE, 'spots_read_by_eye.txt'), encoding='utf-8'):
        if l.startswith('printed|'):
            _, st, no, n, gross = l.strip().split('|')
            seen[st] = (n, gross, '', no)
        elif not l.startswith('#'):
            st, p, rate, ds = l.rstrip('\n').split('|')
            for x in ds.split(','):
                d, h, mi, a = re.fullmatch(r'(\d+) (\d+):(\d\d)([ap])', x).groups()
                eye.setdefault(st, []).append((f'2026-07-{int(d):02d}', t24(h, mi, a), p, f'{int(rate)}.00', 'PFAMOSENTV01H', st, ''))
    s, c = [], []
    for r in docs:
        u = r['document_id']
        pdf = os.path.join(pdfs, u + '.pdf')
        t = text(pdf, '-layout')
        if len(t.strip()) < 300:
            got, off, two, pr, how = eye[r['station']], '', ('', '', ''), seen[r['station']], 'by eye, a scan without text (Claude Opus 5.6, an AI model)'
        else:
            (got, off), two, pr, how = first(t), second(text(pdf, '-raw')), printed(t), "a program, from the paper's text"
        c.append([u, pr[3], pr[0], pr[1].replace(',', ''), pr[2].replace(',', ''), two[0], two[1], two[2], off, how])
        s += [[u, *x[:3], x[3].replace(',', ''), *x[4:]] for x in got]
    for n, head, rs in (('spots_read.tsv', 'document_id day clock_time program_or_line_as_printed rate_usd ad_code channel_network_or_zone printed_beside_it', s),
                        ('invoices_counted_again.tsv', 'document_id invoice_no_printed spots_printed gross_printed cash_price_printed ad_codes_counted second_count_first_day second_count_last_day lines_that_did_not_run how_read', c)):
        with open(os.path.join(out, n), 'w', encoding='utf-8', newline='') as f:
            f.write('\t'.join(head.split()) + '\n' + ''.join('\t'.join(map(str, r)) + '\n' for r in rs))
    print(len(s), 'spots of', len(c), 'papers')


if __name__ == '__main__':
    main(*sys.argv[1:3])
