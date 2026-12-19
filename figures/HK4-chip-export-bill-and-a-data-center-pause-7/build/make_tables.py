#!/usr/bin/env python3
"""Make the tables of the two sets, as their owners define them, and their overlap.

SET A  the 59 members for restricting chip exports, exactly as HK1 publishes them (rows.tsv, among_the_59 = yes).
SET B1 the sponsors and cosponsors of DB1's three pause bills (H.R. 9442, S. 4214, S. 5889), recounted from
       the congress.gov responses saved in congress_gov/ (and compared with DB1's counted rows of Dec. 11, 2026).
SET B2 the members HK1's own table records as for a pause by their own words (outside.tsv): the classes that
       begin "FOR A PAUSE" or "FOR PAUSES".
With --sets-only it writes the four set tables alone (set_a_the_59, set_b1_on_a_pause_bill, set_b1_changes_since_dec11,
set_b2_for_a_pause_by_own_words) and nothing else.

Run from the folder above build/:  python3 -I build/make_tables.py  [--sets-only] [--root DIR]
Reads only inputs/ and congress_gov/ under the root; writes tables/ under the root."""
import csv, json, os, sys, hashlib

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
IN = os.path.join(ROOT, 'inputs')
CG = os.path.join(ROOT, 'congress_gov')
OUT = os.path.join(ROOT, 'tables')

PAUSE_BILLS = [  # DB1's three bills that impose a pause (DB1 record/counted_rows.tsv, class "pause")
    ('H.R. 9442', 'hr9442', 'Artificial Intelligence Data Center Moratorium Act'),
    ('S. 4214', 's4214', 'Artificial Intelligence Data Center Moratorium Act'),
    ('S. 5889', 's5889', 'Moratorium on AI Data Centers Act'),
]
SHORT_ACT = {  # short names of the five chip-export bill families, as HK1 names them
    'Chip Security Act': 'Chip Security', 'AI OVERWATCH Act': 'AI OVERWATCH', 'MATCH Act': 'MATCH',
    'Remote Access Security Act': 'Remote Access Security', 'GAIN AI Act': 'GAIN AI',
}
# The card's words for each member's pause record: plain words, no quotation marks; each is checked by
# the ladder against the owner's cells it rests on (outside.tsv what_it_says / condition_or_limit / words).
PAUSE_CARD_WORDS = {
    'Elizabeth Warren': ('A national moratorium until data centers show they pay their full costs',
                         ['national moratorium', 'pay their full costs']),
    'Elissa Slotkin': ('A pause on new data centers until states have their own frameworks',
                       ['new data centers until states have their own']),
    'Patrick Ryan': ("Backs New York's temporary moratorium on new hyperscale data centers",
                     ['temporary moratorium on new hyperscale data center']),
    'John R. Moolenaar': ('Backs state and local moratoriums on new data centers until conditions are met',
                          ['state and local governments instituting moratoriums on new data center construction until certain conditions are met']),
}


def read_tsv(path):
    with open(path, encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    for i, r in enumerate(rows):
        r['_line'] = i + 2  # the header is line 1
    return rows


def write_tsv(path, cols, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, '') for c in cols])


def chip_acts(cell):
    """'GAIN AI Act (S. 3150, cosponsor, 2025-11-06); ...' -> [(act, number, role, date)]"""
    out = []
    for part in [p.strip() for p in cell.split(';') if p.strip() and p.strip() != '-']:
        act, _, rest = part.partition(' (')
        num, role, date = [x.strip() for x in rest.rstrip(')').split(',')]
        out.append((act, num, role, date))
    return out


def export_card_words(acts):
    n = len(acts)
    sponsor = [a for a in acts if a[2] == 'sponsor']
    if n == 1:
        return f'1 bill: the {acts[0][0]}'
    return f'{n} bills'


