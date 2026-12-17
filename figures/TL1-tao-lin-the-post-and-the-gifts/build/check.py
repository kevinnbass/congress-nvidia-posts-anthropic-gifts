"""Checks the entry this file stands in. Reads only; writes nothing; removes nothing; standard library only.
Tests (each prints its count of items and faults):
  recount    record.tsv, record/recipients.tsv and record/by_kind.tsv are what build/make_record.py makes from the 68 entries
  bars       one bar for each recipient, in order, at the recipient's dollars; the 40 bars add to the total the card prints
  people     each recipient's name, party letter, chamber and dollars as drawn equal the entries; nobody is missing or added
  candidate  a candidate is marked and is never counted as a member
  filings    each line read again in a filing equals its entry, and so do the lines of the payment platforms and the 48-hour notice
  amounts    study dollars and filing dollars stand in separate columns; the two differ in the one entry the platform files at $7,287.11
  quote      the words of the post are the same in every file that quotes the post, and the condition stands first
  crop       post_crop.png is the file record/post.tsv names, at its box, which starts below the post above
  payments   the foot states the dollars two employers are listed for; behind the three study entries stand two platform payments; the same
             sign stands at the two rows in the roster and nowhere else
  ranking    the place, the number of donors and the scope on the card, and the three other readings, are what the frozen table gives
  shares     the table of later shares adds up to each member's gifts through a joint committee, stands in no total, is the file
             sources.tsv names by its sha256, and carries its label
  beside     the lines beside the count are in no entry and no total, but for the later report and the in-kind line of entries counted once
  wording    the kicker, the headline, the line on the employer, the label of the reply and the headings are the fixed ones
  tie        every record of record/identity.tsv is there, rests on a source and equals the lines read, the two payments that tie the states
             agree, and LIMITS.md says what the identification rests on
  address    the tables hold the named columns and no other; no text holds a street address
  words      none of the refused words in a drawn text, claims.tsv, quotes.tsv or LIMITS.md
  basis      no sentence says a sum went to a member, a candidate or a party: each stands with "committees linked to" or the like
  numbers    every dollar amount and every count with its noun in a drawn text, claims.tsv and LIMITS.md is a value of the record
  figure     the texts of figure.html equal the text rows of elements.tsv; figure.png is 3000 by 3750 pixels
  claims     every row of claims.tsv and elements.tsv rests on rows and files that exist
Then it plants faults, each of which its own test must refuse. Last line: check: PASS or check: FAIL.
Usage: python3 -I -B build/check.py"""
import copy
import hashlib
import importlib.util
import re
import struct
import sys
from decimal import Decimal as D
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

E = Path(__file__).resolve().parent.parent
TITLE = 'Tao Lin gave $286,074 to committees tied to both parties.'
FIXED = {'kicker': 'TAO LIN: THE POST AND THE GIFTS / GIFT DATES JULY 26, 2025 – OCT. 15, 2026', 'title': TITLE, 'employer': 'Employer on the filings: Anthropic',
         'post.reply': 'Reply about jobs lost to automation', 'big.dates': 'Gift dates: July 26, 2025 to Oct. 15, 2026', 'col.1.head': 'By member or candidate, largest first',
         'col.2.head': 'By member or candidate, 21 to 40', 'col.1.right': 'Gross dollars', 'col.2.right': 'Gross dollars',
         'foot.what': 'Personal contributions filed with Anthropic as employer. Includes campaigns, leadership PACs and joint fundraisers.'}
SIGN = '†'
TIE = ('That is a strong inference from public records. No single filing links the X account to a contribution, and no statement by Tao Lin confirms it.',
       'The description was read; the recording was not heard.', 'is also on 12 of the 64 committee lines read again, all 12 from Massachusetts and all listing Anthropic')
TIES = ('POST', 'GITHUB', 'FEC-1943157', 'FEC-1887724', 'FEC-1996950', 'FEC-2022695', 'FEC-2027053', 'FEC-1886696', 'FEC-1942656', 'FEC-1921124', 'FEC-2026143', 'FEC-2026545', 'PALISADE', 'PACING')
FROZEN, SHARES, BESIDE = 'record/frozen_nov26_givers_by_dollars.tsv', 'record/joint_shares.tsv', 'record/lines_beside_the_count.tsv'
LABEL = "from the recipients' reports, some filed after Nov. 26, 2026; separate from the Nov. 26 count"
POST = "If we don't slow down AI, almost all humans will be obsoleted from almost all jobs in the next 3 years. These are not the same!"
SENTENCE = POST.split(' These')[0]
CONDITION = "If we don't slow down AI"
COLUMNS = {'record/gifts_as_filed.tsv': 'entry recipient bioguide standing party chamber date study_usd filing_usd study_gift_id study_split kind committee committee_id own_committees_study_usd '
           'attributed_elsewhere_study_usd matched_to_neither_study_usd name_as_filed employer_as_filed occupation_as_filed state_as_filed filing_number line_of form_line line_number '
           'transaction_id via_committee_id read_from_sha256',
           'record/filing_lines_read.tsv': 'entry filing filing_sha256 line_number form_type committee_id transaction_id last_name first_name date filing_usd employer occupation equal',
           'record/platform_and_notice_lines.tsv': 'entries line_of filing filing_sha256 line_number form_type committee_id transaction_id last_name first_name date usd employer occupation',
           'record/two_employers.tsv': 'entry recipient date study_usd platform_filing platform_line_number platform_transaction_id platform_payment_usd platform_employer committee_filing '
           'committee_filing_sha256 committee_line_number committee_transaction_id committee_date committee_usd committee_employer committee_occupation',
           FROZEN: 'place giver_key giver study_usd study_usd_in_lin_gift_dates study_usd_to_serving_members members candidates',
           SHARES: 'member joint_committee_id committee_id committee kind memo_date usd basis filing_number filing_day line_number transaction_id source_url sha256',
           BESIDE: 'n about filing filing_sha256 line_number form_line committee_id transaction_id name date usd employer_or_note_as_printed how_it_bears',
           'record/identity.tsv': 'n record name_as_printed employer_as_printed occupation_as_printed date usd state street_address source_id place what_it_ties',
           'record/study_scope.tsv': 'field value read_from'}
