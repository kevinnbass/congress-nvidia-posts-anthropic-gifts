"""Writes record/ for one donor from the owner's tables (whole-person basis, gifts dated from the start of the owner's period on).
Inputs, given as arguments (no path is written into this file):
  --owner    the folder of the owner's final tables: wide_final_by_donor.tsv, refunds_taken_out.tsv, late_lines_kept.tsv,
             wide_all_lines_outside.tsv, person_alias.tsv (the last two are read for rows of the person; none means nothing to copy)
  --catmap   the owner's CATEGORY_MAP.tsv
  --lines    the folder of the record's line tables: donor_gifts.tsv, donor_other_federal.tsv, donors_full.tsv, and in its db_csv/ the
             study's table member_lines_not_counted.csv (which member each member's committee of the lines not counted belongs to)
  --ruling   the owner's RULING.md: the dates words are the phrase "in filings received to <date>" (or "on file to <date>") of its newest
             section that gives one
  --late     (optional, repeatable) another table of late gift lines (form of late_lines_kept.tsv: giver, category, date, usd, recipient_id);
             late_lines_kept.tsv of --owner is always read
  --dates-words  (optional) the dates words, where the newest section of RULING.md gives them otherwise than on a line "Dates, said exactly:"
  --person   the person key (LIN,TAO)
  --published-before  (optional) card_rows.tsv of this entry as published before; copied byte for byte to record/card_rows_as_published_before.tsv
             (the figures LIMITS.md gives as published before a correction of the owner's table)
  --lines-as-filed    (optional, may repeat) the study owner's table of lines read at the filings themselves; copied byte for byte to record/ under its own name
  --out      a new folder (refuses one that exists)
The card's dollars are the owner's rows (wide_final_by_donor.tsv, leads apart); its line counts are the owner's less one line for each refunded gift. The lines behind them are copied (the
machine path of a filing left out; the city as filed kept) and added again here by the owner's rules, refunds of the person taken out; every category and
basis must come to the owner's row to the cent and the line, or the record is refused. Recipients, first and last dates, the part of the
earlier card (the study's counted lines, record/owner_row_donor_totals.tsv) and the candidate's part come from the lines.
The members of the title: the members of the counted lines (donor_gifts.tsv, member_key) and the members whose committees hold the person's
lines that name no employer or another (member_lines_not_counted.csv, member_key of each such line, matched by transaction id).
The copied line tables keep the city as filed and leave out only the machine path of a filing and the column network_link (a note of another record);
copies.tsv gives each copy's source, the columns left out and the sha256 of the copy before the cut of network_link.
Section 20 of the owner's ruling: where --owner holds section20_kind_at_gift_date.tsv, a line takes its category from what its
committee was on the date of the gift (the table's category_at_the_gift, for a gift dated from_date to to_date), not from the committee's
kind in the FEC's later list; the line's own columns stay as filed. The lines so placed are listed in record/lines_placed_by_kind_at_gift_date.tsv
and the owner's rows of the committees of this person's lines are copied byte for byte to record/owner_rows_kind_at_gift_date.tsv.
Section 19 (cents): where --owner holds section19_cents.tsv, a row of this person there is the cents of a line's filed amount where the
tables held whole dollars: its dollars are added to the line's category and basis, and it adds no line (it is the same filing line; the line
it belongs to must be found among the person's lines by date and held dollars, or the record is refused). Its rows are copied byte for byte
to record/owner_rows_cents_of_filed_amounts.tsv. The earlier card's part (the study's counted lines) keeps the dollars as the study held them.
Rows of equal dollars stand in the owner's table's own order (the first row of each category in wide_final_by_donor.tsv); the record is refused
if that order differs from the earlier rule (the category key) between equals.
Exit 0 when every check passes, 1 when one fails. Removes nothing."""
import argparse
import csv
import hashlib
import re
import sys
from decimal import Decimal as D
from pathlib import Path

