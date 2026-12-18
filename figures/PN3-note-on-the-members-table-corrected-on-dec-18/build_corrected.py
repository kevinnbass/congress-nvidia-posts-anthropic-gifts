#!/usr/bin/env python3
"""Build the dated corrected table of employee gifts beside the frozen one.

Reads   data/money/frozen_employee_gifts.tsv (never changed)
        data/controls/reference_committee_coverage.tsv, data/money/member_totals.tsv
        figures/PN3-note-on-the-members-table-corrected-on-dec-18/inputs/*.tsv
Writes  figures/PN3-note-on-the-members-table-corrected-on-dec-18/employee_gifts.tsv, corrections.tsv, member_totals.tsv

  python3 build_corrected.py [--root REPO]   build, run the controls, write (exit 1 if a control fails; nothing written)
  python3 build_corrected.py --check         build in memory and compare with the files on disk (exit 1 on a difference)
  python3 build_corrected.py --plant         add one dollar to one line in memory; the controls must fail (exit 1), nothing written
Python 3 standard library only.
"""
import argparse, hashlib, os, re, sys
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN_LINES, FROZEN_USD = 1317, Decimal('7147847.98')
ADDED_LINES, ADDED_USD = 43, Decimal('312200.00')
CORRECTED_USD = Decimal('7447047.98')
ADDED_NOTE = 'added: first filed in a report received Nov. 29 to Dec. 9, 2026'


def read_lines(path):
    with open(path, encoding='utf-8', newline='') as f:
        text = f.read()
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    return [l[:-1] if l.endswith('\r') else l for l in lines]


def read_table(path):
    L = read_lines(path)
    head = L[0].split('\t')
    rows = []
    for x in L[1:]:
        f = x.split('\t')
        if len(f) != len(head):
            raise SystemExit('%s: a line has %d fields, header %d' % (path, len(f), len(head)))
        rows.append(dict(zip(head, f)))
    return head, rows


def money(text):
    return Decimal(text)


def fmt_usd(d):
    # the frozen table writes Python's shortest float form (3500.0, 1857.14); control C2 proves it for every frozen line
    return repr(float(d))


def fmt2(d):
    return '{:,.2f}'.format(d)


def person_key(name_as_filed):
    last, _, first = name_as_filed.partition(',')
    first = first.strip().split(' ')[0] if first.strip() else ''
    return re.sub('[^A-Z]', '', last.upper()) + ',' + re.sub('[^A-Z]', '', first.upper())


def nkey(s):
    return int(s) if s.isdigit() else 0


