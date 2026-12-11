"""Makes the four made files of this folder from record/: rows.tsv (one row per member of the 62 on the frozen rosters: both classes,
the class on line D, the order drawn), record.tsv (every count the cards and the texts use, each counted here; the rows of line D each
set beside the line of record/line_d/SUMMARY.txt it must equal), quotes.tsv (every quotation drawn, with its source) and elements.tsv
(every text of both cards). Line D (the 59 by the seven classes, and "none of these found" with its limit) is counted from
record/outside.tsv and record/by_member.tsv, the two members whose site was not read in full and the two with a lead that is not counted
from record/line_d/line_d_by_member.tsv; the wording of each class and the order of its names are read from record/line_d/SUMMARY.txt.
Usage: python3 -I -B build/make_record.py --outdir <folder> [--card1-line-d mark|type]
(writes the four files there; refuses a file that exists; removes nothing; --card1-line-d chooses how card 1 points to line D: a neutral
mark at the nine cells with one key line (mark, the default), or one line of type and no mark (type))"""
import argparse
import collections
import csv
import html
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
MON = {1: 'Jan.', 2: 'Feb.', 3: 'March', 4: 'April', 5: 'May', 6: 'June', 7: 'July', 8: 'Aug.', 9: 'Sept.', 10: 'Oct.', 11: 'Nov.', 12: 'Dec.'}
# line D: each class of record/outside.tsv (and the window's class AGAINST_PAUSE) to its wording in SUMMARY.txt line D; the record
# id of each class. The wording printed anywhere is read from SUMMARY.txt, never from this table.
CLASSES = [('D.national', 'for a national pause with a condition', lambda c: c == 'FOR A PAUSE, WITH A CONDITION'),
           ('D.one_state', 'for a pause in one State', lambda c: c.startswith('FOR A PAUSE IN ONE STATE')),
           ('D.states_localities', 'for pauses by States and localities with a condition', lambda c: c == 'FOR PAUSES BY STATES AND LOCALITIES, WITH A CONDITION'),
           ('D.right', 'names a right of States to pause', lambda c: c.startswith('NAMES A RIGHT')),
           ('D.against', 'against a pause', lambda c: c.startswith('AGAINST A PAUSE')),
           ('D.false_choice', 'calls a moratorium one side of a false choice and is for building under conditions',
            lambda c: c.startswith('CALLS A MORATORIUM ONE SIDE OF A FALSE CHOICE'))]
SIDE_OF = {'D.national': 'for', 'D.one_state': 'for', 'D.states_localities': 'for', 'D.right': 'right', 'D.against': 'against', 'D.false_choice': 'choice'}
# condition (4), word for word as record/line_d states it: the limit that stands beside "none of these found" wherever its count is printed
LIMIT_D = ("on the members' own releases and pages of 2026 as far as read; two sites not read in full (Richard Blumenthal, Jeanne Shaheen); "
           "interviews and other outlets read only where a lead pointed")
NOT_IN_FULL = ('Richard Blumenthal', 'Jeanne Shaheen')
# the posts threshold as ruled (condition (2)): the phrase printed on card 1
POSTS_PHRASE = 'five or more own posts on Nvidia, chips or export controls'
MARK = '2'  # card 1's one neutral mark at a member named on card 2
# the twelve words drawn from the op-ed: an entry holds at most 14 words from one news-site page
STEFANIK_12 = 'hardworking New York families and workers will miss out on economic opportunities'
NEWS_WORDS_MAX = 14
# the quotations of a page that is not copied into this folder (sources.tsv: "not copied here") whose saved page prints a curly apostrophe
CURLY_NOT_HERE = {('T-W20', "until certain conditions are met to the community's satisfaction")}
NEWS_SITES = ('T-W21', 'S-CNBC-CAPTIONS')  # the op-ed at ALFA News; CNBC's captions
FIRST_FOUR = ['Elizabeth Warren', 'Elissa Slotkin', 'Michael Baumgartner', 'Brian K. Fitzpatrick']
# the members on one chip-export bill, on no roster, whom the record holds for a pause in the window (drawn by name, never as a cell)
OFF_PAUSE = ('André Carson', 'Steve Cohen', 'Josh Hawley')
WORD = {2: 'two', 3: 'three', 4: 'four', 5: 'five'}
PAUSE = {'AGAINST_PAUSE': 'against', 'PAY_COSTS_NO_PAUSE': 'mention', 'CRITICAL_NO_PAUSE': 'mention', 'NEUTRAL_MENTION': 'mention', 'NONE': 'none',
         'FOR_PAUSE': 'for'}


def tsv(p):
    return list(csv.DictReader(io.StringIO(Path(p).read_text(encoding='utf-8'), newline=''), delimiter='\t'))


def day(iso):
    y, m, d = (int(x) for x in iso[:10].split('-'))
    return f'{MON[m]} {d}, {y}'


def surname(n):
    n = re.sub(r',? Jr\.$', '', n)
    return 'Van Epps' if n.endswith('Van Epps') else n.split()[-1]


def acts(s):
    """The chip-export acts of a member as the table lists them: [(short title, number, role, date)]."""
    return re.findall(r'([^;()]+?) \(([^,]+), (sponsor|cosponsor), ([0-9-]{10})\)', s)


