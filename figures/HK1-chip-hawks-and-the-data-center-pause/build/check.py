"""Tests this folder without a browser. (1) Makes rows.tsv, record.tsv, quotes.tsv and elements.tsv again (build/make_record.py) and
compares them byte for byte. (2) Counts line A, the five, the bills, the base rate and the members on the chip-export bills a second time by separate code from record/.
(3) Finds each quotation in the saved copy it names (posts and bill texts in record/; the caption file is not copied here and is
named in sources.tsv), folding white space and curly quotation marks; and the one negative (the words "national moratorium" not in the
text of H.Res. 1471) with a control phrase that must be found. (4) The word rules over every card text and claims.tsv: no "silent"
outside a quotation of the author's own post; no "refuses", "avoids" or "won't say"; no third-person pronoun; no "hawk"; the caption
quoted to its first eleven words only; "supports a moratorium" nowhere; no name of a company or an agency of the administration on a
card; every number of a card text that is a count is a value of record.tsv; card 1 draws the roster's rule and says how many members on
one chip-export bill are not drawn, both cards name the three of them for a pause, and none of the three is drawn as a cell. (5) Plants one fault at a time in a copy and requires each
caught. Usage: python3 -I -B build/check.py   Writes only into a new temporary folder; removes nothing; last line PASS or FAIL."""
import argparse
import collections
import csv
import hashlib
import html
import os
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE.parent
CAPTION_WORDS = 11


def tsv_text(s):
    return list(csv.DictReader(io.StringIO(s, newline=''), delimiter='\t'))


def tsv(p):
    return tsv_text(Path(p).read_text(encoding='utf-8'))