ON, OFF, LEAD = 'names Anthropic on the line', 'same person, line names no employer or another', 'lead only (never added)'
CATMAP = {'candidate who does not serve (non-member)': 'candidates', 'party committee': 'party',
          'joint fundraising committee not in the member sets': 'joint_other', 'PAC (leadership PAC)': 'other_pacs',
          'super PAC': 'super_hybrid', 'hybrid PAC': 'super_hybrid', 'other (not in the committee master)': 'other',
          'member or candidate-set committee (line not counted)': 'members_other_lines'}
DROP = {'filing_path'}   # no machine path in the public entry; the city as filed stays (the owner's word, round 4: the study's public gifts table prints it)
CUT = {'network_link'}   # the owner's one cut (a note of another record), in the copy of donor_other_federal.tsv
CARD_NAME = {'company_pac': 'AnthroPAC'}   # the owner's words: the company's own PAC is "AnthroPAC" on a card
COUNT_UNIT = {'members': 'members', 'candidates': 'candidates'}
CENTS = 'cents of the filed amount'   # section 19: the owner's basis of a cents row (the same line, its filed cents)
STRICT = ('ANTHROPIC', 'ANTROPIC', 'ANTRHOPIC')
DONOR_COLS = ['person_key', 'name', 'counted_usd', 'state_usd', 'identity_confidence']


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def copy_rows(src, out, keep):
    lines = Path(src).read_text(encoding='utf-8').split('\n')
    kept = [lines[0]] + [ln for ln in lines[1:] if ln and keep(ln.split('\t'))]
    Path(out).write_text('\n'.join(kept) + '\n', encoding='utf-8')
    return len(kept) - 1


def write(p, header, rows):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join(str(r[h]) for h in header) + '\n')


def base(b):
    """The owner's bases, folded: on the line (refunds of such gifts with them), off the line, lead."""
    if b.startswith('lead'):
        return 'lead'
    return 'off' if ('no employer' in b) else 'on'