def counts():
    M = tsv(F / 'record' / 'by_member.tsv')
    H = [r for r in M if r['chips_class'].startswith('FOR')]
    k = collections.Counter(PAUSE[r['class_key']] for r in H)
    P = tsv(F / 'record' / 'posts_by_member.tsv')
    base = collections.Counter()
    for r in P:
        if int(r['w1_own_posts']) + int(r['w2_own_posts']) == 0:
            continue
        g = 'roster' if r['on_a_roster'] == 'yes' else 'other'
        base[g, 'with posts'] += 1
        base[g, 'dc'] += int(r['w1_dc']) + int(r['w2_dc']) > 0
        base[g, 'pause word'] += int(r['w1_dc_pause_word']) + int(r['w2_dc_pause_word']) > 0
    B = [r for r in tsv(F / 'record' / 'bills_by_member.tsv') if r['withdrawn'] == 'no']
    read = [r for r in B if r['text_read'] == 'yes']
    crs = [r for r in B if r['found_by'] == 'CRS summary']
    # a bill counts only if its title names data centers or its text, read, names them; a CRS summary only finds a bill
    counted = [r for r in B if bill_counted(r)]
    not_counted = [r for r in B if not bill_counted(r)]
    chips = {r['member']: r['chips_class'] for r in M}
    on = {r['roster_name'] for r in counted if r['on_the_roster_of_62'] == 'yes'}
    on_not = {r['roster_name'] for r in not_counted if r['on_the_roster_of_62'] == 'yes'} - on
    on_names = {r['roster_name'] for r in counted if r['on_the_roster_of_62'] == 'yes' and bill_class(r) != 'definition'}
    on_def = {r['roster_name'] for r in counted if r['on_the_roster_of_62'] == 'yes' and bill_class(r) == 'definition'} - on_names
    def_titles = sorted({r['title'] for r in counted if bill_class(r) == 'definition'})
    global DEF_ACTS
    DEF_ACTS = def_titles
    titled_on = {r['roster_name'] for r in B if r['found_by'] == 'title' and r['on_the_roster_of_62'] == 'yes'}
    imposes = [r for r in counted if r['what_the_bill_does_about_a_pause'] == 'IMPOSES A PAUSE']
    assert imposes == [r for r in read if r['what_the_bill_does_about_a_pause'] == 'IMPOSES A PAUSE']
    O = tsv(F / 'record' / 'outside.tsv')
    names59 = {r['member'] for r in H}
    oc = {}
    for r in O:
        if r['member'] in names59:
            assert oc.get(r['member'], r['outside_class']) == r['outside_class'], r['member']
            oc[r['member']] = r['outside_class']
    for r in P:
        if r['member'] in names59 and int(r['w1_own_posts']) + int(r['w2_own_posts']) > 0:
            base['n59', 'with posts'] += 1
            base['n59', 'dc'] += int(r['w1_dc']) + int(r['w2_dc']) > 0
            base['n59', 'pause word'] += int(r['w1_dc_pause_word']) + int(r['w2_dc_pause_word']) > 0
    WB = tsv(F / 'record' / 'chip_bills_by_member.tsv')
    off = [r for r in WB if r['on_a_frozen_roster'] == 'no']
    off_pause = [r for r in off if r['in_the_window_for_a_pause_or_a_limit'].startswith('FOR A PAUSE')]
    # line D: a class for each member of the 59 found outside the two sources, else AGAINST_PAUSE in the window
    cls = {}
    for m, c in oc.items():
        kk = [i for i, _, f in CLASSES if f(c)]
        assert len(kk) == 1, (m, c)
        cls[m] = kk[0]
    for r in H:
        if r['class_key'] == 'AGAINST_PAUSE':
            assert cls.get(r['member'], 'D.against') == 'D.against', r['member']
            cls[r['member']] = 'D.against'
        assert r['class_key'] != 'FOR_PAUSE', r['member']
    SUMD = (F / 'record' / 'line_d' / 'SUMMARY.txt').read_text(encoding='utf-8')
    LD = summary_line_d(SUMD)
    for i, label, _ in CLASSES:
        mine = sorted(m for m, k in cls.items() if k == i)
        assert LD[i][0] == label and sorted(LD[i][2]) == mine and LD[i][1] == len(mine), (i, LD[i], mine)
    LDM = {r['member']: r for r in tsv(F / 'record' / 'line_d' / 'line_d_by_member.tsv')}
    none = sorted(names59 - set(cls))
    notfull = sorted(m for m in none if LDM[m]['own_releases_and_pages_of_2026_searched'] == 'SITE REFUSED PART-WAY')
    leads = sorted(m for m in none if LDM[m]['lead_only_not_counted'].strip())
    assert sorted(m for m in LDM if LDM[m]['own_releases_and_pages_of_2026_searched'] == 'SITE REFUSED PART-WAY') == notfull == sorted(NOT_IN_FULL), notfull
    assert LD['D.none'][1] == len(none) and sorted(LD['D2.not_in_full'][2]) == notfull and sorted(LD['D2.lead'][2]) == leads, (LD, notfull, leads)
    assert all(LDM[m]['class_key'] == next(x for x in M if x['member'] == m)['class_key'] for m in LDM), 'line A differs between record/by_member.tsv and record/line_d/line_d_by_member.tsv'
    R = [('roster', len(M), 'members on either frozen roster', 'record/by_member.tsv'),
         ('n59', len(H), 'of them, for restricting chip exports (chips_class FOR)', 'record/by_member.tsv'),
         ('n59.by_act', sum(r['chips_class'] == 'FOR (act)' for r in H), 'of the 59, for restricting by a chip-export bill', 'record/by_member.tsv'),
         ('n59.by_post', sum(r['chips_class'] == 'FOR (post)' for r in H), 'of the 59, for restricting by their own posts', 'record/by_member.tsv'),
         ('noside', len(M) - len(H), 'on a roster, no side stated on chips (not among the 59)', 'record/by_member.tsv'),
         ('A.for', k['for'], 'of the 59, for a pause by a bill or a post in the window', 'record/by_member.tsv class_key'),
         ('A.against', k['against'], 'of the 59, against a pause by a bill or a post in the window', 'record/by_member.tsv class_key'),
         ('A.mention', k['mention'], 'of the 59, a mention of data centers with no side on a pause', 'record/by_member.tsv class_key'),
         ('A.none', k['none'], 'of the 59, no post found on the build-out', 'record/by_member.tsv class_key'),
         ('B.found', len(oc), 'of the 59, a statement or act found outside the two sources (the window\'s posts and the two moratorium bills)', 'record/outside.tsv'
          + f" | beside record/line_d/SUMMARY.txt line B: {LD['B'][3]!r}"),
         *[(i, len([m for m, k in cls.items() if k == i]), f"line D, the 59: {LD[i][0]}: {', '.join(LD[i][2])}",
            f"record/outside.tsv outside_class; record/by_member.tsv class_key | beside record/line_d/SUMMARY.txt line D: {LD[i][3]!r}") for i, _, _ in CLASSES],
         ('D.position', len(cls), 'line D, the 59: with a class above (a position or a stated view on a pause)', 'record/outside.tsv; record/by_member.tsv class_key'
          + f" | the sum of the six counts of record/line_d/SUMMARY.txt line D: {sum(LD[i][1] for i, _, _ in CLASSES)}"),
         ('D.none', len(none), f"line D, the 59: {LD['D.none'][0]}; its limit: {LIMIT_D}", 'record/outside.tsv; record/by_member.tsv'
          + f" | beside record/line_d/SUMMARY.txt line D: {LD['D.none'][3]!r}"),
         ('D.none_not_read_in_full', len(notfull), f"of the {len(none)} with none of these found, a site not read in full: {', '.join(NOT_IN_FULL)}",
          'record/line_d/line_d_by_member.tsv own_releases_and_pages_of_2026_searched' + f" | beside record/line_d/SUMMARY.txt line D2: {LD['D2.not_in_full'][3]!r}"),
         ('D.none_lead_not_counted', len(leads), f"of the {len(none)} with none of these found, a lead that is not counted (LIMITS.md; never on a card)",
          'record/line_d/line_d_by_member.tsv lead_only_not_counted' + f" | beside record/line_d/SUMMARY.txt line D2: {LD['D2.lead'][3]!r}"),
         ('bills.titled', len({r['bill'] for r in B if r['found_by'] == 'title'}), 'bills and resolutions naming data centers in a title', 'record/bills_by_member.tsv'),
         ('bills.crs', len({r['bill'] for r in crs}), 'bills found by a CRS summary', 'record/bills_by_member.tsv'),
         ('bills.crs_read', len({r['bill'] for r in crs if r['text_read'] == 'yes'}), 'bills found by a CRS summary, text read', 'record/bills_by_member.tsv'),
         ('bills.not_read', len({r['bill'] for r in B if r['text_read'] != 'yes'}), 'bills found by a CRS summary whose text is not yet read', 'record/bills_by_member.tsv text_read'),
         ('bills.roster_titled', len(titled_on), 'roster members on one or more titled bills', 'record/bills_by_member.tsv'),
         ('bills.crs_counted', len({r['bill'] for r in crs if bill_class(r) == 'words'}), 'bills found by a CRS summary whose text, read, names data centers (counted)',
          'record/bills_by_member.tsv counted_for_line_a; record/texts/'),
         ('bills.crs_definition', len({r['bill'] for r in crs if bill_class(r) == 'definition'}),
          "bills found by a CRS summary whose text defines the facility by its computing load without the words (counted by the text's definition)",
          'record/bills_by_member.tsv counted_for_line_a; record/bills_found_by_a_summary.tsv'),
         ('bills.crs_not_counted', len({r['bill'] for r in crs if not bill_counted(r)}),
          'bills found by a CRS summary whose text, read, neither names data centers nor defines such a facility (not counted: found by a summary; text read; does not name data centers)',
          'record/bills_by_member.tsv counted_for_line_a; record/bills_found_by_a_summary.tsv'),
         ('bills.roster', len(on), 'roster members on a bill on data centers (its title or text names them, or its text defines the facility by its computing load)', 'record/bills_by_member.tsv'),
         ('bills.n59', sum(chips[n].startswith('FOR') for n in on), "of the 59, on a bill on data centers (its title or text names them, or its text defines the facility by its computing load)",
          'record/bills_by_member.tsv counted_for_line_a; record/by_member.tsv'),
         ('bills.n59_names', sum(chips[n].startswith('FOR') for n in on_names), 'of them, on a bill naming data centers in a title or in the text read',
          'record/bills_by_member.tsv counted_for_line_a; record/by_member.tsv'),
         ('bills.n59_definition', sum(chips[n].startswith('FOR') for n in on_def),
          "of them, only by a bill whose text defines the facility by its computing load, without the words (" + '; '.join(def_titles) + ')',
          'record/bills_by_member.tsv counted_for_line_a; record/bills_found_by_a_summary.tsv'),
         ('bills.n59_not_counted_only', sum(chips[n].startswith('FOR') for n in on_not),
          'of the 59, on a bill found by a CRS summary whose text neither names data centers nor defines such a facility, and on no bill counted',
          'record/bills_by_member.tsv counted_for_line_a; record/bills_found_by_a_summary.tsv'),
         ('bills.ids', len({r['member_id'] for r in counted}), 'member ids on a bill on data centers (its title or text names them, or its text defines the facility by its computing load)', 'record/bills_by_member.tsv'),
         ('bills.ids_other', len({r['member_id'] for r in counted}) - len({r['member_id'] for r in counted if r['on_the_roster_of_62'] == 'yes'}),
          'of them, not on the roster', 'record/bills_by_member.tsv'),
         ('bills.imposes_ids', len({r['member_id'] for r in imposes}), 'member ids on a bill that imposes a pause', 'record/bills_by_member.tsv'),
         ('bills.imposes_roster', len({r['member_id'] for r in imposes if r['on_the_roster_of_62'] == 'yes'}), 'roster members on a bill that imposes a pause', 'record/bills_by_member.tsv'),
         ('base.roster', base['roster', 'with posts'], 'roster members with own posts in the two windows', 'record/posts_by_member.tsv'),
         ('base.other', base['other', 'with posts'], 'other members with own posts in the two windows', 'record/posts_by_member.tsv'),
         ('base.roster_dc', base['roster', 'dc'], 'roster members with a post naming data centers', 'record/posts_by_member.tsv'),
         ('base.other_dc', base['other', 'dc'], 'other members with a post naming data centers', 'record/posts_by_member.tsv'),
         ('base.roster_pause', base['roster', 'pause word'], 'roster members with a post pairing data centers with a word of pause', 'record/posts_by_member.tsv'),
         ('base.other_pause', base['other', 'pause word'], 'other members with a post pairing data centers with a word of pause', 'record/posts_by_member.tsv'),
         ('base.n59', base['n59', 'with posts'], 'of the 59, members with own posts in the two windows', 'record/posts_by_member.tsv; record/by_member.tsv'),
         ('base.n59_dc', base['n59', 'dc'], 'of the 59, a post naming data centers', 'record/posts_by_member.tsv; record/by_member.tsv'),
         ('base.n59_pause', base['n59', 'pause word'], 'of the 59, a post pairing data centers with a word of pause', 'record/posts_by_member.tsv; record/by_member.tsv'),
         ('roster.bills', sum(r['bills_roster'] == 'yes' for r in M), 'on the bills roster (two or more chip-export bill families)', 'record/by_member.tsv'),
         ('roster.posts', sum(r['posts_roster'] == 'yes' for r in M), 'on the posts roster (five or more own posts tagged Nvidia (the study\'s topic label for Nvidia, chips and export controls), Oct. 27 to Nov. 26, 2026)', 'record/by_member.tsv'),
         ('roster.both', sum(r['bills_roster'] == 'yes' and r['posts_roster'] == 'yes' for r in M), 'on both rosters', 'record/by_member.tsv'),
         ('wide.on_a_bill', len(WB), 'serving members on one or more of the five chip-export bill families', 'record/chip_bills_by_member.tsv'),
         ('wide.one_family', sum(r['chip_export_bill_families'] == '1' for r in WB), 'of them, on exactly one family', 'record/chip_bills_by_member.tsv'),
         ('wide.two_or_more', sum(int(r['chip_export_bill_families']) >= 2 for r in WB), 'of them, on two or more families (the bills roster)', 'record/chip_bills_by_member.tsv'),
         ('wide.among59', sum(r['among_the_59'] == 'yes' for r in WB), 'of them, among the 59', 'record/chip_bills_by_member.tsv'),
         ('wide.among59_one_family', sum(r['among_the_59'] == 'yes' and r['chip_export_bill_families'] == '1' for r in WB), 'of the 59 on a bill, on exactly one family (and on the posts roster)', 'record/chip_bills_by_member.tsv'),
         ('wide.not_drawn', len(off), 'of them, on no frozen roster and not drawn', 'record/chip_bills_by_member.tsv'),
         ('wide.not_drawn_one_family', sum(r['chip_export_bill_families'] == '1' for r in off), 'of those not drawn, on exactly one family', 'record/chip_bills_by_member.tsv'),
         ('wide.not_drawn_for_pause', len(off_pause), 'of those not drawn, for a pause by an act or a post in the window', 'record/chip_bills_by_member.tsv')]
    assert sorted(r['member'] for r in off_pause) == sorted(OFF_PAUSE), off_pause
    return {a: b for a, b, _, _ in R}, R, M, H, O, cls, LD