STREET = re.compile(r'\b\d{1,6} (?:[NSEW]\.? )?[A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)? (?:St|Street|Ave|Avenue|Rd|Road|Blvd|Boulevard|Dr|Drive|Ln|Lane|Way|Ct|Court|Pl|Place)\b|\bP\.? ?O\.? Box\b|\b[A-Z]{2} \d{5}\b')
REFUSED = re.compile(r"(?i)\bbought\b|\bbuy(?:s|ing)?\b|paid off|\bpay(?:s|ing)? off|\bbrib|in exchange|in return for|Anthropic gave|Anthropic's money|Anthropic money"
                     r"|contribution limit|over the limit|legal limit|\bresearcher|three (?:of the )?gifts|\b65 (?:original )?(?:gifts|payments|contributions)"
                     r"|Anthropic's Tao Lin|Tao Lin of Anthropic|Tao Lin,? (?:works|is employed|an? (?:employee|engineer)) (?:at|by|of|with) Anthropic|Anthropic employee Tao|now (?:at|with) Anthropic"
                     r"|\bgot\b|\b(?:Budd|Rounds|Letlow) (?:received|took)\b|in no report|no report yet|(?:still lacks|without) a report|not yet in a report"
                     r"|(?:employed by|worked (?:at|for)|works (?:at|for)|employer of Tao Lin is|Lin's employer,?) Concord")
PERSON = re.compile(r'(?i)\b(?:members(?: of Congress)?|Republicans|Democrats)\b')
LINKED = re.compile(r"(?i)committees? (?:linked|tied) to|linked committee|serving members only|own committees|joint fundraiser|owned by members|side\b|covers|campaigns and leadership PACs of")
COUNT = re.compile(r'\b(\d+) (donors|givers|members|recipients|entries|Republicans|Democrats|gifts|committees|senators|representatives)\b')


def tsv(text):
    L = text.rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:]]


def load():
    T = {str(p.relative_to(E)): p.read_text(encoding='utf-8') for p in sorted(E.rglob('*')) if p.is_file() and p.suffix in ('.md', '.tsv', '.html')}
    return {'text': T, 'crop': (E / 'post_crop.png').read_bytes(), 'png': (E / 'figure.png').read_bytes()[:32],
            'files': {str(p.relative_to(E)) for p in E.rglob('*') if p.is_file()}}


def t(d, n):
    return tsv(d['text'][n])


def post(d):
    return {r['field']: r['value'] for r in t(d, 'record/post.tsv')}


def elements(d):
    return {r['element_id']: r for r in t(d, 'elements.tsv')}


def money(x):
    return f'${int(D(x).quantize(D(1))):,}'


_spec = importlib.util.spec_from_file_location('make_record', E / 'build' / 'make_record.py')
MR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MR)


def recount(d):
    F, n = [], 0
    for name, want in MR.tables({k: t(d, k) for k in MR.READS}).items():
        a, b = want.rstrip('\n').split('\n'), d['text'][name].rstrip('\n').split('\n')
        n += len(a)
        F += [f'{name}: {x.split(chr(9))[0]}' for x, y in zip(a, b) if x != y]
        if len(a) != len(b):
            F.append(f'{name}: {len(b)} lines, made again {len(a)}')
    return n, F


def bars(d):
    el, G = elements(d), t(d, 'record/gifts_as_filed.tsv')
    B = [(k, r['text']) for k, r in el.items() if k.endswith('.bar')]
    W = MR.recipients(G)
    F = [] if [k for k, _ in B] == [f'r.{i}.bar' for i in range(1, len(W) + 1)] else ['not one bar for each recipient, in order']
    F += [f'{k}: {v}' for (k, v), r in zip(B, W) if D(v) != r['study_usd']]
    s = sum(D(v) for _, v in B)
    if money(s) != el['big.num']['text'] or s != sum(D(g['study_usd']) for g in G):
        F.append(f'the bars add to {s}, the card prints {el["big.num"]["text"]}')
    return len(B) + 1, F


def people(d):
    el, G = elements(d), t(d, 'record/gifts_as_filed.tsv')
    want = {}
    for g in G:
        w = want.setdefault(g['recipient'], [g['party'], MR.CHAMBER[g['chamber']], D(0)])
        w[2] += D(g['study_usd'])
    got = {el[k]['text']: (el[k[:-4] + 'pc']['text'], el[k[:-4] + 'usd']['text']) for k in el if re.fullmatch(r'r\.\d+\.name', k)}
    F = [f'missing: {x}' for x in want if x not in got] + [f'not in the entries: {x}' for x in got if x not in want]
    F += [f'{x}: drawn {got[x]}' for x, w in want.items() if x in got and got[x] != (f'{w[0]}, {w[1]}', money(w[2]))]
    n = {p: len({g['recipient'] for g in G if g['party'] == p}) for p in 'RD'}
    s = {p: money(sum(D(g['study_usd']) for g in G if g['party'] == p)) for p in 'RD'}
    for p, w in (('R', 'Republicans'), ('D', 'Democrats')):
        if el.get(f'parties.{p}', {}).get('text') != f'Committees linked to {n[p]} {w}, {s[p]}.':
            F.append(f'parties.{p}: the line on the party')
    return len(want) + 1, F


