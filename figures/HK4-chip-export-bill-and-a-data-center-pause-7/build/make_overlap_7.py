#!/usr/bin/env python3
"""The seven. Among the 124 members on any of the five chip-export bills (sponsor or cosponsor) or
among HK1's 59, the members on a bill that imposes a data-center pause (set B1, as read from congress.gov) or for a
pause in their own words by HK1's table (set B2). Writes tables/overlap_7.tsv: one row a member, both records with
their source rows, and the words the card prints; tables/summary_7.json; and tables/pause_bill_by_side.tsv: the four
cells (a pause bill among the 124 and among the other serving members) with Fisher's exact test, two-sided.
Run after make_tables.py, from the folder above build/:
    python3 -I build/make_overlap_7.py [--root DIR]"""
import csv, json, os, re, sys
from math import comb

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_tables import read_tsv, write_tsv, chip_acts  # noqa: E402

SHORT_TITLE = {'H.R. 9442': 'Artificial Intelligence Data Center Moratorium Act', 'S. 4214': 'Artificial Intelligence Data Center Moratorium Act',
               'S. 5889': 'Moratorium on AI Data Centers Act'}
# The card's words for a pause in the member's own words: source, date and condition, as HK1's table has them.
# Each is checked by the ladder against the owner's cells (the phrases in the second element).
OWN_WORDS = {
    'Elissa Slotkin': ('Own posts, Dec. 7 and 8: a pause on new data centers until states have their own frameworks',
                       ['own post on X', '2026-12-07', '2026-12-08', 'a pause of new data centers', 'on new data centers until states have their own frameworks']),
    'Elizabeth Warren': ('CNBC interview, Sept. 29: national, until data centers show they pay their full costs',
                         ['CNBC', '2026-09-29', 'a national moratorium', 'show the local community they pay their full costs']),
    'John R. Moolenaar': ('Campaign site: supports state and local moratoriums until conditions are met',
                          ['campaign site', 'supports state and local governments instituting moratoriums', 'until certain conditions are met']),
    'Patrick Ryan': ("Newsletter, Oct. 13: thanks the Governor for New York's temporary moratorium",
                     ['newsletter', '2026-10-13', "thanks the Governor for New York's temporary moratorium"]),
}


def fisher_two_sided(a, b, c, d):
    """Fisher's exact test, two-sided, for the table [[a, b], [c, d]]: the sum of the probabilities of every table with
    the same margins that is no more probable than the one observed."""
    r1, c1, n = a + b, a + c, a + b + c + d
    lo, hi = max(0, r1 + c1 - n), min(r1, c1)
    def p(x):
        return comb(c1, x) * comb(n - c1, r1 - x) / comb(n, r1)
    p0 = p(a)
    return sum(p(x) for x in range(lo, hi + 1) if p(x) <= p0 * (1 + 1e-7))