def summary_line_d(s):
    """SUMMARY.txt: lines B, D and D2: {id: (wording, count, [names in its order], the piece of the line)}."""
    out = {}
    b = re.search(r'^B\. FOUND OUTSIDE THOSE TWO SOURCES, for (\d+) of the 59:', s, re.M)
    out['B'] = ('found outside those two sources', int(b.group(1)), [], b.group(0))
    d = re.search(r'^D\. A and B together, the 59: (.*)\.$', s, re.M).group(1)
    ids = [i for i, _, _ in CLASSES] + ['D.none']
    pieces = d.split('; ')
    assert len(pieces) == len(ids), pieces
    for i, piece in zip(ids, pieces):
        m = re.fullmatch(r'(.+?) (\d+)(?: \((.+)\))?', piece)
        out[i] = (m.group(1), int(m.group(2)), m.group(3).split(', ') if m.group(3) else [], piece)
    d2 = re.search(r'^D2\. Of the (\d+) with none found: (\d+) have a site that was NOT READ IN FULL \(([^:]+):.*?; (\d+) have a LEAD that is not counted \((.*)\)\.$', s, re.M)
    out['D2.not_in_full'] = ('a site not read in full', int(d2.group(2)), d2.group(3).split(', '), d2.group(0)[:d2.group(0).index(':') + 1] + ' ' + d2.group(2) + ' have a site that was NOT READ IN FULL (' + d2.group(3) + ': ...)')
    lead_names = re.findall(r'(?:^|\); |\(|; )([A-Z][a-z]+ [A-Z][a-z]+): (?:FOR|AGAINST) A PAUSE', d2.group(5))
    out['D2.lead'] = ('a lead that is not counted', int(d2.group(4)), lead_names, d2.group(4) + ' have a LEAD that is not counted (' + ', '.join(lead_names) + ': ...)')
    assert int(d2.group(1)) == out['D.none'][1] and len(lead_names) == int(d2.group(4)), d2.groups()
    return out