def candidate(d):
    el, G = elements(d), t(d, 'record/gifts_as_filed.tsv')
    C = {g['recipient'] for g in G if g['standing'] == 'candidate'}
    M = {g['recipient'] for g in G if g['standing'] == 'member'}
    F = [f'{g["entry"]}: a member without an id, or a candidate with one' for g in G if (g['standing'] == 'member') != bool(re.fullmatch(r'[A-Z]\d{6}', g['bioguide']))]
    drawn = {el[k[:-4] + 'name']['text'] for k in el if k.endswith('.role') and el[k]['text'] == 'candidate'}
    if drawn != C or C & M:
        F.append(f'marked as candidate: {sorted(drawn)}; in the entries: {sorted(C)}')
    if len(C) != 1 or el['big.label']['text'] != f'to committees linked to {len(M)} members of Congress and one candidate':
        F.append('the label under the number')
    return len(G) + 2, F


def filings(d):
    G = {g['entry']: g for g in t(d, 'record/gifts_as_filed.tsv')}
    F, L = [], t(d, 'record/filing_lines_read.tsv')
    q = lambda s: s.replace('"', '').upper()  # noqa: E731
    for r in L:
        g = G[r['entry']]
        if (r['date'], D(r['filing_usd']), r['filing'][4:], r['transaction_id'], q(f'{r["last_name"]}, {r["first_name"]}'), q(r['employer']), q(r['occupation']), r['equal']) != \
                (g['date'], D(g['filing_usd']), g['filing_number'], g['transaction_id'], q(g['name_as_filed']), q(g['employer_as_filed']), q(g['occupation_as_filed']), 'yes'):
            F.append(f'entry {r["entry"]}')
        if 'ANTHROPIC' not in r['employer'].upper() or not re.fullmatch('[0-9a-f]{64}', r['filing_sha256']):
            F.append(f'entry {r["entry"]}: employer or sha256')
    PL = t(d, 'record/platform_and_notice_lines.tsv')
    for r in PL:
        g = [G[x] for x in r['entries'].split(',')]
        if D(r['usd']) != sum(D(x['filing_usd']) for x in g) or {(r['filing'][4:], r['transaction_id'], r['line_number'], r['date'], q(r['employer']))} != \
                {(x['filing_number'], x['transaction_id'], x['line_number'], x['date'], q(x['employer_as_filed'])) for x in g}:
            F.append(f'entries {r["entries"]}: not the line of the platform or the notice')
    done = [r['entry'] for r in L] + [x for r in PL for x in r['entries'].split(',')]
    if sorted(done, key=int) != list(G):
        F.append('not one line for each entry')
    return len(L) + len(PL) + 1, F


def amounts(d):
    G, TE = t(d, 'record/gifts_as_filed.tsv'), {r['entry']: r for r in t(d, 'record/two_employers.tsv')}
    F = [f'entry {g["entry"]}: study {g["study_usd"]}, filing {g["filing_usd"]}' for g in G if D(g['study_usd']) != D(g['filing_usd']) and D(TE.get(g['entry'], {}).get('platform_payment_usd', 0)) != D(g['filing_usd'])]
    off = [g for g in G if D(g['study_usd']) != D(g['filing_usd'])]
    if [(g['study_usd'], g['filing_usd']) for g in off] != [('7287.00', '7287.11')]:
        F.append('the entries whose two amounts differ')
    s, f = (sum(D(g[c]) for g in G) for c in ('study_usd', 'filing_usd'))
    L = ' '.join(d['text']['LIMITS.md'].split())
    if money(s) != money(f) or f"The number on the card is the study's: ${s:,.2f}" not in L or f'the precision of the filings come to ${f:,.2f} (`filing_usd`)' not in L:
        F.append('LIMITS.md does not set the two sums apart, or the two do not round to one number')
    for name in (*COLUMNS, 'record/recipients.tsv', 'record/by_kind.tsv'):
        h = d['text'][name].split('\n', 1)[0].split('\t')
        if 'usd' in h and name not in (SHARES, BESIDE, 'record/platform_and_notice_lines.tsv', 'record/identity.tsv'):
            F.append(f'{name}: a column of dollars without its kind')
    return len(G) + 3 + len(COLUMNS), F


def quote(d):
    P, el, Q = post(d), elements(d), t(d, 'quotes.tsv')
    alt = Page(d['text']['figure.html']).alt
    held = {'record/post.tsv': P['post_text'], 'elements.tsv post.crop': el['post.crop']['text'], 'quotes.tsv': Q[0]['quotation'], 'figure.html, the picture\'s text': alt}
    F = [k for k, v in held.items() if v != POST]
    held2 = {'record/post.tsv sentence': P['highlighted_sentence'], 'elements.tsv post.highlight': el['post.highlight']['text']}
    F += [k for k, v in held2.items() if v != SENTENCE or not v.startswith(CONDITION)]
    n = len(held) + len(held2)
    for name, text in d['text'].items():    # wherever the words on jobs stand, the condition comes first
        if name.startswith('build/'):
            continue
        text = unescape(re.sub(r'base64,[A-Za-z0-9+/=]+', '', text))
        for m in re.finditer(r'obsoleted from almost all jobs', text):
            n += 1
            if CONDITION + ', almost all humans will be ' != text[max(0, m.start() - len(CONDITION) - 28):m.start()]:
                F.append(f'{name}: the words on jobs without the condition')
    first = P['highlight_boxes'].split(';')[0].split(',')
    word = P['first_and_last_word_boxes'].split(';')[0].split(',')
    if not int(first[0]) <= int(word[0]) or len(P['highlight_boxes'].split(';')) != 2:
        F.append('the highlight starts after the condition')
    return n + 1, F


def crop(d):
    P = post(d)
    b = d['crop']
    x0, y0, x1, y1 = (int(v) for v in P['crop_box'].split(','))
    F = []
    if hashlib.sha256(b).hexdigest() != P['crop_sha256']:
        F.append('post_crop.png is not the file record/post.tsv names')
    if struct.unpack('>II', b[16:24]) != (x1 - x0, y1 - y0):
        F.append('post_crop.png is not of the size of its box')
    if not int(P['post_above_ends_at_row']) < y0 <= int(P['name_row_starts_at_row']):
        F.append('the box reaches into the post above')
    return 3, F