def load_b1_today():
    idx = {r['name']: r for r in read_tsv(os.path.join(CG, 'responses.tsv')) if r['http_status'] == '200'}
    rows = []
    for number, key, title in PAUSE_BILLS:
        bill_r, cos_r = idx[f'{key}_bill'], idx[f'{key}_cosponsors']
        bill = json.load(open(os.path.join(CG, bill_r['file']), encoding='utf-8'))['bill']
        cos = json.load(open(os.path.join(CG, cos_r['file']), encoding='utf-8'))
        if bill.get('title') != title:
            raise SystemExit(f'title differs for {number}: {bill.get("title")!r}')
        if cos['pagination']['count'] != len(cos.get('cosponsors', [])):
            raise SystemExit(f'cosponsor page incomplete for {number}')
        for s in bill.get('sponsors', []):
            rows.append(dict(bill=number, title=title, bioguide=s['bioguideId'], name_as_printed=s['fullName'],
                             role='sponsor', party=s['party'], state=s['state'], date=bill['introducedDate'],
                             withdrawn='', source=f"congress_gov/{bill_r['file']} (read {bill_r['read_utc']}; {bill_r['address'].split('?')[0]})"))
        for c in cos.get('cosponsors', []):
            rows.append(dict(bill=number, title=title, bioguide=c['bioguideId'], name_as_printed=c['fullName'],
                             role='cosponsor', party=c['party'], state=c['state'], date=c.get('sponsorshipDate', ''),
                             withdrawn=c.get('sponsorshipWithdrawnDate', '') or '',
                             source=f"congress_gov/{cos_r['file']} (read {cos_r['read_utc']}; {cos_r['address'].split('?')[0]})"))
    for r in rows:
        r['chamber'] = 'Senate' if r['name_as_printed'].startswith('Sen.') else 'House'
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = read_tsv(os.path.join(IN, 'hk1', 'rows.tsv'))
    chips = {r['member']: r for r in read_tsv(os.path.join(IN, 'hk1', 'chip_bills_by_member.tsv'))}
    bym = {r['member']: r for r in read_tsv(os.path.join(IN, 'hk1', 'by_member.tsv'))}
    posts = {r['member']: r for r in read_tsv(os.path.join(IN, 'hk1', 'posts_by_member.tsv'))}
    outside = read_tsv(os.path.join(IN, 'hk1', 'outside.tsv'))
    db1 = [r for r in read_tsv(os.path.join(IN, 'db1', 'counted_rows.tsv')) if r['class'] == 'pause']

    # ---- SET A
    set_a = []
    for r in rows:
        if r['among_the_59'] != 'yes':
            continue
        p = posts[r['member']]
        b = bym[r['member']]
        if (p['party'], p['chamber']) != (r['party'], r['chamber']):
            raise SystemExit(f'party or chamber differ for {r["member"]}')
        set_a.append(dict(member=r['member'], party=r['party'], state=r['state'], chamber=r['chamber'],
                          bioguide=p['bioguide'], chips_class=r['chips_class'],
                          export_record=b['chips_act_or_first_words'],
                          source=f"inputs/hk1/rows.tsv line {r['_line']}; inputs/hk1/by_member.tsv line {b['_line']}; bioguide from inputs/hk1/posts_by_member.tsv line {p['_line']}"))
    write_tsv(os.path.join(OUT, 'set_a_the_59.tsv'),
              ['member', 'party', 'state', 'chamber', 'bioguide', 'chips_class', 'export_record', 'source'], set_a)
    a_ids = {r['bioguide']: r for r in set_a}

    # ---- SET B1, today and on Dec. 11
    b1 = load_b1_today()
    b1_dec11 = {(r['bill'], r['member_id']) for r in db1}
    b1_today = {(r['bill'], r['bioguide']) for r in b1}
    for r in b1:
        r['on_db1_dec11'] = 'yes' if (r['bill'], r['bioguide']) in b1_dec11 else 'no'
        r['in_set_a'] = 'yes' if r['bioguide'] in a_ids else 'no'
    write_tsv(os.path.join(OUT, 'set_b1_on_a_pause_bill.tsv'),
              ['bill', 'title', 'bioguide', 'name_as_printed', 'role', 'party', 'state', 'chamber', 'date', 'withdrawn',
               'on_db1_dec11', 'in_set_a', 'source'], b1)
    added = sorted(b1_today - b1_dec11)
    gone = sorted(b1_dec11 - b1_today)
    withdrawn = [r for r in b1 if r['withdrawn']]
    changes = [dict(what='sponsor or cosponsor rows on Dec. 11 (DB1 record/counted_rows.tsv, class pause)', value=len(b1_dec11)),
               dict(what='sponsor or cosponsor rows today (congress.gov)', value=len(b1_today)),
               dict(what='added since Dec. 11', value=len(added), detail='; '.join(f'{b} {m}' for b, m in added) or '-'),
               dict(what='no longer listed since Dec. 11', value=len(gone), detail='; '.join(f'{b} {m}' for b, m in gone) or '-'),
               dict(what='withdrawn cosponsorships today', value=len(withdrawn), detail='; '.join(r['name_as_printed'] for r in withdrawn) or '-'),
               dict(what='distinct members today', value=len({r['bioguide'] for r in b1}))]
    for number, key, title in PAUSE_BILLS:
        changes.append(dict(what=f'{number} names today (sponsor and cosponsors)', value=sum(1 for r in b1 if r['bill'] == number)))
    write_tsv(os.path.join(OUT, 'set_b1_changes_since_dec11.tsv'), ['what', 'value', 'detail'], changes)

    # ---- SET B2 (one row a member; the first source row of the member in outside.tsv)
    set_b2, seen = [], set()
    for r in outside:
        if not (r['outside_class'].startswith('FOR A PAUSE') or r['outside_class'].startswith('FOR PAUSES')):
            continue
        if r['member'] in seen:
            continue
        seen.add(r['member'])
        alls = [x for x in outside if x['member'] == r['member']]
        set_b2.append(dict(member=r['member'], outside_class=r['outside_class'], kind=r['kind'], date=r['date'],
                           what_it_says=r['what_it_says'], condition_or_limit=r['condition_or_limit'],
                           words_in_the_source=' || '.join(x['words_in_the_source'] for x in alls),
                           address=' ; '.join(x['source'] for x in alls),
                           source='inputs/hk1/outside.tsv line ' + ', '.join(str(x['_line']) for x in alls)))
    write_tsv(os.path.join(OUT, 'set_b2_for_a_pause_by_own_words.tsv'),
              ['member', 'outside_class', 'kind', 'date', 'what_it_says', 'condition_or_limit', 'words_in_the_source', 'address', 'source'], set_b2)

    if '--sets-only' in sys.argv:
        print(json.dumps(dict(set_a=len(set_a), set_b1_rows=len(b1), set_b2=len(set_b2)), sort_keys=True))
        return
    # ---- overlaps
    ov_b1 = [dict(member=a_ids[r['bioguide']]['member'], bill=r['bill'], role=r['role'], source=r['source'])
             for r in b1 if r['bioguide'] in a_ids]
    write_tsv(os.path.join(OUT, 'overlap_a_and_b1_on_a_pause_bill.tsv'), ['member', 'bill', 'role', 'source'], ov_b1)
    a_names = {r['member']: r for r in set_a}
    overlap = []
    for r in set_b2:
        if r['member'] not in a_names:
            continue
        a = a_names[r['member']]
        acts = chip_acts(a['export_record'])
        card_pause, must = PAUSE_CARD_WORDS[r['member']]
        overlap.append(dict(member=r['member'], party=a['party'], state=a['state'], chamber=a['chamber'],
                            party_state=f"{a['party']}-{a['state']}",
                            card_export=export_card_words(acts), export_record=a['export_record'],
                            export_bills=len(acts),
                            card_pause=card_pause, pause_class=r['outside_class'], pause_kind=r['kind'], pause_date=r['date'],
                            pause_words=r['words_in_the_source'], pause_address=r['address'],
                            on_a_pause_bill='no' if r['member'] not in {x['member'] for x in ov_b1} else 'yes',
                            source=f"set A: {a['source']} | set B2: {r['source']}"))
    order = {'Senate': 0, 'House': 1}
    overlap.sort(key=lambda x: (order[x['chamber']], x['member'].split()[-1]))
    cols = ['member', 'party', 'state', 'chamber', 'party_state', 'card_export', 'export_bills', 'export_record',
            'card_pause', 'pause_class', 'pause_kind', 'pause_date', 'pause_words', 'pause_address', 'on_a_pause_bill', 'source']
    headline = 'b1' if ov_b1 else 'b2'
    write_tsv(os.path.join(OUT, 'overlap_on_the_card.tsv'), cols, overlap if headline == 'b2' else [])

    # ---- wider alternatives (for the report and NOTES only; not drawn)
    wide = {r['bioguide']: r for r in read_tsv(os.path.join(IN, 'hk1', 'chip_bills_by_member.tsv'))}
    wide_ids = set(wide) | set(a_ids)
    name_of = {**{k: v['member'] for k, v in wide.items()}, **{k: v['member'] for k, v in a_ids.items()}}
    b1_ids = {r['bioguide'] for r in b1}
    b2_names = {r['member'] for r in set_b2}
    b2_ids = {r['bioguide'] for r in set_a if r['member'] in b2_names}
    alt = [
        dict(set='A n B1: the 59, on a pause bill', count=len({r['member'] for r in ov_b1}), names='; '.join(sorted({r['member'] for r in ov_b1})) or '-'),
        dict(set='A n B2: the 59, for a pause by own words (the card)', count=len(overlap), names='; '.join(r['member'] for r in overlap)),
        dict(set='A n (B1 u B2)', count=len({r['member'] for r in ov_b1} | {r['member'] for r in overlap}),
             names='; '.join(sorted({r['member'] for r in ov_b1} | {r['member'] for r in overlap}))),
        dict(set='senators of A n (B1 u B2)', count=sum(1 for r in overlap if r['chamber'] == 'Senate'),
             names='; '.join(r['member'] for r in overlap if r['chamber'] == 'Senate')),
        dict(set='wider export side (on any of the five chip-export bills, or among the 59) n B1', count=len(wide_ids & b1_ids),
             names='; '.join(sorted(name_of[i] for i in wide_ids & b1_ids))),
        dict(set='wider export side n (B1 u B2)', count=len(wide_ids & (b1_ids | b2_ids)),
             names='; '.join(sorted(name_of[i] for i in wide_ids & (b1_ids | b2_ids)))),
        dict(set='size of the wider export side', count=len(wide_ids), names='-'),
    ]
    write_tsv(os.path.join(OUT, 'alternatives_not_drawn.tsv'), ['set', 'count', 'names'], alt)

    # ---- the numbers the card prints, each with its cell
    numbers = [
        dict(printed=str(len(overlap)), where='headline number', cell='tables/overlap_on_the_card.tsv: count of rows'),
        dict(printed='59', where='headline', cell='tables/set_a_the_59.tsv: count of rows'),
        dict(printed='3', where='foot line 2 (the 3 data-center pause bills)', cell='tables/set_b1_on_a_pause_bill.tsv: distinct values of column bill (H.R. 9442, S. 4214, S. 5889)'),
        dict(printed='None of the 59', where='foot line 2', cell=f'tables/overlap_a_and_b1_on_a_pause_bill.tsv: {len(ov_b1)} rows'),
        dict(printed='2 or more of 5 chip-export bills, or 5 or more own posts', where='foot line 1',
             cell="inputs/hk1/LIMITS.md point 1 (the owner's rule for the 59)"),
        dict(printed='Dec. 18, 2026', where='kicker, right', cell='congress_gov/responses.tsv: read_utc of the pause-bill reads, 2026-12-19 about 02:57 UTC (Dec. 18, about 8:57 PM Central)'),
    ]
    for r in overlap:
        numbers.append(dict(printed=r['card_export'], where=f"row {r['member']}, export side",
                            cell=f"tables/overlap_on_the_card.tsv: column export_bills = {r['export_bills']} (the bills listed in export_record)"))
    write_tsv(os.path.join(OUT, 'numbers_on_the_card.tsv'), ['printed', 'where', 'cell'], numbers)
    summary = dict(set_a=len(set_a), set_b1_members=len({r['bioguide'] for r in b1}), set_b1_rows=len(b1),
                   set_b2=len(set_b2), a_and_b1=len(ov_b1), a_and_b2=len(overlap), headline=headline,
                   added_since_dec11=len(added), gone_since_dec11=len(gone))
    json.dump(summary, open(os.path.join(OUT, 'summary.json'), 'w'), indent=1, sort_keys=True)
    print(json.dumps(summary, sort_keys=True))


if __name__ == '__main__':
    main()