def strings(C, M, H, O, cls, LD, form='mark'):
    """Every text of both cards: (element_id, size on the 1500 page, text, rests_on)."""
    oc = {}
    for r in O:
        oc.setdefault(r['member'], r)
    E = []
    a = E.append
    a(('c1.h1', 50, f"{C['n59']} members of Congress for restricting chip exports, each on a pause of the data-center build-out at home",
       'n59'))
    for key, label in (('A.for', 'for a pause'), ('A.against', 'against a pause'), ('A.mention', 'a mention of data centers, no side on a pause'),
                       ('A.none', 'no post found on the build-out')):
        a((f'c1.band.{key}.n', 92, str(C[key]), key))
        a((f'c1.band.{key}.t', 24, label, key))
    a(('c1.bills', 25, f"On a bill on data centers: {C['bills.n59']} of the {C['n59']}; {C['bills.n59_names']} by a bill naming them in a title or the text read, "
                       f"{C['bills.n59_definition']} by the {' and the '.join(DEF_ACTS)}, whose text defines the facility by its computing load. "
                       f"On a bill that imposes a pause: {C['bills.imposes_roster']}.", 'bills.n59; bills.n59_names; bills.n59_definition; bills.imposes_roster'))
    a(('c1.base', 25, f"The base rate, every member with posts: a post pairing data centers with a word of pause, {C['base.roster_pause']} of the "
                      f"{C['base.roster']} roster members and {C['base.other_pause']} of the {C['base.other']} others; a post naming data centers at all, "
                      f"{C['base.roster_dc']} of {C['base.roster']} and {C['base.other_dc']} of {C['base.other']}.",
       'base.roster_pause; base.roster; base.other_pause; base.other; base.roster_dc; base.other_dc'))
    a(('c1.date', 23, f"The four counts are of the {C['n59']}, by a bill or a post in the window: posts of Oct. 27 to Dec. 4, 2026, and the two moratorium bills "
                      f"(S. 4214, H.R. 9442). Rosters frozen Dec. 10, 2026. {bills_open(C)}",
       'record/by_member.tsv; bills.not_read'))
    sec = (('for', 'FOR A PAUSE', 'A.for'), ('against', 'AGAINST A PAUSE', 'A.against'),
           ('mention', 'A MENTION OF DATA CENTERS, NO SIDE ON A PAUSE', 'A.mention'), ('none', 'NO POST FOUND ON THE BUILD-OUT', 'A.none'))
    for c_, label, key in sec:
        a((f'c1.sec.{c_}', 25, f'{label}: {C[key]}', key))
    rows = []
    for c_, _, _ in sec:
        grp = [r for r in H if PAUSE[r['class_key']] == c_]
        # the order of the cells is the earlier version's, kept so that every cell stays where it was checked: the four members found
        # outside the two sources first (Warren, Slotkin, Baumgartner, Fitzpatrick), then by surname
        grp.sort(key=lambda r: (r['member'] not in FIRST_FOUR, FIRST_FOUR.index(r['member']) if r['member'] in FIRST_FOUR else 0, surname(r['member']), r['member']))
        rows += grp
    for i, r in enumerate(rows, 1):
        a((f'c1.cell.{i:02d}.name', 24, r['member'], f'record/by_member.tsv: {r["member"]}'))
        a((f'c1.cell.{i:02d}.ps', 24, f"{r['party']}-{r['state']}", f'record/by_member.tsv: {r["member"]}'))
        if form == 'mark' and r['member'] in cls:
            a((f'c1.cell.{i:02d}.tag', 23, MARK, f'rows.tsv drawn_on_card_2_as: {r["member"]}'))
    a(('c1.key.chips', 23, 'CHIPS: for restricting chip exports by a bill / by own posts', 'chips_class'))
    a(('c1.key.pause', 23, 'PAUSE: against / a mention, no side / no post found', 'class_key'))
    if form == 'mark':
        a(('c1.key.lead', 23, f"Named on card 2, under its class: the {C['D.position']} of the {C['n59']} with a position or a stated view on a pause, "
                              "in the window or outside it.", 'D.position; n59; rows.tsv drawn_on_card_2_as'))
    else:
        a(('c1.key.lead', 23, f"The {C['D.position']} of the {C['n59']} with a position or a stated view on a pause, in the window or outside it, "
                              "are named on card 2, each under its class.", 'D.position; n59; rows.tsv drawn_on_card_2_as'))
    a(('c1.foot', 23, 'Sources: the members\' own posts on X; govinfo\'s bill status files and texts, saved Dec. 10, 2026; CNBC\'s captions of Sept. 29, 2026. '
                      'Rows, code and sources: the repository linked with this picture.', 'sources.tsv'))
    a(('c1.rule', 23, f"The {C['n59']}: members on two or more of five chip-export bills, or with {POSTS_PHRASE} from "
                      f"Oct. 27 to Nov. 26, 2026, who are for restricting chip exports.", 'wide.two_or_more; n59; LIMITS.md point 1'))
    a(('c1.notdrawn', 23, f"Not drawn: {C['wide.not_drawn']} members on one chip-export bill each. {WORD[C['wide.not_drawn_for_pause']].capitalize()} of them "
                          f"are for a pause by an act or a post in the window: {', '.join(OFF_PAUSE)}.", 'wide.not_drawn; wide.not_drawn_for_pause; record/chip_bills_by_member.tsv'))
    # card 2: line D, the nine by name under the seven classes, in SUMMARY.txt's wording and order
    a(('c2.h1', 44, f"Of the {C['n59']} members of Congress for restricting chip exports, {C['D.position']} have a position or a stated view "
                    f"on record on pausing data centers", 'D.position; n59'))
    byname = {r['member']: r for r in M}
    first = {}
    for r in O:
        first.setdefault(r['member'], r)
    Q, drawn, j = [], [], 0
    for g, (i, _, _) in enumerate(CLASSES, 1):
        label, n, names, _ = LD[i]
        a((f'c2.g{g}.hd', 24, f"{label[0].upper()}{label[1:]}: {C[i]}", f'{i}; record/line_d/SUMMARY.txt line D'))
        for m in names:
            j += 1
            r = byname[m]
            o = first.get(m)
            w, kind, cond, src = ROW[m](o)
            if o is not None:  # the words drawn are a piece of the words record/outside.tsv gives for that member, or the post it names
                assert fold(w.replace(' ... ', ' ')).lower() in fold(o['words_in_the_source']).lower() or src.startswith('P-') or all(
                    fold(p).lower() in fold(o['words_in_the_source']).lower() for p in w.split(' ... ')), (m, w)
            assert len(w.replace('...', ' ').split()) <= 25, m
            a((f'c2.r{j}.name', 26, m, f'record/by_member.tsv: {m}'))
            a((f'c2.r{j}.meta', 23, f"{r['party']}-{r['state']}, {r['chamber']}", f'record/by_member.tsv: {m}'))
            a((f'c2.r{j}.words', 23, f'"{w}"', f'quotes.tsv: {src}'))
            a((f'c2.r{j}.kind', 23, kind, f'sources.tsv: {src}'))
            a((f'c2.r{j}.cond', 23, cond, f'record/outside.tsv: {m} condition_or_limit' if o is not None else f'quotes.tsv: {src}'))
            for piece in w.split(' ... '):
                Q.append((piece, src, m, label))
            if m == 'Elissa Slotkin':
                Q.append(('until states have their own development framework', src, m, label))
            if m == 'Brian K. Fitzpatrick':
                Q.append(('national moratorium', 'T-H.Res.1471', m, 'a phrase searched for and NOT found in the text'))
            if m == 'John R. Moolenaar':
                Q.append(("until certain conditions are met to the community's satisfaction", src, m, label))
            if m == 'David McCormick':
                Q.append(('Developers should pay for their own power and transmission needs', src, m, label))
            drawn.append((m, label, j))
    a(('c2.none.hd', 24, f"{LD['D.none'][0][0].upper()}{LD['D.none'][0][1:]}: {C['D.none']}", 'D.none; record/line_d/SUMMARY.txt line D'))
    a(('c2.none.t', 23, f"{LIMIT_D[0].upper()}{LIMIT_D[1:]}.", "D.none; the limit word for word (LIMITS.md point 5)"))
    a(('c2.foot1', 23, 'The window: posts of Oct. 27 to Dec. 4, 2026, and the two moratorium bills (S. 4214, H.R. 9442). The other rows: outside it.', 'record/outside.tsv'))
    a(('c2.foot2', 23, f'Bills as govinfo\'s files held them on Dec. 10, 2026. Rosters frozen Dec. 10, 2026. {bills_open(C)} '
                       'Rows, code and sources: the repository linked with this picture.', 'sources.tsv; bills.not_read'))
    WB = {r['member']: r for r in tsv(F / 'record' / 'chip_bills_by_member.tsv')}
    tr = [WB[m] for m in OFF_PAUSE]
    assert all(r['chip_export_bill_families'] == '1' and r['chip_export_bill_acts'].startswith('Chip Security Act (') for r in tr), tr
    hr = [r for r in tr if r['in_the_window_for_a_pause_or_a_limit'] == 'FOR A PAUSE: HR 9442 (cosponsor, 2026-06-24)']
    po = [r for r in tr if r['in_the_window_for_a_pause_or_a_limit'] == 'FOR A PAUSE: 1 post(s) from 2026-11-11']
    assert [r['member'] for r in hr] == ['André Carson', 'Steve Cohen'] and [r['member'] for r in po] == ['Josh Hawley'], tr
    ps = lambda r: f"{r['member']} {r['party']}-{r['state']}"
    a(('c2.three', 23, f"Not among the {C['n59']}, each on one chip-export bill (the Chip Security Act), for a pause by an act or a post in the window: "
                       f"{ps(hr[0])} and {ps(hr[1])}, cosponsors of the moratorium bill H.R. 9442; {ps(po[0])}, a post of {day(po[0]['in_the_window_for_a_pause_or_a_limit'][-10:])}.",
       'record/chip_bills_by_member.tsv; wide.not_drawn_for_pause'))
    # quotes.tsv holds each quotation of a saved page as the page prints it (its curly apostrophe); the card prints straight marks
    pages = {r['source_id']: r['in_this_folder'] for r in tsv(F / 'sources.tsv') if r['source_id'] in ('T-W06', 'T-W20', 'T-W21', 'T-H12')
             and r['in_this_folder'].startswith('record/')}
    Q2 = []
    for q, src, m, lab in Q:
        if (src, q) in CURLY_NOT_HERE:  # a page not copied here: its apostrophe as the saved page prints it (build/check.py --pages reads it there)
            q = q.replace("'", '’')
        elif src in pages and "'" in q:
            raw = re.sub(r'\s+', ' ', (F / pages[src]).read_text(encoding='utf-8'))
            if q.replace("'", '\u2019') in raw:
                q = q.replace("'", '\u2019')
        Q2.append((q, src, m, lab))
    # an entry holds at most 14 words from one news-site page: counted over every quotation of that page
    for src in NEWS_SITES:
        n = sum(len(q.split()) for q, s_, _, lab in Q2 if s_ == src and not lab.startswith('a phrase searched for'))
        assert n <= NEWS_WORDS_MAX, f'refused: {n} words from the news-site page {src}, over {NEWS_WORDS_MAX}'
    return E, rows, drawn, Q2