def pages(d):
    el = elements(d)
    out = [(k, r['text']) for k, r in el.items() if r['kind'] != 'mark' or k == 'post.highlight']
    out += [(f'claims.tsv {r["n"]}', r['sentence']) for r in t(d, 'claims.tsv')] + [(f'quotes.tsv {r["n"]}', r['quotation']) for r in t(d, 'quotes.tsv')]
    return out + [(f'LIMITS.md line {i}', x) for i, x in enumerate(d['text']['LIMITS.md'].split('\n'), 1)]


def wording(d):
    el = elements(d)
    F = [f'{k}: {el.get(k, {}).get("text")}' for k, v in FIXED.items() if el.get(k, {}).get('text') != v]
    if t(d, 'claims.tsv')[0]['sentence'] != TITLE:
        F.append('the first claim is not the headline')
    if t(d, 'quotes.tsv')[1]['place'] != 'excerpt from its opening sentence':
        F.append('quotes.tsv 2: its place')
    src = el.get('foot.src', {}).get('text', '')
    if not src.startswith('Filings on file Nov. 26, 2026, for the gifts. Sources: '):
        F.append('foot.src: the day of the filings')
    return len(FIXED) + 3, F


def payments(d):
    el, G, TE = elements(d), {g['entry']: g for g in t(d, 'record/gifts_as_filed.tsv')}, t(d, 'record/two_employers.tsv')
    F = []
    if [r['entry'] for r in TE] != [k for k, g in G.items() if g['line_of'] == 'the payment platform']:
        F.append('record/two_employers.tsv: not the entries read from a payment platform')
    pay = {}
    for r in TE:
        g = G[r['entry']]
        if (r['recipient'], r['date'], r['study_usd'], r['platform_employer'].upper(), r['platform_filing'], r['platform_transaction_id'], r['platform_line_number']) != \
                (g['recipient'], g['date'], g['study_usd'], g['employer_as_filed'].replace('"', '').upper(), f'FEC-{g["filing_number"]}', g['transaction_id'], g['line_number']):
            F.append(f'entry {r["entry"]}: not its entry')
        if 'ANTHROPIC' not in r['platform_employer'].upper() or 'ANTHROPIC' in r['committee_employer'].upper() or r['committee_date'] != r['date']:
            F.append(f'entry {r["entry"]}: the two reports')
        pay.setdefault((r['platform_transaction_id'], r['platform_payment_usd']), D(0))
        pay[r['platform_transaction_id'], r['platform_payment_usd']] += D(r['committee_usd'])
    if len(pay) != 2 or len(TE) != 3 or any(D(k[1]) != v for k, v in pay.items()):
        F.append('not two platform payments, each equal to the lines of the receiving committee')
    if el.get('foot.two', {}).get('text') != f"{SIGN} For the {money(sum(D(r['study_usd']) for r in TE))} marked, the payment platforms listed Anthropic. The receiving committees listed other employers.":
        F.append('foot.two: not the line the tables give')
    names = {el[k[:-4] + 'name']['text'] for k in el if k.endswith('.sign') and el[k]['text'] == SIGN}
    if names != {r['recipient'] for r in TE}:
        F.append(f'the sign stands at {sorted(names)}')
    return len(TE) + 4, F


def ranking(d):
    el, G, V = elements(d), t(d, 'record/gifts_as_filed.tsv'), t(d, FROZEN)
    F, tot = [], sum(D(g['study_usd']) for g in G)
    mem = sum(D(g['study_usd']) for g in G if g['standing'] == 'member')
    own = [r for r in V if r['giver_key'] == MR.KEY]
    if len(own) != 1 or [D(own[0][c]) for c in ('study_usd', 'study_usd_in_lin_gift_dates', 'study_usd_to_serving_members')] != [tot, tot, mem]:
        F.append("the row of Tao Lin is not the sum of the entries")
    if len({r['giver_key'] for r in V}) != len(V):
        F.append('a donor stands twice')
    for r in V:
        if int(r['place']) != sum(D(x['study_usd']) > D(r['study_usd']) for x in V) + 1:
            F.append(f'place {r["place"]}: {r["giver"]}')
    at = lambda c, v: (MR.ordinal(sum(D(x[c]) > v for x in V if x['giver_key'] != MR.KEY) + 1), sum(D(x[c]) > 0 for x in V))  # noqa: E731
    place = at('study_usd', tot)
    if el.get('big.rank', {}).get('text') != f'{place[0]} by dollars among {place[1]} donors listing Anthropic in the full study':
        F.append('big.rank: not the place and the scope the table gives')
    two = sum(D(x['study_usd']) for x in t(d, 'record/two_employers.tsv'))
    a, b, c = at('study_usd_in_lin_gift_dates', tot), at('study_usd_to_serving_members', mem), at('study_usd', tot - two)
    L = ' '.join(d['text']['LIMITS.md'].split())
    for x in (f'for every donor: {a[0]} of {a[1]};', f'all dates: {b[0]} of {b[1]}, at ${mem:,.2f};', f'every other donor unchanged: {c[0]}, at ${tot - two:,.2f}.',
              'belongs to the snapshot of Nov. 26, 2026', 'are frozen, not corrected', 'from $461,000.00 to $454,000.00'):
        if x not in L:
            F.append(f'LIMITS.md on the rank does not say: {x}')
    return len(V) + 9, F


