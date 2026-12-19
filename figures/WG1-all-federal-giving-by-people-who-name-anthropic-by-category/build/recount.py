"""WG1: the study owner's table recounted from the lines in record/ (rule A35: the entry carries the table and its lines).
For each category, gifts dated Jan. 1, 2025 or later, lines that name Anthropic as employer, refunded money out: lines, people (a person whose
net in the category is above zero), dollars; the same three for the conduit row (two categories together); and every line of the
super PAC row. The selection is the owner's: record lines (donor_gifts.tsv, donor_other_federal.tsv, keys joined by
person_alias.tsv), lines of people outside the record (wide_all_lines_outside.tsv, kept; a person filed under two names joined by
outside_alias.tsv), lines first filed in the late reports (late_lines_kept.tsv; a destination read at the filing set by
late_destinations_read.tsv), the refunded money (refunds_taken_out.tsv, the rows taken out), the earmarked lines at a conduit PAC
(conduit_pac_lines.tsv: out, or moved to the lines of members' committees not in the Members row), and the campaigns' shares of gifts to
their joint committees that the tables also held at the joint committee (shares_held_twice.tsv: a late line that repeats a notice
line of the record is not in late_lines_kept.tsv; a share on a line that stays, kept late line or record lines, is taken out as a
negative line of its part and category, counted as no line); and a conduit's line in the record beside the committee's own line of
the same gift (conduit_copies_in_the_record.tsv: left out whole, or the part the committee's line holds taken out as a negative line,
counted as no line). Lines on a state party's Levin account are not in late_lines_kept.tsv
(late_lines_levin_account.tsv lists them).
Section 19 of the owner's ruling (the reconciliation with the one-method count): the lines the tables lacked and the refunds of two of
them (section19_found_lines.tsv, made by the owner's script from section19_added_lines.tsv and section19_giver_alias.tsv), the cents of
filed amounts (section19_cents.tsv, counted as no line), rows of the record left out or a refund netted on the line
(section19_record_rows.tsv), one refund not taken (section19_refunds_not_taken.tsv). lines(before19=True) leaves section 19 out and gives the
table as it stood before it.
Section 20 of the owner's ruling: a line is placed by what its committee was on the date of the gift (section20_kind_at_gift_date.tsv: a line
whose committee id is listed and whose date lies from from_date to to_date, both included, takes category_at_the_gift). The line tables
the owner's script writes (late lines, section 19's lines) carry the category already; lines(before20=True) puts those lines back in the
category of the FEC's list and applies nothing of section 20, which gives the table as it stood after section 19 (before19=True implies it).
Usage: imported by build/check.py; python3 -I -B build/recount.py prints the recount."""
import csv, re, collections
from decimal import Decimal as D
from pathlib import Path

E = Path(__file__).resolve().parent.parent
STRICT = re.compile(r'\b(ANTHROPIC|ANTROPIC|ANTRHOPIC)', re.I)
CATMAP = {'candidate who does not serve (non-member)': 'candidates', 'party committee': 'party',
          'joint fundraising committee not in the member sets': 'joint_other', 'PAC (leadership PAC)': 'other_pacs',
          'super PAC': 'super_hybrid', 'hybrid PAC': 'super_hybrid', 'other (not in the committee master)': 'other',
          'member or candidate-set committee (line not counted)': 'members_other_lines'}
REFUND = 'refunded money the tables still held, taken out'
CONDUIT_PACS = ('C00679191', 'C00767749')   # as the owner's script names them
REFUND_OFF = 'refunded money on a line naming no employer or another, taken out'
def tsv(p): return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))


def of_key(r):
    c = r['category']
    if c == 'PAC': return 'company_pac' if r['recipient_name'].upper().startswith('ANTHROPIC PBC POLITICAL ACTION') else 'other_pacs'
    return CATMAP[c]


def kinds(rec):
    """Section 20: committee id -> its row of section20_kind_at_gift_date.tsv (empty when the file is not in record/)."""
    p = Path(rec) / 'section20_kind_at_gift_date.tsv'
    return {r['committee_id']: r for r in tsv(p)} if p.exists() else {}


def list_category(r):
    """The category the FEC's list gives a committee of section20_kind_at_gift_date.tsv (its kind_in_the_fec_list, in CATMAP's words)."""
    k = re.sub(r' \(type \w\)$', '', r['kind_in_the_fec_list'])
    return CATMAP[k]