def main():
    ap = argparse.ArgumentParser()
    for a in ('--owner', '--catmap', '--lines', '--person', '--out', '--ruling'):
        ap.add_argument(a, required=True)
    ap.add_argument('--late', action='append', default=[])
    ap.add_argument('--dates-words', default='', help='the dates words, when the newest section of RULING.md gives them in another form')
    ap.add_argument('--published-before', default='', help='card_rows.tsv of this entry as published before')
    ap.add_argument('--lines-as-filed', action='append', default=[], help='a table of the owner\'s of lines as filed, copied byte for byte')
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    own, lns, who = Path(a.owner), Path(a.lines), a.person
    bad = []
    n1 = copy_rows(own / 'wide_final_by_donor.tsv', out / 'owner_rows_by_category_and_basis.tsv', lambda c: c[0] == who)
    dfull = [r for r in rd(lns / 'donors_full.tsv') if r['person_key'] == who]
    write(out / 'owner_row_donor_totals.tsv', DONOR_COLS, dfull)   # the columns the card uses; the study's earlier sums of other columns are not the final table's
    n3 = len(dfull)
    rf = [r for r in rd(own / 'refunds_taken_out.tsv') if r.get('giver') == who]
    n4 = copy_rows(own / 'refunds_taken_out.tsv', out / 'owner_rows_refunds_taken_out.tsv',
                   lambda c, h=Path(own / 'refunds_taken_out.tsv').read_text(encoding='utf-8').split('\n')[0].split('\t'): dict(zip(h, c)).get('giver') == who)
    Path(out / 'category_map.tsv').write_bytes(Path(a.catmap).read_bytes())
    inputs = [('wide_final_by_donor.tsv', sha(own / 'wide_final_by_donor.tsv'), n1, 'owner_rows_by_category_and_basis.tsv', 'rows of the person, byte for byte'),
              ('refunds_taken_out.tsv', sha(own / 'refunds_taken_out.tsv'), n4, 'owner_rows_refunds_taken_out.tsv', 'rows of the person, byte for byte'),
              ('donors_full.tsv', sha(lns / 'donors_full.tsv'), n3, 'owner_row_donor_totals.tsv', 'row of the person, columns ' + ', '.join(DONOR_COLS) + ' (its other columns are earlier sums of the study, not the final table)'),
              ('CATEGORY_MAP.tsv', sha(a.catmap), len(rd(a.catmap)), 'category_map.tsv', 'whole file, byte for byte'),
              ('RULING.md', sha(a.ruling), 1, 'dates.tsv', 'the dates words (the phrase "in filings received to ..." of its newest section that gives one)')]
    # tables of the final issue that hold no row of this person: read, listed, nothing to copy
    for n, col in (('wide_all_lines_outside.tsv', None), ('person_alias.tsv', None), ('outside_alias.tsv', None), ('late_destinations_read.tsv', None)):
        txt = (own / n).read_text(encoding='utf-8')
        hit = [ln for ln in txt.split('\n')[1:] if ln and (who in ln or who.replace(',', ', ') in ln.upper())]
        if hit:
            bad.append(f'{n} holds {len(hit)} rows that may be this person: look')
        inputs.append((n, sha(own / n), len(hit), '(none: no row of this person)', 'read for rows of the person'))
    # the dates words, from the newest section of RULING.md that gives them
    secs = re.split(r'\n(?=## )', Path(a.ruling).read_text(encoding='utf-8'))
    PH = re.compile(r'in filings (?:received|on file) to (?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}')
    said = [(sec.split('\n', 1)[0], PH.findall(sec)) for sec in secs if PH.search(sec)]
    if a.dates_words:
        words = a.dates_words
        said = ['given as an argument: ' + words]
    elif not said:
        bad.append('RULING.md gives no phrase "in filings received to <date>"')
        words = ''
    else:
        head, found = said[-1]
        words = found[0]
        if len(set(found)) != 1:
            bad.append(f'the newest section ({head}) gives two date phrases: {sorted(set(found))}')
        said = [f'{head}: "{words}"']
    dg = [r for r in rd(lns / 'donor_gifts.tsv') if r['person_key'] == who]
    of = [r for r in rd(lns / 'donor_other_federal.tsv') if r['person_key'] == who]
    copies = []
    for name, rows, src in (('lines_counted_to_members_and_candidates.tsv', dg, 'donor_gifts.tsv'), ('lines_other_federal.tsv', of, 'donor_other_federal.tsv')):
        before = [h for h in rows[0].keys() if h not in DROP]
        hdr = [h for h in before if h not in CUT]
        write(out / name, before, rows)
        sha_before = sha(out / name)
        write(out / name, hdr, rows)
        left = sorted((DROP | CUT) & set(rows[0]))
        inputs.append((src, sha(lns / src), len(rows), name, 'rows of the person; columns ' + ', '.join(left) + ' left out'))
        copies.append({'copy': name, 'source_table': src, 'sha256_of_the_source_table': sha(lns / src), 'rows': len(rows),
                       'columns_left_out': ', '.join(left) or '(none)',
                       'the_cut': ('column network_link (a note of another record) cut at the owner\'s word' if CUT & set(rows[0]) else '(no cut: the source has no column network_link)'),
                       'sha256_before_the_cut': sha_before if CUT & set(rows[0]) else '(the same as published)', 'sha256_as_published': sha(out / name)})
    late = []
    for i, p in enumerate([str(own / 'late_lines_kept.tsv')] + a.late, 1):
        rows = [r for r in rd(p) if (r.get('giver') or r.get('person')) == who]
        name = 'lines_late_first_filed_after_the_earlier_files.tsv' if i == 1 else f'lines_late_{i}.tsv'
        if rows:
            hdr = [h for h in rows[0].keys() if h not in DROP]
            write(out / name, hdr, rows)
            copies.append({'copy': name, 'source_table': Path(p).name, 'sha256_of_the_source_table': sha(p), 'rows': len(rows),
                           'columns_left_out': ', '.join(sorted(DROP & set(rows[0]))) or '(none)', 'the_cut': '(no cut: the source has no column network_link)',
                           'sha256_before_the_cut': '(the same as published)', 'sha256_as_published': sha(out / name)})
        inputs.append((Path(p).name, sha(p), len(rows), name if rows else '(none: no row of this person)', 'rows of the person; ' + (', '.join(sorted(DROP & set(rows[0]))) + ' left out' if rows and DROP & set(rows[0]) else 'no column left out')))
        late += [r for r in rows if r.get('kept_or_why', 'kept') == 'kept']
    ob = rd(out / 'owner_rows_by_category_and_basis.tsv')
    periods = sorted({r['period'] for r in ob})
    period = next((p for p in periods if p.endswith(' on')), '')
    start_year = period.split(' ')[0]
    if any(r['period'] != period for r in ob):
        bad.append('the owner holds rows of another period for this person: they are not on the card; look')

    def per_ok(d):
        return d >= f'{start_year}-01-01'
    # every line, in the owner's categories and bases
    L = []   # key, basis(on/off/lead/refund), usd, date, recipient, is_wiener, from_study
    for r in dg:
        L.append(('candidates' if r['is_candidate'] == 'yes' else 'members', 'on', D(r['usd']), r['date'],
                  r['member_key'] if r['is_candidate'] != 'yes' else r['committee_id'], r['set_name'] == 'Scott Wiener', True))
    of_tran = {}
    # section 20: the committee's kind on the date of the gift (the owner's table), where --owner holds it
    p20 = own / 'section20_kind_at_gift_date.tsv'
    k20 = {r['committee_id']: r for r in rd(p20)} if p20.exists() else {}
    placed = []
    for r in of:
        of_tran[len(L)] = r['tran_id']
        c = r['category']
        key = ('company_pac' if r['recipient_name'].upper().startswith('ANTHROPIC PBC POLITICAL ACTION') else 'other_pacs') if c == 'PAC' else CATMAP[c]
        s20 = k20.get(r['recipient_id'])
        if s20 and s20['from_date'] <= r['date'] <= s20['to_date'] and s20['category_at_the_gift'] != key:
            placed.append({'tran_id': r['tran_id'], 'date': r['date'], 'usd': r['other_usd'], 'recipient_id': r['recipient_id'],
                           'recipient_name_as_filed': r['recipient_name'], 'category_as_filed_in_the_line': c, 'category_by_the_fec_list': key,
                           'category_at_the_gift': s20['category_at_the_gift'], 'name_at_the_gift': s20['name_at_the_gift'],
                           'file_num': r['file_num'], 'identity_class': r['identity_class']})
            key = s20['category_at_the_gift']
        b = 'lead' if r['identity_class'] == 'lead only' else ('on' if any(w in r['employer_as_filed'].upper() for w in STRICT) else 'off')
        L.append((key, b, D(r['other_usd'] or '0'), r['date'], r['recipient_id'], False, False))
    for r in late:
        L.append((r['category'], 'on', D(r['usd']), r['date'], r.get('recipient_id') or r.get('recipient'), False, False))
    # section 19: the cents of a line's filed amount (the same line: dollars in, no line added)
    p19 = own / 'section19_cents.tsv'
    c19 = [r for r in rd(p19) if r['giver'] == who] if p19.exists() else []
    for r in c19:
        hit = [x for x in L if x[0] == r['category'] and x[3] == r['date'] and x[2] == D(r['held_usd']) and x[1] in ('on', 'off')]
        if len(hit) != 1:
            bad.append(f'section19_cents.tsv: the cents row of {r["date"]} {r["usd"]} matches {len(hit)} lines of the person here, not one')
            continue
        L.append((r['category'], 'cents-' + hit[0][1], D(r['usd']), r['date'], hit[0][4], False, False))
    for r in rf:
        b = 'off' if 'no employer' in r['basis'] else 'on'
        m = re.search(r'refund ([0-9]{4})([0-9]{2})([0-9]{2}) ', r['lines_that_show_it'])
        L.append((r['category'], 'refund-' + b, -D(r['usd']), f'{m.group(1)}-{m.group(2)}-{m.group(3)}' if m else '', r['committee_id'], False, False))
    # lines at a conduit PAC that the owner's table of conduit lines takes out (copies of a gift held at the named committee, or refunded)
    cp_path = own / 'conduit_pac_lines.tsv'
    if cp_path.exists():
        cp = [r for r in rd(cp_path) if r['person_key'] == who]
        n5 = copy_rows(cp_path, out / 'owner_rows_conduit_lines.tsv', lambda c: c[0] == who)
        inputs.append(('conduit_pac_lines.tsv', sha(cp_path), n5, 'owner_rows_conduit_lines.tsv' if n5 else '(none: no row of this person)', 'rows of the person, byte for byte'))
        for r in cp:
            hit = [i for i, x in enumerate(L) if not x[6] and x[4] == r['conduit_id'] and x[3] == r['date'] and x[2] == D(r['usd'])]
            tid = [i for i in hit if of_tran.get(i) == r['transaction']]
            if r['verdict'].startswith('out') and (tid or len(hit) == 1):
                L[(tid or hit)[0]] = None
            else:
                bad.append(f'conduit line {r["transaction"]} ({r["verdict"]}): not matched to one line here, or a move this script does not make: look')
        L = [x for x in L if x is not None]
    L = [x for x in L if per_ok(x[3])]
    # a refunded gift and its refund both come out (the owner's rule): for each refund, one gift line of the same committee, category and
    # basis, of at least the refunded dollars, leaves the count of lines and recipients (the latest such line, not one of the earlier card)
    gone = []
    for x in [x for x in L if x[1].startswith('refund')]:
        cand = [i for i, y in enumerate(L) if i not in gone and y[0] == x[0] and y[1] == x[1][7:] and y[4] == x[4] and y[2] >= -x[2] and not y[5] and not y[6]]
        if not cand:
            bad.append(f'a refund of {-x[2]} to {x[4]} matches no gift line here')
            continue
        gone.append(max(cand, key=lambda i: L[i][3]))
    # the check: every category and folded basis equal to the owner's row
    for k in sorted({x[0] for x in L} | {r['category'] for r in ob}):
        for b in ('on', 'off', 'lead'):
            mine = [x for x in L if x[0] == k and x[1].replace('refund-', '').replace('cents-', '') == b]
            theirs = [r for r in ob if r['category'] == k and base(r['basis']) == b]
            mu, ml = sum((x[2] for x in mine), D(0)), sum(1 for x in mine if not x[1].startswith(('refund', 'cents')))
            tu, tl = sum((D(r['usd']) for r in theirs), D(0)), sum(int(r['lines']) for r in theirs if 'refund' not in r['basis'] and not r['basis'].startswith(CENTS))
            if (mu, ml) != (tu, tl):
                bad.append(f'{k} / {b}: the lines here give {ml} lines and {mu}, the owner\'s rows {tl} lines and {tu}')
    cm = {r['key']: r for r in rd(a.catmap)}
    rows = []
    for k in [r['key'] for r in rd(a.catmap)]:
        theirs = [r for r in ob if r['category'] == k and base(r['basis']) != 'lead']
        if not theirs:
            continue
        add = [x for i, x in enumerate(L) if x[0] == k and x[1] in ('on', 'off') and i not in gone]
        on = sum((D(r['usd']) for r in theirs if base(r['basis']) == 'on'), D(0))
        off = sum((D(r['usd']) for r in theirs if base(r['basis']) == 'off'), D(0))
        if on + off == 0:
            continue
        study = sum((x[2] for x in L if x[0] == k and x[6]), D(0)) if k == 'members' else sum((x[2] for x in L if x[0] == k and x[5]), D(0))
        rows.append({'category': k, 'name_on_card': CARD_NAME.get(k, cm[k]['name_on_cards']),
                     'usd': f'{on + off:.2f}', 'usd_names_anthropic': f'{on:.2f}', 'usd_matched_by_name_and_zip': f'{off:.2f}',
                     'lines': sum(int(r['lines']) for r in theirs if 'refund' not in r['basis'] and not r['basis'].startswith(CENTS)) - sum(1 for i in gone if L[i][0] == k),
                     'recipients': len({x[4] for x in add}),
                     'recipient_unit': COUNT_UNIT.get(k, 'committees'),
                     'usd_in_earlier_card': f'{study:.2f}',
                     'usd_scott_wiener': f'{sum((x[2] for x in L if x[0] == k and x[5]), D(0)):.2f}',
                     'first_date': min(x[3] for x in add), 'last_date': max(x[3] for x in add)})
    first = {}
    for i, r in enumerate(ob):
        first.setdefault(r['category'], i)
    rows.sort(key=lambda r: (-D(r['usd']), first.get(r['category'], 10 ** 6)))   # equals in the owner's table's own order
    if [r['category'] for r in rows] != [r['category'] for r in sorted(rows, key=lambda r: (-D(r['usd']), r['category']))]:
        bad.append('rows of equal dollars: the table\'s own order differs from the earlier rule (the category key): look')
    # the owner's word (round 3): the row of members' committees on lines naming no employer or another stands straight under the Members row
    mo = [r for r in rows if r['category'] == 'members_other_lines']
    rows = [r for r in rows if r['category'] != 'members_other_lines']
    if mo:
        at = next((i for i, r in enumerate(rows) if r['category'] == 'members'), -1) + 1
        rows[at:at] = mo
    for i, r in enumerate(rows, 1):
        r['order'] = i
    lead = [x for x in L if x[1] == 'lead']
    # the members of the title: members of the counted lines, and the members whose committees hold the lines naming no employer or another
    mem_keys = sorted({r['member_key'] for r in dg if r['is_candidate'] != 'yes' and per_ok(r['date'])})
    mo_tran = {r['tran_id'] for r in of if r['identity_class'] != 'lead only' and CATMAP.get(r['category']) == 'members_other_lines' and per_ok(r['date'])}
    mo_tran -= {r['transaction'] for r in (cp if cp_path.exists() else []) if r['verdict'].startswith('out')}
    mlnc_path = lns / 'db_csv' / 'member_lines_not_counted.csv'
    raw = mlnc_path.read_text(encoding='utf-8').split('\n')
    parsed = list(csv.reader(raw[:1] + [ln for ln in raw[1:] if ln]))
    if len(parsed) != 1 + len([ln for ln in raw[1:] if ln]):
        bad.append('member_lines_not_counted.csv: a record spans two lines; the copy needs another way')
    mh = parsed[0]
    keep = [i for i, c in enumerate(parsed[1:], 1) if c[mh.index('person_key')] == who and c[mh.index('tran_id')] in mo_tran]
    mlnc = [dict(zip(mh, parsed[i])) for i in keep]
    (out / 'lines_member_committees_not_counted.csv').write_text('\n'.join([raw[0]] + [[ln for ln in raw[1:] if ln][i - 1] for i in keep]) + '\n', encoding='utf-8')
    inputs.append(('member_lines_not_counted.csv', sha(mlnc_path), len(keep), 'lines_member_committees_not_counted.csv',
                   'rows of the person whose transaction is one of the counted lines at members\' committees naming no employer or another, byte for byte'))
    if {r['tran_id'] for r in mlnc} != mo_tran:
        bad.append(f'member_lines_not_counted.csv names no member for {sorted(mo_tran - {r["tran_id"] for r in mlnc})}')
    mo_keys = sorted({r['member_key'] for r in mlnc})
    mo_row = next((r for r in rows if r['category'] == 'members_other_lines'), None)
    if mo_row and len({r['committee_id'] for r in mlnc}) != int(mo_row['recipients']):
        bad.append('the committees of member_lines_not_counted.csv are not the committees of the row')
    mem_row = next(r for r in rows if r['category'] == 'members')
    if len(mem_keys) != int(mem_row['recipients']):
        bad.append(f'the members of the counted lines ({len(mem_keys)}) are not the recipients of the Members row ({mem_row["recipients"]})')
    added = [k for k in mo_keys if k not in mem_keys]
    write(out / 'members_of_the_title.tsv', ['member_key', 'on_lines', 'committees_of_lines_naming_no_employer_or_another'],
          [{'member_key': k, 'on_lines': ('listing Anthropic' if k in mem_keys else '') + (' and ' if k in mem_keys and k in mo_keys else '') + ('naming no employer or another' if k in mo_keys else ''),
            'committees_of_lines_naming_no_employer_or_another': '; '.join(sorted({r['committee'] for r in mlnc if r['member_key'] == k}))} for k in sorted(set(mem_keys) | set(mo_keys))])
    donor = rd(out / 'owner_row_donor_totals.tsv')[0]
    hdr = ['order', 'category', 'name_on_card', 'usd', 'usd_names_anthropic', 'usd_matched_by_name_and_zip', 'lines', 'recipients', 'recipient_unit',
           'usd_in_earlier_card', 'usd_scott_wiener', 'first_date', 'last_date']
    write(out / 'card_rows.tsv', hdr, rows)
    tot = {'all_federal_usd': f'{sum((D(r["usd"]) for r in rows), D(0)):.2f}',
           'names_anthropic_usd': f'{sum((D(r["usd_names_anthropic"]) for r in rows), D(0)):.2f}',
           'matched_by_name_and_zip_usd': f'{sum((D(r["usd_matched_by_name_and_zip"]) for r in rows), D(0)):.2f}',
           'earlier_card_usd': donor['counted_usd'],
           'red_parts_usd': f'{sum((D(r["usd_in_earlier_card"]) for r in rows), D(0)):.2f}',
           'leads_usd': f'{sum((D(r["usd"]) for r in ob if base(r["basis"]) == "lead"), D(0)):.2f}',
           'leads_lines': sum(int(r['lines']) for r in ob if base(r['basis']) == 'lead'),
           'refunds_usd': f'{sum((D(r["usd"]) for r in rf), D(0)):.2f}', 'refunds_lines': len(rf), 'refunded_gift_lines_out': len(gone),
           'late_usd': f'{sum((D(r["usd"]) for r in late), D(0)):.2f}', 'late_lines': len(late),
           'state_usd': donor.get('state_usd', ''),
           'lines': sum(r['lines'] for r in rows), 'cents_of_filed_amounts_usd': f'{sum((D(r["usd"]) for r in c19), D(0)):.2f}', 'first_date': min(r['first_date'] for r in rows), 'last_date': max(r['last_date'] for r in rows),
           'period_start_year': start_year, 'dates_words': words,
           'members_and_other_lines_usd': f'{D(mem_row["usd"]) + (D(mo_row["usd"]) if mo_row else D(0)):.2f}',
           'members_and_other_lines_members': len(set(mem_keys) | set(mo_keys)),
           'members_on_lines_listing_anthropic': len(mem_keys), 'members_added_by_other_lines': len(added),
           'members_added_keys': ' '.join(added), 'members_of_other_lines_already_counted': ' '.join(k for k in mo_keys if k in mem_keys)}
    if tot['red_parts_usd'] != tot['earlier_card_usd']:
        bad.append(f'the study\'s counted lines here come to {tot["red_parts_usd"]}, the earlier card to {tot["earlier_card_usd"]}: the red mark needs the owner\'s word')
    for r in rows:
        if D(r['usd_in_earlier_card']) > D(r['usd_names_anthropic']):
            bad.append(f'{r["category"]}: the earlier card\'s part is larger than the row (a refund of a counted gift?): the red mark needs the owner\'s word')
    if p19.exists():
        n19 = copy_rows(p19, out / 'owner_rows_cents_of_filed_amounts.tsv', lambda c, h=p19.read_text(encoding='utf-8').split('\n')[0].split('\t'): dict(zip(h, c)).get('giver') == who)
        inputs.append(('section19_cents.tsv', sha(p19), n19, 'owner_rows_cents_of_filed_amounts.tsv' if n19 else '(none: no row of this person)', 'rows of the person, byte for byte'))
    if k20:
        cids = sorted({x['recipient_id'] for x in placed} | {r['recipient_id'] for r in of if r['recipient_id'] in k20})
        n20 = copy_rows(p20, out / 'owner_rows_kind_at_gift_date.tsv', lambda c: c[0] in cids)
        inputs.append(('section20_kind_at_gift_date.tsv', sha(p20), n20, 'owner_rows_kind_at_gift_date.tsv' if n20 else '(none: no committee of this person)',
                       'rows of the committees of the person\'s lines, byte for byte'))
        write(out / 'lines_placed_by_kind_at_gift_date.tsv', ['tran_id', 'date', 'usd', 'recipient_id', 'recipient_name_as_filed', 'category_as_filed_in_the_line',
              'category_by_the_fec_list', 'category_at_the_gift', 'name_at_the_gift', 'file_num', 'identity_class'], placed)
    if a.published_before:
        pb = Path(a.published_before)
        (out / 'card_rows_as_published_before.tsv').write_bytes(pb.read_bytes())
        inputs.append(('card_rows.tsv (as published before)', sha(pb), len(rd(pb)), 'card_rows_as_published_before.tsv', 'this entry\'s rows as published before, byte for byte'))
    for laf in a.lines_as_filed:
        lp = Path(laf)
        (out / lp.name).write_bytes(lp.read_bytes())
        inputs.append((lp.name, sha(lp), len(rd(lp)), lp.name, 'the study owner\'s lines as read at the filings, byte for byte'))
    write(out / 'copies.tsv', ['copy', 'source_table', 'sha256_of_the_source_table', 'rows', 'columns_left_out', 'the_cut', 'sha256_before_the_cut', 'sha256_as_published'], copies)
    write(out / 'card_totals.tsv', ['field', 'value'], [{'field': k, 'value': v} for k, v in tot.items()])
    write(out / 'dates.tsv', ['field', 'value'], [{'field': 'dates_words', 'value': words}, {'field': 'from', 'value': said[-1] if said else ''}])
    write(out / 'inputs.tsv', ['table_read', 'sha256', 'rows', 'copied_as', 'how'],
          [dict(zip(['table_read', 'sha256', 'rows', 'copied_as', 'how'], i)) for i in inputs])
    for b in bad:
        print('CHECK FAILED:', b)
    print('lines placed by the kind of their committee at the gift (section 20):', '; '.join(f"{x['date']} {x['usd']} {x['recipient_id']} {x['category_by_the_fec_list']} -> {x['category_at_the_gift']}" for x in placed) or 'none')
    print('record written:', len(rows), 'rows; all federal', tot['all_federal_usd'], '; leads', tot['leads_usd'], '; refunds of the person', tot['refunds_usd'],
          '; late lines', tot['late_usd'], '; dates:', words, '; checks', 'PASS' if not bad else 'FAIL')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