def shares(d):
    S, G = t(d, SHARES), t(d, 'record/gifts_as_filed.tsv')
    F, got, want = [], {}, {}
    for r in S:
        got[r['member']] = got.get(r['member'], D(0)) + D(r['usd'])
        if not re.fullmatch('[0-9a-f]{64}', r['sha256']) or not r['line_number'].isdigit():
            F.append(f'{r["member"]}: its filing')
    for g in G:
        if g['kind'] == MR.KINDS[2] or g['line_of'].startswith("the member's own committee"):
            want[g['recipient']] = want.get(g['recipient'], D(0)) + D(g['filing_usd'])
    F += [f'{m}: shares {v}, gifts through the joint committee {want.get(m)}' for m, v in got.items() if want.get(m) != v]
    if hashlib.sha256(d['text'][SHARES].encode()).hexdigest() != [r['sha256_of_the_copy_read'] for r in t(d, 'sources.tsv') if r['source_id'] == 'SHARES'][0]:
        F.append('not the file sources.tsv names')
    lack = {m: v for m, v in want.items() if m not in got}
    if set(lack) != {'Katie Boyd Britt', 'James E. Risch', 'Tim Scott'} or f'${sum(lack.values()):,.2f} of the gifts through joint committees is unmatched' not in ' '.join(d['text']['LIMITS.md'].split()):
        F.append('the gifts with no line in the table')
    if len({(r['filing_number'], r['transaction_id']) for r in S}) != len(S):
        F.append('a share stands twice')
    for n in ('LIMITS.md', 'REPRODUCE.md', 'sources.tsv'):
        if LABEL not in ' '.join(d['text'][n].split()):
            F.append(f'{n}: the table of later shares without its label')
    return len(S) + len(got) + 6, F


def beside(d):
    B, G = {r['about']: r for r in t(d, BESIDE)}, t(d, 'record/gifts_as_filed.tsv')
    key = {(g['filing_number'], g['transaction_id']) for g in G}
    once = {"Horsford's later report", 'the in-kind gift to the Ossoff campaign'}
    F = [f'{k}: {"not " if k in once else ""}one of the entries' for k, r in B.items() if (r['transaction_id'] in {x for _, x in key}) != (k in once)]
    L = ' '.join(d['text']['LIMITS.md'].split())
    for k, r in B.items():
        if r['filing'] not in L or r['line_number'] not in L:
            F.append(f'{k}: LIMITS.md does not name its filing and line')
    r, p = B['the Lieu refund'], B['the gift that was refunded']
    if (r['usd'], p['usd'], p['employer_or_note_as_printed']) != ('7000.00', '7000.00', 'Refunded in the subsequent period.') or p['date'] in {g['date'] for g in G if g['recipient'] == 'Ted Lieu'}:
        F.append('the Lieu refund and its payment')
    if 'New Hampshire Democratic Party' not in L or 'is outside the count' not in L:
        F.append('LIMITS.md does not set the party gift outside the count')
    return 2 * len(B) + 2, F


def tie(d):
    I, S = t(d, 'record/identity.tsv'), {r['source_id'] for r in t(d, 'sources.tsv')}
    F = [] if [r['source_id'] for r in I] == list(TIES) else ['record/identity.tsv: its records']
    F += [f'{r["source_id"]}: not in sources.tsv' for r in I if r['source_id'] not in S]
    LR = t(d, 'record/filing_lines_read.tsv')
    L = {(r['filing'], f'line {r["line_number"]}'): (f'{r["last_name"]}, {r["first_name"]}', r['employer'], r['occupation'], r['date'], r['filing_usd']) for r in LR}
    L.update({(r['committee_filing'], f'line {r["committee_line_number"]}'): ('LIN, TAO', r['committee_employer'], r['committee_occupation'], r['date'], r['committee_usd']) for r in t(d, 'record/two_employers.tsv')})
    n = 0
    for r in I:
        k = L.get((r['source_id'], r['place']))
        n += bool(k)
        if k and (r['name_as_printed'], r['employer_as_printed'], r['occupation_as_printed'], r['date'], r['usd']) != k:
            F.append(f'{r["source_id"]}: not the line read')
    P = post(d)
    if I and (I[0]['name_as_printed'] != f'{P["display_name"]} ({P["account"]})' or not all('LIN' in r['name_as_printed'].upper() and 'TAO' in r['name_as_printed'].upper() for r in I)):
        F.append('a name')
    by = {r['source_id']: r for r in I}
    six = [r for r in I if r['street_address'].startswith('the same in the six filings')]
    if [r['source_id'] for r in six] != list(TIES[2:8]) or {r['state'] for r in six} != {'California'} or 'METR' not in {r['employer_as_printed'] for r in six}:
        F.append('the six lines with one street address')
    for a, b, st in (('FEC-1942656', 'FEC-1921124', ('California', 'Massachusetts')), ('FEC-2026143', 'FEC-2026545', ('Florida', 'California'))):
        a, b = by.get(a), by.get(b)
        if not a or not b or (a['date'], D(a['usd'])) != (b['date'], D(b['usd'])) or (a['state'], b['state']) != st:
            F.append('a payment that ties two states')
    half = [r for r in LR if r['filing'] == 'FEC-1921124' and f'lines {r["line_number"]} and' in by.get('FEC-1921124', {}).get('place', '') or r['filing'] == 'FEC-1921124' and by.get('FEC-1921124', {}).get('place', '').endswith(f'and {r["line_number"]}')]
    if sum(D(r['filing_usd']) for r in half) != D(by.get('FEC-1921124', {}).get('usd', '0')):
        F.append('FEC-1921124: not the sum of its two lines')
    x = ' '.join(d['text']['LIMITS.md'].split())
    F += [f'LIMITS.md does not say: {s}' for s in TIE if s not in x]
    return len(I) + n + 8, F


