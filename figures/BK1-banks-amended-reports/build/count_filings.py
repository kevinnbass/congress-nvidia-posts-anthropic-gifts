"""Counts everything the Banks card draws from the Federal Election Commission's daily electronic filing archive (the daily zip files and
an index of them, index.sqlite with a table filings: file_number, day, form_type, filer_id, name, cov_from, cov_through, amend_flag, amends),
and writes the tables of record/ into a new folder. One member of a zip is opened at a time; fields are split by the byte 0x1C; on a
Schedule A line the transaction id is field 3, the giver's last and first name 8 and 9, the election 18, the date 20, the amount 21, the
employer 24, the occupation 25, the memo code 43 and the memo text 44 (counted from 1).

THE TWO RULES (LIMITS.md states them in the same words; build/check.py tests that the two agree):
  The cell as both rules read it: outer spaces off, quotation marks at either end off and outer spaces off again, in that order; upper case.
  A1, Anthropic as the employer: the employer cell, read so, holds ANTHROPIC with no letter directly on either side of it.
  A2, another named employer: the employer cell, read so and with any run of periods and spaces at its end taken off, is not empty, does
     not hold REQUESTED, is not Anthropic by A1, and is none of N/A, NA, NONE, NOT EMPLOYED, RETIRED, SELF, SELF EMPLOYED, SELF-EMPLOYED,
     UNEMPLOYED, HOMEMAKER.
  "INFORMATION REQUESTED": the employer cell, read so, holds REQUESTED.

Writes: lines_first_filed_and_amended.tsv, other_lines_changed.tsv, lines_in_the_two_reports.tsv, refunds_schedule_b.tsv,
report_2025_q3_lines.tsv, base_rate_counts.tsv, software_split.tsv (by the filing software the newest amendment's header names, field 4
of the HDR record), text_notes.tsv (the text notes (TEXT records) of the two first-filed reports and their amendments, whole, with the
line of the filing that holds each, its words and its sha256; and of FEC-1920284 and FEC-2025003, which carry none),
rule_a1_cells.tsv and rule_a2_cells.tsv (the two rule tables: the cells each rule decides, with their lines and the decision),
jfc_shares.tsv (the memo receipts by which the committees that share the 3 joint gifts report their shares), jfc_transfers.tsv (the
joint committee's transfers of June 24, 2026, Schedule B line 22 of FEC-2011598), named_to_a_list_word.tsv (lines first filed with another
named employer, or with Anthropic, whose employer cell in the newest amendment is a word of the list of rule A2 or empty), searches.tsv
(what was searched for each negative the card and LIMITS.md state, how many items, what was found, and a control), text_notes_by_report.tsv,
amount_by_kind.tsv and covers.tsv. The base rate takes its committees from the study's gift table (data/money/frozen_employee_gifts.tsv:
filing_committee_id, committee_as_filed_id, donor_filing_committee_id) and its reports from the amended reports on Form 3 or Form 3X
(form types F3A and F3XA) of those committees; a Schedule A line of fewer than 25 fields is not read.
Usage: python3 -I -B build/count_filings.py --archive <folder of the daily zips and index.sqlite> --gifts <frozen_employee_gifts.tsv> --out <new folder>
Refuses a file that exists; removes nothing."""
import argparse, collections, csv, datetime, hashlib, os, re, sqlite3, sys, zipfile
from decimal import Decimal

FS = '\x1c'
IR = 'INFORMATION REQUESTED'
NOT_NAMED = {'N/A', 'NA', 'NONE', 'NOT EMPLOYED', 'RETIRED', 'SELF', 'SELF EMPLOYED', 'SELF-EMPLOYED', 'UNEMPLOYED', 'HOMEMAKER'}
# the third kind of near cell of rule_a2_cells.tsv: a cell that, read as the rule reads it, is exactly one of these (counted as named)
FIXED_NEAR = ['NOT-EMPLOYED', 'RETIREE', 'MYSELF', 'HOME MAKER', 'DISABLED', 'STUDENT', 'REFUSED', 'UNKNOWN', 'NULL', 'NOT APPLICABLE']
# the examples of rule_a2_cells.tsv's fourth group: cells counted as named that give a non-answer in other words
EXAMPLES = ['NO EMPLOYER', 'BEST EFFORTS MADE', 'N.A', 'NONE--']
PAIRS = [('BANKS FOR SENATE', 'C00577999', '1994865', '2011599'), ('BANKS VICTORY FUND', 'C00734913', '1994622', '2011598')]
WORD = 'ANTHROPIC'


def read_as_the_rules_read(cell):
    """Outer spaces off, quotation marks at either end off, outer spaces off again; upper case."""
    return cell.strip().strip('"').strip().upper()


def anthropic(cell):
    """A1: the cell, read so, holds ANTHROPIC with no letter directly on either side of it."""
    b = read_as_the_rules_read(cell)
    i = b.find(WORD)
    while i >= 0:
        if not b[i - 1:i].isalpha() and not b[i + len(WORD):i + len(WORD) + 1].isalpha():
            return True
        i = b.find(WORD, i + 1)
    return False


def without_final_period(cell):
    """The cell read as the rules read it, with any run of periods and spaces at its end taken off."""
    return re.sub(r'[.\s]+$', '', read_as_the_rules_read(cell))


def named(cell):
    """A2: the cell, read so and with any run of periods and spaces at its end taken off, is not empty, holds no REQUESTED, is not Anthropic
    by A1, is not a NOT_NAMED word."""
    b = without_final_period(cell)
    return b != '' and 'REQUESTED' not in b and not anthropic(cell) and b not in NOT_NAMED


def requested(cell):
    return 'REQUESTED' in read_as_the_rules_read(cell)


def amount(s):
    try:
        return Decimal(s.strip().strip('"') or '0')
    except Exception:
        return Decimal(0)


def within_two_letters(cell):
    """True when the cell holds the letters ANTHROPIC anywhere, or a word of it (or its letters run together) is at most two letters
    (an insertion, a deletion, a substitution or two neighbours swapped) from ANTHROPIC."""
    b = read_as_the_rules_read(cell)
    if WORD in b:
        return True
    words = set(re.findall(r'[A-Z]+', b))
    run = re.sub(r'[^A-Z]', '', b)
    if len(run) <= len(WORD) + 4:
        words.add(run)
    return any(abs(len(w) - len(WORD)) <= 2 and distance(w, WORD) <= 2 for w in words)


