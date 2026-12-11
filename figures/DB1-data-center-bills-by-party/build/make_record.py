"""Makes the record of the card from the input tables held in record/: record.tsv (every value the picture and the texts print, what it
is, how it was counted, and the sha256 of each file it was read from), record/counted_rows.tsv (one row for each member of Congress on
each bill counted, with the member's party from the members table and the line of the bills table it was read from),
record/post_not_counted.tsv (the one own post for a pause that the record holds and does not count), record/bill_by_release.tsv (the
bill of Dec. 9, 2026: its sponsor's release, its text and its status file), record/input_tables.tsv, and elements.tsv (every text drawn on the picture, its size, the record rows it rests on, and the record row of any emphasis).
The rule of every count (rule B1): a member counts on a bill when the bills table has a row for the member on that bill as sponsor or
cosponsor with withdrawn = no, and the member is one of the serving members of the members table (533; party and chamber from it). The
bills table is HK1's, and one bill more: S. 5889, whose members are those of its status file held in record/status_files/ (its sponsor;
its cosponsors, none on the day read) and whose class is read from its text held in record/release/ (record/release/release_and_text.tsv,
the deciding words), by HK1's rule.
A member on two bills of one class counts once in that class. The class is the bills table's column what_the_bill_does_about_a_pause:
IMPOSES A PAUSE; NO PAUSE: BARS OR CONDITIONS BUILDING IN ONE RESPECT; PROTECTS A STATE'S OR A LOCALITY'S POWER (and, not drawn,
OPPOSES A PAUSE and SAYS NOTHING ON A PAUSE).
The exact test (rule B2): for each class drawn, the Democrats on it of all Democrats beside the Republicans on it of all Republicans, by
Fisher's exact test, two-sided: every table with the same margins is weighed by its hypergeometric probability, and the p-value is the
sum over the tables as probable as the observed one or less, in exact fractions (Python's fractions and math.comb), printed with three
significant digits, rounded half up.
Usage: python3 -I -B build/make_record.py --record-dir <the folder record/ of this entry> --out <new folder>
Writes only into the new folder (refuses files that exist); removes nothing."""
import argparse
import csv
import hashlib
import io
import re
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

HK1C = 'd1a4e1d3ad9d37abacec444805752f726d5a39e5'
POSTC = '02e40dbed5ae1017e6560e095ce7333f8bb111d0'
HK1P = 'figures/HK1-chip-hawks-and-the-data-center-pause/'
REPO = 'https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts'
GOV = 'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/'
READ = 'read 2026-12-11'
INPUTS = {
    'bills': ('hk1/bills_by_member.tsv', f'{REPO}/blob/{HK1C}/{HK1P}record/bills_by_member.tsv', f'commit {HK1C}'),
    'chip': ('hk1/chip_bills_by_member.tsv', f'{REPO}/blob/{HK1C}/{HK1P}record/chip_bills_by_member.tsv', f'commit {HK1C}'),
    'outside': ('hk1/outside.tsv', f'{REPO}/blob/{HK1C}/{HK1P}record/outside.tsv', f'commit {HK1C}'),
    'limits': ('hk1/LIMITS.md', f'{REPO}/blob/{HK1C}/{HK1P}LIMITS.md', f'commit {HK1C}'),
    'members': ('members/members.tsv', f'{REPO}/blob/{POSTC}/data/members/members.tsv', f'commit {POSTC}'),
    'release': ('release/release_and_text.tsv', 'made from the saved release and text (sources.tsv)', 'read 2026-12-11'),
    'text': ('release/OFFICIAL-Moratorium-on-AI-Data-Centers-Act.pdf',
             'https://www.hawley.senate.gov/wp-content/uploads/2026/12/OFFICIAL-Moratorium-on-AI-Data-Centers-Act.pdf', 'saved 2026-12-11T08:40:17Z'),
    'reread': ('reread/status_files_read_again.tsv', 'made from the saved status files (sources.tsv)', 'read 2026-12-11'),
    'search': ('reread/search.tsv', 'made from the saved status files (sources.tsv)', 'read 2026-12-11'),
    'newbills': ('reread/bills_introduced_from_dec_1.tsv', 'made from the saved status files (sources.tsv)', 'read 2026-12-11'),
}
STATUS = ['hr10119', 'hr11002', 'hr11100', 'hr11175', 'hr8241', 'hr9262', 'hr9442', 'hr9777', 'hr9939', 'hres1471', 's3682', 's3852',
          's4214', 's5658', 's5889']