def address(d):
    F, n = [], 0
    for name, cols in COLUMNS.items():
        n += 1
        if d['text'][name].split('\n', 1)[0].split('\t') != cols.split():
            F.append(f'{name}: its columns')
    for name, x in d['text'].items():
        n += name not in ('CHECKS.md', 'MANIFEST.tsv')     # read too, but not counted: CHECKS.md prints this count
        m = STREET.search(re.sub(r'base64,[A-Za-z0-9+/=]+', '', x))
        if m:
            F.append(f'{name}: "{m.group(0)}"')
    return n, F


def words(d):
    return len(pages(d)), [f'{k}: "{m.group(0)}"' for k, x in pages(d) for m in [REFUSED.search(x)] if m]


def basis(d):
    """No sentence gives a sum or a gift to a member, a candidate or a party: the committees receive it."""
    P, F = pages(d), []
    names = '|'.join(re.escape(r['recipient']) for r in t(d, 'record/recipients.tsv'))
    for k, x in P:
        for s in re.split(r'(?<=[.;:]) (?=[A-Z])|\| ', x):
            if re.search(r'\$\d', s) or re.search(r'(?i)\b(?:gave|went|gifts?|given)\b', s):
                if PERSON.search(s) and not LINKED.search(s) and not re.search(r'(?i)\b(?:candidates?|members?) (?:count|covered)', s):
                    F.append(f'{k}: a sum or gift beside members or a party, without the committees: "{s[:90]}"')
                m = re.search(rf"(?:\$[\d,.]+|gave|went|gifts?)[^.;:]{{0,24}} to (?:{names})(?!'s|[\w. ]*'s| Victory Fund)", s)
                if m:
                    F.append(f'{k}: "{m.group(0)}"')
    return len(P), F


def numbers(d):
    REC = t(d, 'record.tsv')
    sums = [r['value'] for r in REC if re.fullmatch(r'\d+\.\d\d', r['value'])]
    for n in (*COLUMNS, 'record/recipients.tsv', 'record/by_kind.tsv'):
        sums += [v for r in t(d, n) if n != FROZEN for k, v in r.items() if k.endswith('usd') and re.fullmatch(r'\d+\.\d\d', v)]
    ok = {money(x) for x in sums} | {f'${D(x):,.2f}' for x in sums}
    counts = {r['value'] for r in REC if r['value'].isdigit()}
    F, n = [], 0
    for k, x in pages(d):
        for m in re.finditer(r'\$\d{1,3}(?:,\d{3})*(?:\.\d\d)?', x):
            n += 1
            if m.group(0) not in ok:
                F.append(f'{k}: {m.group(0)}')
        for m in COUNT.finditer(x):
            n += 1
            if m.group(1) not in counts:
                F.append(f'{k}: {m.group(0)}')
    return n, F


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.stack, self.out, self.alt = [], {}, None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'img':
            self.alt = a.get('alt')
        if tag in ('img', 'meta'):
            return
        self.stack.append(a.get('data-el'))
        if a.get('data-el'):
            self.out[a['data-el']] = ''

    def handle_endtag(self, tag):
        self.stack.pop()

    def handle_data(self, x):
        for k in self.stack:
            if k:
                self.out[k] += x


def figure(d):
    got = Page(d['text']['figure.html']).out
    want = {k: r['text'] for k, r in elements(d).items() if r['kind'] == 'text'}
    F = [f'{k}: not its row of elements.tsv' for k in sorted(set(got) | set(want)) if got.get(k) != want.get(k)]
    if struct.unpack('>II', d['png'][16:24]) != (3000, 3750):
        F.append('figure.png: its size')
    return len(want) + 1, F


def claims(d):
    ids = {r['id'] for r in t(d, 'record.tsv')}
    F, n = [], 0
    for name, key in (('claims.tsv', 'n'), ('elements.tsv', 'element_id')):
        for r in t(d, name):
            for x in r['rests_on'].split(';'):
                n += 1
                x = x.strip()
                f = x.split(' ')[0]
                ok = x in ids or (f in d['files'] and (f.startswith('record/') or f == 'post_crop.png')) or (x.startswith('scale 0 to ') and x[11:] in ids)
                if not ok:
                    F.append(f'{name} {r[key]}: {x}')
    return n, F


TESTS = [recount, bars, people, candidate, filings, amounts, quote, crop, payments, ranking, shares, beside, wording, tie, address, words, basis, numbers, figure, claims]


def sub(name, a, b, count=1):
    def f(d):
        assert a in d['text'][name], (name, a)
        d['text'][name] = d['text'][name].replace(a, b, count)
    return f


def cut_row(name, start):
    def f(d):
        L = d['text'][name].split('\n')
        K = [x for x in L if not x.startswith(start)]
        assert len(K) < len(L)
        d['text'][name] = '\n'.join(K)
    return f


def other_crop(d):
    d['crop'] = d['crop'][:-20] + bytes(20)


def drawn(text):
    """A sentence planted in the foot of the card."""
    return sub('elements.tsv', 'foot.what\ttext\t', 'foot.what\ttext\t' + text + ' ')


def said(text):
    """A sentence planted in LIMITS.md."""
    return sub('LIMITS.md', '# Limits', '# Limits\n\n' + text)