# the one pattern by which a saved text names data centers ("data center", "data centers", "data centre", "data-center", "datacenter")
DC = re.compile(r'\bdata[\s\-]*cent(?:er|re)s?\b', re.I)
COUNTED_TITLE = 'counted: a title names data centers'
COUNTED_DEF = "counted by the text's definition; the words are not in the text"
NOT_COUNTED = 'not counted: found by a summary; text read; does not name data centers'
# the written definition pattern: a text that does not name data centers counts where it defines a covered facility by information technology
# or computing load, that is a definition ("the term X means ...") speaking of a facility, a load, a site or a campus (FAC) and of information
# technology or computation (ITC); such a bill is never said to name data centers
FAC = re.compile(r'\b(?:facility|facilities|load|loads|site|sites|campus)\b', re.I)
ITC = re.compile(r'\b(?:information technology|computational|computing|computation)\b', re.I)


def defined_terms(t):
    """[(term, definition)]: each 'the term X means ...' of the text, the definition to its first sentence end, to the next definition of a
    list, or to 600 characters."""
    out = []
    for m in re.finditer(r'\b[Tt]he terms? "?([A-Za-z][\w\- ]{1,60}?)"? means\b', t):
        d = t[m.end():m.end() + 600]
        n = re.search(r'[;.] \(\w+\) [Tt]he terms? ', d)
        d = d[:n.start()] if n else d
        e = re.search(r'\.(?= [A-Z(]|$)', d)
        out.append((m.group(1).strip(), d[:e.start()] if e else d))
    return out