def main():
    out = os.path.join(ROOT, 'tables')
    chips = read_tsv(os.path.join(ROOT, 'inputs', 'hk1', 'chip_bills_by_member.tsv'))
    set_a = read_tsv(os.path.join(out, 'set_a_the_59.tsv'))
    b1 = read_tsv(os.path.join(out, 'set_b1_on_a_pause_bill.tsv'))
    b2 = read_tsv(os.path.join(out, 'set_b2_for_a_pause_by_own_words.tsv'))
    outside = read_tsv(os.path.join(ROOT, 'inputs', 'hk1', 'outside.tsv'))
    wide = {}
    for r in chips:  # the 117 on one or more of the five bills
        wide[r['bioguide']] = dict(member=r['member'], party=r['party'], state=r['state'], chamber=r['chamber'],
                                   in_59=r['among_the_59'], chip_record=r['chip_export_bill_acts'],
                                   chip_source=f"inputs/hk1/chip_bills_by_member.tsv line {r['_line']}")
    for r in set_a:  # the 59 (7 of them by posts only, not in the table above)
        if r['bioguide'] not in wide:
            wide[r['bioguide']] = dict(member=r['member'], party=r['party'], state=r['state'], chamber=r['chamber'], in_59='yes',
                                       chip_record=r['export_record'], chip_source=r['source'])
    b1_by = {}
    for r in b1:
        b1_by.setdefault(r['bioguide'], []).append(r)
    b2_names = {r['member']: r for r in b2}
    rows = []
    for bid, w in wide.items():
        on_bill = b1_by.get(bid, [])
        own = b2_names.get(w['member']) if w['in_59'] == 'yes' else None
        if not on_bill and not own:
            continue
        acts = chip_acts(w['chip_record'])
        cs = [a for a in acts if a[0] == 'Chip Security Act']
        lead = cs[0] if cs else acts[0]
        chip_card = f'{lead[0]} ({lead[1]}), {lead[2]}'
        if len(acts) > 1:
            chip_card += f'; {len(acts) - 1} more bills' if len(acts) > 2 else '; 1 more bill'
        if on_bill:
            p = on_bill[0]
            kind = 'on a pause bill'
            pause_card = f"{SHORT_TITLE[p['bill']]} ({p['bill']}), {p['role']}"
            pause_record = f"{p['bill']} {p['title']}: {p['role']}, {p['date']} (congress.gov: {p['name_as_printed']})"
            pause_source = p['source']
        else:
            kind = 'for a pause in their own words'
            pause_card = OWN_WORDS[w['member']][0]
            lines = [x for x in outside if x['member'] == w['member']]
            pause_record = ' || '.join(f"{x['outside_class']} | {x['kind']} | {x['date']} | {x['what_it_says']} | {x['condition_or_limit']} | {x['words_in_the_source']} | {x['source']}" for x in lines)
            pause_source = own['source']
        rows.append(dict(member=w['member'], party=w['party'], state=w['state'], chamber=w['chamber'],
                         party_state=f"{w['party']}-{w['state']}", among_the_59=w['in_59'], bioguide=bid,
                         chip_bills=len(acts), chip_card=chip_card, chip_record=w['chip_record'], chip_source=w['chip_source'],
                         pause_kind=kind, pause_card=pause_card, pause_record=pause_record, pause_source=pause_source))
    korder = {'on a pause bill': 0, 'for a pause in their own words': 1}
    corder = {'Senate': 0, 'House': 1}
    rows.sort(key=lambda r: (korder[r['pause_kind']], corder[r['chamber']], r['member'].split()[-1]))
    write_tsv(os.path.join(out, 'overlap_7.tsv'),
              ['member', 'party', 'state', 'chamber', 'party_state', 'among_the_59', 'bioguide', 'chip_bills', 'chip_card',
               'chip_record', 'chip_source', 'pause_kind', 'pause_card', 'pause_record', 'pause_source'], rows)
    summary = dict(wide_export_side=len(wide), overlap_7=len(rows),
                   on_a_pause_bill=sum(1 for r in rows if r['pause_kind'] == 'on a pause bill'),
                   own_words=sum(1 for r in rows if r['pause_kind'] != 'on a pause bill'),
                   all_on_chip_security_act=all('Chip Security Act' in r['chip_record'] for r in rows))
    # the four cells: on a pause bill among the 124, and among the other serving members (DB1's base, LIMITS point 12)
    m = re.search(r'holds (\d+) members serving on Nov\. 26, 2026', open(os.path.join(ROOT, 'inputs', 'db1', 'LIMITS.md'), encoding='utf-8').read())
    serving = int(m.group(1))
    b1_ids = {r['bioguide'] for r in b1}
    a_on = len(b1_ids & set(wide))
    o_on = len(b1_ids) - a_on
    a_n, o_n = len(wide), serving - len(wide)
    p = fisher_two_sided(a_on, a_n - a_on, o_on, o_n - o_on)
    write_tsv(os.path.join(out, 'pause_bill_by_side.tsv'), ['group', 'members', 'on_a_pause_bill', 'not_on_one', 'share', 'source'], [
        dict(group='the 124 (on a chip-export bill, or among the 59)', members=a_n, on_a_pause_bill=a_on, not_on_one=a_n - a_on,
             share=f'{100 * a_on / a_n:.1f}%', source='tables/overlap_7.tsv base; tables/set_b1_on_a_pause_bill.tsv'),
        dict(group='the other serving members', members=o_n, on_a_pause_bill=o_on, not_on_one=o_n - o_on,
             share=f'{100 * o_on / o_n:.1f}%', source=f'inputs/db1/LIMITS.md point 12 ({serving} serving) less the 124; tables/set_b1_on_a_pause_bill.tsv'),
        dict(group="Fisher's exact test, two-sided", members='', on_a_pause_bill='', not_on_one='', share=f'p = {p:.3f}',
             source='build/make_overlap_7.py fisher_two_sided'),
    ])
    summary.update(serving=serving, pause_bill_124=a_on, pause_bill_other=o_on, other=o_n, fisher_two_sided_p=round(p, 4))
    json.dump(summary, open(os.path.join(out, 'summary_7.json'), 'w'), indent=1, sort_keys=True)
    print(json.dumps(summary, sort_keys=True))


if __name__ == '__main__':
    main()