PLANTS = [
    ('quote', 'a word of the quotation changed', sub('elements.tsv', 'almost all humans will', 'all humans will')),
    ('quote', 'a word changed in the saved words', sub('record/post.tsv', 'next 3 years', 'next 5 years')),
    ('quote', 'the condition cut from the highlighted sentence', sub('record/post.tsv', "highlighted_sentence\tIf we don't slow down AI, almost", 'highlighted_sentence\tAlmost')),
    ('quote', 'the highlight starting after the condition', sub('record/post.tsv', 'highlight_boxes\t44,', 'highlight_boxes\t700,')),
    ('quote', 'a claim that quotes the words on jobs without the condition', sub('claims.tsv', "If we don't slow down AI, almost", 'Almost')),
    ('people', 'a member missing from the card', cut_row('elements.tsv', 'r.17.')),
    ('people', 'an amount changed on the card', sub('elements.tsv', '$14,000', '$41,000')),
    ('people', 'a party letter changed', sub('elements.tsv', 'r.5.pc\ttext\tR, House', 'r.5.pc\ttext\tD, House')),
    ('people', 'a name changed', sub('elements.tsv', 'Jerry Moran', 'Nathaniel Moran')),
    ('people', 'the line on the Republicans without the committees', sub('elements.tsv', 'Committees linked to 18 Republicans, $149,574.', '18 Republicans, $149,574.')),
    ('people', 'the sum of the Democrats changed', sub('elements.tsv', 'Democrats, $136,500.', 'Democrats, $136,600.')),
    ('bars', 'a bar changed, so that the 40 bars do not add to the total', sub('elements.tsv', 'r.9.bar\tmark\t8500.00', 'r.9.bar\tmark\t9500.00')),
    ('bars', 'the total changed', sub('elements.tsv', 'big.num\ttext\t$286,074', 'big.num\ttext\t$296,074')),
    ('recount', 'an entry changed', sub('record/gifts_as_filed.tsv', '2025-10-25\t5000.00', '2025-10-25\t5500.00')),
    ('recount', 'a value of record.tsv changed', sub('record.tsv', 'W.neither\t43287.00', 'W.neither\t42287.00')),
    ('candidate', 'the candidate counted as a member', sub('elements.tsv', 'linked to 39 members of Congress and one candidate', 'linked to 40 members of Congress')),
    ('candidate', 'the label under the number without the committees', sub('elements.tsv', 'to committees linked to 39 members', 'to 39 members')),
    ('candidate', 'the candidate not marked', cut_row('elements.tsv', 'r.28.role')),
    ('filings', 'a line of a filing that differs from its entry', sub('record/filing_lines_read.tsv', '2025-07-26\t2500.00', '2025-07-26\t2600.00')),
    ('filings', 'the line of a payment platform changed', sub('record/platform_and_notice_lines.tsv', '13619767', '13619771')),
    ('filings', 'the 48-hour notice missing', cut_row('record/platform_and_notice_lines.tsv', '68\t')),
    ('amounts', 'the 11 cents dropped from the filing amount', sub('record/gifts_as_filed.tsv', '7287.00\t7287.11', '7287.00\t7287.00')),
    ('amounts', 'the filing amount put in the place of the study amount', sub('record/gifts_as_filed.tsv', '7287.00\t7287.11', '7287.11\t7287.11')),
    ('amounts', 'the two sums exchanged in LIMITS.md', sub('LIMITS.md', "the study's: $286,074.12", "the study's: $286,074.23")),
    ('amounts', 'a column of dollars without its kind', sub('record/recipients.tsv', '\tstudy_usd\t', '\tusd\t')),
    ('crop', 'another picture in the place of the crop', other_crop),
    ('crop', 'a box that reaches into the post above', sub('record/post.tsv', 'crop_box\t30,486,', 'crop_box\t30,300,')),
    ('payments', 'the line on the two payments missing', cut_row('elements.tsv', 'foot.two')),
    ('payments', 'its amount changed', sub('elements.tsv', 'the $14,287 marked', 'the $14,278 marked')),
    ('payments', 'the sign missing at Ted Lieu', cut_row('elements.tsv', 'r.19.sign')),
    ('payments', 'the sign missing at Robert J. Wittman', cut_row('elements.tsv', 'r.11.sign')),
    ('payments', 'the sign at one more row', sub('elements.tsv', 'r.12.pc\t', 'r.12.sign\ttext\t†\tE.entries\nr.12.pc\t')),
    ('payments', 'the two halves of one payment given two payments', sub('record/two_employers.tsv', 'SA11AI_742474998', 'SA11AI_742474999')),
    ('ranking', 'the rank changed', sub('elements.tsv', 'big.rank\ttext\t6th by', 'big.rank\ttext\t5th by')),
    ('ranking', 'the number of donors changed', sub('elements.tsv', 'among 124 donors', 'among 142 donors')),
    ('ranking', 'the rank without its scope', sub('elements.tsv', 'listing Anthropic in the full study', 'listing Anthropic')),
    ('ranking', 'the donor below raised above', sub(FROZEN, '\t284300.00\t', '\t288300.00\t')),
    ('ranking', 'a donor missing from the table', cut_row(FROZEN, '5\t')),
    ('ranking', 'the reading by gift dates changed in LIMITS.md', sub('LIMITS.md', '6th of 105', '5th of 105')),
    ('ranking', 'the reading of serving members changed in LIMITS.md', sub('LIMITS.md', '7th of 98', '6th of 98')),
    ('ranking', 'the frozen sum called corrected', sub('LIMITS.md', 'are frozen, not corrected', 'are corrected')),
    ('ranking', 'the Markov correction changed', sub('LIMITS.md', '$454,000.00', '$461,000.00')),
    ('shares', 'a later share changed', sub(SHARES, '\t2787.11\t', '\t2787.00\t')),
    ('shares', 'one letter of the table changed, no amount', sub(SHARES, 'Start Rising PAC', 'Start rising PAC')),
    ('shares', 'a later share missing', cut_row(SHARES, 'Julia Letlow\tC00816058\tC00187450')),
    ('shares', 'the table of later shares without its label', sub('LIMITS.md', LABEL, 'part of the count')),
    ('beside', 'the party gift counted', sub('LIMITS.md', '(FEC-2059199, line 49) is outside the count', '(FEC-2059199, line 49) is in the count')),
    ('beside', "Horsford's later report under another transaction id", sub(BESIDE, '\t11517846\t', '\t11517847\t')),
    ('beside', 'the refund tied to the counted September payment', sub(BESIDE, '2025-10-23', '2025-09-24')),
    ('wording', 'the dates in the kicker without the word gift', sub('elements.tsv', 'GIFT DATES JULY', 'JULY')),
    ('wording', 'the dates in the box without the word gift', sub('elements.tsv', 'Gift dates: July', 'July')),
    ('wording', 'the headline of the round before', sub('elements.tsv', TITLE, 'Tao Lin gave $286,074 across both parties.')),
    ('wording', 'the employer not as a filing fact', sub('elements.tsv', 'Employer on the filings: Anthropic', 'Employer: Anthropic')),
    ('wording', 'the old label on the reply', sub('elements.tsv', 'Reply about jobs lost to automation', "Reply to a software engineer's post")),
    ('wording', 'the old heading of the rows', sub('elements.tsv', 'By member or candidate, largest first', 'All 40 recipients, largest first')),
    ('wording', 'the red row without its gross basis', sub('elements.tsv', 'col.1.right\ttext\tGross dollars', 'col.1.right\ttext\tDollars')),
    ('wording', 'the campaigns left out of the foot', sub('elements.tsv', 'Includes campaigns, leadership', 'Includes leadership')),
    ('wording', 'the day of the filings left out', sub('elements.tsv', 'Filings on file Nov. 26, 2026, for the gifts. ', '')),
    ('wording', 'the old place of the second quotation', sub('quotes.tsv', 'excerpt from its opening sentence', 'its opening words')),
    ('tie', 'the sentence that Tao Lin has not confirmed it missing', sub('LIMITS.md', 'statement by Tao Lin confirms it', 'statement by Tao Lin denies it')),
    ('tie', 'the sentence that the recording was not heard missing', sub('LIMITS.md', 'the recording was not heard', 'the recording was heard')),
    ('tie', 'an employer changed in a record of identity', sub('record/identity.tsv', 'REDWOOD RESEARCH', 'REDWOOD')),
    ('tie', 'the two halves at Rounds for Senate changed', sub('record/identity.tsv', '7000.00\tMassachusetts', '3500.00\tMassachusetts')),
    ('tie', 'a state changed', sub('record/identity.tsv', 'Florida\t', 'California\t')),
    *[('tie', f'the record {i} of identity missing ({s})', cut_row('record/identity.tsv', f'{i}\t')) for i, s in enumerate(TIES, 1)],
    ('address', 'a street address in a page', said('100 Example Street')),
    ('address', 'one more column in the table of entries', sub('record/gifts_as_filed.tsv', 'occupation_as_filed\t', 'occupation_as_filed\tcity_as_filed\t')),
    ('words', 'a refused word on the card', drawn('Both parties were bought.')),
    ('words', 'the company named as the giver', drawn('Anthropic gave.')),
    ('words', 'incorrect payment count on the card', drawn('Three gifts have two employers.')),
    ('words', 'incorrect payment count in LIMITS.md', said('Three of the gifts have two employers.')),
    ('words', 'the 65 ids called gifts', said('These are 65 gifts as given.')),
    ('words', 'the 65 ids called payments', said('These are 65 payments.')),
    ('words', 'the company as owner of the donor, in the headline', sub('elements.tsv', 'title\ttext\tTao Lin', "title\ttext\tAnthropic's Tao Lin")),
    ('words', 'a claim of employment today', said('Tao Lin works at Anthropic.')),
    ('words', 'a member named as the one who got the money', sub('claims.tsv', "The largest total is $25,500, to Ted Budd's joint fundraiser", 'Budd got $25,500')),
    ('words', 'the largest row as money received in person', said('Budd received $25,500.00.')),
    ('words', 'the frozen column read as a missing report', said('The $43,287.00 is in no report yet.')),
    ('words', 'Concord USA as the employer', said('Tao Lin worked at Concord USA.')),
    ('words', 'the limits on contributions', said('This is over the limit.')),
    ('words', 'a job title no filing prints', said('A researcher.')),
    ('basis', 'a sum said to have gone to the members', sub('claims.tsv', 'went to committees linked to 39 members', 'went to 39 members')),
    ('basis', 'a sum said to have gone to a party', said('The $136,500.00 went to 22 Democrats.')),
    ('basis', 'a sum said to have gone to one member', said('The sum of $25,500.00 went to Ted Budd.')),
    ('numbers', 'an amount in LIMITS.md that no table holds', sub('LIMITS.md', '$43,287.00', '$43,278.00')),
    ('numbers', 'a count in a claim that no table holds', sub('claims.tsv', '18 Republicans', '19 Republicans')),
    ('figure', 'a text of the page changed', sub('figure.html', 'of Congress and one candidate</div>', 'of Congress and a candidate</div>')),
    ('claims', 'a claim that rests on a row that does not exist', sub('claims.tsv', 'P.R.usd', 'P.X.usd')),
]


def main():
    d = load()
    bad, base = 0, {}
    for f in TESTS:
        n, F = f(d)
        bad += len(F)
        base[f.__name__] = F
        print(f'{f.__name__}: {n} items, {len(F)} faults')
        for x in F[:20]:
            print('   FAULT', x)
    by, caught = {}, 0
    names = {f.__name__: f for f in TESTS}
    for own, what, plant in PLANTS:
        c = {'text': dict(d['text']), 'crop': d['crop'], 'png': d['png'], 'files': copy.copy(d['files'])}
        plant(c)
        ok = bool(set(names[own](c)[1]) - set(base[own]))     # a fault the folder itself does not have
        caught += ok
        by.setdefault(own, []).append(ok)
        if not ok:
            print('   NOT REFUSED', own, what)
    print('planted faults by test: ' + '; '.join(f'{k} {sum(v)} of {len(v)}' for k, v in by.items()))
    print(f'planted faults: {caught} of {len(PLANTS)} refused, each by its own test')
    ok = not bad and caught == len(PLANTS)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