for _b in STATUS:
    _t = _b.rstrip('0123456789')
    INPUTS['st_' + _b] = (f'status_files/BILLSTATUS-119{_b}.xml', f'{GOV}{_t}/BILLSTATUS-119{_b}.xml', READ + ' (in the zip of its type)')
# the public posts table, not copied here (27150981 bytes): named by its address and sha256 for the one post the card names
POSTS_TABLE = ('data/posts/posts_all.tsv', '4a23d0265da13d8e1f140bd82592d5fcd503be1dacc8e91c5f191b6f03477672', 27150981)
POST = ('https://x.com/HawleyMO/status/2120540934287114356', '2026-11-11', 'MORATORIUM on data centers')
CLASSES = [('pause', 'IMPOSES A PAUSE', 'a bill that imposes a pause'),
           ('bars', 'NO PAUSE: BARS OR CONDITIONS BUILDING IN ONE RESPECT', 'a bill that bars or conditions building in one respect'),
           ('protects', "PROTECTS A STATE'S OR A LOCALITY'S POWER", "a bill that protects a State's or a locality's power over data centers"),
           ('opposes', 'OPPOSES A PAUSE', 'a bill that opposes a pause'),
           ('nothing', 'SAYS NOTHING ON A PAUSE', 'a bill that says nothing on a pause')]
WORDS_OF = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}
HEADS = {'pause': 'On a bill that imposes a pause', 'bars': 'On a bill that bars or conditions building in one respect',
         'protects': "On a bill that protects a State's or a locality's power over data centers (no pause imposed)"}
PARTIES = [('D', 'Democrats'), ('I', 'Independents'), ('R', 'Republicans')]
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def sha(b):
    return hashlib.sha256(b).hexdigest()