def plain(raw):
    """The words of a saved bill text: govinfo's quotation and term tags as quotation marks, other tags out, entities resolved, white space
    folded."""
    raw = re.sub(r'</?(?:quote|term)\b[^>]*>', '"', raw)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
    return re.sub(r'\s+', ' ', t).strip()


_HITS = {}
DEF_ACTS = []


def text_hits(rel):
    """(hits of DC, the defined terms that define a covered facility by computing load) in the saved text at rel, read once."""
    if rel not in _HITS:
        t = plain((F / rel).read_text(encoding='utf-8'))
        _HITS[rel] = (len(DC.findall(t)), sorted({k for k, d in defined_terms(t) if FAC.search(d) and ITC.search(d)}))
    return _HITS[rel]


def bill_class(r):
    """'title', 'words' (the text names data centers), 'definition' (the text defines the facility by computing load, without the words)
    or 'no'. The column counted_for_line_a must say what the saved text gives; a CRS summary is never the ground."""
    c = r['counted_for_line_a']
    if r['found_by'] == 'title':
        assert c == COUNTED_TITLE, (r['bill'], c)
        return 'title'
    assert r['found_by'] == 'CRS summary' and r['text_read'] == 'yes' and r['text_in_this_folder'].startswith('record/texts/'), r['bill']
    n, defs = text_hits(r['text_in_this_folder'])
    want = f'counted: text read, {n} hits of the pattern' if n else COUNTED_DEF if defs else NOT_COUNTED
    assert c == want, f"refused: {r['bill']}: counted_for_line_a {c!r}, the saved text gives {want!r}"
    return 'words' if n else 'definition' if defs else 'no'