def build(root, plant=False):
    P = lambda *a: os.path.join(root, *a)
    D = 'figures/PN3-note-on-the-members-table-corrected-on-dec-18'
    controls, report = [], []

    def control(name, ok, detail=''):
        controls.append((name, bool(ok), detail))

    # ---- frozen table
    fl = read_lines(P('data/money/frozen_employee_gifts.tsv'))
    head = fl[0].split('\t')
    assert len(head) == 30, len(head)
    C = {h: i for i, h in enumerate(head)}
    frozen = [x.split('\t') for x in fl[1:]]
    for f in frozen:
        if len(f) != 30:
            raise SystemExit('frozen line with %d fields' % len(f))
    fz_usd = sum((money(f[C['usd']]) for f in frozen), Decimal(0))
    control('C1 frozen table: 1,317 lines, $7,147,847.98', len(frozen) == FROZEN_LINES and fz_usd == FROZEN_USD,
            '%d lines, $%s' % (len(frozen), fmt2(fz_usd)))
    bad_fmt = [f for f in frozen if fmt_usd(money(f[C['usd']])) != f[C['usd']]]
    control('C2 frozen usd written in one number form (so added and reduced lines use it)', not bad_fmt,
            '%d lines differ' % len(bad_fmt))

    # ---- inputs
    _, late = read_table(P(D, 'inputs/late_member_lines.tsv'))
    _, refunds = read_table(P(D, 'inputs/refunds.tsv'))
    _, alias = read_table(P(D, 'inputs/person_keys.tsv'))
    _, ref = read_table(P('data/controls/reference_committee_coverage.tsv'))
    _, mt = read_table(P('data/money/member_totals.tsv'))
    alias_map = {a['key_in_the_record']: a['counted_under'] for a in sorted(alias, key=lambda a: a['key_in_the_record'])}
    ref_by = {}
    for r in ref:
        ref_by.setdefault(r['committee_id'], []).append(r)
    bioguide = {}
    for f in frozen:
        bioguide.setdefault(f[C['member_key']], f[C['bioguide']])
    for r in mt:
        bioguide.setdefault(r['member_key'], r['bioguide'])

    # ---- corrected copies of the frozen lines
    rows = [{'f': list(f), 'orig': '\t'.join(f), 'line_no': i + 2, 'corr': [], 'drop': False} for i, f in enumerate(frozen)]
    corrections = []

    def corr_row(action, row, usd_corr, why, gift=('', '', ''), refund=('', '', ''), key_before=''):
        f = row['f']
        o = row['orig'].split('\t') if row['orig'] else list(f)
        corrections.append({
            'action': action, 'member_key': f[C['member_key']], 'seq': f[C['seq']],
            'person_key': f[C['name_on_cards']], 'person_key_before': key_before or o[C['name_on_cards']],
            'date': f[C['date']], 'committee_id': f[C['committee_as_filed_id']], 'committee': f[C['committee']],
            'usd_frozen': o[C['usd']] if row['line_no'] else '', 'usd_corrected': usd_corr, 'why': why,
            'gift_file': gift[0], 'gift_line': gift[1], 'gift_tran': gift[2],
            'refund_file': refund[0], 'refund_line': refund[1], 'refund_tran': refund[2],
            'frozen_line_no': str(row['line_no']) if row['line_no'] else '',
            'frozen_line': row['orig'].replace('\t', ' | ') if (row['line_no'] and action == 'left out') else '',
        })

    # refunds
    left_usd, reduced_usd = Decimal(0), Decimal(0)
    n_left = n_reduced = 0
    for rf in sorted(refunds, key=lambda r: (r['committee_id'], r['giver'])):
        rusd = money(rf['refund_usd'])
        gifts = re.findall(r'gift (\d{8}) ([\d.]+) f(\d+) l(\d+) ([^;\s]+) ([^;\s]+)', rf['lines_that_show_it'])
        cand = [r for r in rows if r['f'][C['committee_as_filed_id']] == rf['committee_id']
                and r['f'][C['name_on_cards']] == rf['giver']]
        if gifts:
            ptr = {(g[2], g[5]) for g in gifts}
            cand = [r for r in cand if (r['f'][C['donor_filing_file']], r['f'][C['donor_filing_tran']]) in ptr]
        else:
            suffix = rf['refund_tran'].split('_', 1)[-1]
            cand = [r for r in cand if r['f'][C['donor_filing_file']] == rf['refund_file']
                    and r['f'][C['donor_filing_tran']].split('_', 1)[-1] == suffix and money(r['f'][C['usd']]) == rusd]
        rule = 'the one frozen line the refund row points to'
        if not cand:
            control('C11 refund %s %s matched to a frozen line' % (rf['giver'], rf['committee_id']), False, 'no line')
            continue
        if len(cand) > 1:
            elec = dict(x.split('=', 1) for x in rf['gift_elections'].split(';') if x)
            same_e = [r for r in cand if elec.get('%s:%s' % (r['f'][C['donor_filing_file']], r['f'][C['donor_filing_line_no']]))
                      == rf['refund_election']]
            if rf['refund_election'] and 0 < len(same_e) < len(cand):
                cand, rule = same_e, 'the frozen line of the election the refund line names (%s)' % rf['refund_election']
            if len(cand) > 1:
                cand.sort(key=lambda r: (r['f'][C['date']], nkey(r['f'][C['donor_filing_line_no']])))
                rule = ('two frozen lines fit equally (same date, both election %s as the refund line names); '
                        'the later one taken (higher line number of the same filing)' % (rf['refund_election'] or 'not named'))
                cand = cand[-1:]
        row = cand[0]
        usd = money(row['f'][C['usd']])
        gptr = (row['f'][C['donor_filing_file']], row['f'][C['donor_filing_line_no']], row['f'][C['donor_filing_tran']])
        rptr = (rf['refund_file'], rf['refund_line_no'], rf['refund_tran'])
        if rusd == usd:
            row['drop'] = True
            left_usd += usd
            n_left += 1
            corr_row('left out', row, '0.00', 'refunded in full (%s %s, %s); %s' % (rf['refund_line_type'], rf['refund_date'], fmt2(rusd), rule),
                     gptr, rptr)
        elif rusd < usd:
            new = usd - rusd
            row['f'][C['usd']] = fmt_usd(new)
            row['corr'].append('usd reduced from %s by a refund of %s (%s %s, file %s line %s, transaction %s)'
                               % (fmt2(usd), fmt2(rusd), rf['refund_line_type'], rf['refund_date'], *rptr))
            reduced_usd += rusd
            n_reduced += 1
            corr_row('reduced', row, '%.2f' % new, 'refunded in part (%s %s, %s); %s' % (rf['refund_line_type'], rf['refund_date'], fmt2(rusd), rule),
                     gptr, rptr)
        else:
            control('C11 refund %s not above its gift' % rf['giver'], False, 'refund %s > gift %s' % (rusd, usd))
    control('C11 refunds: 2 frozen lines left out ($10,500.00), 2 reduced ($2,500.00)',
            n_left == 2 and left_usd == Decimal('10500.00') and n_reduced == 2 and reduced_usd == Decimal('2500.00'),
            'left out %d $%s; reduced %d $%s' % (n_left, fmt2(left_usd), n_reduced, fmt2(reduced_usd)))

    # ---- added lines
    seq_max = {}
    for f in frozen:
        seq_max[f[C['member_key']]] = max(seq_max.get(f[C['member_key']], 0), int(f[C['seq']]))
    names_by_committee = {}
    for f in frozen:
        names_by_committee.setdefault(f[C['committee_as_filed_id']], set()).add((f[C['member_key']], f[C['kind']], f[C['committee']]))
    added = []
    unmapped = []
    for r in late:
        refs = ref_by.get(r['recipient_id'], [])
        if len(refs) != 1:
            unmapped.append((r['recipient_id'], len(refs)))
            continue
        m = refs[0]['member_key']
        fzn = sorted(names_by_committee.get(r['recipient_id'], set()))
        if len(fzn) == 1 and fzn[0][0] == m:
            kind, cname, cnsrc = fzn[0][1], fzn[0][2], 'frozen'
        elif not fzn:
            kind, cname, cnsrc = refs[0]['kind'], refs[0]['name'], 'reference'
        else:
            unmapped.append((r['recipient_id'], 'frozen names %r' % (fzn,)))
            continue
        key = r['giver'] if r['giver_kind'] == 'a record donor' else person_key(r['name_as_filed'])
        added.append({'m': m, 'r': r, 'kind': kind, 'cname': cname, 'cnsrc': cnsrc, 'key': key})
    control('C10 each added line\'s committee tied to exactly one member (and the frozen table agrees)', not unmapped, repr(unmapped))
    added.sort(key=lambda a: (a['m'], a['r']['date'], nkey(a['r']['filing']), nkey(a['r']['line'])))
    added_rows = []
    for a in added:
        r, m = a['r'], a['m']
        seq_max[m] = seq_max.get(m, 0) + 1
        f = [''] * 30
        f[C['member_key']] = m
        f[C['bioguide']] = bioguide.get(m, '')
        f[C['seq']] = str(seq_max[m])
        f[C['date']] = r['date']
        f[C['usd']] = fmt_usd(money(r['usd']))
        f[C['kind']] = a['kind']
        f[C['committee']] = a['cname']
        f[C['source']] = 'filings-only'
        f[C['name_as_filed']] = r['name_as_filed']
        f[C['name_on_cards']] = a['key']
        f[C['employer_as_filed']] = r['employer_as_filed']
        f[C['occupation_as_filed']] = r['occupation_as_filed']
        f[C['city_as_filed']] = r['city']
        f[C['state_as_filed']] = r['state']
        f[C['committee_as_filed_id']] = r['recipient_id']
        f[C['donor_pointer_source']] = 'late_reports'
        f[C['donor_filing_file']] = r['filing']
        f[C['donor_filing_line']] = r['line_type']
        f[C['donor_filing_line_no']] = r['line']
        f[C['donor_filing_tran']] = r['transaction']
        f[C['donor_filing_committee_id']] = r['filer_id']
        row = {'f': f, 'orig': '', 'line_no': 0, 'corr': [ADDED_NOTE], 'drop': False, 'added': a}
        added_rows.append(row)
        corr_row('added', row, '%.2f' % money(r['usd']), ADDED_NOTE[len('added: '):] + ('; committee name from the %s table' % a['cnsrc']),
                 (r['filing'], r['line'], r['transaction']))
    control('C10b no member gets a missing bioguide', all(r['f'][C['bioguide']] for r in added_rows))

    # ---- person keys
    n_rekey = 0
    for row in rows + added_rows:
        if row['drop']:
            continue
        k = row['f'][C['name_on_cards']]
        if k in alias_map:
            row['f'][C['name_on_cards']] = alias_map[k]
            row['corr'].append('person key changed from %s' % k)
            n_rekey += 1
            corr_row('re-keyed', row, '%.2f' % money(row['f'][C['usd']]),
                     'one person under two keys: %s is counted under %s' % (k, alias_map[k]),
                     (row['f'][C['donor_filing_file']], row['f'][C['donor_filing_line_no']], row['f'][C['donor_filing_tran']]),
                     key_before=k)

    if plant:
        # one dollar added to one unchanged line, in memory only
        target = next(r for r in rows if not r['corr'] and not r['drop'])
        target['f'][C['usd']] = fmt_usd(money(target['f'][C['usd']]) + 1)
        report.append('PLANT: one dollar added to frozen line %d (member %s seq %s)' % (target['line_no'], target['f'][0], target['f'][2]))

    # ---- output table
    out_rows = [r for r in rows if not r['drop']] + added_rows
    out_lines = ['\t'.join(head + ['correction'])]
    for r in out_rows:
        out_lines.append('\t'.join(r['f'] + ['; '.join(r['corr'])]))
    co_usd = sum((money(r['f'][C['usd']]) for r in out_rows), Decimal(0))
    ad_usd = sum((money(r['f'][C['usd']]) for r in added_rows), Decimal(0))
    expect = FROZEN_USD - left_usd - reduced_usd + ADDED_USD
    control('C3 corrected table: $7,447,047.98 = 7,147,847.98 - 7,000.00 - 3,500.00 - 1,500.00 - 1,000.00 + 312,200.00; 1,358 lines',
            co_usd == CORRECTED_USD == expect and len(out_rows) == FROZEN_LINES - 2 + ADDED_LINES,
            '%d lines, $%s' % (len(out_rows), fmt2(co_usd)))
    control('C4 added lines: 43, $312,200.00', len(added_rows) == ADDED_LINES and ad_usd == ADDED_USD,
            '%d lines, $%s' % (len(added_rows), fmt2(ad_usd)))
    unchanged = [r for r in rows if not r['drop'] and not r['corr']]
    neq = [r['line_no'] for r in unchanged if '\t'.join(r['f']) != r['orig']]
    order_ok = [r['line_no'] for r in rows if not r['drop']] == sorted(r['line_no'] for r in rows if not r['drop'])
    control('C5 unchanged lines equal the frozen bytes in their 30 columns, in the frozen order, before the added lines',
            not neq and order_ok,
            '%d unchanged lines; %d differ' % (len(unchanged), len(neq)))
    left_keys = sorted({r['f'][C['name_on_cards']] for r in out_rows} & set(alias_map))
    control('C6 no key_in_the_record left in name_on_cards', not left_keys, repr(left_keys))

    fz_ptr = {(f[C['donor_filing_file']], f[C['donor_filing_tran']]) for f in frozen if f[C['donor_filing_tran']]}
    rep = sorted((r['f'][0], r['f'][2]) for r in added_rows
                 if (r['f'][C['donor_filing_file']], r['f'][C['donor_filing_tran']]) in fz_ptr)
    control('C7 no added line repeats a frozen line (same donor filing and transaction)', not rep, repr(rep))
    coinc = []
    fz_sig = {}
    for r in rows:
        f = r['f']
        sig = (alias_map.get(r['orig'].split('\t')[C['name_on_cards']], r['orig'].split('\t')[C['name_on_cards']]),
               f[C['committee_as_filed_id']], f[C['date']], money(r['orig'].split('\t')[C['usd']]))
        fz_sig.setdefault(sig, []).append(r)
    for a in added_rows:
        f = a['f']
        sig = (f[C['name_on_cards']], f[C['committee_as_filed_id']], f[C['date']], money(f[C['usd']]))
        for r in fz_sig.get(sig, []):
            coinc.append('added %s seq %s (%s, %s %s, %s, file %s line %s) = frozen line %d (%s seq %s, file %s line %s, source %s)'
                         % (f[0], f[2], sig[0], sig[1], sig[2], fmt2(sig[3]), f[C['donor_filing_file']], f[C['donor_filing_line_no']],
                            r['line_no'], r['f'][0], r['f'][2], r['f'][C['donor_filing_file']] or '-',
                            r['f'][C['donor_filing_line_no']] or '-', r['f'][C['source']]))
    report.append('LIST (not a failure): added lines with a frozen line of the same person key, committee id, date and usd: %d' % len(coinc))
    report.extend('  ' + c for c in coinc)

    before = {f[C['name_on_cards']] for f in frozen}
    after = {r['f'][C['name_on_cards']] for r in out_rows}
    report.append('person keys: %d before, %d after; enter: %s; leave: %s'
                  % (len(before), len(after), ', '.join(sorted(after - before)) or '-', ', '.join(sorted(before - after)) or '-'))

    # ---- member totals
    mt_rows = {}
    for f in frozen:
        t = mt_rows.setdefault(f[0], [f[1], 0, Decimal(0), 0, Decimal(0)])
        t[1] += 1
        t[2] += money(f[C['usd']])
    for r in out_rows:
        t = mt_rows.setdefault(r['f'][0], [r['f'][1], 0, Decimal(0), 0, Decimal(0)])
        t[3] += 1
        t[4] += money(r['f'][C['usd']])
    mt_lines = ['member_key\tbioguide\tfrozen_lines\tfrozen_usd\tcorrected_lines\tcorrected_usd\tdifference_usd']
    for k in sorted(mt_rows):
        t = mt_rows[k]
        mt_lines.append('%s\t%s\t%d\t%.2f\t%d\t%.2f\t%.2f' % (k, t[0], t[1], t[2], t[3], t[4], t[4] - t[2]))
    s = [sum((Decimal(l.split('\t')[i]) for l in mt_lines[1:]), Decimal(0)) for i in (2, 3, 4, 5, 6)]
    control('C9 member_totals sums equal the two tables',
            s[0] == len(frozen) and s[1] == fz_usd and s[2] == len(out_rows) and s[3] == co_usd and s[4] == co_usd - fz_usd,
            'frozen %d $%s; corrected %d $%s; difference $%s' % (s[0], fmt2(s[1]), s[2], fmt2(s[3]), fmt2(s[4])))

    # ---- corrections table
    order = {'left out': 0, 'reduced': 1, 're-keyed': 2, 'added': 3}
    ccols = ['action', 'member_key', 'seq', 'person_key', 'person_key_before', 'date', 'committee_id', 'committee', 'usd_frozen',
             'usd_corrected', 'why', 'gift_file', 'gift_line', 'gift_tran', 'refund_file', 'refund_line', 'refund_tran',
             'frozen_line_no', 'frozen_line']
    corrections.sort(key=lambda c: (order[c['action']], c['member_key'], nkey(c['seq']), c['person_key_before']))
    c_lines = ['\t'.join(ccols)] + ['\t'.join(c[k] for k in ccols) for c in corrections]
    touched = {id(r) for r in added_rows} | {id(r) for r in rows if not r['drop'] and r['corr']}
    nact = {a: sum(1 for c in corrections if c['action'] == a) for a in order}
    control('C12 corrections.tsv: one row per added, left-out, reduced or re-keyed line',
            nact['added'] == len(added_rows) and nact['left out'] == n_left and nact['reduced'] == n_reduced
            and nact['re-keyed'] == n_rekey and sum(1 for r in out_rows if r['corr']) == len(touched),
            ', '.join('%s %d' % (a, nact[a]) for a in order))

    files = {'employee_gifts.tsv': '\n'.join(out_lines) + '\n', 'corrections.tsv': '\n'.join(c_lines) + '\n',
             'member_totals.tsv': '\n'.join(mt_lines) + '\n'}
    return files, controls, report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=os.path.normpath(os.path.join(HERE, '..', '..')))
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--check', action='store_true')
    g.add_argument('--plant', action='store_true')
    a = ap.parse_args()
    files, controls, report = build(a.root, plant=a.plant)
    for line in report:
        print(line)
    failed = 0
    for name, ok, detail in controls:
        print('%s  %s  [%s]' % ('PASS' if ok else 'FAIL', name, detail))
        failed += not ok
    outdir = os.path.join(a.root, 'figures/PN3-note-on-the-members-table-corrected-on-dec-18')
    if failed:
        print('controls: %d failed; nothing written' % failed)
        return 1
    if a.plant:
        print('PLANT: every control passed with the planted dollar: the controls cannot see it')
        return 0  # a plant the controls cannot see is itself the failure the caller looks for (exit 0 = not caught)
    if a.check:
        diff = 0
        for name in sorted(files):
            p = os.path.join(outdir, name)
            on_disk = open(p, encoding='utf-8', newline='').read() if os.path.exists(p) else None
            same = on_disk == files[name]
            diff += not same
            print('%s  %s  sha256 %s' % ('SAME' if same else 'DIFFERS', name, hashlib.sha256(files[name].encode()).hexdigest()))
        print('check: %s' % ('files on disk equal a fresh build' if not diff else '%d file(s) differ' % diff))
        return 1 if diff else 0
    for name in sorted(files):
        with open(os.path.join(outdir, name), 'w', encoding='utf-8', newline='') as f:
            f.write(files[name])
        print('wrote %s  sha256 %s' % (name, hashlib.sha256(files[name].encode()).hexdigest()))
    print('controls: all %d passed' % len(controls))
    return 0


if __name__ == '__main__':
    sys.exit(main())