def lines(rec=None, before19=False, before20=False):
    """Every line on the basis of the card: (part, category, giver id, usd, is_refund, line detail)."""
    rec = Path(rec or E / 'record')
    before20 = before20 or before19
    K20 = kinds(rec)
    def s20(cid, date, cat):   # section 20, applied where a line takes its category from its committee
        t = K20.get(cid)
        if before20 or not t or not (t['from_date'] <= date <= t['to_date']): return cat
        return t['category_at_the_gift']
    def back20(cid, date, cat):   # before section 20: a line the owner's script placed by section 20 goes back to the list's category
        t = K20.get(cid)
        if not before20 or not t or not (t['from_date'] <= date <= t['to_date']) or cat != t['category_at_the_gift']: return cat
        return list_category(t)
    alias = {r['key_in_the_record']: r['counted_under'] for r in tsv(rec / 'person_alias.tsv')}
    oal = {}   # people outside the record filed under two names (name|city|state as filed -> the one they count under)
    if (rec / 'outside_alias.tsv').exists():
        oal = {tuple(r['giver_as_filed'].split('|')): tuple(r['counted_under'].split('|')) for r in tsv(rec / 'outside_alias.tsv')}
    def og(t): t = tuple(x.upper().strip() for x in t); return ('o',) + oal.get(t, t)
    dest = {}  # late lines whose destination the filing states: (filing, line) -> category
    if (rec / 'late_destinations_read.tsv').exists():
        dest = {(r['filing'], r['line']): r['category'] for r in tsv(rec / 'late_destinations_read.tsv')}
    L = []
    for r in tsv(rec / 'donor_gifts.tsv'):
        if r['date'] >= '2025-01-01':
            L.append(('record', s20(r['committee_id'], r['date'], 'candidates' if r['is_candidate'] == 'yes' else 'members'), alias.get(r['person_key'], r['person_key']), D(r['usd']), False,
                      (r['name_as_filed'], r['date'], r['committee_id'], r['committee'], r['employer_as_filed'], r['filing_file'], r['filing_tran'], 'donor_gifts.tsv')))
    cpl = {}   # earmarked lines at a conduit PAC: a copy or a refunded gift is out; a gift with no line at the named member's committee moves
    if (rec / 'conduit_pac_lines.tsv').exists():
        cpl = {(r['person_key'], r['date'], r['transaction']): r['verdict'] for r in tsv(rec / 'conduit_pac_lines.tsv')}
    ccr = set()   # a conduit's line in the record beside the committee's own line of the same gift: left out
    if (rec / 'conduit_copies_in_the_record.tsv').exists():
        ccr = {(r['person_key'], r['date'], r['tran_id'], r['recipient_id']): r for r in tsv(rec / 'conduit_copies_in_the_record.tsv')}
    seen_cc = set(); s19 = {}; seen19 = set()   # section 19: rows of the record left out, or a refund netted on the line
    if (rec / 'section19_record_rows.tsv').exists() and not before19:
        s19 = {(alias.get(r['person_key'], r['person_key']), r['date'], r['tran_id'], r['recipient_id']): r for r in tsv(rec / 'section19_record_rows.tsv')}
    for r in tsv(rec / 'donor_other_federal.tsv'):
        cc = ccr.get((r['person_key'], r['date'], r['tran_id'], r['recipient_id']))
        if cc:
            seen_cc.add((r['person_key'], r['date'], r['tran_id'], r['recipient_id']))
            if D(cc.get('usd_out') or cc.get('usd')) != D(r['other_usd'] or '0') and STRICT.search(r['employer_as_filed']) and r['date'] >= '2025-01-01':
                pk0 = alias.get(r['person_key'], r['person_key'])
                L.append(('record', s20(r['recipient_id'], r['date'], of_key(r)), pk0, -D(cc['usd_out']), True,
                          (r['name_as_filed'], r['date'], r['recipient_id'], r['recipient_name'], r['employer_as_filed'], r['file_num'], r['tran_id'], 'conduit_copies_in_the_record.tsv')))
            else: continue   # the whole line is the copy: left out
        pk = alias.get(r['person_key'], r['person_key'])
        k19 = (pk, r['date'], r['tran_id'], r['recipient_id']); q = s19.get(k19)
        if q:
            if D(r['other_usd'] or '0') != D(q['usd']) or k19 in seen19: raise SystemExit(f'section19_record_rows.tsv: {k19} does not fit its line')
            seen19.add(k19)
            if q['action'] == 'refund netted on the line':
                L.append(('record', s20(r['recipient_id'], r['date'], of_key(r)), pk, D(q['usd']), True,
                          (r['name_as_filed'], r['date'], r['recipient_id'], r['recipient_name'], r['employer_as_filed'], r['file_num'], r['tran_id'], 'section19_record_rows.tsv')))
            elif 'left out' not in q['action']: raise SystemExit(f"section19_record_rows.tsv: action {q['action']!r} not known")
            continue
        v = cpl.get((pk, r['date'], r['tran_id'])) if r['recipient_id'] in CONDUIT_PACS else None
        if v and v.startswith('out'): continue
        if r['date'] >= '2025-01-01' and r['identity_class'] != 'lead only' and STRICT.search(r['employer_as_filed']):
            L.append(('record', 'members_other_lines' if v else s20(r['recipient_id'], r['date'], of_key(r)), alias.get(r['person_key'], r['person_key']), D(r['other_usd'] or '0'), False,
                      (r['name_as_filed'], r['date'], r['recipient_id'], r['recipient_name'], r['employer_as_filed'], r['file_num'], r['sub_id'] or r['tran_id'], 'donor_other_federal.tsv')))
    if set(ccr) - seen_cc: raise SystemExit(f'conduit_copies_in_the_record.tsv: lines not found in donor_other_federal.tsv: {sorted(set(ccr) - seen_cc)}')
    if set(s19) - seen19: raise SystemExit(f'section19_record_rows.tsv: lines not found in donor_other_federal.tsv: {sorted(set(s19) - seen19)}')
    for r in tsv(rec / 'wide_all_lines_outside.tsv'):
        if r['kept_or_why_dropped'] == 'kept' and r['date'] >= '2025-01-01':
            g = og((r['name'], r['city'], r['state']))
            L.append(('outside', s20(r['recipient'], r['date'], 'other' if r['cat'] == 'conduit_unresolved' else r['cat']), g, D(r['amount']), False,
                      (r['name'], r['date'], r['recipient'], r['recipient_name'], r['employer'], r['file_num'], r['ptr'], 'wide_all_lines_outside.tsv')))
    for r in tsv(rec / 'late_lines_kept.tsv'):
        if r['date'] >= '2025-01-01':
            g = alias.get(r['giver'], r['giver']) if r['giver_kind'] == 'a record donor' else og(r['giver'].split('|'))
            L.append(('late', back20(r['recipient_id'], r['date'], dest.get((r['filing'], r['line']), r['category'])), g, D(r['usd']), False,
                      (r['name_as_filed'], r['date'], r['recipient_id'], '', r['employer_as_filed'], r['filing'], f"line {r['line']}", 'late_lines_kept.tsv')))
    late_at = {(r['filing'], r['line']): (alias.get(r['giver'], r['giver']) if r['giver_kind'] == 'a record donor' else og(r['giver'].split('|')))
               for r in tsv(rec / 'late_lines_kept.tsv')}
    if (rec / 'shares_held_twice.tsv').exists():
        for r in tsv(rec / 'shares_held_twice.tsv'):
            if r['part_out'] == 'record donors': part, g = 'record', alias.get(r['person_key'], r['person_key'])
            elif r['part_out'].startswith('first filed'):
                g = late_at.get((r['second_filing'], r['second_line']))
                if g is None: continue   # the late line is left out of late_lines_kept.tsv: nothing stands to take the share from
                part = 'late'
            else: raise SystemExit(f"shares_held_twice.tsv: part {r['part_out']!r} not known")
            L.append((part, r['category_out'], g, -D(r['usd_out']), True,
                      ('', r['notice_date'], r['joint_committee_id'], r['joint_committee_name'], '', r['notice_filing'], r['notice_transaction'], 'shares_held_twice.tsv')))
    for r in tsv(rec / 'refunds_taken_out.tsv'):
        if r['basis'] == REFUND:   # a refund on a line naming no employer, and a refunded lead, touch no total of this card
            g = alias.get(r['giver'], r['giver']) if r['part'] == 'record donors' else og(r['giver'].split('|'))
            L.append(('record' if r['part'] == 'record donors' else 'outside', r['category'], g, -D(r['usd']), True,
                      ('', '', r['committee_id'], '', '', '', '', 'refunds_taken_out.tsv')))
    if (rec / 'section19_found_lines.tsv').exists() and not before19:
        for r in tsv(rec / 'section19_found_lines.tsv'):
            g = alias.get(r['giver'], r['giver']) if r['giver_kind'].startswith('a record donor') else og(r['giver'].split('|'))
            if (r['kind'] == 'gift') != (D(r['usd']) > 0) or (r['kind'] == 'gift' and not STRICT.search(r['employer_as_filed'])): raise SystemExit(f'section19_found_lines.tsv: {r}')
            L.append(('found', back20(r['recipient_id'], r['date'], r['category']), g, D(r['usd']), r['kind'] != 'gift',
                      (r['name_as_filed'], r['date'], r['recipient_id'], '', r['employer_as_filed'], r['filing'], f"line {r['line']}", 'section19_found_lines.tsv')))
        for r in tsv(rec / 'section19_cents.tsv'):   # the cents of a line already counted: no line of its own
            g = og(r['giver'].split('|')) if '|' in r['giver'] else alias.get(r['giver'], r['giver'])
            L.append(('found', r['category'], g, D(r['usd']), True, (r['name_as_filed'], r['date'], '', '', '', r['filing'], f"line {r['line']}", 'section19_cents.tsv')))
    if (rec / 'section19_refunds_not_taken.tsv').exists() and before19:   # the refund the table before section 19 still netted
        for r in tsv(rec / 'section19_refunds_not_taken.tsv'):
            nm = re.sub(r'[^A-Z,]', '', r['person'].split(':')[-1].upper())
            gs = {l[2] for l in L if isinstance(l[2], tuple) and l[0] != 'record' and re.sub(r'[^A-Z,]', '', l[2][1]) == nm and l[5][2] == r['committee_id']}
            if len(gs) != 1: raise SystemExit(f"section19_refunds_not_taken.tsv: {r['person']}: {gs}")
            L.append(('outside', 'candidates', gs.pop(), -D(r['usd']), True, ('', '', r['committee_id'], '', '', '', '', 'section19_refunds_not_taken.tsv')))
    return L