def distance(a, b):
    """Edit distance with neighbour swaps (optimal string alignment)."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', required=True)
    ap.add_argument('--gifts', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    Z, OUT = a.archive, a.out
    os.makedirs(OUT, exist_ok=True)
    names = ['lines_first_filed_and_amended.tsv', 'other_lines_changed.tsv', 'lines_in_the_two_reports.tsv', 'refunds_schedule_b.tsv',
             'report_2025_q3_lines.tsv', 'base_rate_counts.tsv', 'software_split.tsv', 'text_notes.tsv',
             'rule_a1_cells.tsv', 'rule_a2_cells.tsv', 'jfc_shares.tsv', 'searches.tsv',
             'text_notes_by_report.tsv', 'amount_by_kind.tsv', 'covers.tsv', 'jfc_transfers.tsv', 'named_to_a_list_word.tsv']
    for n in names:
        if os.path.exists(os.path.join(OUT, n)):
            sys.exit(f'count_filings.py: {n} exists in {OUT}')
    db = sqlite3.connect('file:' + os.path.join(Z, 'index.sqlite') + '?mode=ro', uri=True)
    day_of = dict(db.execute('select file_number, day from filings'))
    cname = {}
    for fid, nm in db.execute('select filer_id, name from filings order by day, file_number'):
        cname.setdefault(fid, nm)

    def lines(fn):
        with zipfile.ZipFile(os.path.join(Z, day_of[int(fn)] + '.zip')) as z:
            return [l.rstrip('\r') for l in z.read(f'{fn}.fec').decode('latin-1').split('\n')]

    def software(fn):
        for l in lines(fn)[:3]:
            f = l.split(FS)
            if f[0].upper().startswith('HDR') and len(f) > 3:
                return f[3].strip().upper()
        return ''

    SHORT = {}

    def sched_a(fn, first_only=True):
        """The Schedule A lines of a filing of 25 fields or more, by transaction id; the lines of fewer fields are counted in SHORT, not read."""
        out = {}
        SHORT[fn] = collections.Counter()
        for i, l in enumerate(lines(fn), 1):
            f = l.split(FS)
            if f[0][:2] == 'SA' and len(f) <= 24:
                SHORT[fn][len(f)] += 1
            if f[0][:2] == 'SA' and len(f) > 24:
                if f[2] in out and not first_only:
                    sys.exit(f'transaction id twice in {fn}')
                out.setdefault(f[2], (i, f, l))
        return out

    def amendments_of(fn):
        return [r[0] for r in db.execute("select file_number from filings where cast(amends as text) = ? order by day, file_number", (str(fn),))]

    def w(name, header, rows, about=()):
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as fh:
            for line in about:
                fh.write('# ' + line + '\n')
            fh.write('\t'.join(header) + '\n')
            for r in rows:
                cells = [str(c).replace('\t', ' ') for c in r]
                if len(cells) != len(header):
                    sys.exit(f'count_filings.py: a row of {name} has {len(cells)} cells under {len(header)} names')
                fh.write('\t'.join(cells) + '\n')

    shown = lambda l: l.replace(FS, '|')  # noqa: E731
    L1, L2, L3 = [], [], []
    TWO = {}
    for name, cid, o, n in PAIRS:
        O, A = sched_a(o, False), sched_a(n, False)
        TWO[o], TWO[n] = O, A
        both = set(O) & set(A)
        nm = an = nm_ir = an_ir = 0
        for t in sorted(O, key=lambda t: (O[t][1][19], t)):
            i, f, l = O[t]
            if anthropic(f[23]):
                j, g, m = A.get(t, ('', None, ''))
                L1.append([name, cid, f'FEC-{o}', i, f'FEC-{n}', j, f[0], t, f[17], f[19], f[20], f[42], f[43], f[23], g[23] if g else '(not in the amendment)',
                           f[24], g[24] if g else '', shown(l), shown(m)])
            if t not in both:
                continue
            ea = A[t][1][23]
            if anthropic(f[23]):
                an += 1
                an_ir += read_as_the_rules_read(ea) == IR
            elif named(f[23]):
                nm += 1
                nm_ir += read_as_the_rules_read(ea) == IR
            eo_, ea_ = read_as_the_rules_read(f[23]), read_as_the_rules_read(ea)
            if eo_ != ea_ and not anthropic(f[23]) and (ea_ == IR or eo_ == IR):
                L2.append([name, cid, f'FEC-{o}', i, f'FEC-{n}', A[t][0], f[0], t, 'to ' + IR if ea_ == IR else 'from ' + IR, f[19], f[20], f[23], ea,
                           shown(l), shown(A[t][2])])
        changed = [t for t in both if O[t][1] != A[t][1]]
        alone = [t for t in changed if [k for k in range(max(len(O[t][1]), len(A[t][1]))) if O[t][1][k:k + 1] != A[t][1][k:k + 1]] == [23]]
        ir_first = [t for t in O if read_as_the_rules_read(O[t][1][23]) == IR]
        ir_given = [t for t in ir_first if t in A and named(A[t][1][23])]
        L3.append([name, cid, f'FEC-{o}', f'FEC-{n}', len(O), len(A), len(both), nm, nm_ir, an, an_ir, len(set(A) - set(O)), len(set(O) - set(A)),
                   len(changed), len(alone), len(ir_first), len(ir_given)])
    w(names[0], ['committee', 'committee_id', 'first_filed_report', 'line_no', 'amended_report', 'amended_line_no', 'schedule_line', 'transaction_id',
                 'election', 'date', 'amount', 'memo_code', 'memo_text', 'employer_first_filed', 'employer_amended', 'occupation_first_filed',
                 'occupation_amended', 'first_filed_line_as_printed_fields_split_by_bar', 'amended_line_as_printed_fields_split_by_bar'], L1)
    w(names[1], ['committee', 'committee_id', 'first_filed_report', 'line_no', 'amended_report', 'amended_line_no', 'schedule_line', 'transaction_id',
                 'change', 'date', 'amount', 'employer_first_filed', 'employer_amended', 'first_filed_line_as_printed_fields_split_by_bar',
                 'amended_line_as_printed_fields_split_by_bar'], L2)
    w(names[2], ['committee', 'committee_id', 'first_filed_report', 'amended_report', 'schedule_a_lines_first_filed', 'schedule_a_lines_amended',
                 'lines_in_both_by_transaction_id', 'first_filed_with_another_named_employer', 'of_these_named_now_INFORMATION_REQUESTED',
                 'first_filed_with_ANTHROPIC', 'of_these_anthropic_now_INFORMATION_REQUESTED', 'lines_in_the_amendment_only', 'lines_in_the_first_filed_report_only',
                 'lines_in_both_with_any_field_changed', 'of_them_the_employer_alone', 'first_filed_with_INFORMATION_REQUESTED',
                 'of_these_a_named_employer_in_the_amendment'], L3)
    CV = []
    for fn in (1994865, 2011599, 1994622, 2011598, 1994594, 2003781, 2000379, 2000421):
        ls = lines(fn)
        cv = [x.strip().strip('"') for x in ls[1].split(FS)]
        tl, tf = (cv[16], cv[17]) if cv[0].startswith('F3X') else (cv[17], cv[18])
        CV.append([f'FEC-{fn}', cv[0], cv[1], cv[2], software(fn), tl, tf, cv[4]])
    w(names[14], ['report', 'form', 'committee_id', 'committee', 'software_named_by_the_header', 'treasurer_last_name', 'treasurer_first_name',
                  'street_on_the_cover'], CV)

    givers = {(r[17].split('|')[7].strip().upper(), r[17].split('|')[8].strip().upper()) for r in L1}
    of_giver = lambda f: (f[7].strip().upper(), f[8].strip().upper()) in givers or (f[8].strip().upper(), f[7].strip().upper()) in givers  # noqa: E731
    R = []
    for fn, day, form, fid, cf, ct in db.execute("select file_number, day, form_type, filer_id, cov_from, cov_through from filings where filer_id in "
                                                 "('C00577999','C00734913') and form_type like 'F3%' and cov_from >= '20260401' order by filer_id, cov_from, file_number"):
        raw = lines(fn)
        ls = [l.split(FS) for l in raw]
        cover = ls[1]
        sb = [f for f in ls if f[0][:2] == 'SB' and len(f) > 22]
        to_g = [f for f in sb if of_giver(f)]
        rf = [f for f in sb if f[0].startswith('SB28') or 'REFUND' in FS.join(f[22:24]).upper()]
        sa = [(i, f) for i, f in enumerate(ls, 1) if f[0][:2] == 'SA' and len(f) > 24]
        neg = [(i, f) for i, f in sa if amount(f[20]) < 0]
        sa_g = [(i, f) for i, f in sa if of_giver(f)]
        new_g = [(i, f) for i, f in sa_g if fn not in (1994865, 2011599, 1994622, 2011598)]
        R.append([fid, f'FEC-{fn}', day, form, cf, cover[14] if cover[0].startswith('F3X') else cover[16], len(sb), len(to_g), len(rf),
                  '; '.join(f'{f[0]} {f[7]} {f[8]} {f[19]} {f[20]} {f[22]}' for f in rf), len(neg), sum(1 for i, f in neg if of_giver(f)), len(sa_g),
                  '; '.join(f'line {i}: {f[0]} {f[19]} {f[20]} employer {f[23]} occupation {f[24]}' for i, f in new_g)])
    w(names[3], ['committee_id', 'report', 'filed_day', 'form', 'coverage_from', 'coverage_through_on_the_cover', 'schedule_b_lines',
                 'lines_to_the_seven_givers', 'refund_lines', 'refund_lines_as_printed', 'schedule_a_lines_below_zero',
                 'of_them_of_the_seven_givers', 'schedule_a_lines_of_the_seven_givers', 'those_lines_outside_the_two_reports_and_their_amendments'], R)

    q = [[1920284, i, f[0], f[2], f[17], f[19], f[20], f[23], f[24], shown(l)] for i, l in enumerate(lines(1920284), 1)
         for f in [l.split(FS)] if f[0][:2] == 'SA' and len(f) > 24 and anthropic(f[23])]
    amends = db.execute("select count(*) from filings where cast(amends as text) = '1920284'").fetchone()[0]
    w(names[4], ['report', 'line_no', 'schedule_line', 'transaction_id', 'election', 'date', 'amount', 'employer', 'occupation',
                 'line_as_printed_fields_split_by_bar'], q)

    # ---- the base rate, the software split and the two rule tables: one pass over every amended report of the study's committees
    ids = set()
    with open(a.gifts, encoding='utf-8', newline='') as fh:
        for r in csv.DictReader(fh, delimiter='\t'):
            for k in ('filing_committee_id', 'committee_as_filed_id', 'donor_filing_committee_id'):
                if r[k].startswith('C'):
                    ids.add(r[k])
    am = [(fid, fn, day, am_) for fn, day, fid, am_ in db.execute(
        "select file_number, day, filer_id, amends from filings where amend_flag='A' and form_type in ('F3A','F3XA')") if fid in ids]
    by_orig = collections.defaultdict(list)
    skipped = 0
    for fid, fn, day, am_ in am:
        try:
            o = int(am_)
        except (TypeError, ValueError):
            skipped += 1
            continue
        if o not in day_of:
            skipped += 1
            continue
        by_orig[(fid, o)].append((day, fn))
    C, D = collections.Counter(), collections.Counter()
    comm, comm_a = set(), set()
    SW = collections.defaultdict(collections.Counter)
    sw_comm, sw_comm_a = collections.defaultdict(set), collections.defaultdict(set)
    sw_comm_ir = collections.defaultdict(set)
    banks = {c for _, c, _, _ in PAIRS}
    two = {int(o) for _, _, o, _ in PAIRS}
    LW = collections.defaultdict(collections.Counter)
    LWc = collections.defaultdict(set)
    first_compared, amended_compared = [], []
    CODES = collections.Counter()

    def kind_of_report(code):
        """The kind of report its cover's report code names (field 12 of a Form 3 cover, field 10 of a Form 3X cover)."""
        c = code.strip().upper()
        return ('quarterly or year-end' if c in ('Q1', 'Q2', 'Q3', 'YE') else 'monthly' if re.fullmatch(r'M[0-9]+', c) else
                'pre-election' if c.startswith('12') else 'post-election' if c.startswith('30') else 'mid-year' if c in ('MY', 'MYE') else 'other')
    AU1 = collections.defaultdict(lambda: {'lines': 0, 'committees': set(), 'reports': set(), 'found': 0, 'changed': 0, 'either': 0})
    AU2 = collections.defaultdict(lambda: {'lines': 0, 'committees': set(), 'found': 0, 'to_ir': 0, 'two': 0})
    near_cache = {}

    def near(cell):
        if cell not in near_cache:
            near_cache[cell] = within_two_letters(cell)
        return near_cache[cell]
    for (fid, o), lst in sorted(by_orig.items()):
        lst.sort()
        O = {t: v[1] for t, v in sched_a(o).items()}
        first_compared.append(o)
        amended_compared += [fn for _, fn in lst]
        cv0 = lines(o)[1].split(FS)
        CODES[cv0[9] if cv0[0].strip('"').upper().startswith('F3X') else cv0[11]] += 1
        comm.add(fid)
        As = []
        for day, fn in lst:
            A = {t: v[1] for t, v in sched_a(fn).items()}
            As.append(A)
            C['reports'] += 1
            for t, f in O.items():
                if t not in A:
                    continue
                ea = A[t][23]
                C['matched'] += 1
                if anthropic(f[23]):
                    C['anth'] += 1
                    C['anth kept'] += anthropic(ea)
                elif named(f[23]):
                    C['named'] += 1
                    C['named to requested'] += requested(ea)
                    C['named to requested, ' + ('banks' if fid in banks else 'others')] += requested(ea)
        newest = As[-1]
        sw = software(lst[-1][1])
        sw_comm[sw].add(fid)
        side = 'banks' if fid in banks else 'others'
        for t, f in O.items():
            g = newest.get(t)
            found_any = any(t in A for A in As)
            ir_any = any(t in A and requested(A[t][23]) for A in As)
            now_ir = g is not None and requested(g[23])
            if g is not None and (anthropic(f[23]) or named(f[23])):
                wd = without_final_period(g[23])
                if wd == '' or wd in NOT_NAMED:
                    grp = 'CAMPAIGN MANAGER 360' if sw == 'CAMPAIGN MANAGER 360' else 'OTHER SOFTWARE'
                    kd = 'anthropic' if anthropic(f[23]) else 'named'
                    for key in ((grp, wd or '(empty)'), (grp, 'ALL'), ('ALL', wd or '(empty)'), ('ALL', 'ALL')):
                        LW[key][kd] += 1
                        LW[key][kd + ', ' + side] += 1
                        LWc[key].add(fid)
            if anthropic(f[23]):
                sw_comm_a[sw].add(fid)
                SW[sw]['anthropic'] += 1
                SW[sw]['anthropic found again'] += found_any
                SW[sw]['anthropic to IR'] += now_ir
                SW[sw]['anthropic to IR, ' + side] += now_ir
                D['distinct'] += 1
                comm_a.add(fid)
                D['not in newest' if g is None else 'kept' if anthropic(g[23]) else 'requested' if requested(g[23]) else 'other'] += 1
            elif named(f[23]):
                SW[sw]['named'] += 1
                SW[sw]['named found again'] += found_any
                SW[sw]['named to IR'] += now_ir
                SW[sw]['named to IR, ' + side] += now_ir
                SW[sw]['named to IR in any amendment, ' + side] += ir_any
                if ir_any and side == 'others':
                    sw_comm_ir[sw].add(fid)
            for col, cell in (('employer', f[23]), ('occupation', f[24])):
                if near(cell):
                    r = AU1[(col, cell)]
                    r['lines'] += 1
                    r['committees'].add(fid)
                    r['reports'].add(o)
                    r['found'] += found_any
                    r['changed'] += any(t in A and read_as_the_rules_read(A[t][23 if col == 'employer' else 24]) != read_as_the_rules_read(cell) for A in As)
                    r['either'] += any(t in A and (A[t][23] != f[23] or A[t][24] != f[24]) for A in As)
            r = AU2[f[23]]
            r['lines'] += 1
            r['committees'].add(fid)
            r['found'] += found_any
            r['to_ir'] += ir_any
            r['two'] += o in two
    def named_by_the_rule_without_the_period(cell):
        b0 = read_as_the_rules_read(cell)
        return b0 != '' and 'REQUESTED' not in b0 and not anthropic(cell) and b0 not in NOT_NAMED
    per = [(c, r) for c, r in AU2.items() if not named(c) and named_by_the_rule_without_the_period(c)]
    short_first = sum(sum(SHORT[x].values()) for x in first_compared)
    short_am = sum(sum(SHORT[x].values()) for x in amended_compared)
    short_fields = collections.Counter()
    for x in first_compared + amended_compared:
        short_fields.update(SHORT[x])
    rows = [('committee ids of the study', len(ids)), ('amended reports on Form 3 or Form 3X (F3A, F3XA) of them in the archive', len(am)),
            ('amended reports whose first-filed report is not in the archive', skipped), ('committees compared', len(comm)),
            ('first-filed reports with an amendment compared', len(by_orig)), ('of them with more than one amendment', sum(1 for v in by_orig.values() if len(v) > 1)),
            ('amended reports compared', C['reports']), ('receipt lines matched by transaction id (comparisons)', C['matched']),
            ('distinct lines first filed with Anthropic as the employer', D['distinct']), ('committees with such a line', len(comm_a)),
            ('distinct: still Anthropic in the newest amendment', D['kept']), ('distinct: INFORMATION REQUESTED in the newest amendment', D['requested']),
            ('distinct: another employer cell in the newest amendment', D['other']), ('distinct: not in the newest amendment', D['not in newest']),
            ('comparisons: lines first filed with Anthropic found again', C['anth']), ('comparisons: of them still Anthropic', C['anth kept']),
            ('comparisons: lines first filed with another named employer', C['named']), ('comparisons: of them INFORMATION REQUESTED', C['named to requested']),
            ('comparisons: of them INFORMATION REQUESTED, at the two Banks committees', C['named to requested, banks']),
            ('comparisons: of them INFORMATION REQUESTED, at other committees', C['named to requested, others']),
            ('the 2025 July to September report of Banks for Senate (FEC-1920284): amendments of it in the archive', amends),
            ('Schedule A lines of fewer than 25 fields in the first-filed reports compared (not read)', short_first),
            ('Schedule A lines of fewer than 25 fields in the amended reports compared (not read)', short_am),
            ('first-filed reports compared, by the report code on the cover', '; '.join(f'{k} {v}' for k, v in sorted(CODES.items()))),
            ('first-filed reports compared, by kind of report', '; '.join(f'{k} {v}' for k, v in sorted(collections.Counter(
                {kk: sum(v for c, v in CODES.items() if kind_of_report(c) == kk) for kk in {kind_of_report(c) for c in CODES}}).items(), key=lambda kv: -kv[1]))),
            ('the fields of those lines', '; '.join(f'{k} fields: {v}' for k, v in sorted(short_fields.items())) or 'none'),
            ('distinct lines whose employer cell the run of periods and spaces at its end alone takes out of rule A2', sum(r['lines'] for c, r in per)),
            ('cells of those lines', len(per)),
            ('distinct lines first filed with another named employer, a word of the list of rule A2 or an empty cell in the newest amendment', LW[('ALL', 'ALL')]['named']),
            ('distinct lines first filed with Anthropic, a word of the list of rule A2 or an empty cell in the newest amendment', LW[('ALL', 'ALL')]['anthropic']),
            ('the archive runs to', db.execute('select max(day) from filings').fetchone()[0])]
    w(names[5], ['measure', 'count'], rows)
    lw = []
    for grp in ('CAMPAIGN MANAGER 360', 'OTHER SOFTWARE', 'ALL'):
        ks = sorted((k for k in LW if k[0] == grp and k[1] != 'ALL'), key=lambda k: (-LW[k]['named'], k[1])) + [(grp, 'ALL')]
        for k in ks:
            if k in LW:
                lw.append([k[0], k[1], LW[k]['named'], LW[k]['named, banks'], LW[k]['anthropic'], len(LWc[k])])
    w(names[16], ['software_named_by_the_newest_amendment', 'cell_in_the_newest_amendment_as_rule_A2_reads_it', 'lines_first_filed_with_another_named_employer',
                  'of_them_at_the_two_banks_committees', 'lines_first_filed_with_anthropic', 'committees'], lw,
      about=['Lines first filed with another named employer (rule A2) or with Anthropic (rule A1) whose employer cell in the newest amendment, read as rule A2',
             'reads it, is a word of the list of rule A2 or is empty. A line is its first-filed report and transaction id, among the reports compared for the',
             'base rate (LIMITS.md, point 16); a line not in the newest amendment is not counted here. OTHER SOFTWARE is every committee report whose newest',
             'amendment names any software but CAMPAIGN MANAGER 360 in its header, or none. The rows of a group by cell, then its total (ALL).',
             'Lines beginning with # are this note; the header is the first line that does not. Made by build/count_filings.py.'])
    keys = ['anthropic', 'anthropic found again', 'anthropic to IR', 'anthropic to IR, banks', 'anthropic to IR, others', 'named', 'named found again',
            'named to IR', 'named to IR, banks', 'named to IR, others', 'named to IR in any amendment, banks', 'named to IR in any amendment, others']
    srows = [[s_, len(sw_comm[s_]), len(sw_comm_a[s_]), len(sw_comm_a[s_] - banks), sum(1 for c in sw_comm_a[s_] - banks if SW[s_]['anthropic to IR, others'])]
             + [SW[s_][k] for k in keys] for s_ in sorted(sw_comm)]
    srows.append(['ALL', len(comm), len(comm_a), len(comm_a - banks), '']
                 + [sum(SW[s_][k] for s_ in SW) for k in keys])
    for r_, s_ in zip(srows, sorted(sw_comm) + [None]):
        r_.append(len(sw_comm_ir[s_]) if s_ else len(set().union(*sw_comm_ir.values())))
    w(names[6], ['software_named_by_the_newest_amendment', 'committees', 'committees_with_an_anthropic_line', 'of_them_not_the_two_banks_committees',
                 'of_those_with_an_anthropic_line_changed'] + ['lines_' + k.replace(' ', '_').replace(',', '') for k in keys]
      + ['committees_not_the_two_banks_committees_with_a_named_line_IR_in_any_amendment'], srows)

    def com(s):
        return '; '.join(f'{c} {cname.get(c, "")}' for c in sorted(s))
    AB1 = ['Rule A1 (LIMITS.md, point 9): how it decides every cell near the word ANTHROPIC. Lines beginning with # are this note; the header is the first line that does not.',
           'What it lists: every employer cell and every occupation cell, as printed, of the Schedule A lines of the first-filed reports compared for the base rate',
           '(a line is its first-filed report and transaction id) that holds the letters ANTHROPIC anywhere, or holds a word (or its letters run together) at most',
           'two letters from ANTHROPIC (an insertion, a deletion, a substitution or two neighbours swapped). The list is complete for those reports: no such cell is left out.',
           'What it leaves out: lines of reports not compared for the base rate (LIMITS.md, point 16), and cells further than two letters from the word.',
           'decision IN means the line is counted as naming Anthropic as the employer; the IN rows add up to the base rate count of such lines.',
           'Made by build/count_filings.py.']
    a1 = []
    for (col, cell), r in sorted(AU1.items(), key=lambda kv: (kv[0][0], -kv[1]['lines'], kv[0][1])):
        dec = ('IN' if anthropic(cell) else 'OUT') if col == 'employer' else 'OUT (the rule reads the employer cell only)'
        b = read_as_the_rules_read(cell)
        why = ('ANTHROPIC with no letter directly on either side of it' if anthropic(cell) else
               'the letters ANTHROPIC inside a longer word' if WORD in b else 'within two letters of ANTHROPIC, not the word')
        a1.append([col, cell, b, r['lines'], len(r['committees']), com(r['committees']), '; '.join(f'FEC-{x}' for x in sorted(r['reports'])), r['found'], r['changed'],
                   r['either'], dec, why])
    w(names[8], ['column', 'cell_as_printed', 'cell_as_the_rule_reads_it', 'distinct_first_filed_lines', 'committees', 'committee_ids_and_names', 'first_filed_reports',
                 'lines_found_again_in_an_amendment', 'lines_whose_cell_differs_in_an_amendment',
                 'lines_whose_employer_or_occupation_cell_as_printed_differs_in_an_amendment', 'decision', 'why'], a1, about=AB1)

    def kind(cell):
        """Why a cell is near the rule's edge: a NOT_NAMED word (or an empty cell) written another way (in quotation marks, with a final
        period, in other letter case); a cell beginning with RETIRED or SELF; a cell that, read as the rule reads it, is one of FIXED_NEAR."""
        p = cell.strip()
        b = read_as_the_rules_read(cell)
        bf = without_final_period(cell)
        k = []
        if bf in NOT_NAMED or bf == '':
            if p.startswith('"') or p.endswith('"'):
                k.append('in quotation marks')
            if b != bf:
                k.append('with a final period')
            if p.strip('"').strip() != p.strip('"').strip().upper():
                k.append('other letter case')
        elif re.match(r'(RETIRED|SELF)', bf):
            k.append('beginning with ' + ('RETIRED' if bf.startswith('RETIRED') else 'SELF'))
        elif bf in FIXED_NEAR:
            k.append('one of the fixed list')
        return '; '.join(k)

    def why2(cell):
        bf = without_final_period(cell)
        return ('a named employer' if named(cell) else 'empty' if bf == '' else 'holds REQUESTED' if 'REQUESTED' in bf else
                'Anthropic by A1' if anthropic(cell) else 'a NOT_NAMED word')
    ins = sorted(((c, r) for c, r in AU2.items() if named(c)), key=lambda kv: (-kv[1]['lines'], kv[0]))
    outs = sorted(((c, r) for c, r in AU2.items() if not named(c)), key=lambda kv: (-kv[1]['lines'], kv[0]))
    tie = lambda lst_: (lst_[59][1]['lines'], sum(1 for c, r in lst_[60:] if r['lines'] == lst_[59][1]['lines']))  # noqa: E731
    (n1, t1), (n2, t2) = tie(ins), tie(outs)
    AB2 = ['Rule A2 (LIMITS.md, point 9): how it decides the employer cells of the Schedule A lines of the first-filed reports compared for the base rate. Lines',
           'beginning with # are this note; the header is the first line that does not. A line is its first-filed report and transaction id; every Schedule A line',
           'of 25 fields or more is counted, whatever its employer (a line of fewer fields is not read: LIMITS.md, point 16).',
           'What it lists, in four groups. (1) most frequent counted as named: the 60 cells counted as another named employer on the most lines. (2) most frequent',
           'counted as not named: the 60 cells not so counted on the most lines. In each, cells with the same number of lines stand in the order of the cell as',
           'printed (by character code), and the group ends at its 60th cell. Cells not listed that have as many lines as the 60th cell: ' + f'group (1), {t1} (each {n1} lines);',
           f'group (2), {t2} (each {n2} line{"s" if n2 != 1 else ""}). These two groups are a sample: the other cells of each kind are not listed.',
           '(3) near cell, three kinds, each complete: a word of the list of A2 (or an empty cell) written in quotation marks, with a final period or in other letter',
           'case; a cell beginning with RETIRED or SELF; a cell that, read as the rule reads it, is exactly ' + ', '.join(FIXED_NEAR[:-1]) + ' or ' + FIXED_NEAR[-1] + '.',
           'The column near_because says which.',
           '(4) counted as named, examples: a cell beginning with another word of the list, or giving a non-answer in other words, is counted as named and is not',
           'a near cell. The examples are every cell that, read as the rule reads it, is ' + ', '.join(EXAMPLES[:-1]) + ' or ' + EXAMPLES[-1] + '; other such cells are not listed.',
           'A cell can stand in more than one group.',
           'What it leaves out: the cells of lines of reports not compared for the base rate (LIMITS.md, point 16). Made by build/count_filings.py.']
    a2 = []
    for group, lst_ in (('most frequent counted as named', ins[:60]), ('most frequent counted as not named', outs[:60])):
        for c, r in lst_:
            a2.append([group, c, without_final_period(c), r['lines'], len(r['committees']), r['found'], r['to_ir'], r['two'], 'IN' if named(c) else 'OUT', why2(c), kind(c)])
    for c, r in sorted(AU2.items(), key=lambda kv: (-kv[1]['lines'], kv[0])):
        k = kind(c)
        if k:
            a2.append(['near cell', c, without_final_period(c), r['lines'], len(r['committees']), r['found'], r['to_ir'], r['two'], 'IN' if named(c) else 'OUT', why2(c), k])
    for c, r in sorted(AU2.items(), key=lambda kv: (EXAMPLES.index(without_final_period(kv[0])) if without_final_period(kv[0]) in EXAMPLES else 99, -kv[1]['lines'], kv[0])):
        if without_final_period(c) in EXAMPLES:
            a2.append(['counted as named, examples', c, without_final_period(c), r['lines'], len(r['committees']), r['found'], r['to_ir'], r['two'],
                       'IN' if named(c) else 'OUT', why2(c), kind(c)])
    w(names[9], ['group', 'cell_as_printed', 'cell_as_the_rule_reads_it', 'distinct_first_filed_lines', 'committees', 'lines_found_again_in_an_amendment',
                 'lines_INFORMATION_REQUESTED_in_an_amendment', 'lines_in_the_two_reports_of_the_card', 'decision', 'why', 'near_because'], a2, about=AB2)

    def note_rows(fn):
        return [(i, FS.join(l.split(FS)[5:])) for i, l in enumerate(lines(fn), 1) if l.split(FS)[0].strip('"').upper().startswith('TEXT')]

    def named_in(fn, note):
        tids, emps = set(), set()
        for l in lines(fn):
            f = l.split(FS)
            if f[0][:2] == 'SA' and len(f) > 24:
                tids.add(f[2].strip().upper())
                if named(f[23]):
                    emps.add(without_final_period(f[23]))
        hit = lambda x: re.search(r'(?<![A-Z0-9])' + re.escape(x) + r'(?![A-Z0-9])', note.upper())  # noqa: E731
        return sum(1 for t in tids if len(t) > 3 and hit(t)), sum(1 for e in emps if hit(e))

    def about(nr):
        return ('; '.join(str(i) for i, _ in nr), '; '.join(str(len(x.split())) for _, x in nr),
                '; '.join(hashlib.sha256(x.encode('latin-1')).hexdigest() for _, x in nr))

    N = []
    for name, cid, o, n in PAIRS:
        no, nn = note_rows(o), note_rows(n)
        t_hits = sum(named_in(fn, x)[0] for fn, nr in ((o, no), (n, nn)) for _, x in nr)
        e_hits = sum(named_in(fn, x)[1] for fn, nr in ((o, no), (n, nn)) for _, x in nr)
        N.append([name, f'FEC-{o}', software(o), len(no), *about(no), f'FEC-{n}', software(n), len(nn), *about(nn),
                  'yes' if [x for _, x in no] == [x for _, x in nn] else 'NO',
                  'yes' if any(anthropic(x) or WORD in x.upper() for _, x in no + nn) else 'no', t_hits, e_hits,
                  ' / '.join(x.replace(FS, '|') for _, x in no), ' / '.join(x.replace(FS, '|') for _, x in nn)])
    for fn in (1920284, 2025003):
        nr = note_rows(fn)
        N.append(['BANKS FOR SENATE', f'FEC-{fn}', software(fn), len(nr), *about(nr), '', '', '', '', '', '', '', '', '', '',
                  ' / '.join(x.replace(FS, '|') for _, x in nr), ''])
    w(names[7], ['committee', 'first_filed_report', 'first_filed_software', 'first_filed_text_notes', 'first_filed_note_line', 'first_filed_note_words',
                 'first_filed_note_sha256', 'amended_report', 'amended_software', 'amended_text_notes', 'amended_note_line', 'amended_note_words',
                 'amended_note_sha256', 'the_amendments_notes_word_for_word_the_first_filed_reports', 'a_note_names_anthropic',
                 'transaction_ids_of_the_reports_named_in_a_note', 'named_employers_of_the_reports_named_in_a_note',
                 'the_first_filed_reports_note_as_printed', 'the_amendments_note_as_printed'], N)

    # ---- every report of the two committees in the archive, and whether it carries a text note on best efforts
    NB = []
    for fn, fday, form, fid, cf, ct in db.execute("select file_number, day, form_type, filer_id, cov_from, cov_through from filings where filer_id in "
                                                  "('C00577999','C00734913') and form_type like 'F3%' order by filer_id, day, file_number"):
        nr = note_rows(fn)
        NB.append([fid, f'FEC-{fn}', fday, form, cf, ct, len(nr), 'yes' if any('BEST EFFORTS' in x.upper() for _, x in nr) else 'no'])
    w(names[12], ['committee_id', 'report', 'filed_day', 'form', 'coverage_from', 'coverage_through', 'text_notes', 'a_note_on_best_efforts'], NB)
    # ---- the amount by kind of committee, from the study's gift table (column kind), for this member
    K = collections.OrderedDict()
    with open(a.gifts, encoding='utf-8', newline='') as fh:
        for r in csv.DictReader(fh, delimiter='\t'):
            if r['member_key'] == 'banks':
                k = K.setdefault(r['kind'], [0, Decimal(0)])
                k[0] += 1
                k[1] += Decimal(r['usd'])
    w(names[13], ['member_key', 'kind', 'lines', 'usd'], [['banks', k, v[0], f'{v[1]:.2f}'] for k, v in K.items()])

    # ---- the shares of the 3 joint gifts: the joint committee's transfers (Schedule B line 22 of its amended report) name the committees
    # that share its proceeds; each reports its share of a gift as a memo receipt (Schedule A) whose memo names the joint committee.
    unq = lambda l: [x.strip().strip('"').strip() for x in l.split(FS)]  # noqa: E731
    jg = {}
    for i, l in enumerate(lines(1994622), 1):
        f = unq(l)
        if f[0].startswith('SA') and len(f) > 24 and anthropic(f[23]):
            jg[f[2]] = {'giver': (f[7].upper(), f[8].upper()), 'date': f[19], 'amount': f[20], 'line': i, 'employer': f[23], 'occupation': f[24], 'amended': ''}
    for l in lines(2011598):
        f = unq(l)
        if f[0].startswith('SA') and f[2] in jg:
            jg[f[2]]['amended'] = f[23]
    transfers = [unq(l) for l in lines(2011598) if unq(l)[0] == 'SB22']
    tday = {f[19] for f in transfers}
    if len(tday) != 1:
        sys.exit('count_filings.py: the joint committee\'s transfers are not of one day')
    tday = tday.pop()
    recip = []
    for f in transfers:
        if f[24] not in recip:
            recip.append(f[24])
    by_giver = {g['giver']: t for t, g in jg.items()}
    J, share, other_memo, recip_reports = [], collections.Counter(), {}, {}
    for cid in recip:
        rep = db.execute("select file_number, day, cov_from, cov_through, name from filings where filer_id = ? and amend_flag = 'N' and form_type like 'F3%' "
                         "and cov_from <= ? and cov_through >= ?", (cid, tday, tday)).fetchall()
        if len(rep) != 1:
            sys.exit(f'count_filings.py: {len(rep)} first-filed reports of {cid} cover {tday}')
        fn, fday, cf, ct, cn = rep[0]
        ams = amendments_of(fn)
        recip_reports[cid] = (fn, ams)
        amended = {}
        for x in ams:
            for i, l in enumerate(lines(x), 1):
                f = unq(l)
                if f[0].startswith('SA') and len(f) > 24:
                    amended[f[2]] = (x, i, f[23])
        other_memo[cid] = 0
        for i, l in enumerate(lines(fn), 1):
            f = unq(l)
            if not (f[0].startswith('SA') and len(f) > 24):
                continue
            raw = l.split(FS)
            memo = ' '.join(f[42:45]) if len(f) > 43 else ''
            if 'BANKS VICTORY FUND' not in memo.upper():
                continue
            gv = (f[7].upper(), f[8].upper())
            if gv not in by_giver:
                other_memo[cid] += 1
                continue
            t = by_giver[gv]
            g = jg[t]
            share[t] += Decimal(f[20])
            ax = amended.get(f[2])
            J.append([g['date'], g['amount'], g['occupation'], f'FEC-1994622 line {g["line"]}', g['employer'], g['amended'], cid, cn, f'FEC-{fn}', fday,
                      f'{cf} to {ct}', str(i), f[0], f[2], f[19], f[20], raw[23], raw[24], f'FEC-{ax[0]}' if ax else '', ax[2] if ax else '', memo.strip(),
                      ';'.join(f'FEC-{x}' for x in ams) or 'none in the archive'])
    J.sort(key=lambda r: (r[0], r[1], r[3], r[6]))
    w(names[10], ['gift_date', 'gift_amount', 'occupation_on_the_gift', 'gift_line', 'gift_employer_first_filed', 'gift_employer_amended',
                  'receiving_committee_id', 'receiving_committee', 'report', 'report_filed', 'report_covers', 'line_no', 'schedule_line', 'transaction_id', 'date',
                  'amount', 'employer_as_printed', 'occupation_as_printed', 'amended_by', 'employer_in_the_amendment', 'memo_text',
                  'amendments_of_the_report_in_the_archive'], J)
    shares_ok = all(share[t] == Decimal(g['amount']) for t, g in jg.items())
    first22 = {unq(l)[2]: i for i, l in enumerate(lines(1994622), 1) if unq(l)[0] == 'SB22'}
    TR = []
    for i, l in enumerate(lines(2011598), 1):
        f = unq(l)
        if f[0] == 'SB22':
            TR.append(['FEC-2011598', i, f[0], f[2], f[19], f[20], f[24], f[6], f[22], f'FEC-1994622 line {first22[f[2]]}' if f[2] in first22 else 'no', shown(l)])
    w(names[15], ['report', 'line_no', 'schedule_line', 'transaction_id', 'date', 'amount', 'receiving_committee_id', 'receiving_committee_as_printed', 'purpose',
                  'the_same_transaction_id_in_the_first_filed_report', 'line_as_printed_fields_split_by_bar'], TR)

    # ---- searches for the negatives (each with a control)
    S = []
    # 1 the text notes of the amendments
    tids16 = {r[7].upper() for r in L1}
    emps2 = {without_final_period(f[23]) for fn in TWO for (_, f, _) in TWO[fn].values() if named(f[23])}
    change_words = ['CHANGED', 'CORRECTED', 'AMENDED THE EMPLOYER', 'EMPLOYER OF THESE', 'THESE LINES', 'THESE CONTRIBUTIONS', 'REDESIGNAT']

    def note_hits(note):
        u = note.upper()
        return (sum(1 for t in tids16 if re.search(r'(?<![A-Z0-9])' + re.escape(t) + r'(?![A-Z0-9])', u)) + sum(1 for e in emps2 if re.search(
            r'(?<![A-Z0-9])' + re.escape(e) + r'(?![A-Z0-9])', u)) + sum(1 for x in change_words if x in u) + (1 if anthropic(u) else 0))
    amd_notes = [x for _, _, _, n in PAIRS for _, x in note_rows(n)]
    planted = amd_notes[0] + ' THE EMPLOYER OF ' + sorted(tids16)[0] + ' WAS CHANGED.'
    S.append(['NEG.why.text', "the TEXT records of the two amendments (FEC-2011599, FEC-2011598): any transaction id of the 16 lines, any named employer of the "
              "two reports and their amendments, ANTHROPIC, or the words " + ', '.join(change_words), len(amd_notes),
              sum(1 for x in amd_notes if note_hits(x)), 'the same search over a copy of the first note with one sentence added that names one of the 16 transaction ids',
              1 if note_hits(planted) else 0])
    # 2 the cells of the 16 lines other than the employer
    def diff_fields(r):
        a_, b_ = r[-2].split('|'), r[-1].split('|')
        return [k for k in range(max(len(a_), len(b_))) if (a_[k] if k < len(a_) else None) != (b_[k] if k < len(b_) else None) and k != 23]
    d16 = [diff_fields(r) for r in L1]
    d10 = [diff_fields(r) for r in L2]
    S.append(['NEG.why.cells', 'the cells of each of the 16 lines other than the employer (among them the memo code, the memo text and the purpose), '
              'as first filed and as amended', len(d16), sum(1 for x in d16 if x),
              'the same comparison over the other lines of the two reports changed to or from INFORMATION REQUESTED', sum(1 for x in d10 if x)])
    # 3 the covers
    cov_d, cov_text = [], 0
    for _, _, o, n in PAIRS:
        co, cn_ = lines(o)[1].split(FS), lines(n)[1].split(FS)
        for k in range(max(len(co), len(cn_))):
            x, y = (co[k] if k < len(co) else ''), (cn_[k] if k < len(cn_) else '')
            if x != y:
                isnum = lambda s: re.fullmatch(r'-?[0-9]+(\.[0-9]+)?', s.strip() or '0') is not None  # noqa: E731
                isday = lambda s: re.fullmatch(r'20[0-9]{6}', s.strip()) is not None  # noqa: E731
                kd = 'form type' if k == 0 else 'date' if isday(x) or isday(y) else 'number' if isnum(x) and isnum(y) else 'text'
                cov_d.append(kd)
                cov_text += kd == 'text'
    S.append(['NEG.why.covers', 'the cover record of each first-filed report against its amendment: the fields that differ, by kind '
              f'({", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(cov_d).items()))})', 2, cov_text,
              'fields that differ of any kind (the form type differs on both)', len(cov_d)])
    # 4 Form 99s
    f99 = db.execute("select count(*) from filings where filer_id in ('C00577999','C00734913') and form_type like 'F99%' and day >= '20260911'").fetchone()[0]  # the newest day is read below
    last = db.execute('select max(day) from filings').fetchone()[0]
    days = db.execute("select count(distinct day) from filings where day between '20260911' and ?", (last,)).fetchone()[0]
    span = (datetime.date(int(last[:4]), int(last[4:6]), int(last[6:])) - datetime.date(2026, 9, 11)).days + 1
    ctl99 = db.execute("select count(*) from filings where filer_id = 'C00577999' and form_type like 'F99%' and file_number = 1980265").fetchone()[0]
    S.append(['NEG.why.f99', f"Form 99 filings of C00577999 and C00734913 in the archive dated Sept. 11, 2026 to {last} (days of the archive in that span: {days} of {span})",
              days, f99, 'the same query without the date finds FEC-1980265, the Form 99 of May 29, 2026', ctl99])
    # 5 refunds
    late = [r for r in R]
    S.append(['NEG.refund.sb', 'Schedule B lines of the 8 reports of the two committees from April 2026 on: lines to any of the seven givers',
              sum(r[6] for r in late), sum(r[7] for r in late), 'the same reading finds the refund lines those reports list (to other givers or of expenses)', sum(r[8] for r in late)])
    S.append(['NEG.refund.sa', 'Schedule A lines below $0 of the same 8 reports (' + ', '.join(f'{r[1]} {r[10]}' for r in late) + '): lines of any of the seven givers',
              sum(r[10] for r in late), sum(r[11] for r in late), 'the same name test finds the seven givers\' own Schedule A lines in those reports', sum(r[12] for r in late)])
    # 6 the joint gifts' other two reports: amendments
    pac, nrsc = recip_reports.get('C00832469'), recip_reports.get('C00027466')
    pac_all = db.execute("select count(*), sum(amend_flag = 'A') from filings where filer_id = 'C00832469'").fetchone()
    ctl_am = len(amendments_of(1994865))
    S.append(['NEG.shares.amended', f'filings in the archive that amend FEC-{pac[0]} (C00832469) or FEC-{nrsc[0]} (C00027466)', 2, len(pac[1]) + len(nrsc[1]),
              'the same query finds the amendment of FEC-1994865', ctl_am])
    S.append(['NEG.shares.pac_amendments', 'filings of C00832469 in the archive that are amendments', pac_all[0], pac_all[1] or 0,
              'filings of C00577999 in the archive that are amendments', db.execute("select sum(amend_flag = 'A') from filings where filer_id = 'C00577999'").fetchone()[0]])
    S.append(['NEG.shares.sum', 'the 3 joint gifts: each gift less the sum of its memo receipts in jfc_shares.tsv', len(jg), sum(1 for t, g in jg.items() if share[t] != Decimal(g['amount'])),
              'memo receipts in the three reports whose memo names Banks Victory Fund, of other givers (not written)', sum(other_memo.values())])
    # 7 the PAC's reports from April 2026: refunds and lines to the seven
    pr = db.execute("select file_number from filings where filer_id = 'C00832469' and form_type like 'F3%' and cov_from >= '20260401' order by cov_from").fetchall()
    p_sb = p_neg = p_sa = 0
    for (fn,) in pr:
        ls = [l.split(FS) for l in lines(fn)]
        p_sb += sum(1 for f in ls if f[0][:2] == 'SB' and len(f) > 22 and of_giver(f))
        p_neg += sum(1 for f in ls if f[0][:2] == 'SA' and len(f) > 24 and amount(f[20]) < 0 and of_giver(f))
        p_sa += sum(1 for f in ls if f[0][:2] == 'SA' and len(f) > 24 and of_giver(f))
    S.append(['NEG.shares.pac_refund', f'the {len(pr)} reports of C00832469 from April 2026 on: Schedule B lines to the seven givers and Schedule A lines below $0 of them',
              len(pr), p_sb + p_neg, 'the same name test finds Schedule A lines of those names there (the 3 memo receipts of the joint gifts among them)', p_sa])
    # 8 Team Banks's amendment of Aug. 3, 2026
    tb = db.execute("select file_number, amends from filings where filer_id = 'C00902486' and amend_flag = 'A' and form_type like 'F3%'").fetchall()
    tb_named = tb_ir = tb_anth = tb_both = 0
    for fn, o in tb:
        O, A = sched_a(int(o)), sched_a(fn)
        for t, (_, f, _) in O.items():
            tb_anth += anthropic(f[23])
            if t in A:
                tb_both += 1
                if named(f[23]):
                    tb_named += 1
                    tb_ir += requested(A[t][1][23])
        tb_anth += sum(1 for (_, f, _) in A.values() if anthropic(f[23]))
    S.append(['NEG.teambanks', 'Team Banks (C00902486), its amendment of Aug. 3, 2026 (' + ', '.join(f'FEC-{fn} of FEC-{o}' for fn, o in tb) +
              f'): lines found in both {tb_both}; first filed with another named employer, of them INFORMATION REQUESTED in the amendment; lines with Anthropic as the employer in either',
              tb_named, tb_ir + tb_anth, 'the same comparison on Banks for Senate\'s two reports finds its named lines changed to INFORMATION REQUESTED',
              L3[0][8]])
    S.append(['POS.2025003', "Schedule A lines of the seven givers in Banks for Senate's report for July to September 2026 (FEC-2025003): " +
              next((r[13] for r in R if r[1] == 'FEC-2025003'), ''), 1, next((r[12] for r in R if r[1] == 'FEC-2025003'), 0),
              'amendments of FEC-2025003 in the archive', len(amendments_of(2025003))])
    w(names[11], ['id', 'what_was_searched', 'items_searched', 'found', 'control', 'control_found'], S)

    for r in srows:
        print('software', r)
    for r in N:
        print('notes', r[:17])
    for m, c in rows:
        print(f'{m}: {c}')
    for r in S:
        print('search', r[0], '| items', r[2], '| found', r[3], '| control', r[5])
    print(f'joint gifts: {len(jg)}; memo receipts {len(J)}; each gift the sum of its memo receipts: {shares_ok}; transfers (Schedule B line 22 of FEC-2011598) {len(TR)}')
    for r in lw:
        print('list word', r)
    print(f'rule tables: {len(a1)} cells near ANTHROPIC; {len(a2)} rows of named-employer cells')
    print(f'count_filings: {len(L1)} lines first filed with Anthropic in the two reports; {len(L2)} other lines changed; {len(R)} later reports read; '
          f'{len(q)} lines of FEC-1920284; tables written to {OUT}')


if __name__ == '__main__':
    main()