def bill_counted(r):
    """A row of record/bills_by_member.tsv: counted for line A only by its title, or by its text read naming data centers. The column
    counted_for_line_a must say what the saved text gives; a CRS summary is never the ground."""
    return bill_class(r) != 'no'


def bills_open(C):
    """The one clause on bills that both cards print: nothing open, or how many bills found by a CRS summary are not yet read."""
    n = C['bills.not_read']
    return 'Nothing is open on bills as of Dec. 10, 2026.' if n == 0 else f'{n} bills found by a CRS summary are not yet read.'


def fold(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()


def _when(o):
    return 'no date on the page' if o['date'] == 'no date on the page' else day(o['date'])


# each member of line D: (the words drawn, a piece of the words record/outside.tsv gives or of the post it names; the kind of source and its date;
# the condition or limit in type; the source id). Dates are read from record/outside.tsv.
ROW = {
    'Elissa Slotkin': lambda o: ('three big pauses: ... new data centers until states have their own development framework',
                                 'Three own posts on X, Dec. 7 and 8, 2026, after the window; the words of the post of Dec. 8',
                                 'Its condition, in the post\'s words: "until states have their own development framework".', 'P-2130452615414550706'),
    'Elizabeth Warren': lambda o: ('YOU DO A NATIONAL MORATORIUM UNTIL THE DATA CENTERS CAN ESTABLISH',
                                   f"A television interview, {_when(o)}, before the window; the first eleven words of CNBC's captions",
                                   'Its condition, in our words: until data centers show the local community they pay their full costs.', 'S-CNBC-CAPTIONS'),
    'Patrick Ryan': lambda o: ('Thanks to Governor Hochul, New York has a temporary moratorium on new hyperscale data center development.',
                               f"The member's own newsletter, {_when(o)}, before the window",
                               'One State\'s moratorium, and a temporary one; not a national moratorium.', 'T-W06'),
    'John R. Moolenaar': lambda o: ('I support state and local governments instituting moratoriums on new data center construction',
                                    "The member's campaign site, in the first person; no date on the page",
                                    'Its condition: "until certain conditions are met to the community\'s satisfaction". Not a national moratorium.', 'T-W20'),
    'Brian K. Fitzpatrick': lambda o: ('adopt statewide pauses on new data centers until the State passes real protections',
                                       'A resolution, H.Res. 1471, the member a cosponsor since Sept. 14, 2026, before the window',
                                       'A right of States; the words "national moratorium" are not in it.', 'T-H.Res.1471'),
    'Elise M. Stefanik': lambda o: (STEFANIK_12,
                                    f"An op-ed under the member's name (ALFA News), {_when(o)}, before the window",
                                    'Said of one State\'s moratorium, New York\'s.', 'T-W21'),
    'Michael Baumgartner': lambda o: ('rather than broad restrictions, blanket moratoria, or policies that impede responsible development',
                                      'A bill the member sponsors, H.R. 9419, introduced June 24, 2026, before the window',
                                      'A statement of policy in the bill (SEC. 3); the bill itself is on who pays for power and water.', 'T-H.R.9419'),
    'Richard McCormick': lambda o: ("Pause data center construction? That's a pause on jobs, local tax base and investment Georgia communities are counting on.",
                                    'A post on X, Oct. 28, 2026, in the window', 'No condition in the post.', 'P-2115613475447697846'),
    'David McCormick': lambda o: ("But the choice is not between a moratorium and a runaway buildout that steamrolls communities. That false choice threatens America's future.",
                                  f"An address, {_when(o)}, printed in a release on the member's official site, before the window",
                                  'For building under conditions: "Developers should pay for their own power and transmission needs". '
                                  'No sentence says in so many words that the speaker opposes either moratorium.', 'T-H12'),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--card1-line-d', default='mark', choices=['mark', 'type'])
    a = ap.parse_args()
    o = Path(a.outdir)
    o.mkdir(parents=True, exist_ok=True)
    names = ['rows.tsv', 'record.tsv', 'quotes.tsv', 'elements.tsv']
    for n in names:
        if (o / n).exists():
            sys.exit(f'refused: {n} exists')
    C, R, M, H, O, cls, LD = counts()
    E, rows, drawn, Q = strings(C, M, H, O, cls, LD, a.card1_line_d)
    order = {r['member']: i for i, r in enumerate(rows, 1)}
    oc = {}
    for r in O:
        oc.setdefault(r['member'], r)
    on2 = {m: lab for m, lab, _ in drawn}
    out = ['member\tparty\tstate\tchamber\tamong_the_59\tchips_class\tchips_mark\tpause_class_in_the_window\tpause_mark\tfound_outside\t'
           'outside_letter\tdrawn_on_card_1_at\tdrawn_on_card_2_as\tdata_center_bills_by_title\tline_d_mark\n']
    for r in sorted(M, key=lambda r: (order.get(r['member'], 99), r['member'])):
        h = r['chips_class'].startswith('FOR')
        out.append('\t'.join([r['member'], r['party'], r['state'], r['chamber'], 'yes' if h else 'no', r['chips_class'],
                              {'FOR (act)': 'bill', 'FOR (post)': 'posts'}.get(r['chips_class'], '-'), r['data_centers_class'],
                              PAUSE[r['class_key']] if h else '-', oc[r['member']]['outside_class'] if r['member'] in oc and h else '-',
                              '-', f'{order[r["member"]]:02d}' if h else 'not drawn (not among the 59)',
                              on2.get(r['member'], '-'), r['data_center_bills_by_title'],
                              MARK if a.card1_line_d == 'mark' and r['member'] in on2 else '-']) + '\n')
    (o / 'rows.tsv').write_text(''.join(out), encoding='utf-8')
    (o / 'record.tsv').write_text('id\tvalue\twhat\tsource\n' + ''.join(f'{a_}\t{b}\t{c}\t{d}\n' for a_, b, c, d in R), encoding='utf-8')
    (o / 'quotes.tsv').write_text('quotation\tsource_id\tmember\tdrawn_as\n' + ''.join('\t'.join(q) + '\n' for q in Q), encoding='utf-8')
    (o / 'elements.tsv').write_text('element_id\tsize_px_on_1500\ttext\trests_on\n' + ''.join(f'{a_}\t{b}\t{c}\t{d}\n' for a_, b, c, d in E), encoding='utf-8')
    print(f'make_record: 4 files written; {len(rows)} cells, {len(drawn)} rows by name under {len(CLASSES)} classes, {len(Q)} quotations, {len(E)} texts')
    return 0


if __name__ == '__main__':
    sys.exit(main())