THIN = ('members_other_lines', 'held_for_nominee', 'other')   # the three parts of the thin row


def roll(L, cats):
    ls = [l for l in L if l[1] in cats]
    net = collections.defaultdict(lambda: D(0))
    for l in ls: net[l[2]] += l[3]
    return sum(1 for l in ls if not l[4]), sum(1 for v in net.values() if v > 0), sum((l[3] for l in ls), D(0))


def table(rec=None, before19=False, before20=False):
    L = lines(rec, before19, before20)
    cats = sorted({l[1] for l in L})
    T = {c: roll(L, {c}) for c in cats}
    T['conduit'] = roll(L, set(THIN))
    T['total'] = roll(L, set(cats))
    return T, L


def super_lines(L):
    """The lines of the super PAC row, largest first (a refund would stand as its own negative line; there is none)."""
    S = [l for l in L if l[1] == 'super_hybrid']
    return sorted(S, key=lambda l: (-l[3], l[5][1], l[5][0]))


def name_pairs(L):
    """Names that may be one person each: two people of the count (net above zero in some row) with the same last name and the same
    first word of the first name, as filed (another town, or a longer name). None is proven; each counts as filed. Returns
    [(person, rows), (person, rows)] for each pair, and the rows in which both members of a pair stand."""
    net = collections.defaultdict(lambda: D(0))
    for l in L: net[(l[2], l[1])] += l[3]
    rows = collections.defaultdict(set)
    for (g, c), v in net.items():
        if v > 0: rows[g].add(c)
    def nk(g):
        name = g[1] if isinstance(g, tuple) else g.replace(',', ', ')
        last, _, first = name.partition(',')
        return (re.sub(r'[^A-Z]', '', last.upper()), (first.strip().split() or [''])[0].upper())
    grp = collections.defaultdict(list)
    for g in rows: grp[nk(g)].append(g)
    out = []
    for k in sorted(grp):
        gs = sorted(grp[k], key=str)
        if len(gs) > 1: out.append(([(g, sorted(rows[g])) for g in gs], sorted(set.intersection(*[rows[g] for g in gs]))))
    return out


if __name__ == '__main__':
    T, L = table()
    for k, v in T.items(): print(k, v[0], v[1], f'{v[2]:.2f}')
    P = name_pairs(L)
    print(f'names that may be one person each (same last name and first name as filed, another town or a longer name; none proven): {len(P)} pairs; pairs standing twice in one row: {sum(1 for _, both in P if both)}')
    for ps, both in P: print('  ' + ' / '.join(f"{'|'.join(g[1:]) if isinstance(g, tuple) else g} ({', '.join(r)})" for g, r in ps) + (f'  BOTH IN {both}' if both else ''))