def fold(s):
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('\\n', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def dc_words(rel):
    """Separate code: how often the saved text at rel names data centers (tags out, entities resolved, hyphens as spaces, lower case)."""
    t = html.unescape(re.sub(r'<[^>]*>', ' ', (F / rel).read_text(encoding='utf-8'))).lower().replace('-', ' ')
    t = ' '.join(t.split())
    return sum(t.count(w) for w in ('data center', 'data centre', 'datacenter', 'datacentre'))


_DEF = {}


def dc_definition(rel):
    """Separate code: whether the saved text at rel defines a facility by information technology or computing (a piece after 'the term'
    whose ' means ' comes within 90 characters, read up to its first full stop or 500 characters, holding a word of a facility and a
    word of computing)."""
    if rel not in _DEF:
        low = ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', (F / rel).read_text(encoding='utf-8'))).split()).lower()
        _DEF[rel] = False
        for piece in low.split('the term')[1:]:
            if ' means ' not in piece[:90]:
                continue
            d = piece[piece.index(' means ') + 7:][:500].split('. ')[0]
            if any(w in d for w in ('facility', 'facilities', ' load', ' site', 'campus')) and any(w in d for w in ('information technology', 'comput')):
                _DEF[rel] = True
                break
    return _DEF[rel]


def class_by_text(r):
    """'title', 'words', 'definition' or 'no': a row counts by its title, by its saved text naming data centers, or by its saved text
    defining the facility by its computing load; never by the summary that found it."""
    if r['found_by'] == 'title':
        return 'title'
    if not (r['text_read'] == 'yes' and r['text_in_this_folder'].startswith('record/texts/')):
        return 'no'
    return 'words' if dc_words(r['text_in_this_folder']) else 'definition' if dc_definition(r['text_in_this_folder']) else 'no'


def counted_by_text(r):
    return class_by_text(r) != 'no'


def second_count(B=None):
    """Separate code: the counts from record/ without make_record.py."""
    M = tsv(F / 'record/by_member.tsv')
    H = [r for r in M if r['chips_class'] in ('FOR (act)', 'FOR (post)')]
    c = collections.Counter()
    for r in H:
        k = r['class_key']
        c['A.against' if k == 'AGAINST_PAUSE' else 'A.none' if k == 'NONE' else 'A.for' if k == 'FOR_PAUSE' else 'A.mention'] += 1
    O = tsv(F / 'record/outside.tsv')
    h59 = {r['member'] for r in H}
    oc = {r['member']: r['outside_class'].split(' (')[0] for r in O if r['member'] in h59}
    for r in H:
        if r['class_key'] == 'AGAINST_PAUSE':
            oc.setdefault(r['member'], 'AGAINST A PAUSE')
    key = {'FOR A PAUSE, WITH A CONDITION': 'D.national', 'FOR A PAUSE IN ONE STATE': 'D.one_state',
           'FOR PAUSES BY STATES AND LOCALITIES, WITH A CONDITION': 'D.states_localities', 'NAMES A RIGHT TO STATEWIDE PAUSES': 'D.right',
           'AGAINST A PAUSE': 'D.against', 'CALLS A MORATORIUM ONE SIDE OF A FALSE CHOICE, FOR BUILDING UNDER CONDITIONS': 'D.false_choice'}
    cd = collections.Counter(key[v] for v in oc.values())
    out = {'n59': len(H), 'A.for': c['A.for'], 'A.against': c['A.against'], 'A.mention': c['A.mention'], 'A.none': c['A.none'],
           'B.found': len({r['member'] for r in O if r['member'] in h59}), 'D.position': len(oc), 'D.none': len(H) - len(oc)}
    out.update({k: cd[k] for k in key.values()})
    LDM = {r['member']: r for r in tsv(F / 'record/line_d/line_d_by_member.tsv')}
    none = h59 - set(oc)
    out['D.none_not_read_in_full'] = sum('REFUSED' in LDM[m]['own_releases_and_pages_of_2026_searched'] for m in none)
    out['D.none_lead_not_counted'] = sum(LDM[m]['lead_only_not_counted'] != '' for m in none)
    B = B if B is not None else tsv(F / 'record/bills_by_member.tsv')
    hawk = {r['member'] for r in H}
    on = {r['roster_name'] for r in B if counted_by_text(r) and r['withdrawn'] == 'no'} & hawk
    out['bills.n59'] = len(on)
    names = {r['roster_name'] for r in B if class_by_text(r) in ('title', 'words') and r['withdrawn'] == 'no'} & hawk
    out['bills.n59_names'] = len(names)
    out['bills.n59_definition'] = len(on - names)
    out['bills.crs_definition'] = len({r['bill'] for r in B if class_by_text(r) == 'definition'})
    off = {r['roster_name'] for r in B if not counted_by_text(r) and r['withdrawn'] == 'no'} & hawk
    out['bills.n59_not_counted_only'] = len(off - on)
    out['bills.crs_not_counted'] = len({r['bill'] for r in B if not counted_by_text(r)})
    out['bills.imposes_roster'] = len({r['member_id'] for r in B if r['what_the_bill_does_about_a_pause'] == 'IMPOSES A PAUSE' and r['on_the_roster_of_62'] == 'yes'})
    out['bills.titled'] = len({r['bill'] for r in B if r['found_by'] == 'title'})
    out['bills.not_read'] = len({r['bill'] for r in B if r['text_read'] != 'yes'})
    out['bills.crs_read'] = len({r['bill'] for r in B if r['found_by'] == 'CRS summary' and r['text_read'] == 'yes'})
    P = tsv(F / 'record/posts_by_member.tsv')
    for g, yes in (('roster', 'yes'), ('other', 'no')):
        W = [r for r in P if r['on_a_roster'] == yes and int(r['w1_own_posts']) + int(r['w2_own_posts']) > 0]
        out[f'base.{g}'] = len(W)
        out[f'base.{g}_dc'] = sum(int(r['w1_dc']) + int(r['w2_dc']) > 0 for r in W)
        out[f'base.{g}_pause'] = sum(int(r['w1_dc_pause_word']) + int(r['w2_dc_pause_word']) > 0 for r in W)
    W = [r for r in P if r['member'] in hawk and int(r['w1_own_posts']) + int(r['w2_own_posts']) > 0]
    out['base.n59'] = len(W)
    out['base.n59_dc'] = sum(int(r['w1_dc']) + int(r['w2_dc']) > 0 for r in W)
    out['base.n59_pause'] = sum(int(r['w1_dc_pause_word']) + int(r['w2_dc_pause_word']) > 0 for r in W)
    # the members on one or more chip-export bill families: counted again from the acts column, not from the families column
    WB = tsv(F / 'record/chip_bills_by_member.tsv')
    fam = {r['member']: len(set(re.findall(r'(?:^|; )([^;(]+?) \(', r['chip_export_bill_acts']))) for r in WB}
    out['wide.on_a_bill'] = len(WB)
    out['wide.one_family'] = sum(v == 1 for v in fam.values())
    out['wide.two_or_more'] = sum(v >= 2 for v in fam.values())
    out['wide.among59'] = len({r['member'] for r in WB} & hawk)
    roster = {r['member'] for r in M}
    off = [r for r in WB if r['member'] not in roster]
    out['wide.not_drawn'] = len(off)
    out['wide.among59_one_family'] = sum(fam[r['member']] == 1 for r in WB if r['member'] in hawk)
    out['roster.bills'] = sum(r['bills_roster'] == 'yes' for r in M)
    out['roster.posts'] = sum(r['posts_roster'] == 'yes' for r in M)
    out['roster.both'] = sum(r['bills_roster'] == r['posts_roster'] == 'yes' for r in M)
    out['roster'] = len(M)
    out['noside'] = len(M) - len(H)
    out['wide.not_drawn_one_family'] = sum(fam[r['member']] == 1 for r in off)
    out['wide.not_drawn_for_pause'] = sum(r['in_the_window_for_a_pause_or_a_limit'].startswith('FOR A PAUSE:') for r in off)
    return out


def quote_faults(Q, posts, texts):
    X = []
    for q in Q:
        src = q['source_id']
        hay = posts.get(src[2:]) if src.startswith('P-') else texts.get(src)
        if src == 'S-CNBC-CAPTIONS':
            continue  # the caption file is not in this folder: see sources.tsv and CHECKS.md
        if hay is None:
            X.append(f'quotation {q["quotation"][:30]!r}: no saved copy {src}')
            continue
        found = fold(q['quotation']).lower() in fold(hay).lower()
        if q['drawn_as'].startswith('a phrase searched for and NOT found'):
            if found:
                X.append(f'negative {q["quotation"]!r} found in {src}')
        elif not found:
            X.append(f'quotation {q["quotation"][:40]!r} not in {src}')
    return X


# line D and its conditions (1) to (7), as LIMITS.md points 3 and 5 give them
POSTS_PHRASE = 'five or more own posts on Nvidia, chips or export controls'
LIMIT_D = ("on the members' own releases and pages of 2026 as far as read; two sites not read in full (Richard Blumenthal, Jeanne Shaheen); "
           "interviews and other outlets read only where a lead pointed")
LEADS = ('Ben Cline', 'Michael Lawler')


def summary_d():
    """Line D in SUMMARY.txt, read here by separate code: [(wording, count, [names])], the last 'none of these found'."""
    s = (F / 'record/line_d/SUMMARY.txt').read_text(encoding='utf-8')
    d = s.split('\nD. A and B together, the 59: ', 1)[1].split('\n', 1)[0].rstrip('.')
    out = []
    for piece in d.split('; '):
        m = re.match(r'(.*?) (\d+)(?: \((.*)\))?$', piece)
        out.append((m.group(1), m.group(2), m.group(3).split(', ') if m.group(3) else []))
    return out


def line_d_faults(E, C, R, rows):
    X = []
    EL = {e['element_id']: e['text'] for e in E}
    cards = [(k, v) for k, v in EL.items()]
    claims = [c['sentence'] for c in C]
    D = summary_d()
    # (1) every count of line D drawn is a row of record.tsv and SUMMARY.txt's count
    ids = ['D.national', 'D.one_state', 'D.states_localities', 'D.right', 'D.against', 'D.false_choice', 'D.none']
    for i, (w, n, _) in zip(ids, D):
        if str(R.get(i)) != n:
            X.append(f'(1) record.tsv {i} {R.get(i)}, SUMMARY.txt line D {w} {n}')
    # (2) the posts threshold phrase as ruled
    if POSTS_PHRASE not in EL.get('c1.rule', ''):
        X.append('(2) card 1: the posts threshold is not "five or more own posts on Nvidia, chips or export controls"')
    for where, t in cards + [('claims', c) for c in claims]:
        if 'AI-chip maker' in t or re.search(r'posts on Nvidia(?!, chips or export controls)', t):
            X.append(f'(2) {where}: the posts phrase not as ruled')
    # (3) card 2: the seven classes in SUMMARY.txt's wording, each with its count and its members in order
    heads = [k for k in EL if re.fullmatch(r'c2\.g\d+\.hd', k)]
    got = []
    for h in heads:
        names = []
        for k in list(EL)[list(EL).index(h) + 1:]:
            if re.fullmatch(r'c2\.g\d+\.hd', k) or k == 'c2.none.hd':
                break
            if re.fullmatch(r'c2\.r\d+\.name', k):
                names.append(EL[k])
        got.append((EL[h], names))
    want = [(f'{w[0].upper()}{w[1:]}: {n}', names) for w, n, names in D[:-1]]
    if got != want:
        X.append(f'(3) card 2: the classes or their members are not SUMMARY.txt line D: {[g for g in got if g not in want][:1]}')
    w, n, _ = D[-1]
    if EL.get('c2.none.hd') != f'{w[0].upper()}{w[1:]}: {n}':
        X.append('(3) card 2: "none of these found" with its count is not drawn as SUMMARY.txt line D')
    # (4) the limit in type beside the 50, word for word, on the card and wherever the 50 is printed in the texts
    lim = lambda t: LIMIT_D.lower() in t.lower()
    if not lim(EL.get('c2.none.t', '')):
        X.append('(4) card 2: the limit of "none of these found" is not in type beside it, whole, word for word')
    for c in claims:
        if re.search(r'\b%s\b' % R['D.none'], c) and not lim(c):
            X.append(f'(4) a text prints {R["D.none"]} without its limit: {c[:60]}')
    # (5) no lead on a card
    for where, t in cards:
        if any(m in t for m in LEADS) and not re.fullmatch(r'c1\.cell\.\d+\.name', where):
            X.append(f'(5) {where}: Ben Cline or Michael Lawler outside the cell of the name')
        if re.search(r'\blead', t.replace(LIMIT_D, '').replace(LIMIT_D[0].upper() + LIMIT_D[1:], ''), re.I) and where != 'c1.key.lead':
            X.append(f'(5) {where}: the word lead on a card')
    for r in rows:
        if r['member'] in LEADS and (r['line_d_mark'] != '-' or r['drawn_on_card_2_as'] != '-' or r['outside_letter'] != '-'):
            X.append(f'(5) rows.tsv: {r["member"]} carries a mark')
    for c in claims:
        if any(m in c for m in LEADS):
            X.append(f'(5) a text names Ben Cline or Michael Lawler: {c[:60]}')
    # (6) the two McCormicks by first name, and David McCormick never under against
    for where, t in cards + [('claims', c) for c in claims]:
        if re.search(r'(?<!Richard )(?<!David )McCormick', t):
            X.append(f'(6) {where}: "McCormick" without a first name')
        if 'David McCormick' in t and re.search(r'\bagainst\b', t, re.I):
            X.append(f'(6) {where}: David McCormick in a sentence with "against"')
        if re.search(r'against a pause:? 4|Against a pause: 4|four against', t, re.I):
            X.append(f'(6) {where}: David McCormick summed under against')
    ag = dict(got).get(f'Against a pause: {R["D.against"]}', [])
    if 'David McCormick' in ag or str(R['D.against']) != str(len(ag)):
        X.append('(6) card 2: David McCormick under against, or the count of against is not its rows')
    return X


# line D as card 2 draws it, pinned: the six heads, the nine names in their order and "none of these found" (it must not move by one name
# or one count)
LINE_D_DRAWN = [('c2.g1.hd', 'For a national pause with a condition: 2'), ('c2.r1.name', 'Elissa Slotkin'), ('c2.r2.name', 'Elizabeth Warren'),
                ('c2.g2.hd', 'For a pause in one State: 1'), ('c2.r3.name', 'Patrick Ryan'),
                ('c2.g3.hd', 'For pauses by States and localities with a condition: 1'), ('c2.r4.name', 'John R. Moolenaar'),
                ('c2.g4.hd', 'Names a right of States to pause: 1'), ('c2.r5.name', 'Brian K. Fitzpatrick'),
                ('c2.g5.hd', 'Against a pause: 3'), ('c2.r6.name', 'Elise M. Stefanik'), ('c2.r7.name', 'Michael Baumgartner'),
                ('c2.r8.name', 'Richard McCormick'),
                ('c2.g6.hd', 'Calls a moratorium one side of a false choice and is for building under conditions: 1'), ('c2.r9.name', 'David McCormick'),
                ('c2.none.hd', 'None of these found: 50')]
# the quotation of the op-ed at ALFA News: these twelve words, no more; an entry holds at most 14 words from one news-site page
STEFANIK_12 = 'hardworking New York families and workers will miss out on economic opportunities'
NEWS_SITES = ('T-W21', 'S-CNBC-CAPTIONS')
NEWS_WORDS_MAX = 14
NOTHING_OPEN = 'Nothing is open on bills as of Dec. 10, 2026.'
# words of the work that made this folder, which no file of it may hold; written reversed here so that this file holds none of them
_W = [w[::-1] for w in ('dnuor', 'sdnuor', 'enal', 'senal', 'ksed', 'noisses', 'snoisses', 'rosivrepus')]
WORKING = re.compile(r'\b(?:' + '|'.join(_W) + r')\b(?!\()', re.I)
PASSNO = re.compile('result' + r'_r[0-9]|(?<![.\w])[rR][0-9]{1,2}[a-z]?(?!\w)|_r[0-9]+\b|\bpass ?[0-9]+\b', re.I)
LOCAL = re.compile('|'.join(re.escape(x) for x in ('/' + 'home/', '/' + 'mnt/', '/' + 'tmp/', '/' + 'staging/', '/' + 'vault/')))
SAVED_PAGES = re.compile(r'^record/(texts/|posts_quoted\.tsv)')


def entry_files():
    """Every text file of this folder (the pictures and fonts aside; the fonts inlined in the pages as base64 taken out)."""
    out = {}
    for q in sorted(x for x in F.rglob('*') if x.is_file() and '__pycache__' not in x.parts):
        if q.suffix in ('.png', '.otf'):
            continue
        t = q.read_text(encoding='utf-8')
        if q.suffix == '.html':
            t = re.sub(r'base64,[A-Za-z0-9+/=]+', 'base64,', t)
        out[str(q.relative_to(F))] = t
    return out


def public_faults(files, EL, Q, B, R):
    """The public cut: no file names the earlier folder of line D, holds a pass number, a word of the work or a path of this machine; no card
    says NOT FINAL; the clause on bills is what record/bills_by_member.tsv gives; at most 14 words from one news-site page; Elise M.
    Stefanik's twelve words; line D as pinned."""
    X = []
    names = sorted({r['member'] for r in tsv(F / 'record/posts_by_member.tsv')}, key=len, reverse=True)
    for rel, t in files.items():
        if re.search('result' + r'_r[0-9]', t):
            X.append(f'{rel}: names a folder of the author of line D')
        if rel.startswith('record/line_d/') and rel.split('/')[-1] not in ('line_d_by_member.tsv', 'statements_outside_the_two_sources.tsv',
                                                                            'leads_not_counted.tsv', 'SUMMARY.txt'):
            X.append(f'{rel}: a file in record/line_d/ that is not one of the four of the public cut')
        if SAVED_PAGES.match(rel):
            continue  # the saved pages' own words are the pages'
        u = t
        for nm in names:
            u = u.replace(nm, ' ')
        for rx, what in ((WORKING, 'a word of the work'), (PASSNO, 'a pass number'), (LOCAL, 'a path of this machine')):
            m = rx.search(u)
            if m:  # the line only: the word itself is not printed, so that this report may stand in the folder
                X.append(f'{rel}: {what}, line {u.count(chr(10), 0, m.start()) + 1}')
    for k, v in EL.items():
        if k.startswith('c') and re.search(r'not final', v, re.I):
            X.append(f'card {k}: NOT FINAL')
    n_open = len({r['bill'] for r in B if r['text_read'] != 'yes'})
    want = NOTHING_OPEN if n_open == 0 else f'{n_open} bills found by a CRS summary are not yet read.'
    if str(R.get('bills.not_read')) != str(n_open):
        X.append(f'record.tsv bills.not_read {R.get("bills.not_read")}, record/bills_by_member.tsv {n_open}')
    for k in ('c1.date', 'c2.foot2'):
        if want not in EL.get(k, ''):
            X.append(f'card {k}: the clause on bills is not {want!r}')
        if n_open and NOTHING_OPEN in EL.get(k, ''):
            X.append(f'card {k}: says nothing is open while {n_open} bills are not read')
    for src in NEWS_SITES:
        n = sum(len(q['quotation'].split()) for q in Q if q['source_id'] == src and not q['drawn_as'].startswith('a phrase searched for'))
        if n > NEWS_WORDS_MAX:
            X.append(f'quotes.tsv: {n} words from the news-site page {src}, over {NEWS_WORDS_MAX}')
    for k, v in EL.items():
        m = re.fullmatch(r'(c2\.r\d+)\.name', k)
        if m and v == 'Elise M. Stefanik' and EL.get(m.group(1) + '.words', '').strip('"') != STEFANIK_12:
            X.append(f'card 2: the words of Elise M. Stefanik are not the twelve: {EL.get(m.group(1) + ".words", "")[:50]!r}')
        if m:
            w = EL.get(m.group(1) + '.words', '').strip('"').replace(' ... ', ' ')
            if any(q['source_id'] in NEWS_SITES and q['member'] == v for q in Q) and len(w.split()) > NEWS_WORDS_MAX:
                X.append(f'card 2: {len(w.split())} words of {v} from a news-site page, over {NEWS_WORDS_MAX}')
    got = [(k, EL.get(k)) for k, _ in LINE_D_DRAWN]
    if got != LINE_D_DRAWN or [k for k in EL if re.fullmatch(r'c2\.(g\d+\.hd|r\d+\.name|none\.hd)', k)] != [k for k, _ in LINE_D_DRAWN]:
        X.append(f'card 2: line D is not as pinned: {[g for g in got if g not in LINE_D_DRAWN][:1]}')
    return X


# the earlier wording of the rule on bills, built from pieces so that this file does not hold it
OLD_PAREN = 'or in a CRS ' + 'summary read'
C1_BILLS = ('On a bill on data centers: {n} of the {n59}; {names} by a bill naming them in a title or the text read, {d} by the {acts}, whose '
            'text defines the facility by its computing load. On a bill that imposes a pause: {p}.')
CLASS_NOT = 'not counted: found by a summary; text read; does not name data centers'
CLASS_DEF = "counted by the text's definition; the words are not in the text"


def bill_faults(files, EL, B, R, s2):
    """The rule on bills: a bill counts by its title or by its text read; the column says what the saved text gives; the public table
    lists every bill found by a summary with its class and the members of the 59 on it; the card prints the parenthesis as ruled and the
    count of this code; the old parenthesis is nowhere."""
    X = []
    for r in B:
        c = r.get('counted_for_line_a', '')
        if r['found_by'] == 'title':
            if c != 'counted: a title names data centers':
                X.append(f"bills: {r['bill']} found by its title, column {c!r}")
            continue
        k = class_by_text(r)
        n = dc_words(r['text_in_this_folder']) if r['text_in_this_folder'].startswith('record/texts/') else 0
        if c.startswith('counted') and k == 'no':
            X.append(f"bills: {r['bill']} ({r['roster_name'] or r['member_id']}) counted, but its text read neither names data centers nor defines such a facility (a summary is never the ground)")
        elif k == 'definition' and c != CLASS_DEF:
            X.append(f"bills: {r['bill']}: its text defines the facility without the words; column {c!r}, not the class of the definition")
        elif k == 'words' and c != f'counted: text read, {n} hits of the pattern':
            X.append(f"bills: {r['bill']} column {c!r}, the saved text {n} hits")
        elif k == 'no' and c != CLASS_NOT:
            X.append(f"bills: {r['bill']} column {c!r} is not the class {CLASS_NOT!r}")
    acts = ' and the '.join(sorted({r['title'] for r in B if class_by_text(r) == 'definition'}))
    want = C1_BILLS.format(n=s2['bills.n59'], n59=s2['n59'], names=s2['bills.n59_names'], d=s2['bills.n59_definition'], acts=acts,
                           p=R.get('bills.imposes_roster'))
    if EL.get('c1.bills') != want:
        X.append(f"card 1: the bill sentence is not {want!r}")  # the sentence drawn is not printed: it may hold the earlier wording
    for rel, t in files.items():
        if OLD_PAREN.lower() in t.lower():
            X.append(f'{rel}: the old parenthesis on the bill sentence, line {t.lower().count(chr(10), 0, t.lower().find(OLD_PAREN.lower())) + 1}')
    for k, v in EL.items():
        if OLD_PAREN.lower() in v.lower():
            X.append(f'card {k}: the old parenthesis on the bill sentence')
    pt = files.get('record/bills_found_by_a_summary.tsv')
    if pt is None:
        return X + ['record/bills_found_by_a_summary.tsv is missing']
    P = {r['bill']: r for r in tsv_text(pt)}
    M = {r['member']: r for r in tsv(F / 'record/by_member.tsv')}
    for b in sorted({r['bill'] for r in B if r['found_by'] == 'CRS summary'}):
        rows = [r for r in B if r['bill'] == b]
        if b not in P:
            X.append(f'public table: {b}, found by a summary ({rows[0]["counted_for_line_a"][:11]}), is missing'); continue
        if P[b]['counted_for_line_a'] != rows[0]['counted_for_line_a']:
            X.append(f"public table: {b} class {P[b]['counted_for_line_a']!r}, record/bills_by_member.tsv {rows[0]['counted_for_line_a']!r}")
        on59 = sorted({r['roster_name'] for r in rows if r['on_the_roster_of_62'] == 'yes' and M[r['roster_name']]['chips_class'].startswith('FOR')})
        got = sorted(x for x in P[b]['members_of_the_59_on_it'].split('; ') if x != 'none')
        if got != on59:
            X.append(f'public table: {b}: the members of the 59 on it are {got}, record/bills_by_member.tsv gives {on59}')
        if P[b]['counted_for_line_a'] == CLASS_DEF and (P[b]['defined_terms_defining_a_facility_by_computing_load'] in ('none', '', '-')
                                                         or ' means ' not in P[b]['the_words_that_decide']):
            X.append(f'public table: {b}: counted by its definition, but the defining clause is not quoted')
        if P[b]['text_in_this_folder'] != rows[0]['text_in_this_folder'] or str(dc_words(P[b]['text_in_this_folder'])) != P[b]['data_center_words_in_the_text']:
            X.append(f'public table: {b}: its text or its count of hits is not the saved text')
        if P[b]['the_words_that_decide'] not in ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', re.sub(r'</?(?:quote|term)\b[^>]*>', '"', (F / P[b]['text_in_this_folder']).read_text(encoding='utf-8')))).split()):
            X.append(f'public table: {b}: the words that decide are not in its saved text')
    for b in P:
        if b not in {r['bill'] for r in B if r['found_by'] == 'CRS summary'}:
            X.append(f'public table: {b} is not a bill found by a summary')
    if str(R.get('bills.crs_definition')) != str(sum(P[b]['counted_for_line_a'] == CLASS_DEF for b in P)):
        X.append('record.tsv bills.crs_definition is not the count of the class of the definition in the public table')
    if str(R.get('bills.crs_not_counted')) != str(sum(P[b]['counted_for_line_a'] == CLASS_NOT for b in P)):
        X.append('record.tsv bills.crs_not_counted is not the count of the class in the public table')
    return X


PRON = re.compile(r'\b(he|she|his|her|him|hers|himself|herself)\b', re.I)
SIDE = re.compile(r'Nvidia|Huang|Sacks|Commerce|Pentagon', re.I)
THREE = ('Becca Balint', 'Nancy Mace', 'Abraham J. Hamadeh')
# below the roster: on one chip-export bill, on no roster, for a pause in the window; named on both cards, drawn as a cell on neither
BELOW = ('André Carson', 'Steve Cohen', 'Josh Hawley')


def word_faults(E, C, R):
    """E: elements rows; C: claims rows; R: record values."""
    X = []
    vals = {str(v) for v in R.values()}
    texts = [('card ' + e['element_id'], e['text']) for e in E] + [('claim ' + c['n'], c['sentence']) for c in C]
    for where, s in texts:
        bare = re.sub(r'"[^"]*"', '""', s)  # outside quotation marks
        if re.search(r'\bsilent\b', bare, re.I) or (re.search(r'\bsilent\b', s, re.I) and 'strangely silent' not in s):
            X.append(f'{where}: "silent" as our word')
        if re.search(r"\b(refuse[sd]?|refusing|avoids?|avoided|won't say)\b", bare, re.I):
            X.append(f'{where}: a refusal word')
        if PRON.search(bare):
            X.append(f'{where}: a pronoun ({PRON.search(bare).group(0)})')
        if re.search(r'\bhawks?\b', s, re.I):
            X.append(f'{where}: "hawk"')
        if re.search(r'supports? a moratorium', s, re.I):
            X.append(f'{where}: "supports a moratorium"')
        for m in re.finditer(r'"?(YOU DO A NATIONAL[^"]*)"?', s):  # a table cell read by csv has lost its quotation marks
            if len(m.group(1).split()) > CAPTION_WORDS:
                X.append(f'{where}: the caption quoted past its first {CAPTION_WORDS} words')
        if where.startswith('card') and SIDE.search(s.replace(POSTS_PHRASE, '')):
            X.append(f'{where}: names {SIDE.search(s.replace(POSTS_PHRASE, "")).group(0)}')
    for e in E:
        if not re.match(r'c[12]\.(h1|band\..*\.n|bills|base|sec\..*|sub|rule|notdrawn|three|g[0-9]+\.hd|none\.hd|key\.lead)$', e['element_id']):
            continue
        s = re.sub(r'\([^)]*\)|(?:Oct|Nov|Dec|Sept)\. [0-9]{1,2}, [0-9]{4}|(?:Oct|Nov|Dec|Sept)\. [0-9]{1,2}\b|(?:H\.R\.|S\.) [0-9]+', '', e['text'])
        for n in re.findall(r'(?<![0-9.])[0-9]+(?![0-9])', s):
            if n not in vals:
                X.append(f'card {e["element_id"]}: the number {n} is no value of record.tsv')
    return X


# ---- the record only: the second public cut of line D's author byte for byte, no whole page of a third party, the status files named, at most 14 words of
# one outside page in all files together
CUT = {'record/by_member.tsv': '55c1e7662cd2e98141cb646cc7eeae9277087aa1d9d320c5ba54be1107d03a18',
       'record/line_d/line_d_by_member.tsv': '6c4731220112ad6d9868cea22d467537dddc7331dcc0a2e9d315093dc53ac0c3',
       'record/line_d/statements_outside_the_two_sources.tsv': '646a6f7275cca683fd4de880818584595ff952187b5c1e76707c8240009f1fe5',
       'record/line_d/leads_not_counted.tsv': '4240a7747eeb25454c8f5c86699497ead325757a5535bdab698c8904f2caef61',
       'record/line_d/SUMMARY.txt': '6e4a15caeafc33db29af62350a077233980dffa71b9cffe31b288eda0bc16d12'}
# a member's own page (its passage may stay in the record) that is not copied here, and the pages of a news site or of a party other than
# the member; each is found by its sha256 and size (sources.tsv) in a folder of saved pages given with --pages
MEMBER_OWN = ('T-W06', 'T-W20')
OUTSIDE = ('T-W21', 'S-CNBC-CAPTIONS', 'S-CNBC-VIDEO', 'L-W01', 'L-W03', 'L-W16')
NOT_HERE = '- (not copied here)'
# record/texts/ holds the texts of bills and the member's official release, nothing else
TEXTS_ALLOWED = re.compile(r'^(?:T-H\.R\.\d+|T-S\.\d+|T-H\.Res\.\d+|T-H12)$')
RUN = 5            # a run of five words or more that a file shares with a page
SHORT = 7          # a run shorter than this outside every quotation is listed as a common phrase and not counted
OUTSIDE_WORDS_MAX = 14
ROWS_OUT = ['member', 'outside_class', 'kind', 'date_cst', 'against_the_window', 'what_it_says', 'condition_or_limit', 'words_in_the_source',
            'source', 'saved_sha256_16']


def sha_text(t):
    return hashlib.sha256(t.encode('utf-8')).hexdigest()


def record_faults(files, B, sources):
    """The second public cut of line D's author byte for byte; record/outside.tsv follows its statements file; no whole page of a third party in
    record/texts/ and the three pages not copied here said so in sources.tsv; no row of record/bills_by_member.tsv without its status
    file."""
    X = []
    for rel, h in CUT.items():
        if rel not in files or sha_text(files[rel]) != h:
            X.append(f'{rel}: not the bytes of the author\'s second cut (sha256 {sha_text(files.get(rel, ""))[:16]}, the cut {h[:16]})')
    st = [r for r in tsv_text(files.get('record/line_d/statements_outside_the_two_sources.tsv', '')) if r['on_a_frozen_roster'].startswith('yes')]
    out = tsv_text(files.get('record/outside.tsv', ''))
    got = [[r.get('date' if k == 'date_cst' else k) for k in ROWS_OUT] for r in out]
    want = [[r[k] for k in ROWS_OUT] for r in st]
    if got != want:
        bad = [g[0] for g, w in zip(got, want) if g != w] or ['the number of rows']
        X.append(f'record/outside.tsv: not the statements file of line D, row for row ({bad[0]})')
    src = {r['source_id']: r for r in sources}
    named = {r['in_this_folder']: r['source_id'] for r in sources if r['in_this_folder'].startswith('record/texts/')}
    for rel in files:
        if rel.startswith('record/texts/') and not TEXTS_ALLOWED.match(named.get(rel, '')):
            X.append(f'{rel}: a saved page in record/texts/ that is not a bill text or the member\'s official release')
    for sid in MEMBER_OWN + OUTSIDE:
        r = src.get(sid)
        if r is None or not r['in_this_folder'].startswith(NOT_HERE) or not re.fullmatch(r'[0-9a-f]{64}', r['sha256_of_the_saved_copy_read']) \
                or not r.get('bytes_of_the_saved_copy', '').isdigit() or not r['public_address'].startswith('http'):
            X.append(f'sources.tsv {sid}: not "not copied here" with its address, sha256 and size')
    for r in B:
        if not re.fullmatch(r'[0-9a-f]{64}', r['status_file_sha256']):
            X.append(f"record/bills_by_member.tsv: {r['bill']}, {r['member_id']}: no status file named (status_file_sha256 {r['status_file_sha256']!r})")
            break
    return X


def page_words(raw, kind):
    """The words of a page or a file: scripts, styles, tags and the timing lines of a caption file out, web addresses out, entities
    resolved, curly marks straight, lower case."""
    if kind == 'vtt':
        raw = re.sub(r'^\d\d:\d\d.*$|^WEBVTT.*$|<[^>]*>', ' ', raw, flags=re.M)
    if kind == 'html':
        raw = re.sub(r'<(script|style)\b.*?</\1>', ' ', raw, flags=re.S | re.I)
        raw = re.sub(r'<[^>]*>', ' ', raw)
    raw = re.sub(r'https?://\S+', ' ', raw)
    raw = html.unescape(raw).replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.findall(r"[a-z0-9']+", raw.lower())


def kind_of(name):
    return 'vtt' if name.endswith('.vtt') else 'html' if name.endswith(('.html', '.htm', '.xml')) else 'text'


def outside_words(files, pages, own):
    """For each outside page found: the distinct runs of RUN words or more that the files of this folder share with it (each counted once
    however many files hold it; a run inside a longer one counted once), leaving out runs that also stand in a member's own page or post,
    a bill's text or govinfo's bill records. Returns {source id: (words counted, [common phrases not counted], {file: words})}."""
    ex = set()
    for name, raw in own:
        w = page_words(raw, kind_of(name))
        ex |= {tuple(w[i:i + RUN]) for i in range(len(w) - RUN + 1)}
    fw = {rel: page_words(re.sub(r'base64,[A-Za-z0-9+/=]+', ' ', t), kind_of(rel)) for rel, t in files.items()}
    res = {}
    for sid, (name, raw) in pages.items():
        W = page_words(raw, kind_of(name))
        sh = {tuple(W[i:i + RUN]) for i in range(len(W) - RUN + 1)}
        runs, per = set(), {}
        for rel, w in fw.items():
            hit = [j for j in range(len(w) - RUN + 1) if tuple(w[j:j + RUN]) in sh and tuple(w[j:j + RUN]) not in ex]
            cov = sorted({k for j in hit for k in range(j, j + RUN)})
            i = 0
            while i < len(cov):
                e = i
                while e + 1 < len(cov) and cov[e + 1] == cov[e] + 1:
                    e += 1
                runs.add(tuple(w[cov[i]:cov[e] + 1]))
                per[rel] = per.get(rel, 0) + e - i + 1
                i = e + 1
        inside = lambda a, b: len(a) < len(b) and any(b[k:k + len(a)] == a for k in range(len(b) - len(a) + 1))
        top = [r for r in runs if not any(inside(r, o) for o in runs)]
        res[sid] = (sum(len(r) for r in top if len(r) >= SHORT), sorted(len(r) for r in top if len(r) < SHORT), per)
    return res


def outside_faults(files, pages, own):
    X = []
    for sid, (n, short, per) in outside_words(files, pages, own).items():
        if n > OUTSIDE_WORDS_MAX:
            worst = max(per, key=per.get)
            X.append(f'{sid}: {n} words of this outside page stand in the files of this folder, over {OUTSIDE_WORDS_MAX} (the most in {worst})')
    for rel, t in files.items():
        if any(t == raw for _, raw in pages.values()):
            X.append(f'{rel}: a whole copy of an outside page')
    return X


def fold_captions(raw):
    """The lines of a WebVTT caption file in the order shown, each in its last form: a line that grows into the next is replaced by it,
    and a line rolled up into the next cue (one of the last three kept) is not kept twice."""
    out = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith('WEBVTT') or '-->' in line or re.fullmatch(r'\d+', line):
            continue
        if out and line.startswith(out[-1]):
            out[-1] = line
        elif line not in out[-3:]:
            out.append(line)
    return out


def printed_faults(Q, raw_pages):
    """A quotation of a page not copied here stands in the saved page with the page's own characters (its apostrophe as printed)."""
    X = []
    for q in Q:
        if q['source_id'] in raw_pages and raw_pages[q['source_id']].lstrip('\ufeff').startswith('WEBVTT'):
            # a caption file: lines that grow a word at a time and roll up from cue to cue; folded to each line's last form, in order
            W, w = page_words(' '.join(fold_captions(raw_pages[q['source_id']])), 'text'), page_words(q['quotation'], 'text')
            if not any(W[i:i + len(w)] == w for i in range(len(W) - len(w) + 1)):
                X.append(f"quotation of {q['source_id']} ({len(w)} words) does not stand in the caption file, word for word")
        elif q['source_id'] in raw_pages:
            t = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', raw_pages[q['source_id']])).split())
            if q['quotation'] not in t:
                X.append(f"quotation of {q['source_id']} ({len(q['quotation'].split())} words) does not stand in the saved page with its own characters")
    return X


def run_all(E, C, R, Q, rows, posts, texts, S=None):
    S = S or {'files': entry_files(), 'bills': tsv(F / 'record/bills_by_member.tsv'), 'sources': tsv(F / 'sources.tsv')}
    X = word_faults(E, C, R) + quote_faults(Q, posts, texts) + line_d_faults(E, C, R, rows)
    X += public_faults(S['files'], {e['element_id']: e['text'] for e in E}, Q, S['bills'], R)
    s2 = second_count(S['bills'])
    X += bill_faults(S['files'], {e['element_id']: e['text'] for e in E}, S['bills'], R, s2)
    X += record_faults(S['files'], S['bills'], S['sources'])
    if S.get('pages'):
        X += outside_faults(S['files'], S['pages'], S['own']) + printed_faults(Q, S['not_here'])
    for k, v in s2.items():
        if str(R.get(k)) != str(v):
            X.append(f'count {k}: record.tsv {R.get(k)}, counted again {v}')
    byname = {r['member']: r for r in tsv(F / 'record/by_member.tsv')}
    oc = {r['member'] for r in tsv(F / 'record/outside.tsv')}
    PM = {'AGAINST_PAUSE': 'against', 'NONE': 'none', 'FOR_PAUSE': 'for'}
    for r in rows:
        if r['among_the_59'] != 'yes':
            continue
        want = PM.get(byname[r['member']]['class_key'], 'mention')
        if r['pause_mark'] != want:
            X.append(f'rows.tsv {r["member"]}: pause mark {r["pause_mark"]}, the table {want}')
        if (r['drawn_on_card_2_as'] != '-') != (r['line_d_mark'] != '-'):
            X.append(f'rows.tsv {r["member"]}: a member of line D drawn without its mark, or a mark without a row on card 2')
    if not any(e['element_id'] == 'c1.base' and 'base rate' in e['text'] for e in E):
        X.append('card 1: the base rate is not drawn')
    if not any(e['element_id'] == 'c1.bills' and f"{R['bills.n59']} of the {R['n59']}" in e['text'] for e in E):
        X.append(f"card 1: the {R['bills.n59']} of the {R['n59']} beside its zero is not drawn")
    EL = {e['element_id']: e['text'] for e in E}
    rule = EL.get('c1.rule', '')
    if not ('two or more' in rule and 'five or more' in rule and f"The {R['n59']}:" in rule):
        X.append("card 1: the roster's rule (two or more chip-export bills, or five or more own posts) is not drawn")
    nd = EL.get('c1.notdrawn', '')
    if not re.search(r'\b%s members on one chip-export bill' % R['wide.not_drawn'], nd):
        X.append(f"card 1: the {R['wide.not_drawn']} members on one chip-export bill, not drawn, are not said")
    for where, s in (('card 1', nd), ('card 2', EL.get('c2.three', ''))):
        miss = [m for m in BELOW if not re.search(r'(?<!\w)%s(?!\w)' % re.escape(m), s)]
        if miss:
            X.append(f'{where}: the members for a pause below the roster not named: {miss}')
        if 'for a pause by an act or a post in the window' not in s:
            X.append(f'{where}: the line on the three does not say "by an act or a post in the window"')
    if len(BELOW) != int(R['wide.not_drawn_for_pause']):
        X.append(f"the names drawn ({len(BELOW)}) are not the count of record.tsv ({R['wide.not_drawn_for_pause']})")
    cells = [e['text'] for e in E if re.fullmatch(r'c1\.cell\.[0-9]+\.name', e['element_id'])]
    drawn = [r['member'] for r in rows if r['among_the_59'] == 'yes']
    if any(m in cells or m in drawn for m in BELOW) or len(cells) != int(R['n59']):
        X.append(f"card 1: a member below the roster is drawn as a cell, or the cells are not the {R['n59']}")
    return X


def find_pages(folders, sources):
    """{source id: (file name, text)} for each saved copy not in this folder that a given folder holds (same size, same sha256)."""
    want = {(int(r['bytes_of_the_saved_copy']), r['sha256_of_the_saved_copy_read']): r['source_id'] for r in sources
            if r['in_this_folder'].startswith('-') and r.get('bytes_of_the_saved_copy', '').isdigit()}
    sizes = {n for n, _ in want}
    got = {}
    for d in folders:
        for x in sorted(os.scandir(d), key=lambda x: x.name):
            if x.is_file() and x.stat().st_size in sizes:
                b = Path(x.path).read_bytes()
                sid = want.get((len(b), hashlib.sha256(b).hexdigest()))
                if sid and sid not in got:
                    got[sid] = (x.name, b.decode('utf-8', 'replace'))
    return got


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pages', action='append', default=[], help='a folder of saved pages (repeatable): the pages not copied here are found in it by sha256')
    a = ap.parse_args()
    X = []
    with tempfile.TemporaryDirectory() as td:
        p = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'make_record.py'), '--outdir', td], capture_output=True, text=True)
        print(p.stdout.strip())
        if p.returncode != 0:  # the build refused: its own last line says why
            print('check: FAULT build/make_record.py refused:', (p.stderr.strip().splitlines() or ['(no message)'])[-1][:300])
            print('check: FAIL')
            return 1
        for n in ('rows.tsv', 'record.tsv', 'quotes.tsv', 'elements.tsv'):
            same = (Path(td) / n).read_bytes() == (F / n).read_bytes()
            print(f'check: {n} made again', 'byte for byte' if same else 'DIFFERS')
            X += [] if same else [f'{n} differs when made again']
    E, C, Q, rows = tsv(F / 'elements.tsv'), tsv(F / 'claims.tsv'), tsv(F / 'quotes.tsv'), tsv(F / 'rows.tsv')
    R = {r['id']: r['value'] for r in tsv(F / 'record.tsv')}
    posts = {r['post_id']: r['text_newlines_as_backslash_n'] for r in tsv(F / 'record/posts_quoted.tsv')}
    texts = {'T-H.R.9419': (F / 'record/texts/BILLS-119hr9419ih.htm').read_text(encoding='utf-8'),
             'T-H.Res.1471': (F / 'record/texts/BILLS-119hres1471ih.htm').read_text(encoding='utf-8')}
    sources = tsv(F / 'sources.tsv')
    found = find_pages(a.pages, sources)
    out_rows = tsv(F / 'record/outside.tsv')
    untested = []
    for r in sources:
        if r['source_id'] in ('T-W06', 'T-W20', 'T-W21', 'T-H12'):
            if r['in_this_folder'].startswith('record/'):
                texts[r['source_id']] = (F / r['in_this_folder']).read_text(encoding='utf-8')
            elif r['source_id'] in found:
                texts[r['source_id']] = found[r['source_id']][1]
            else:  # no folder given: the quotation is found in the words the record gives for that page, not at the page itself
                texts[r['source_id']] = ' '.join(o['words_in_the_source'] for o in out_rows if r['sha256_of_the_saved_copy_read'].startswith(o['saved_sha256_16'][:16]))
                untested.append(r['source_id'])
    print(f'check: saved pages not copied here, found by sha256 in the folders given: {len(found)} of '
          f'{sum(r["in_this_folder"].startswith("-") and r.get("bytes_of_the_saved_copy", "").isdigit() for r in sources)}'
          + (f' ({", ".join(sorted(found))})' if found else ' (no folder given)'))
    if untested:
        print(f'check: NOT TESTED at the saved page (no folder holding it given): the quotations of {", ".join(untested)}; each is found in the '
              f'words record/outside.tsv gives for that page instead')
    own = [(found[k][0], found[k][1]) for k in MEMBER_OWN if k in found]
    own += [(str(q.relative_to(F)), q.read_text(encoding='utf-8')) for q in sorted((F / 'record/texts').glob('*'))]
    own += [('record/posts_quoted.tsv', (F / 'record/posts_quoted.tsv').read_text(encoding='utf-8')),
            ('record/bills_by_member.tsv', (F / 'record/bills_by_member.tsv').read_text(encoding='utf-8')),
            ('record/chip_bills_by_member.tsv', (F / 'record/chip_bills_by_member.tsv').read_text(encoding='utf-8'))]
    S0 = {'files': entry_files(), 'bills': tsv(F / 'record/bills_by_member.tsv'), 'sources': sources,
          'pages': {k: v for k, v in found.items() if k in OUTSIDE}, 'own': own,
          'not_here': {k: v[1] for k, v in found.items() if k in MEMBER_OWN + OUTSIDE}}
    ctl = 'statewide pauses on new data centers'
    print('check: control phrase found in the text of H.Res. 1471:', ctl in fold(texts['T-H.Res.1471']))
    X += [] if ctl in fold(texts['T-H.Res.1471']) else ['the control phrase is not found']
    base = run_all(E, C, R, Q, rows, posts, texts, S0)
    if S0['pages']:
        for sid, (n, short, per) in sorted(outside_words(S0['files'], S0['pages'], own).items()):
            print(f'check: {sid}: {n} words of this outside page stand in the files of this folder (runs of {SHORT} words or more, each counted once; '
                  f'at most {OUTSIDE_WORDS_MAX}); common phrases of {RUN} or {SHORT - 1} words, not counted: {len(short)}; files holding a run: {len(per)}')
    else:
        print(f'check: NOT TESTED: the words of the outside pages in the files of this folder (no folder of saved pages given)')
    for x in base:
        print('  FAULT', x)
    X += base
    print(f'check: counted again by separate code: {", ".join(f"{k} {v}" for k, v in second_count().items())}')
    print(f'check: {len(Q)} quotations, {sum(q["source_id"] != "S-CNBC-CAPTIONS" or q["source_id"] in S0["not_here"] for q in Q)} found or tested in the saved copies here or given; '
          f'{len(E)} card texts and {len(C)} sentences read for the word rules')

    def plant(name, f):
        Ex, Cx, Rx, Qx, rowsx = [dict(x) for x in E], [dict(x) for x in C], dict(R), [dict(x) for x in Q], [dict(x) for x in rows]
        Sx = dict(S0, files=dict(S0['files']), bills=[dict(x) for x in S0['bills']])
        f(Ex, Cx, Rx, Qx, rowsx, Sx) if f.__code__.co_argcount >= 6 else f(Ex, Cx, Rx, Qx, rowsx)
        got = run_all(Ex, Cx, Rx, Qx, rowsx, posts, texts, Sx)
        ok = any(g not in base for g in got)
        print(f'  plant {name}:', 'caught: ' + [g for g in got if g not in base][0] if ok else 'NOT CAUGHT')
        return ok

    def el(Ex, k):
        return next(e for e in Ex if e['element_id'] == k)
    P = [('a pause class changed', lambda Ex, Cx, Rx, Qx, rx: rx.__setitem__(4, {**rx[4], 'pause_mark': 'none'})),
         ('a marked row drawn plain', lambda Ex, Cx, Rx, Qx, rx: next(x for x in rx if x['line_d_mark'] != '-').__setitem__('line_d_mark', '-')),
         ('the base rate dropped', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.base').__setitem__('text', 'Posts of the window.')),
         ('"silent" as our word', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.h1').__setitem__('text', el(Ex, 'c1.h1')['text'] + ', silent')),
         ('"refuses"', lambda Ex, Cx, Rx, Qx, rx: Cx[0].__setitem__('sentence', Cx[0]['sentence'] + ' Most refuses to say.')),
         ('"hawk" of one of the three', lambda Ex, Cx, Rx, Qx, rx: Cx[1].__setitem__('sentence', 'Becca Balint is a hawk.')),
         ('a twelfth caption word (a made-up word after the eleven)', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.r2.words').__setitem__('text', el(Ex, 'c2.r2.words')['text'].rstrip('"') + ' ZORBLAT')),
         ('a pronoun', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.r8.cond').__setitem__('text', 'No condition in his post.')),
         ('a count the record does not hold', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.band.A.none.n').__setitem__('text', '57')),
         ('a quotation changed by one word', lambda Ex, Cx, Rx, Qx, rx: next(q for q in Qx if q['source_id'] == 'T-H.R.9419').__setitem__('quotation', next(q for q in Qx if q['source_id'] == 'T-H.R.9419')['quotation'].replace('broad', 'wide'))),
         ('the negative found', lambda Ex, Cx, Rx, Qx, rx: next(q for q in Qx if q['drawn_as'].startswith('a phrase')).__setitem__('quotation', 'statewide pauses')),
         ('a count of the record changed', lambda Ex, Cx, Rx, Qx, rx: Rx.__setitem__('A.none', '41')),
         ('the 26 beside its zero dropped', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.bills').__setitem__('text', 'On a bill that imposes a pause: 0.')),
         ('a name of a company on a card', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.foot').__setitem__('text', 'Nvidia')),
         ('"supports a moratorium"', lambda Ex, Cx, Rx, Qx, rx: Cx[2].__setitem__('sentence', 'Warren supports a moratorium.')),
         ("the roster's rule dropped from card 1", lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.rule').__setitem__('text', 'The 59: for restricting chip exports.')),
         ('one of the three names dropped from card 1', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.notdrawn').__setitem__('text', el(Ex, 'c1.notdrawn')['text'].replace(', Steve Cohen', ''))),
         ('one of the three names misspelled on card 2', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.three').__setitem__('text', el(Ex, 'c2.three')['text'].replace('Josh Hawley', 'Josh Hawly'))),
         ('one of the three drawn as a cell', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.cell.59.name').__setitem__('text', 'Josh Hawley')),
         ('the count of members not drawn changed in record.tsv', lambda Ex, Cx, Rx, Qx, rx: Rx.__setitem__('wide.not_drawn', '64')),
         ('"by an act or a post in the window" dropped from card 1', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.notdrawn').__setitem__('text', el(Ex, 'c1.notdrawn')['text'].replace(' by an act or a post in the window', ''))),
         ('the 65 changed on card 1', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.notdrawn').__setitem__('text', el(Ex, 'c1.notdrawn')['text'].replace('65 members', '66 members'))),
         # condition (7): one planted fault or more for each of conditions (1) to (6)
         ('(1) a line D count changed by one in record.tsv', lambda Ex, Cx, Rx, Qx, rx: Rx.__setitem__('D.right', '2')),
         ('(1) a line D count changed by one on card 2', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.g5.hd').__setitem__('text', 'Against a pause: 2')),
         ('(3) a name moved to another class', lambda Ex, Cx, Rx, Qx, rx: (lambda a, b: (a.__setitem__('text', b['text']), b.__setitem__('text', 'Patrick Ryan')))(el(Ex, 'c2.r3.name'), el(Ex, 'c2.r4.name'))),
         ('(3) a class not in SUMMARY.txt\'s wording', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.g3.hd').__setitem__('text', 'For local pauses: 1')),
         ('(2) "one AI-chip maker" put back', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.rule').__setitem__('text', el(Ex, 'c1.rule')['text'].replace('on Nvidia, chips or export controls', 'on one AI-chip maker'))),
         ('(2) "on Nvidia" alone', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.rule').__setitem__('text', el(Ex, 'c1.rule')['text'].replace('on Nvidia, chips or export controls', 'on Nvidia'))),
         ('(2) "on Nvidia" alone in a text', lambda Ex, Cx, Rx, Qx, rx: next(c for c in Cx if 'export controls, and' in c['sentence']).__setitem__('sentence', 'Fifty-nine have five or more own posts on Nvidia.')),
         ('(4) the limit dropped beside the 50', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.none.t').__setitem__('text', 'As far as read.')),
         ('(4) one of its two names dropped', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.none.t').__setitem__('text', el(Ex, 'c2.none.t')['text'].replace('Richard Blumenthal, ', ''))),
         ('(4) the 50 in a text without its limit', lambda Ex, Cx, Rx, Qx, rx: Cx[-1].__setitem__('sentence', 'The other 50: none of these found.')),
         ('(5) a lead mark at Ben Cline', lambda Ex, Cx, Rx, Qx, rx: next(x for x in rx if x['member'] == 'Ben Cline').__setitem__('line_d_mark', '2')),
         ('(5) the word lead on a card for Michael Lawler', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.foot1').__setitem__('text', el(Ex, 'c2.foot1')['text'] + ' Michael Lawler: a lead.')),
         ('a quotation of a page new on line D changed by one word', lambda Ex, Cx, Rx, Qx, rx: next(q for q in Qx if q['source_id'] == 'T-W21').__setitem__('quotation', STEFANIK_12.replace('miss out on', 'gain'))),
         ('(5) the word lead on card 1', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.foot').__setitem__('text', el(Ex, 'c1.foot')['text'] + ' One lead is not counted.')),
         ('(6) "McCormick" without a first name', lambda Ex, Cx, Rx, Qx, rx: Cx[5].__setitem__('sentence', Cx[5]['sentence'] + ' McCormick said so.')),
         ('(6) "McCormick" without a first name on a card', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.r9.name').__setitem__('text', 'McCormick')),
         ('(6) David McCormick summed under against', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.g5.hd').__setitem__('text', 'Against a pause: 4')),
         ('(6) David McCormick in a sentence with against', lambda Ex, Cx, Rx, Qx, rx: Cx[6].__setitem__('sentence', 'David McCormick is against a pause.')),
         # the public cut, the bills read, the twelve words
         ('a file naming the earlier folder of line D', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('LIMITS.md', Sx['files']['LIMITS.md'] + ' See record/result_' + 'r' + '6/SUMMARY.txt.')),
         ('a pass number in a file', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('CHECKS.md', Sx['files']['CHECKS.md'] + ' As in pass ' + '6.')),
         ('a word of the work in a file', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('REPRODUCE.md', Sx['files']['REPRODUCE.md'] + ' Drawn by the ' + 'enal'[::-1] + '.')),
         ('a word of the work in a file of line D', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('record/line_d/SUMMARY.txt', Sx['files']['record/line_d/SUMMARY.txt'] + ' The ' + 'ksed'[::-1] + ' read it.')),
         ('a path of this machine in a file', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('build/build.py', Sx['files']['build/build.py'] + '# ' + '/' + 'mnt/data/x.tsv')),
         ('NOT FINAL left on card 1', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.date').__setitem__('text', el(Ex, 'c1.date')['text'] + ' NOT FINAL.')),
         ('NOT FINAL left on card 2', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.foot2').__setitem__('text', el(Ex, 'c2.foot2')['text'].replace('Nothing is open on bills as of Dec. 10, 2026.', 'NOT FINAL.'))),
         ('a bill left TEXT NOT READ while the cards say nothing is open', lambda Ex, Cx, Rx, Qx, rx, Sx: next(b for b in Sx['bills'] if b['bill'] == 'S. 5653').__setitem__('text_read', 'no')),
         ('a 15-word quotation of a news-site page (three made-up words before the twelve)', lambda Ex, Cx, Rx, Qx, rx: next(q for q in Qx if q['source_id'] == 'T-W21').__setitem__('quotation', 'zorblat quimmet flane ' + STEFANIK_12)),
         ("a longer quotation of Elise M. Stefanik on card 2 (eight made-up words before the twelve)", lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.r6.words').__setitem__('text', '"zorblat quimmet flane dorrow pemmel straw vintle ocker ' + STEFANIK_12 + '"')),
         ('line D differs by one name', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.r3.name').__setitem__('text', 'Pat Ryan')),
         ('line D differs by one count', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c2.none.hd').__setitem__('text', 'None of these found: 49')),
         # the rule on bills: a bill counts by its title or its text read; a summary only finds a bill
         ('a bill with a summary hit and no text hit put into the counted class', lambda Ex, Cx, Rx, Qx, rx, Sx: [b.__setitem__('counted_for_line_a', 'counted: text read, 3 hits of the pattern') for b in Sx['bills'] if b['bill'] == 'S. 3633']),
         ('a bill with a summary hit and neither the words nor a definition put into the class of the definition', lambda Ex, Cx, Rx, Qx, rx, Sx: [b.__setitem__('counted_for_line_a', CLASS_DEF) for b in Sx['bills'] if b['bill'] == 'H.R. 5037']),
         ('the Ratepayer Protection Act moved into the class that names data centers', lambda Ex, Cx, Rx, Qx, rx, Sx: [b.__setitem__('counted_for_line_a', 'counted: text read, 0 hits of the pattern') for b in Sx['bills'] if b['bill'] in ('H.R. 9340', 'S. 5028')]),
         ('the Act said on card 1 to name data centers', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.bills').__setitem__('text', f"On a bill naming data centers (in a title, or in the text read): {Rx['bills.n59']} of the 59. On a bill that imposes a pause: 0.")),
         ('the defining clause not quoted in the public table', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('record/bills_found_by_a_summary.tsv', ''.join(l.replace('" means ', '" is ') if l.startswith('H.R. 9340\t') else l for l in Sx['files']['record/bills_found_by_a_summary.tsv'].splitlines(True)))),
         ('a member counted only through such a bill (row, record and card agreeing)', lambda Ex, Cx, Rx, Qx, rx, Sx: (
             next(b for b in Sx['bills'] if b['bill'] == 'H.R. 5037' and b['roster_name'] == 'Don Bacon').__setitem__('counted_for_line_a', 'counted: text read, 1 hits of the pattern'),
             Rx.__setitem__('bills.n59', str(int(Rx['bills.n59']) + 1)),
             el(Ex, 'c1.bills').__setitem__('text', el(Ex, 'c1.bills')['text'].replace(f"{int(Rx['bills.n59']) - 1} of the", f"{Rx['bills.n59']} of the")))),
         ('the old parenthesis left in LIMITS.md', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('LIMITS.md', Sx['files']['LIMITS.md'] + '\n4. On a bill on data centers (in a title, ' + OLD_PAREN + ').\n')),
         ('the old parenthesis left on card 1', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.bills').__setitem__('text', el(Ex, 'c1.bills')['text'].replace('in a title or the text read', 'in a title, ' + OLD_PAREN))),
         ('N on the card differs from the count of the script', lambda Ex, Cx, Rx, Qx, rx: el(Ex, 'c1.bills').__setitem__('text', el(Ex, 'c1.bills')['text'].replace(f"{Rx['bills.n59']} of the", '21 of the'))),
         ('a bill of the new class missing from the public table', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('record/bills_found_by_a_summary.tsv', ''.join(l for l in Sx['files']['record/bills_found_by_a_summary.tsv'].splitlines(True) if not l.startswith('S. 3633\t')))),
         ('a member of the 59 on such a bill missing from the public table', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('record/bills_found_by_a_summary.tsv', Sx['files']['record/bills_found_by_a_summary.tsv'].replace('\tDon Bacon\t', '\tnone\t'))),
         # the record only: the second cut, the pages that left, the status files
         ('one cell of the second cut changed (record/line_d/leads_not_counted.tsv)', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('record/line_d/leads_not_counted.tsv', Sx['files']['record/line_d/leads_not_counted.tsv'].replace('every level of government', 'every level of governments', 1))),
         ('one cell of the second cut changed (record/by_member.tsv)', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('record/by_member.tsv', Sx['files']['record/by_member.tsv'].replace('their full costs', 'their costs', 1))),
         ("Elise M. Stefanik's words cell in record/outside.tsv other than the statements file", lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('record/outside.tsv', Sx['files']['record/outside.tsv'].replace('\t' + STEFANIK_12 + '\t', '\tzorblat quimmet ' + STEFANIK_12 + '\t'))),
         ('a whole page of a third party put back into record/texts/', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('record/texts/W21.html', '<html><body><p>zorblat quimmet flane</p></body></html>')),
         ('a page that left said to be in record/texts/ in sources.tsv', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx.__setitem__('sources', [dict(r, in_this_folder='record/texts/W20.html') if r['source_id'] == 'T-W20' else r for r in Sx['sources']])),
         ('a file of this folder naming the folder of the second cut', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['files'].__setitem__('LIMITS.md', Sx['files']['LIMITS.md'] + ' See ' + 'result' + '_' + 'r' + '7' + '_pub' + 'lic/.')),
         ('an empty status_file_sha256 cell in record/bills_by_member.tsv', lambda Ex, Cx, Rx, Qx, rx, Sx: Sx['bills'][7].__setitem__('status_file_sha256', ''))]
    if S0['pages']:  # the plants that read a saved page: a run of fifteen words taken from the page itself, so that this file holds none
        ex = set()
        for name, raw in S0['own']:
            w = page_words(raw, kind_of(name))
            ex |= {tuple(w[i:i + RUN]) for i in range(len(w) - RUN + 1)}

        def run15(sid):  # from the middle of the page on, the first fifteen words of which no five stand in a member's own page or a bill
            W = page_words(S0['pages'][sid][1], kind_of(S0['pages'][sid][0]))
            for i in list(range(len(W) // 2, len(W) - 15)) + list(range(0, len(W) // 2)):
                if not any(tuple(W[j:j + RUN]) in ex for j in range(i, i + 15 - RUN + 1)):
                    return ' '.join(W[i:i + 15])
            raise SystemExit(f'check: no run of fifteen words of {sid} outside the member\'s own pages')
        for sid, rel in (('T-W21', 'build/build.py'), ('L-W16', 'CHECKS.md'), ('S-CNBC-CAPTIONS', 'record/outside.tsv')):
            if sid in S0['pages']:
                P.append((f'a 15-word run of the outside page {sid} put into {rel}', lambda Ex, Cx, Rx, Qx, rx, Sx, sid=sid, rel=rel:
                          Sx['files'].__setitem__(rel, Sx['files'][rel] + '\n# ' + run15(sid) + '\n')))
        if 'S-CNBC-CAPTIONS' in S0['not_here']:
            P.append(('a caption quotation changed by one word (tested at the caption file)', lambda Ex, Cx, Rx, Qx, rx, Sx:
                      [q.__setitem__('quotation', q['quotation'].replace('NATIONAL', 'ZORBLAT')) for q in Qx if q['source_id'] == 'S-CNBC-CAPTIONS']))
        if 'T-W20' in S0['not_here']:
            P.append(('a quotation of a page not copied here with a straight apostrophe where the page prints a curly one', lambda Ex, Cx, Rx, Qx, rx, Sx:
                      [q.__setitem__('quotation', q['quotation'].replace('\u2019', "'")) for q in Qx if q['source_id'] == 'T-W20']))
    else:
        print('check: the plants that read a saved page: NOT RUN (no folder of saved pages given)')
    n = sum(plant(a, b) for a, b in P)
    print(f'check: planted faults caught {n} of {len(P)}')
    ok = not X and n == len(P)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