def table(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8')), delimiter='\t', quoting=csv.QUOTE_NONE))


def day(iso):
    y, m, d = iso.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


def pct(a, b):
    """a share in percent to one decimal, rounded half up, in whole-number arithmetic"""
    t = (2000 * a + b) // (2 * b)
    return f'{t // 10}.{t % 10}'


def fisher_two_sided(a, n1, c, n2):
    """Fisher's exact test, two-sided, of a of n1 beside c of n2, in exact fractions"""
    m = a + c
    whole = comb(n1 + n2, m)
    prob = {k: Fraction(comb(n1, k) * comb(n2, m - k), whole) for k in range(max(0, m - n2), min(m, n1) + 1)}
    return sum((q for q in prob.values() if q <= prob[a]), Fraction(0))


def sig3(f):
    """a fraction with three significant digits, rounded half up: 0.0634 from 0.001 up, 1.91e-07 below; 1 for 1"""
    if f >= 1:
        return '1'
    e = 0
    while f * 10 ** (e + 1) < 1:
        e += 1
    n = int((f * 10 ** (e + 3) * 2 + 1) // 2)
    if n == 1000:
        n, e = 100, e - 1
    if e <= 2:
        return '0.' + '0' * e + str(n)
    return f'{n // 100}.{n % 100:02d}e-{e + 1:02d}'


def release_rows(raw, S, M):
    """the bill of Dec. 9 as rows of the form of the bills table, read from its status file (members) and from release_and_text.tsv
    (its class from the text, its name as the release prints it), and the record row of record/bill_by_release.tsv"""
    import xml.etree.ElementTree as ET
    rel = table(raw['release'])[0]
    if rel['text_sha256'] != S['text'] or rel['status_file_sha256'] != S['st_s5889']:
        sys.exit('make_record: the text or the status file held is not the one release_and_text.tsv names')
    b = ET.fromstring(raw['st_s5889']).find('bill')
    kind = {'HR': 'H.R.', 'S': 'S.', 'HRES': 'H.Res.', 'SRES': 'S.Res.'}[b.findtext('type')]
    number = f"{kind} {b.findtext('number')}"
    if number != rel['number_in_the_status_files'] or b.findtext('introducedDate') != rel['day_the_release_gives']:
        sys.exit('make_record: the status file does not give the number or the day of release_and_text.tsv')
    who = [(x.findtext('bioguideId'), 'sponsor', '', x.findtext('fullName'), '') for x in b.findall('sponsors/item')]
    who += [(x.findtext('bioguideId'), 'cosponsor', x.findtext('sponsorshipDate') or '', x.findtext('fullName'),
             x.findtext('sponsorshipWithdrawnDate') or '') for x in b.findall('cosponsors/item')]
    rows, out = [], []
    for mid, role, date, name, wd in who:
        rows.append({'bill': number, 'found_by': 'title', 'text_read': 'yes', 'introduced': b.findtext('introducedDate'),
                     'title': rel['bill_name_as_the_release_prints_it'], 'member_id': mid, 'name_as_printed': name, 'role': role,
                     'cosponsor_date': date, 'withdrawn': 'yes' if wd else 'no', 'what_the_bill_does_about_a_pause': rel['what_the_bill_does_about_a_pause'],
                     'status_file_sha256': S['st_s5889']})
        m = M.get(mid, {'name': '-', 'party': '-', 'chamber': '-'})
        out.append([number, rel['bill_name_as_the_release_prints_it'], b.findtext('introducedDate'), mid, m['name'], m['party'], m['chamber'],
                    role + (' (the release: introduced)' if role == 'sponsor' else ''), str(len(b.findall('cosponsors/item'))),
                    rel['release_address'], rel['release_saved_utc'], rel['release_sha256'], rel['release_bytes'],
                    rel['release_passage_introduced'], rel['release_passage_what_the_bill_does'], rel['number_printed_in_the_release'],
                    rel['cosponsor_named_in_the_release'], rel['text_address_the_release_links'], rel['text_sha256'], rel['text_bytes'],
                    rel['text_held_here'], rel['text_deciding_words'], rel['text_exception_words'], rel['text_conditions'],
                    rel['text_pause_years'], rel['what_the_bill_does_about_a_pause'], S['st_s5889'], rel['status_file_held_here'],
                    rel['status_files_hold_the_bill'], rel['status_listing_address'], rel['status_listing_saved_utc'][:10],
                    rel['status_listing_sha256'], ' | '.join([S['release'], S['text'], S['st_s5889'], S['members']])])
    head = ['bill', 'name_as_the_release_prints_it', 'introduced', 'member_id', 'member', 'party', 'chamber', 'role', 'cosponsors_in_the_status_file',
            'release_address', 'release_saved_utc', 'release_sha256', 'release_bytes', 'release_passage_introduced',
            'release_passage_what_the_bill_does', 'number_printed_in_the_release', 'cosponsor_named_in_the_release', 'text_address',
            'text_sha256', 'text_bytes', 'text_held_here', 'text_deciding_words', 'text_exception_words', 'text_conditions',
            'text_pause_years', 'what_the_bill_does_about_a_pause', 'status_file_sha256', 'status_file_held_here', 'status_files_hold_the_bill',
            'status_listing_address', 'status_listing_day', 'status_listing_sha256', 'read_from_sha256']
    return rows, ['\t'.join(head)] + ['\t'.join(r) for r in out], rel


def counts(bills, members):
    """{class key: {'rows': [(line, row)], 'members': {id}, 'bills': [bill in order of introduction]}} under rule B1"""
    M = {r['bioguide']: r for r in members}
    out = {}
    for key, cls, _ in CLASSES:
        rows = [(i + 2, r) for i, r in enumerate(bills)
                if r['what_the_bill_does_about_a_pause'] == cls and r['withdrawn'] == 'no' and r['member_id'] in M
                and r['role'] in ('sponsor', 'cosponsor')]
        bl = sorted({r['bill'] for _, r in rows}, key=lambda b: (next(r['introduced'] for _, r in rows if r['bill'] == b), b))
        out[key] = {'rows': rows, 'members': {r['member_id'] for _, r in rows}, 'bills': bl}
    return out


def make(D):
    raw = {k: (D / v[0]).read_bytes() for k, v in INPUTS.items()}
    S = {k: sha(b) for k, b in raw.items()}
    hk1_bills, members = table(raw['bills']), table(raw['members'])
    M = {r['bioguide']: r for r in members}
    rel_rows, bbr, rel = release_rows(raw, S, M)
    bills = hk1_bills + rel_rows
    where = [('record/hk1/bills_by_member.tsv', i + 2, S['bills']) for i in range(len(hk1_bills))] + \
            [('record/bill_by_release.tsv', i + 2, S['release'] + ' | ' + S['text'] + ' | ' + S['st_s5889']) for i in range(len(rel_rows))]
    C = counts(bills, members)
    BS = ('bills', 'release', 'st_s5889')
    hk1_set = {r['bill'] for r in hk1_bills}
    rec = []

    def put(i, v, what, how, *src):
        rec.append((i, str(v), what, how, ' | '.join(S[s] if s in S else s for s in src)))

    def val(i):
        return next(r[1] for r in rec if r[0] == i)

    mon = '|'.join(re.escape(m) for m in MONTHS)
    lim = raw['limits'].decode('utf-8')
    serving = re.search(r'a member serving on ((?:' + mon + r') [0-9]{1,2}, [0-9]{4})', lim).group(1)
    asof = re.search(r'Nothing is open on bills as of ((?:' + mon + r') [0-9]{1,2}, [0-9]{4})', lim).group(1)
    put('card.serving', serving, 'the day the members of the members table were serving, as the published record of HK1 gives it',
        'HK1 LIMITS.md, point 1: a member serving on that day', 'limits', 'members')
    put('card.saved', asof, 'the day as of which the published record of HK1 holds the bills and their sponsors and cosponsors',
        'HK1 LIMITS.md: nothing open on bills as of that day', 'limits', 'bills')
    base = {p: sum(1 for r in members if r['party'] == p) for p, _ in PARTIES}
    put('base.all', len(members), 'serving members of Congress in the members table', 'rows of members.tsv', 'members')
    for p, name in PARTIES:
        put(f'base.{p}', base[p], f'{name} among them', f'rows of members.tsv with party {p}', 'members')
        for ch in ('House', 'Senate'):
            put(f'base.{p}.{ch}', sum(1 for r in members if r['party'] == p and r['chamber'] == ch), f'{name} in the {ch}',
                f'rows of members.tsv with party {p} and chamber {ch}', 'members')
    put('bills.rows', len(hk1_bills), 'rows of the bills table of HK1', 'rows of bills_by_member.tsv', 'bills')
    put('bills.withdrawn_rows', sum(1 for r in hk1_bills if r['withdrawn'] != 'no'), 'rows of the bills table of HK1 with withdrawn other than no',
        'rows of bills_by_member.tsv', 'bills')
    put('release.rows', len(rel_rows), 'rows of record/bill_by_release.tsv: the members on S. 5889 in its status file', 'sponsor and cosponsors '
        'of the status file held', 'release', 'st_s5889', 'members')
    put('release.member', '; '.join(M[r['member_id']]['name'] for r in rel_rows), 'the members on the bill of Dec. 9, 2026 (S. 5889), names '
        'from members.tsv', 'the status file\'s sponsor and cosponsors', 'st_s5889', 'members')
    put('release.party', '; '.join(M[r['member_id']]['party'] for r in rel_rows), 'their party, from members.tsv', 'column party', 'members', 'st_s5889')
    put('release.cosponsors', sum(1 for r in rel_rows if r['role'] == 'cosponsor'), 'cosponsors of S. 5889 in its status file on the day read',
        'cosponsors/item of the status file', 'st_s5889')
    put('release.number_printed', rel['number_printed_in_the_release'], 'the bill number the release of Dec. 9, 2026 prints',
        'the saved release read whole (record/bill_by_release.tsv; build/check.py --own tests it at the saved page)', 'release')
    put('release.cosponsor_named', rel['cosponsor_named_in_the_release'], 'a cosponsor the release names', 'the saved release read whole', 'release')
    put('release.day', rel['day_the_release_gives'], 'the day of the release and, by the status file, the day S. 5889 was introduced',
        'release_and_text.tsv; status file introducedDate', 'release', 'st_s5889')
    put('release.pause_years', rel['text_pause_years'], 'the years of the pause in the text of S. 5889 (section 3(a): the 1-year period)',
        'release_and_text.tsv, text_deciding_words; build/check.py finds the words in the text', 'release', 'text')
    put('release.conditions', rel['text_conditions'], 'the conditions under which building may go on in the text of S. 5889 (section 3(b), '
        'paragraphs (1) to (5))', 'release_and_text.tsv; build/check.py counts the paragraphs in the text', 'release', 'text')
    put('release.class', rel['what_the_bill_does_about_a_pause'], 'the class of S. 5889, read from its text by the rule of HK1 (the text bars '
        'building or upgrading for a time, with conditions)', 'release_and_text.tsv, text_deciding_words', 'release', 'text')
    sr = {r['item']: r['value'] for r in table(raw['search'])}
    put('card.read', sr['read_utc'][:10], 'the day govinfo\'s status files were read again (the zips of every bill type)', 'reread/search.tsv, read_utc', 'search')
    put('card.newest_act', sr['newest_act'], 'the newest day of any act in the status files read: introduced, an action, a cosponsor joining '
        'or withdrawing', 'reread/search.tsv', 'search')
    for k in ('files_read', 'introduced_from_dec_1', 'found', 'found_by_title', 'new_to_the_record', 'control', 'printed_text_s5889',
              'printed_text_newest'):
        put(f'search.{k}', sr[k], next(r['what'] for r in table(raw['search']) if r['item'] == k), 'reread/search.tsv', 'search')
    put('search.new_bills', '; '.join(r['bill'] for r in table(raw['newbills']) if r['in_the_bills_table_of_hk1'] == 'no'),
        'the bills found that the bills table of HK1 does not hold', 'reread/bills_introduced_from_dec_1.tsv', 'newbills')
    rr = table(raw['reread'])
    put('reread.files', len(rr), 'status files held and read again: the bills the card names and S. 5889', 'reread/status_files_read_again.tsv', 'reread')
    put('reread.same', sum(1 for r in rr if r['same_file_as_hk1'] == 'yes'), 'of them, the same file as HK1 read (the same sha256)',
        'column same_file_as_hk1', 'reread')
    for k, c in (('added', 'cosponsors_added_since_hk1'), ('gone', 'cosponsors_gone_since_hk1'), ('withdrawn', 'withdrawn_since_hk1')):
        put(f'reread.{k}', sum(len(r[c].split(', ')) for r in rr if r[c] not in ('none', '-')), f'cosponsors {k} since the files HK1 read, '
            'over the bills the card names', f'column {c}', 'reread')
    ns = [r for r in bills if r['member_id'] not in M]
    put('notserving.rows', len(ns), 'rows of the bills table whose member id is not in the members table (not counted): '
        + '; '.join(sorted({r['name_as_printed'] for r in ns})), 'rows of bills_by_member.tsv', *BS, 'members')
    for key, cls, _ in CLASSES:
        put(f'notserving.{key}', sum(1 for r in ns if r['what_the_bill_does_about_a_pause'] == cls),
            f'of them, rows of the class {cls}', 'rows of bills_by_member.tsv', *BS, 'members')
    for key, cls, words in CLASSES:
        c = C[key]
        put(f'{key}.members', len(c['members']), f'serving members on {words}', 'rule B1, each member once', *BS, 'members')
        put(f'{key}.bills', len(c['bills']), f'bills of the class {cls} with a serving member on them', 'rule B1', *BS, 'members')
        for p, name in PARTIES:
            n = sum(1 for m in c['members'] if M[m]['party'] == p)
            put(f'{key}.{p}', n, f'{name} on {words}', 'rule B1, party from members.tsv', *BS, 'members')
            put(f'{key}.{p}.pct', pct(n, base[p]), f'{name} on {words}, in percent of the {base[p]} {name} in Congress',
                'rule B1; half up to one decimal', *BS, 'members')
            put(f'{key}.{p}.on_none', base[p] - n, f'{name} on no {words[2:]}', f'base.{p} less {key}.{p}', *BS, 'members')
            for ch in ('House', 'Senate'):
                put(f'{key}.{p}.{ch}', sum(1 for m in c['members'] if M[m]['party'] == p and M[m]['chamber'] == ch),
                    f'{name} of the {ch} on {words}', 'rule B1', *BS, 'members')
        if key != 'nothing':
            for j, b in enumerate(c['bills'], 1):
                rs = [r for _, r in c['rows'] if r['bill'] == b]
                src = ('bills',) if b in hk1_set else ('release', 'st_s5889')
                tw = 'as the bills table prints it' if b in hk1_set else 'as its sponsor\'s release prints it (section 1 of its text: its short title)'
                put(f'{key}.bill{j}.number', b, f'bill {j} of the class, by the day introduced', 'column bill' if b in hk1_set else
                    'the status file held: type and number', *src)
                put(f'{key}.bill{j}.title', rs[0]['title'], f'the title of {b} {tw}', 'column title', *src)
                put(f'{key}.bill{j}.introduced', rs[0]['introduced'], f'the day {b} was introduced', 'column introduced', *src)
                put(f'{key}.bill{j}.members', len({r['member_id'] for r in rs}), f'serving members on {b}', 'rule B1', *src, 'members')
                put(f'{key}.bill{j}.status_file', rs[0]['status_file_sha256'], f'the sha256 of govinfo\'s status file of {b} '
                    '(held in record/status_files/ and read again on the day of card.read)', 'column status_file_sha256', *src)
                put(f'{key}.bill{j}.newest_cosponsor', max([r['cosponsor_date'] for r in rs if r['cosponsor_date']] or ['-']),
                    f'the newest cosponsor date on {b}', 'column cosponsor_date', *src)
        if key in ('pause', 'bars', 'protects'):
            p_ = fisher_two_sided(int(val(f'{key}.D')), base['D'], int(val(f'{key}.R')), base['R'])
            put(f'{key}.test_p', sig3(p_), f'exact test, Democrats on {words} of all Democrats beside Republicans of all Republicans',
                'rule B2: Fisher, two-sided, exact fractions, three significant digits', *BS, 'members')
    reps = sorted((m for m in C['bars']['members'] if M[m]['party'] == 'R'), key=lambda m: M[m]['name'])
    for j, m in enumerate(reps, 1):
        bl = sorted({r['bill'] for _, r in C['bars']['rows'] if r['member_id'] == m})
        roles = sorted({r['role'] for _, r in C['bars']['rows'] if r['member_id'] == m})
        put(f'bars.R{j}', M[m]['name'], 'Republican on a bill that bars or conditions building in one respect: ' + ', '.join(
            f'{b} ({next(r["title"] for _, r in C["bars"]["rows"] if r["bill"] == b)})' for b in bl) + f'; {", ".join(roles)}',
            'rule B1', *BS, 'members')
    for m in sorted(C['opposes']['members']):
        put('opposes.name', M[m]['name'], f'the member on the bill that opposes a pause, party {M[m]["party"]}', 'rule B1', *BS, 'members')
    put('pause.I.name', '; '.join(M[m]['name'] for m in sorted(C['pause']['members']) if M[m]['party'] == 'I'),
        'the Independent on a bill that imposes a pause', 'rule B1', *BS, 'members')
    either = C['pause']['members'] | C['bars']['members']
    put('either.members', len(either), 'serving members on a bill that imposes a pause or on one that bars or conditions building',
        'rule B1', *BS, 'members')
    put('either.both', len(C['pause']['members'] & C['bars']['members']), 'of them, on both kinds of bill', 'rule B1', *BS, 'members')
    for p, name in PARTIES:
        put(f'either.{p}', sum(1 for m in either if M[m]['party'] == p), f'{name} on either kind', 'rule B1', *BS, 'members')
    nd = sum(1 for m in either if M[m]['party'] == 'D')
    put('either.D.on_none', base['D'] - nd, 'Democrats on neither kind of bill', 'base.D less either.D', *BS, 'members')
    put('either.D.pct', pct(nd, base['D']), 'either.D in percent of base.D', 'half up to one decimal', *BS, 'members')
    chip = table(raw['chip'])
    for i, r in enumerate(chip):
        cell = r['in_the_window_for_a_pause_or_a_limit']
        if cell.startswith('FOR A PAUSE') and 'post' in cell:
            put('post.name', r['member'], f'the member the chip-bills table marks for a pause by an own post, party {r["party"]}, '
                f'chamber {r["chamber"]}: line {i + 2}, column in_the_window_for_a_pause_or_a_limit: {cell}',
                'chip_bills_by_member.tsv rows whose cell begins FOR A PAUSE and names a post', 'chip')
            put('post.party', r['party'], 'that member\'s party, as the chip-bills table prints it', 'column party', 'chip')
            put('post.date', cell.split('from ')[-1], 'the day of that post, as the chip-bills table prints it', 'the cell, after from', 'chip')
    outside = table(raw['outside'])
    seen = []
    for i, r in enumerate(outside):
        if r['member'] in seen or r['outside_class'].startswith('AGAINST') or r['outside_class'].startswith('CALLS'):
            continue
        seen.append(r['member'])
        put(f'outside.{len(seen)}', r['member'], f'outside.tsv line {i + 2}: {r["outside_class"]}; {r["kind"]}; {r["date"]}',
            'outside.tsv rows of a class for a pause or naming a right to pause, each member once', 'outside')
    put('card.rows', 3, 'the classes drawn as rows', 'a choice of the drawing', 'bills')
    rows = ['class\tbill\tintroduced\ttitle\tmember_id\tname_as_printed\trole\tparty\tchamber\tread_at\tstatus_file_sha256\tread_from_sha256']
    for key, _, _ in CLASSES[:4]:
        for ln, r in C[key]['rows']:
            m = M[r['member_id']]
            wf, wl, ws = where[ln - 2]
            rows.append('\t'.join([key, r['bill'], r['introduced'], r['title'], r['member_id'], r['name_as_printed'], r['role'],
                                   m['party'], m['chamber'], f'{wf} line {wl}', r['status_file_sha256'], ws + ' | ' + S['members']]))
    R = {i: v for i, v, *_ in rec}
    post = ['member\tparty\tdate\taddress\tdeciding_words\tposts_table\tposts_table_sha256\tposts_table_bytes\tclass_in_the_chip_bills_table\tread_from_sha256',
            '\t'.join([R['post.name'], R['post.party'], POST[1], POST[0], POST[2], POSTS_TABLE[0] + ' of the repository at commit ' + POSTC,
                       POSTS_TABLE[1], str(POSTS_TABLE[2]),
                       next(r['in_the_window_for_a_pause_or_a_limit'] for r in chip if r['member'] == R['post.name']),
                       S['chip'] + ' | ' + POSTS_TABLE[1]])]
    return rec, rows, post, elements(R), S, bbr


def elements(R):
    E = []

    def e(i, text, px, rests, emph='-', why='-'):
        E.append((i, text, px, rests, emph, why))
    e('kicker', 'MEMBERS OF CONGRESS ON BILLS ABOUT DATA CENTERS, BY PARTY', 26, 'pause.members; bars.members; protects.members')
    e('title', 'Who is on a bill to pause new data centers', 60, 'pause.members; pause.bills')
    for p, name in PARTIES:
        e(f'party.{p}', name, 44, f'base.{p}')
    nsize = {'pause': 100, 'bars': 72, 'protects': 72}
    for key in ('pause', 'bars', 'protects'):
        e(f'{key}.head', f'{HEADS[key]}: {R[key + ".members"]} members, {R[key + ".bills"]} bills', 30, f'{key}.members; {key}.bills')
        top = max(PARTIES, key=lambda q: int(R[f'{key}.{q[0]}']))[0]
        for p, name in PARTIES:
            red = key == 'pause' and p == top
            e(f'{key}.{p}.n', f'{R[key + "." + p]} of {R["base." + p]}', nsize[key], f'{key}.{p}; base.{p}', f'{key}.{p}' if red else '-',
              'red: the largest party count on a bill that imposes a pause (the one story of the card)' if red else '-')
            if p != 'I':
                e(f'{key}.{p}.pct', f'{R[key + "." + p + ".pct"]}%', 34 if key == 'pause' else 30, f'{key}.{p}.pct')
        if key == 'pause':
            nb = int(R['pause.bills'])
            e('pause.neither', f'{R["pause.D.on_none"]} of the {R["base.D"]} Democrats are on none of the {WORDS_OF[nb]}.', 32,
              'pause.D.on_none; base.D; pause.bills')
            last = f'pause.bill{nb}'
            e('pause.small', f'The Republican is {R["release.member"]}, by a bill introduced {day(R[last + ".introduced"])}: a pause of '
              f'{WORDS_OF[int(R["release.pause_years"])]} year unless {WORDS_OF[int(R["release.conditions"])]} conditions are met.', 24,
              f'pause.R; release.member; release.party; {last}.introduced; release.pause_years; release.conditions')
        for j in range(1, int(R[f'{key}.bills']) + 1):
            b = f'{key}.bill{j}'
            e(f'bills.{key}.{j}', f'{R[b + ".number"]}, {day(R[b + ".introduced"])}: {R[b + ".title"]}', 22,
              f'{b}.number; {b}.title; {b}.introduced')
    e('foot.rule', 'On a bill: sponsor or cosponsor of record, withdrawn cosponsors left out (a cosponsor is not a vote). '
      'A bill is a member\'s own act: posts and statements are not counted.', 23, 'base.all; bills.withdrawn_rows')
    e('foot.read', f'Members serving on {R["card.serving"]}. Bills and cosponsors as govinfo\'s status files held them on {day(R["card.read"])} '
      f'(newest act: {day(R["card.newest_act"])}). What each bill does is read from its text, by HK1\'s rule. Share: of the party\'s members.',
      23, 'card.serving; card.read; card.newest_act')
    e('foot.src', 'Sources: govinfo\'s bill status files; the figure HK1 of this repository; its members table; S. 5889\'s release and text.',
      22, 'card.read; base.all; release.day')
    return E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--record-dir', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    D, O = Path(a.record_dir), Path(a.out)
    rec, rows, post, E, S, bbr = make(D)
    files = {'record.tsv': 'id\tvalue\twhat\thow\tread_from_sha256\n' + ''.join('\t'.join(r) + '\n' for r in rec),
             'record/counted_rows.tsv': '\n'.join(rows) + '\n',
             'record/post_not_counted.tsv': '\n'.join(post) + '\n',
             'record/bill_by_release.tsv': '\n'.join(bbr) + '\n',
             'record/input_tables.tsv': 'file\tsha256\tbytes\tpublic_address\tversion\n' + ''.join(
                 f'record/{v[0]}\t{S[k]}\t{len((D / v[0]).read_bytes())}\t{v[1]}\t{v[2]}\n' for k, v in INPUTS.items()),
             'elements.tsv': 'element_id\ttext\tdrawn\tfont_px_on_1500\trests_on\temphasis\twhy\n' + ''.join(
                 f'{i}\t{t}\tyes\t{px}\t{r}\t{em}\t{w}\n' for i, t, px, r, em, w in E)}
    for n in files:
        if (O / n).exists():
            sys.exit(f'make_record: {n} exists in the folder given')
    for n, s in files.items():
        (O / n).parent.mkdir(parents=True, exist_ok=True)
        (O / n).write_text(s, encoding='utf-8')
    R = {i: v for i, v, *_ in rec}
    print(f'make_record: 6 files written ({len(rec)} record rows, {len(rows) - 1} counted rows, {len(E)} elements); '
          f'imposes a pause {R["pause.members"]} members on {R["pause.bills"]} bills (D {R["pause.D"]}, I {R["pause.I"]}, R {R["pause.R"]}; '
          f'p {R["pause.test_p"]}); bars or conditions {R["bars.members"]} on {R["bars.bills"]} (D {R["bars.D"]}, R {R["bars.R"]}; '
          f'p {R["bars.test_p"]}); either {R["either.members"]} ({R["either.both"]} on both; D {R["either.D"]}, R {R["either.R"]}, '
          f'I {R["either.I"]}); protects {R["protects.members"]} on {R["protects.bills"]} (D {R["protects.D"]}, R {R["protects.R"]}; '
          f'p {R["protects.test_p"]}); opposes {R["opposes.members"]} ({R["opposes.name"]}); says nothing {R["nothing.members"]} on '
          f'{R["nothing.bills"]} (D {R["nothing.D"]}, R {R["nothing.R"]}); not serving {R["notserving.rows"]} rows '
          f'({R["notserving.nothing"]} says nothing, {R["notserving.bars"]} bars or conditions)')


if __name__ == '__main__':
    main()
