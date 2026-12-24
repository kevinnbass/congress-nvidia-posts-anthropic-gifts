#!/usr/bin/env python3
"""Makes every table of tables/ from record/ and build/ad_lines.tsv.   python3 -I -B build/make_tables.py [OUTPUT_FOLDER]
No figure is typed here: every number is read, counted or summed from record/."""
import csv, datetime as dt, os, re, sys
from collections import Counter, defaultdict
from decimal import Decimal as D
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tables')
REC = os.path.join(ROOT, 'record') if len(sys.argv) < 3 else sys.argv[2]
ID = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')


def rows(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def rec(p):
    return rows(os.path.join(REC, p))


def write(name, rs, cols=None):
    cols = cols or list(rs[0])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rs:
            v = ['' if r.get(c) is None else str(r.get(c)) for c in cols]
            assert not any(re.search(r'[\t\r\n]', x) for x in v), (name, v)
            f.write('\t'.join(v) + '\n')


d = lambda v: D(str(v)) if str(v or '').strip() else D(0)
m2 = lambda v: f'{d(v):.2f}'
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'[-\s]+', ' ', s.lower())).split()

# ---------------------------------------------------------------- the words
VOTE = re.compile(r"\b(?:re-?\s?)?elect(?:s|ed|ing|ion|ions|oral)?\b|\bvot(?:e|es|er|ers|ed|ing)\b|\bballots?\b|\bcandidates?\b|\bnovember\b", re.I)
LOOSE = re.compile(r"\bfor congress\b|\bfor senate\b|\bfor governor\b|\bsend\b|\bjoin\b|\bsupport\w*|\bprimary\b|\bcampaign\w*|\bnext year\b|\bdefeat\b|\bcast\b", re.I)


def sentences(t):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', t) if s.strip()]


def ask(t):
    """the closing sentences that tell the viewer to do something"""
    return ' '.join(s for s in sentences(t) if re.match(r'(?:So )?(?:call|tell|thank(?! you))\b', s, re.I))


def klass(a):
    for k, rx in (('stand strong', r'\bstand strong\b'), ('keep fighting', r'\bkeep fighting\b'), ('keep going', r'\bkeep (?:going|standing|putting)\b'), ('thank', r'^thank\b')):
        if re.search(rx, a, re.I):
            return k
    return 'no class'


def paid(t):
    s = [x for x in sentences(t) if x.lower().startswith('paid for by')]
    return s[0] if s else 'none spoken'


films = {r['video']: r for r in rec('readings/films_read.tsv')}
lib_films = {r['video_id']: r for r in rec('libraries/films.tsv')}
pf1_ads = rec('pf1/ads.tsv')
members0 = rec('pf1/members_named.tsv')
paid_lines = {r['ad']: r for r in rec('libraries/who_paid.tsv')}
printed = rec('libraries/printed_words.tsv')
text_ad_words = [r['words'] for r in printed if r['ad'].startswith('search text ad')][0]
subject_of = {}
for a in pf1_ads:
    if a['subjects_by_keyword']:
        subject_of[a['member_named']] = a['subjects_by_keyword']
RULE = [("children", r"\bour kids\b|\bour children\b|\bchildren\b|\bpredators\b"), ("jobs", r"\bprotects? (?:their|American) jobs\b|\bgrow jobs\b"), ("deepfakes", r"\bdeepfakes?\b|\bcloning voices\b")]


def closing_card(f, item):
    if f['closing_card_reading_2']:
        return f['closing_card_reading_2']
    t = f['screen_reading_1'].split(' | ')
    i = [k for k, x in enumerate(t) if re.match(r'(?:call|tell|thank)\b', x, re.I)][0]
    p = [x for x in t if x.lower().startswith('paid for by')]
    return ' / '.join([x for x in t[i:] if x not in p] + p[:1])


ads = []
for a in pf1_ads:
    v = a['item'][6:] if a['item'].startswith('video') else ''
    b = dict(ad=v or a['item'], kind='film' if v else 'TV ad known by a station label', sponsor='Public First Action (the nonprofit)', counted='yes', member=a['member_named'], seat=a['seat'], party=a['party'], title=a['title'], first_day_seen=a['first_day_seen'])
    if v:
        f = films[v]
        a1, a2 = ask(f['spoken_reading_1']), ask(f['spoken_reading_2'])
        assert norm(a1) == norm(a2) and a1, (v, a1, a2)
        k = klass(a2)
        assert k == klass(a1) != 'no class'
        subj = a['subjects_by_keyword'] or subject_of.get(a['member_named']) or '; '.join(n for n, rx in RULE if re.search(rx, f['spoken_reading_2'], re.I))
        same = norm(f['spoken_reading_1']) == norm(f['spoken_reading_2'])
        diff = Counter(norm(f['spoken_reading_1'])) - Counter(norm(f['spoken_reading_2'])), Counter(norm(f['spoken_reading_2'])) - Counter(norm(f['spoken_reading_1']))
        b.update(words_read='yes, twice', reader=f['reader'], read_day_utc=f['read_day_utc'], closing_words_that_ask=a2, class_of_the_ask=k, subject=subj,
                 praise_or_criticism='praises the member; no criticism of the member', praise_judged_by=(a['class_by_a_reader_who_saw_only_the_words'] == 'praises the member' and 'PF1: a rule on the closing words, and a reader given only the words') or 'the same rule on the closing words, and Claude Opus 5.6, an AI model, reading the words',
                 spoken_reading_1=f['spoken_reading_1'], spoken_reading_2=f['spoken_reading_2'], same_words_in_both_readings='yes' if same else 'no: ' + ', '.join(diff[0]) + ' against ' + ', '.join(diff[1]),
                 closing_card=closing_card(f, v), screen_text=f['screen_reading_1'], address='https://www.youtube.com/watch?v=' + v, film_sha256=f['film_sha256'])
        assert f['film_sha256'] == lib_films[v]['sha256'], v
        if a['class_by_the_rule_on_the_closing_words'] not in ('', 'not read'):
            assert a['class_by_the_rule_on_the_closing_words'] == 'praises the member' and a['that_reader_any_criticism_of_the_member'] == 'no'
    else:
        b.update(words_read='no: no film and no words found', closing_words_that_ask='not read', class_of_the_ask='not read', subject='not read', praise_or_criticism='not read')
    ads.append(b)
goog = rec('libraries/google.tsv')
T = [g for g in goog if g['ad_type'] == 'TEXT']
assert len(T) == 1
who = {m['member']: m for m in members0}
ads.append(dict(ad=T[0]['creative_id'], kind='Google search text ad', sponsor=T[0]['advertiser_as_google_prints_it'] + " (the super PAC, not the nonprofit)", counted='no: another sponsor', member=T[0]['member_named'], seat=who[T[0]['member_named']]['seat'], party=who[T[0]['member_named']]['party'],
                title='Nikki Budzinski for Congress - Fighting for Illinois Workers', first_day_seen=T[0]['first_day'], words_read='yes: the ad is text; printed whole by Google', reader='Claude Opus 5.6, an AI model, from the picture Google shows', read_day_utc='2026-12-24', closing_words_that_ask='none', class_of_the_ask='asks nothing', subject='jobs',
                praise_or_criticism='praises the member; no criticism of the member', praise_judged_by='Claude Opus 5.6, an AI model, reading the words', closing_card='', screen_text=text_ad_words, address=T[0]['creative_page']))
assert ads[-1]['title'] in text_ad_words
ACOLS = ['ad', 'kind', 'sponsor', 'counted', 'member', 'seat', 'party', 'title', 'first_day_seen', 'words_read', 'reader', 'read_day_utc', 'closing_words_that_ask', 'class_of_the_ask', 'subject', 'praise_or_criticism', 'praise_judged_by', 'closing_card', 'spoken_reading_1', 'spoken_reading_2', 'same_words_in_both_readings', 'screen_text', 'address', 'film_sha256']
write('ads.tsv', ads, ACOLS)

# ---------------------------------------------------------------- the vote words
nv = []


def test(what, ad, member, places, reader):
    h = [f'{n}: {m.group(0)}' for n, t in places for m in VOTE.finditer(t)]
    l = [f'{n}: "{t[max(0, m.start() - 25):m.end() + 25].strip()}"' for n, t in places for m in LOOSE.finditer(t)]
    nv.append(dict(what=what, ad=ad, member=member, places_tested='; '.join(n for n, t in places if t), vote_words_found=len(h), which='; '.join(h) or 'none', asks_for_a_vote='yes' if h else 'no',
                   looser_words_found='; '.join(l) or 'none', words_read_by=reader))


G = "Gemini 3.8 Flash, an AI model"
for v, f in films.items():
    mem = [a['member'] for a in ads if a['ad'] == v][0]
    test('a film of the nonprofit', v, mem, [('spoken, reading 1', f['spoken_reading_1']), ('spoken, reading 2', f['spoken_reading_2']), ('closing card', closing_card(f, v)), ('screen text, reading 1', f['screen_reading_1']), ('screen text, reading 2', f['screen_reading_2'])], G)
for r in rec('readings/other_cuts_looked_at.tsv'):
    test('another cut of a film above (same sound, other picture)', r['video'], r['member'], [('screen text', r['screen'])], 'Claude Opus 5.6, an AI model, from frames')
meta0 = rec('pf1/meta_ads.tsv')
for r in meta0:
    if r['named_people'] != 'none':
        test("the text beside a film in the nonprofit's Meta ad", r['library_id'], r['named_people'], [('text', r['text_400'])], 'printed by Meta, saved Nov. 27, 2026')
test("the super PAC's text ad, not the nonprofit's", T[0]['creative_id'], T[0]['member_named'], [('text', text_ad_words)], ads[-1]['reader'])
c = rec('readings/control_film.tsv')[0]
test('CONTROL: an ad of a super PAC that asks for a vote (' + c['sponsor'].split(' (')[0] + ', "' + c['title'] + '")', c['video'], 'Carlos De La Cruz, not a member', [('spoken', c['spoken']), ('screen text', c['screen'])], c['reader'] + '; ' + c['screen_reader'])
assert nv[-1]['asks_for_a_vote'] == 'yes', 'the control must be caught'
write('no_vote_words.tsv', nv)

# ---------------------------------------------------------------- TV
buys = rec('stations/tv_buys.tsv')
of_doc = {}
for b in buys:
    for u in ID.findall(b['files']):
        of_doc[u] = b
index = {r['document_id'] for r in rec('stations/index_document_ids.tsv')}
docs = []
DC = ['document_id', 'station', 'place', 'label_counted_under', 'kind', 'label_as_printed', 'order_or_contract', 'estimate', 'invoice_no', 'gross_usd', 'counted_as', 'ad_code', 'in_the_index_dec24', 'in_PF1', 'address', 'sha256']
mo = [r for r in rec('pf1/missouri_documents.tsv') if r['doc_kind'] != 'digital']
mo_ids = {r['doc_id'] for r in mo}
for r in rec('pf1/tv_documents.tsv'):
    if r['uuid'] in mo_ids:  # three papers of KRCG stand in both tables of PF1; here once, with the Missouri papers
        continue
    b = of_doc.get(r['uuid'])
    docs.append(dict(document_id=r['uuid'], station=r['station'], place=b['city'] if b else '', label_counted_under=b['group'] if b else 'in no buy', kind=r['kind'], label_as_printed=r['label_as_printed'], order_or_contract=r['contract_or_order'], estimate=r['estimate'], invoice_no=r['invoice_no'], gross_usd=r['gross_usd'],
                     counted_as='', ad_code=r['ad_ids'], in_PF1='yes', address=r['address'], sha256=r['sha256']))
k = rec('pf1/tv_invoice_added_dec18.tsv')[0]
kb = [b for b in buys if b['station'] == k['station'] and b['contract'] == k['contract']][0]
docs.append(dict(document_id=ID.search(k['address']).group(0), station=k['station'], place=kb['city'], label_counted_under=kb['group'], kind='invoice', label_as_printed=k['label_as_printed'], order_or_contract=k['contract'], estimate=kb['estimate'], invoice_no=k['invoice_no'], gross_usd=k['gross_usd'], in_PF1='yes, in a table of its own', address=k['address'], sha256=k['sha256']))
n = rec('stations/documents_new.tsv')[0]
nb = [b for b in buys if b['contract'] == n['order']][0]
docs.append(dict(document_id=ID.search(n['address']).group(0), station=n['station'], place=nb['city'], label_counted_under=nb['group'], kind=n['kind'], label_as_printed='none printed', order_or_contract=n['order'], estimate=nb['estimate'], gross_usd='', ad_code=n['ad_code'], in_PF1='no', address=n['address'], sha256=n['sha256']))
counted_invoices = set()
for r in docs:
    b = of_doc.get(r['document_id']) or (kb if r['station'] == k['station'] and r['invoice_no'] == k['invoice_no'] else None)
    r['counted_as'] = ('invoice, counted' if r['kind'] == 'invoice' else 'affidavit, counted' if 'affidavit' in r['kind'] else 'its buy is counted as ordered, no invoice on file' if b and b['counted_as'].startswith('ordered') else 'not counted: its buy has an invoice' if b and b['counted_as'] == 'invoiced' else 'not counted')
    if r['kind'] == 'invoice':
        if (r['invoice_no'], d(r['gross_usd'])) in counted_invoices:
            r['counted_as'] = 'not counted: the same invoice, filed a second time'
        counted_invoices.add((r['invoice_no'], d(r['gross_usd'])))
MO = {'invoice': 'invoice, counted', 'order_without_invoice': 'its buy is counted as ordered, no invoice on file', 'order_superseded_by_invoice': 'not counted: its buy has an invoice', 'not_counted': 'not counted'}
for r in mo:
    docs.append(dict(document_id=r['doc_id'], station=r['outlet'], place=r['market'], label_counted_under='MO- Hawley', kind=r['doc_kind'], label_as_printed=r['product_as_filed'], gross_usd=r['gross_usd'], counted_as=MO[r['counted_as']], in_PF1='yes, in its Missouri table', address=r['address'], sha256=r['sha256']))
for r in docs:
    assert sum(x['document_id'] == r['document_id'] for x in docs) == 1, r['document_id']
    r['in_the_index_dec24'] = 'yes' if r['document_id'] in index else 'no'
write('tv_documents.tsv', docs, DC)

docs_ksl = ID.search(k['address']).group(0)
tb = [dict(label=b['group'], how_tied_to_the_label=b['group_basis'], label_as_printed=b['label_as_the_helper_read_it'], station=b['station'], place=b['city'], contract=b['contract'], estimate=b['estimate'], flight_first=b['flight_first'], flight_last=b['flight_last'], order_gross_latest=b['order_gross_latest'], invoices=b['invoices'],
           invoiced_usd=m2(b['invoiced_gross']), on_an_affidavit_usd=m2(b['affidavit_gross']), ordered_no_invoice_usd=m2(b['order_gross_latest'] if b['counted_as'].startswith('ordered') else 0), counted_as=b['counted_as'], order_above_its_invoices_usd=m2(b['order_above_its_invoices_usd']), ad_codes=b['ad_ids'],
           documents=';'.join(ID.findall(b['files']) + ([docs_ksl] if b is kb else [])), changed_since_PF1=b['changed_since_dec19']) for b in buys]
write('tv_buys.tsv', tb)
label_member = {r['tv_label']: r for r in rec('pf1/label_to_member.tsv')}
lab = defaultdict(lambda: dict(buys=0, invoiced=D(0), affidavit=D(0), ordered=D(0), above=D(0), n_ord=0, f=[], l=[]))
for b in tb:
    x = lab[b['label']]
    if b['counted_as'] != 'no dollar figure read':
        x['buys'] += 1
    x['invoiced'] += d(b['invoiced_usd']); x['affidavit'] += d(b['on_an_affidavit_usd']); x['ordered'] += d(b['ordered_no_invoice_usd']); x['above'] += d(b['order_above_its_invoices_usd'])
    x['n_ord'] += b['counted_as'].startswith('ordered')
    if b['flight_first']:
        x['f'].append(b['flight_first']); x['l'].append(b['flight_last'])
x = lab['MO- Hawley']
for r in mo:
    if r['counted_as'] == 'invoice':
        x['invoiced'] += d(r['gross_usd'])
    if r['counted_as'] == 'order_without_invoice':
        x['ordered'] += d(r['gross_usd']); x['n_ord'] += 1
    if r['counted_as'] in ('invoice', 'order_without_invoice'):
        x['f'].append(r['flight_start']); x['l'].append(r['flight_end']); x['buys'] += 1
bl = [dict(label=g, member=label_member[g]['member'], buys_counted=x['buys'], invoiced_usd=m2(x['invoiced']), on_an_affidavit_usd=m2(x['affidavit']), ordered_no_invoice_usd=m2(x['ordered']), orders_with_no_invoice=x['n_ord'], order_above_its_invoices_added_nowhere_usd=m2(x['above']), first_flight_day=min(x['f']), last_flight_day=max(x['l']), how_the_label_is_tied_to_the_member=label_member[g]['how_the_label_is_tied_to_the_member'] if g != nb['group'] else 'the label holds the surname; the one agreement form on file (WFFT) names no member, and no film is on file')
      for g, x in sorted(lab.items(), key=lambda t: (-t[1]['invoiced'], -t[1]['ordered']))]
assert sum(d(r['gross_usd']) for r in docs if r['counted_as'] == 'invoice, counted') == sum(d(r['invoiced_usd']) for r in bl)
bl.append(dict(label='TOTAL OF EACH COLUMN', member='', buys_counted=sum(r['buys_counted'] for r in bl), orders_with_no_invoice=sum(r['orders_with_no_invoice'] for r in bl), first_flight_day=min(r['first_flight_day'] for r in bl), last_flight_day=max(r['last_flight_day'] for r in bl), how_the_label_is_tied_to_the_member='the three dollar columns are three kinds and are not added to each other',
               **{c: m2(sum(d(r[c]) for r in bl)) for c in ('invoiced_usd', 'on_an_affidavit_usd', 'ordered_no_invoice_usd', 'order_above_its_invoices_added_nowhere_usd')}))
write('tv_by_label.tsv', bl)
tv = {r['member']: r for r in bl if r['member']}

# ---------------------------------------------------------------- the two libraries, the FEC, the super PACs, the ballot
gt = [dict(creative_id=g['creative_id'], account_as_google_prints_it=g['advertiser_as_google_prints_it'], ad_type=g['ad_type'], film=g['video_id'], member=g['member_named'], first_day=g['first_day'], last_day=g['last_day'], spend_low_usd=m2(g['spend_low_usd']), spend_high_usd=m2(g['spend_high_usd']), impressions=g['impressions'],
           whose=('the nonprofit, own account' if g['advertiser_as_google_prints_it'].startswith('Public First Action') else "the nonprofit's film, in the account of a super PAC" if g['ad_type'] == 'VIDEO' else "the super PAC's own ad, not the nonprofit's"), same_as_in_the_export_of_nov27=g['same_row_as_export_of_nov27'], note=g['note'], creative_page=g['creative_page']) for g in goog]
write('google.tsv', gt)
mt = [dict(library_id=r['library_id'], page=r['page_name'], paid_for_by=r['disclaimer'], member=r['named_people'] if r['named_people'] != 'none' else 'names no member', first_day=r['first_day'], last_day=r['last_day'], spend_as_printed=r['spend_printed'], spend_low_usd=m2(r['spend_low']), spend_high_usd=m2(r['spend_high']), impressions=r['impressions_printed'], what_it_asks=r['ask_kind'], text=r['text_400'],
           last_read='2026-11-27; on 2026-12-24 (UTC) Meta answered with a refusal (403), so later ads are unknown, not zero') for r in meta0]
write('meta.tsv', mt)
fl = rec('fec_and_ballot/fec_lines.tsv')
write('fec.tsv', [dict(r, counted='yes, once, in its own column', control='the same query finds electioneering lines of other filers; none of this filer names another member') for r in fl])
# an ad that a report lists and that was taken back (build/taken_back.tsv: the amended notice puts it at 0.00, the same report books the refund) is left out of the sum
back = {(r['pac_id'], r['candidate_id']): d(r['usd']) for r in rows(os.path.join(HERE, 'taken_back.tsv')) if d(r['notice_usd']) == 0 and d(r['refund_usd']) == d(r['usd'])}
sa = [dict(r, as_reported_usd=m2(r['usd'])) for r in rec('fec_and_ballot/super_pacs.tsv')]
for r in sa:
    t = sum(back.values()) if r['pac'] == 'TOTAL' else back.get((r['pac_id'], r['candidate_id']), D(0))
    r['taken_back_usd'], r['usd'] = m2(t), m2(d(r['usd']) - t)
assert sum(d(r['taken_back_usd']) for r in sa if r['race']) == sum(back.values()) > 0
write('super_pacs.tsv', sa, ['pac', 'pac_id', 'candidate', 'candidate_id', 'race', 'side', 'usd', 'as_reported_usd', 'taken_back_usd'] + [c for c in sa[0] if c not in ('pac', 'pac_id', 'candidate', 'candidate_id', 'race', 'side', 'usd', 'as_reported_usd', 'taken_back_usd')])
pac = [r for r in sa if r['race']]
day = lambda s: dt.date.fromisoformat(s)
run = defaultdict(list)
for r in gt:
    if r['ad_type'] == 'VIDEO':
        run[r['member']] += [r['first_day'], r['last_day']]
for r in mt:
    if r['member'] in who:
        run[r['member']] += [r['first_day'], r['last_day']]
for mm, r in tv.items():
    run[mm] += [r['first_flight_day'], r['last_flight_day']]
for r in fl:
    run[r['member_named']] += [r['first_public_day']]
C3 = {'on a ballot, seat held': 'seat held', 'on a ballot, another office': 'another office', 'not on a ballot': 'not on a ballot'}
bal = []
for r in rec('fec_and_ballot/ballot.tsv'):
    mm = r['member']
    seen = [a['first_day_seen'] for a in ads if a['member'] == mm and a['counted'] == 'yes']
    q = run[mm] or seen
    p, g = r['primary_day'], r['general_day']
    if not p:
        o = 'on no ballot in 2026'
    elif max(q) < p:
        o = 'before the primary'
    elif min(q) > p and max(q) < g:
        o = 'after the primary, before the general'
    elif min(q) <= p <= max(q):
        o = 'across the primary'
    else:
        o = 'after the general'
    s = [x.strip() for x in r['sources'].split(' ; ')]
    unread = [x for x in s if 'sos.arkansas.gov' in x]
    s = [x for x in s if x not in unread]
    official = [x for x in s if re.search(r'\.gov|myflorida\.com|floridaelectionwatch|entellitrak|tnsosgovfiles', x)]
    bal.append(dict(member=mm, seat_held=r['seat_held'], party=r['party'], on_a_2026_ballot=C3[r['class_2026']], office_stood_for=r['office_stood_for'], primary_day=p, primary_result=r['primary_result'], general_day=g, general_result=r['general_result'], first_run_day=min(run[mm]) if run[mm] else '', last_run_day=max(run[mm]) if run[mm] else '',
                    run_days_against_the_ballot=o + ('' if run[mm] else ' (by the day first seen; no run day on record)'), official_sources=' ; '.join(official), press_sources=' ; '.join(x for x in s if x not in official) or 'none', general_result_rests_on='' if not g else 'press reports' if r['general_result'].startswith('won by press') else "the Governor's proclamation on the certified count" if 'proclamation' in r['general_result'] else "the House Clerk's unofficial list of members-elect" if 'Clerk' in r['general_result'] else "the State's own count",
                    official_page_opened_but_not_readable=' ; '.join(unread), primary_day_from='the FEC\'s calendar of 2026 primaries' if p else '', day_read=r['day_read'].split(';')[0]))
write('ballot.tsv', bal)
ballot = {r['member']: r for r in bal}

# ---------------------------------------------------------------- one row a member
line = {r['member']: r['the_ad_in_one_line'] for r in rows(os.path.join(HERE, 'ad_lines.tsv'))}
mem = []
for m in sorted(members0, key=lambda r: (-d(tv.get(r['member'], {}).get('invoiced_usd')), -d(tv.get(r['member'], {}).get('ordered_no_invoice_usd')), r['member'])):
    n = m['member']
    mine = [a for a in ads if a['member'] == n and a['counted'] == 'yes']
    read = [a for a in mine if a['class_of_the_ask'] != 'not read']
    assert len({(a['class_of_the_ask'], a.get('closing_words_that_ask')) for a in mine}) == 1, n
    a, t, b = mine[0], tv.get(n), ballot[n]
    for q in re.findall(r'"([^"]+)"', line[n]):
        for f in (films[x['ad']] for x in read):
            assert ' '.join(norm(q)) in ' '.join(norm(f['spoken_reading_1'])) and ' '.join(norm(q)) in ' '.join(norm(f['spoken_reading_2'])), (n, q)
    gg = [r for r in gt if r['member'] == n and r['ad_type'] == 'VIDEO']
    me = [r for r in mt if r['member'] == n]
    fe = [r for r in fl if r['member_named'] == n]
    seen = [x['first_day_seen'] for x in mine] + run[n]
    mem.append(dict(member=n, chamber='Senate' if re.search(r'-S\d$', m['seat']) else 'House', seat=m['seat'], party=m['party'], ads_naming_the_member=len(mine), films_read=len(read), the_ad_in_one_line=line[n], closing_words_that_ask=a.get('closing_words_that_ask') or 'not read', class_of_the_ask=a['class_of_the_ask'], subject=a['subject'],
                    asks_for_a_vote='no' if read else 'not read', first_day_seen=min(seen), last_day_seen=max(seen), tv_first_flight_day=t['first_flight_day'] if t else '', tv_last_flight_day=t['last_flight_day'] if t else '',
                    tv_invoiced_usd=t['invoiced_usd'] if t else '0.00', tv_on_an_affidavit_usd=t['on_an_affidavit_usd'] if t else '0.00', tv_ordered_no_invoice_usd=t['ordered_no_invoice_usd'] if t else '0.00',
                    google_low_usd=m2(sum(d(r['spend_low_usd']) for r in gg)), google_high_usd=m2(sum(d(r['spend_high_usd']) for r in gg)), google_account='; '.join(sorted({r['account_as_google_prints_it'] for r in gg})) or 'none',
                    meta_low_usd=m2(sum(d(r['spend_low_usd']) for r in me)), meta_high_usd=m2(sum(d(r['spend_high_usd']) for r in me)), fec_notice_usd=m2(sum(d(r['amount_usd']) for r in fe)),
                    paid_for_line_spoken=paid(films[read[0]['ad']]['spoken_reading_2']) if read else 'not read', paid_for_line_written=re.search(r'paid for by.*', read[0]['closing_card'], re.I).group(0) if read else 'not read',
                    on_a_2026_ballot=b['on_a_2026_ballot'], office_stood_for=b['office_stood_for'], primary_day=b['primary_day'], general_day=b['general_day']))
write('members.tsv', mem)

# ---------------------------------------------------------------- the spots: one row a spot, each invoice once
of = {r['document_id']: r for r in docs}
tie = {g: r['member'] for g, r in label_member.items()}
again = {r['document_id']: r for r in rec('stations/invoices_counted_again.tsv')}
twice = {u for u in again if of[u]['counted_as'].startswith('not counted')}
address = lambda u: of[u]['address']
number = lambda u: of[u].get('invoice_no') or again[u]['invoice_no_printed']
paper = lambda u: 'affidavit' if 'affidavit' in of[u]['kind'] else 'invoice'
sp = []
for r in rec('stations/spots_read.tsv'):
    u = r['document_id']
    if u not in twice:
        sp.append(dict(member=tie[of[u]['label_counted_under']], station=of[u]['station'], paper=paper(u), invoice_no=number(u) or 'none printed', day=r['day'], clock_time=r['clock_time'], program_or_line_as_printed=r['program_or_line_as_printed'], rate_usd=m2(r['rate_usd']), ad_code=r['ad_code'],
                       channel_network_or_zone=r['channel_network_or_zone'], printed_beside_it=r['printed_beside_it'], document_id=u, address=address(u)))
sp.sort(key=lambda r: (r['member'], r['station'], r['day'], r['clock_time'], r['channel_network_or_zone']))
write('tv_spots.tsv', sp)
rows_of = defaultdict(list)
for r in rec('stations/spots_read.tsv'):
    rows_of[r['document_id']].append(r)
bi = []
for u, a in again.items():
    q, g = rows_of[u], d(a['gross_printed'])
    t = sum(d(r['rate_usd']) for r in q)
    assert g == d(of[u]['gross_usd']) or paper(u) == 'affidavit', u
    dates = sorted(r['day'] for r in q)
    ex = ['the same invoice is filed a second time; its spots stand once in tv_spots.tsv'] if u in twice else []
    if t != g:
        assert t == d(a['cash_price_printed']), (u, t, g)
        ex.append('the rates are cash prices and add up to the cash total the invoice prints; the gross billed is the price for payment by credit card')
    if a['ad_codes_counted'] == '':
        ex.append('a scan without text: read by eye, so the second count is the total the invoice prints')
    ok = str(len(q)) == a['spots_printed'] and a['ad_codes_counted'] in ('', str(len(q))) and a['second_count_first_day'] in ('', dates[0]) and a['second_count_last_day'] in ('', dates[-1])
    bi.append(dict(member=tie[of[u]['label_counted_under']], station=of[u]['station'], paper=paper(u), invoice_no=number(u) or 'none printed', rows_counted=len(q), in_tv_spots='no, filed twice' if u in twice else 'yes', spots_the_paper_prints=a['spots_printed'], ad_codes_counted_by_the_second_rule=a['ad_codes_counted'] or 'no text', counts_agree='yes' if ok else 'NO',
                   rates_added_usd=m2(t), gross_billed_usd=m2(g), difference_usd=m2(g - t), first_day=dates[0], last_day=dates[-1], first_day_by_the_second_rule=a['second_count_first_day'] or 'no text', last_day_by_the_second_rule=a['second_count_last_day'] or 'no text', lines_with_no_clock_time_that_did_not_run=a['lines_that_did_not_run'] or '', explanation='; '.join(ex) or 'no difference', how_read=a['how_read'], document_id=u, address=address(u)))
bi.sort(key=lambda r: (r['member'], r['station'], r['first_day'], r['in_tv_spots']))
write('tv_spots_by_invoice.tsv', bi)
assert {u for u in of if of[u]['kind'] == 'invoice' or 'affidavit' in of[u]['kind']} == set(again)

# ---------------------------------------------------------------- the days: each member's primary, TV flight and spots beside the days of 11 CFR 100.29
GENERAL = dt.date(2026, 11, 3)
SIXTY = GENERAL - dt.timedelta(60)
CALENDAR = [r['address'] for r in rec('fec_and_ballot/pages_read.tsv') if r['page'] == 'fec-2026dates.html'][0]
behind = {(r['member'], r['which']): r for r in rec('stations/first_and_last_day_papers.tsv')}
billed_flights = defaultdict(list)
for b in tb:
    if b['counted_as'] in ('invoiced', 'on an affidavit of performance'):
        billed_flights[tie[b['label']]] += [(b['flight_first'], b['flight_last'])]
for r in mo:
    if r['counted_as'] == 'invoice':
        billed_flights['Josh Hawley'].append((r['flight_start'], r['flight_end']))
no_days = Counter(tie[b['label']] for b in tb if not b['flight_first'])
KIND = lambda n: 'cable' if n.startswith(('AMP', 'SPECTRUM', 'not printed')) else 'station'
win = []
for r in mem:
    n, fed = r['member'], r['on_a_2026_ballot'] == 'seat held'
    p = dt.date.fromisoformat(r['primary_day'][:10]) if r['primary_day'] else None
    notice = [x for x in fl if x['member_named'] == n]
    a, z = (notice[0]['first_public_day'], '') if notice else (r['tv_first_flight_day'], r['tv_last_flight_day'])
    A, Z = (dt.date.fromisoformat(x) if x else None for x in (a, z or a))
    inp = bool(fed and A and p - dt.timedelta(30) <= Z and A <= p)
    ing = bool(fed and A and SIXTY <= Z and A <= GENERAL)
    how = ('no TV on file, only films on the internet, which the rule leaves out' if not A else 'not on a ballot in 2026' if r['on_a_2026_ballot'] == 'not on a ballot'
           else 'stood for governor, which is not a federal office' if not fed else "inside the 30 days before the member's primary" if inp else 'inside the 60 days before the general election' if ing
           else "after the member's primary and before the 60 days")
    iv, af = ([x for x in sp if x['member'] == n and x['paper'] == k] for k in ('invoice', 'affidavit'))
    al = sorted(x['day'] for x in iv + af)
    bf = billed_flights.get(n, [])
    cable = sum(KIND(x['station']) == 'cable' for x in iv)
    ran = 'yes, by invoice and by affidavit' if iv and af else 'yes, by invoice' if iv else 'only ordered' if a and not notice else 'by a report to the FEC; no station paper' if notice else 'no TV on file'
    doubt = []
    if notice:
        doubt.append('the report gives the first day only; no station paper is held, so the last TV day and the spots are unknown')
    if not a:
        doubt.append('no TV paper was found; TV before July 9, 2026 and the FCC\'s own search are not read')
    if ran == 'only ordered':
        doubt.append('orders alone: no invoice and no affidavit is on file, so no paper shows that the ad ran')
    if iv and d(r['tv_ordered_no_invoice_usd']):
        doubt.append('some stations have an order and no invoice on file')
    if al and (al[0] > a or al[-1] < z):
        doubt.append('the first or last flight day is a day of an order or a form; the spots with a clock time lie inside the flight')
    if (n, 'last') in behind and behind[n, 'last']['kind_of_paper'] == 'agreement form':
        doubt.append('the last day stands on a form alone; the orders and the invoice end a day earlier')
    if cable or af:
        doubt.append('cable papers list a spot once for each zone or region')
    codes = {x['ad_code'] for x in iv}
    if len(codes) > 1:
        doubt.append('one spot on the bill carries the code of another member\'s ad: ' + ', '.join(sorted(codes)))
    if no_days[n]:
        doubt.append(f'{no_days[n]} forms give no days')
    win.append(dict(member=n, on_a_2026_ballot=r['on_a_2026_ballot'], office_stood_for=r['office_stood_for'], primary_day=r['primary_day'], primary_day_source=CALENDAR if p else '', thirty_days_before_the_primary=(p - dt.timedelta(30)).isoformat() if fed else '',
                    sixty_days_before_the_general=SIXTY.isoformat() if fed else '', tv_first_day=a, tv_last_day=z, tv_days_from='the FEC notice' if notice else 'station papers' if A else 'none on file',
                    tv_first_day_invoice_or_affidavit_only=min((x[0] for x in bf), default=''), tv_last_day_invoice_or_affidavit_only=max((x[1] for x in bf), default=''),
                    first_spot_day=al[0] if al else '', last_spot_day=al[-1] if al else '', spots_on_invoices=len(iv), of_these_on_cable=cable, spots_on_an_affidavit=len(af), invoices_that_print_no_clock_time=sum(x['member'] == n and not x['rows_counted'] for x in bi),
                    days_from_the_primary_to_the_first_tv_day=(A - p).days if fed and A else '', days_from_the_last_tv_day_to_sept4=(SIXTY - Z).days if A and not notice else '',
                    paper_behind_the_first_day=behind[n, 'first']['address'] if (n, 'first') in behind else fl[0]['source'] if notice else '', paper_behind_the_last_day=behind[n, 'last']['address'] if (n, 'last') in behind else '',
                    shown_to_have_run=ran, doubt='; '.join(doubt) or 'none', tv_in_the_days_of_the_rule='yes' if inp or ing else 'no', beside_the_rule=how, in_an_fec_report='yes' if notice else 'no'))
    for w, v in (('first', a), ('last', z)):
        assert (n, w) not in behind or behind[n, w]['day'] == v, (n, w)
write('windows.tsv', win)
assert [r['member'] for r in win if r['tv_in_the_days_of_the_rule'] == 'yes'] == [r['member'] for r in win if r['in_an_fec_report'] == 'yes'], 'an ad in the days of the rule and in no report, or the other way round'

# ---------------------------------------------------------------- would a flight from Sept. 4 to Nov. 3 have been seen?
WC = ['part', 'station', 'members', 'first_day', 'last_day', 'spots_billed', 'this_sponsors_papers_filed_from_sept4', 'labels_of_these', 'other_sponsors_issue_papers_filed_from_sept4', 'sponsors_named', 'example_sponsor', 'example_document', 'issue_papers_with_no_sponsor_named', 'last_row_of_the_index', 'what_it_shows', 'source', 'read_utc']
ix = {r['station']: r for r in rec('stations/index_from_sept4.tsv')}
wc = []
for b in tb:
    if b['flight_last'] >= SIXTY.isoformat():
        i = ix[b['station'].replace('-TV', '')]
        wc.append(dict(part="1 this sponsor's own flights inside the days", station=b['station'], members=tie[b['label']], first_day=b['flight_first'], last_day=b['flight_last'], spots_billed=sum(x['station'] == b['station'] and x['member'] == tie[b['label']] for x in sp), this_sponsors_papers_filed_from_sept4=i['this_sponsors_papers_from_sept4'], labels_of_these=i['labels_of_these'],
                       what_it_shows='a flight inside the days was seen' + ('' if int(i['this_sponsors_papers_from_sept4']) else "; the index has no page of its own for this name"), source=';'.join('https://files.fcc.gov/download/' + u + '.pdf' for u in b['documents'].split(';')), read_utc=i['read_utc']))
cand = {r['member'] for r in win if r['on_a_2026_ballot'] == 'seat held' and r['tv_days_from'] == 'station papers'}
for r in ix.values():
    ms = [x for x in r['members'].split('; ') if x in cand]
    if ms:
        k = int(r['other_issue_papers_from_sept4'])
        wc.append(dict(part='2 a station of the 13 candidates for Congress', station=r['station'], members='; '.join(ms), this_sponsors_papers_filed_from_sept4=r['this_sponsors_papers_from_sept4'], labels_of_these=r['labels_of_these'], other_sponsors_issue_papers_filed_from_sept4=k, sponsors_named=r['sponsors_named'], example_sponsor=r['example_sponsor'], example_document=r['example_document'], issue_papers_with_no_sponsor_named=r['issue_papers_with_no_sponsor_named'], last_row_of_the_index=r['last_row'],
                       what_it_shows='issue papers of other sponsors are listed: a flight here could have been seen' if k else 'shows nothing either way' + (': no page of the index was read' if r['index_page'] == 'none read' else ': no issue paper of any sponsor is listed'), source=r['index_page'], read_utc=r['read_utc']))
opened = rec('stations/papers_with_no_sponsor_opened.tsv')
assert sum(int(r['issue_papers_with_no_sponsor_named']) for r in ix.values()) == len(opened) and not any('public first' in r['advertiser_as_the_paper_prints_it'].lower() for r in opened)
lack = sum(r['in_the_index_dec24'] == 'no' for r in docs)
for a, b in (("the FCC's own search", 'it answered a few single questions and then refused (403)'), ('cable', 'beyond the few papers held, no cable system was looked through'), ('radio', 'not read'), ('streaming and other TV over the internet', 'not read; the rule leaves the internet out'), ('TV before July 9, 2026', 'the index begins on 2026-02-20 and shows nothing either way for most stations'), ('papers held that the index lacks', f'{lack} of {len(docs)}: the index misses papers, so a paper it lacks may exist')):
    wc.append(dict(part='3 not read', station=a, what_it_shows=b, source='record/stations/' if a != 'papers held that the index lacks' else 'tables/tv_documents.tsv, in_the_index_dec24 = no'))
assert len(cand) == 13
write('window_control.tsv', wc, WC)

nb_member = label_member[nb['group']]['member']
wp = []
for a in ads:
    p = paid_lines[a['ad']]
    f = films.get(a['ad'])
    wp.append(dict(ad=a['ad'], member=a['member'], title=a['title'], paid_for_spoken=paid(f['spoken_reading_2']) if f else p['paid_for_spoken'], paid_for_written=re.search(r'paid for by.*', a['closing_card'], re.I).group(0) if f else p['paid_for_written'],
                   spoken_line_the_same_in_both_readings=('yes' if norm(paid(f['spoken_reading_1'])) == norm(paid(f['spoken_reading_2'])) else 'NO') if f else '', name_on_the_station_paper=p['name_on_the_station_paper'].replace('orders and invoices only, no agreement form tied to the label', 'and one agreement form, of WFFT, prints the same name') if a['member'] == nb_member else p['name_on_the_station_paper'], google_account=p['google_account'], who_by_these_lines=p['who_by_these_lines']))
write('who_paid.tsv', wp)

# ---------------------------------------------------------------- what changed since PF1
old = {r['label']: r for r in rec('pf1/tv_by_label.tsv')}
o_tot = old['TOTAL with Missouri']
tot = bl[-1]
nat = [a for a in ads if a['counted'] == 'yes']
rd = [a for a in nat if a['class_of_the_ask'] != 'not read']
o_read = [a for a in pf1_ads if a['state_of_the_words'] == 'words read from the sound']
ch = []
add = lambda what, before, after, why: ch.append(dict(what=what, before=before, after=after, changed='no' if str(before) == str(after) else 'yes', why=why))
add('films whose words are read', len(o_read), len(rd), 'two films opened on Dec. 24, 2026 (UTC) and read twice each: Blackburn (M4n8sDy9VQ4), Moody "Fighting Back" (dyEMCQ0oduE), which has the same words as "Call Moody"')
add('members whose ad is read', len({a['member_named'] for a in o_read}), len({a['member'] for a in rd}), 'Marsha Blackburn')
add('ads of the nonprofit not read', len(pf1_ads) - len(o_read), len(nat) - len(rd), 'the TV ad under the label IN-Banks is left')
add('rows of the table of ads', len(pf1_ads), len(ads), "a Google text ad naming Nikki Budzinski, paid for by the super PAC Public First; marked as not the nonprofit's and in no count")
add('Nikki Budzinski, class of the ask', [r['what_the_ad_asks'] for r in members0 if r['member'] == 'Nikki Budzinski'][0], [r['class_of_the_ask'] for r in mem if r['member'] == 'Nikki Budzinski'][0], 'the class here is of the sentence that asks the viewer for something ("tell her to keep going"); the ad\'s own "Thank you" stands before it')
add('classes of the ask', '; '.join(f'{k}: {v}' for k, v in Counter(r['what_the_ad_asks'] for r in members0).most_common()), '; '.join(f'{k}: {v}' for k, v in Counter(r['class_of_the_ask'] for r in mem).most_common()), 'PF1 had one class for "keep going"; here "keep fighting" is a class of its own')
add('Byron Donalds, TV ordered with no invoice', old['FL-Donalds']['ordered_gross_of_buys_without_invoice'], tv['Byron Donalds']['ordered_no_invoice_usd'], 'two Miami orders (WSVN 89457, ASVN 89458) print the product code 1381 and estimate 9015, which stand on orders labelled FL-Donalds and on no other label')
add('TV ordered with no invoice, under no label', old['no label read']['ordered_gross_of_buys_without_invoice'], m2(lab['no label read']['ordered']) if 'no label read' in lab else '0.00', 'the same two orders')
add('TV invoiced, all labels', o_tot['invoiced_gross'], tot['invoiced_usd'], 'no new invoice in the index')
add('TV on an affidavit, all labels', o_tot['affidavit_of_performance_gross'], tot['on_an_affidavit_usd'], 'no new affidavit in the index')
add('TV ordered with no invoice, all labels', o_tot['ordered_gross_of_buys_without_invoice'], tot['ordered_no_invoice_usd'], 'none of these orders has an invoice in the index now')
add('station papers listed, each once', len({r['uuid'] for r in rec('pf1/tv_documents.tsv')} | mo_ids) + 1, len(docs), "WFFT's agreement form for the Banks buy, filed Sept. 29, 2026; it prints no dollars and no words of the ad")
g1 = {r['creative_id']: r for r in rec('pf1/google_creatives_own_account.tsv')}
own = [r for r in gt if r['whose'] == 'the nonprofit, own account']
assert all(d(g1[r['creative_id']]['spend_low_usd']) == d(r['spend_low_usd']) and d(g1[r['creative_id']]['spend_high_usd']) == d(r['spend_high_usd']) and g1[r['creative_id']]['last_day'] == r['last_day'] for r in own) and len(own) == len(g1)
add("Google, films in the nonprofit's own account", len(g1), len(own), "Google's export updated Dec. 23, 2026 prints the same rows as that of Nov. 27")
add('Meta, library ids', len(meta0), len(mt), 'not read again: Meta refused; the reading of Nov. 27, 2026 stands')
add('members on a 2026 ballot', 'not in PF1', sum(r['on_a_2026_ballot'] != 'not on a ballot' for r in mem), 'new table ballot.tsv')
add('independent expenditures of the three super PACs', 'not in PF1', m2(sum(d(r['usd']) for r in pac)), 'new table super_pacs.tsv')
write('changes_since_PF1.tsv', ch)

# ---------------------------------------------------------------- every number of the page
num = []


def N(key, value, table, row, how):
    num.append(dict(key=key, value=value, table='tables/' + table, row=row, how=how))


usd = lambda v: ('${:,.2f}'.format(d(v)))
cl = Counter(r['class_of_the_ask'] for r in mem)
N('ads_nonprofit', len(nat), 'ads.tsv', 'counted = yes', 'rows counted')
N('films_read', len(rd), 'ads.tsv', 'counted = yes and class_of_the_ask is not "not read"', 'rows counted')
N('members_named', len(mem), 'members.tsv', 'all rows', 'rows counted')
N('members_read', sum(r['films_read'] > 0 for r in mem), 'members.tsv', 'films_read above 0', 'rows counted')
N('films_praise', sum(a['praise_or_criticism'].startswith('praises') for a in rd), 'ads.tsv', 'counted = yes, praise_or_criticism starts with "praises"', 'rows counted')
N('films_vote', sum(r['asks_for_a_vote'] == 'yes' for r in nv if r['what'] == 'a film of the nonprofit'), 'no_vote_words.tsv', 'what = a film of the nonprofit, asks_for_a_vote = yes', 'rows counted')
N('control_hits', nv[-1]['vote_words_found'], 'no_vote_words.tsv', 'the row CONTROL', 'the cell vote_words_found')
for k, key in (('keep fighting', 'keep_fighting'), ('keep going', 'keep_going'), ('thank', 'thank'), ('stand strong', 'stand_strong')):
    N(key, cl[k], 'members.tsv', f'class_of_the_ask = {k}', 'rows counted')
N('not_read', cl['not read'], 'members.tsv', 'class_of_the_ask = not read', 'rows counted')
N('republicans', sum(r['party'] == 'R' for r in mem), 'members.tsv', 'party = R', 'rows counted')
N('democrats', sum(r['party'] == 'D' for r in mem), 'members.tsv', 'party = D', 'rows counted')
N('house', sum(r['chamber'] == 'House' for r in mem), 'members.tsv', 'chamber = House', 'rows counted')
N('senate', sum(r['chamber'] == 'Senate' for r in mem), 'members.tsv', 'chamber = Senate', 'rows counted')
N('on_ballot', sum(r['on_a_2026_ballot'] != 'not on a ballot' for r in mem), 'members.tsv', 'on_a_2026_ballot = seat held or another office', 'rows counted')
N('seat_held', sum(r['on_a_2026_ballot'] == 'seat held' for r in mem), 'members.tsv', 'on_a_2026_ballot = seat held', 'rows counted')
N('another_office', sum(r['on_a_2026_ballot'] == 'another office' for r in mem), 'members.tsv', 'on_a_2026_ballot = another office', 'rows counted')
N('no_ballot', sum(r['on_a_2026_ballot'] == 'not on a ballot' for r in mem), 'members.tsv', 'on_a_2026_ballot = not on a ballot', 'rows counted')
N('between', sum(r['run_days_against_the_ballot'].startswith('after the primary') for r in bal), 'ballot.tsv', 'run_days_against_the_ballot = after the primary, before the general', 'rows counted')
N('before_primary', sum(r['run_days_against_the_ballot'].startswith('before the primary') for r in bal), 'ballot.tsv', 'run_days_against_the_ballot starts with before the primary', 'rows counted')
N('across_primary', sum(r['run_days_against_the_ballot'].startswith('across') for r in bal), 'ballot.tsv', 'run_days_against_the_ballot = across the primary', 'rows counted')
N('chips', sum(r['subject'] == 'export controls on advanced chips' for r in mem), 'members.tsv', 'subject = export controls on advanced chips', 'rows counted')
N('chips_one_text', sum(r['closing_words_that_ask'].endswith('keep advanced chips out of the wrong hands.') for r in mem), 'members.tsv', 'closing_words_that_ask ends with "keep advanced chips out of the wrong hands."', 'rows counted')
two = sum(bool(f['screen_reading_2']) for f in films.values())
num.append(dict(key='screen_twice', value=two, table='record/readings/films_read.tsv', row='screen_reading_2 is not empty', how='rows counted'))
num.append(dict(key='screen_once', value=len(films) - two, table='record/readings/films_read.tsv', row='screen_reading_2 is empty', how='rows counted'))
N('praise_pf1', sum(a.get('praise_judged_by', '').startswith('PF1') for a in ads), 'ads.tsv', 'praise_judged_by starts with PF1', 'rows counted')
N('nominee_list', sum(r['primary_result'].startswith("won the nomination: on the Clerk's list") for r in bal), 'ballot.tsv', "primary_result starts with won the nomination: on the Clerk's list", 'rows counted')
N('tv_invoiced', usd(tot['invoiced_usd']), 'tv_by_label.tsv', 'TOTAL OF EACH COLUMN, invoiced_usd', 'the column summed')
N('tv_affidavit', usd(tot['on_an_affidavit_usd']), 'tv_by_label.tsv', 'TOTAL OF EACH COLUMN, on_an_affidavit_usd', 'the column summed')
N('tv_ordered', usd(tot['ordered_no_invoice_usd']), 'tv_by_label.tsv', 'TOTAL OF EACH COLUMN, ordered_no_invoice_usd', 'the column summed')
N('tv_orders_n', tot['orders_with_no_invoice'], 'tv_by_label.tsv', 'TOTAL OF EACH COLUMN, orders_with_no_invoice', 'the column summed')
N('moody_invoiced', usd(tv['Ashley Moody']['invoiced_usd']), 'members.tsv', 'member = Ashley Moody, tv_invoiced_usd', 'the cell')
N('donalds_ordered', usd(tv['Byron Donalds']['ordered_no_invoice_usd']), 'members.tsv', 'member = Byron Donalds, tv_ordered_no_invoice_usd', 'the cell')
N('banks_ordered', usd(tv['Jim Banks']['ordered_no_invoice_usd']), 'members.tsv', 'member = Jim Banks, tv_ordered_no_invoice_usd', 'the cell')
N('banks_invoiced', usd(tv['Jim Banks']['invoiced_usd']), 'members.tsv', 'member = Jim Banks, tv_invoiced_usd', 'the cell')
N('google_low', usd(sum(d(r['spend_low_usd']) for r in own)), 'google.tsv', 'whose = the nonprofit, own account; spend_low_usd', 'the column summed')
N('google_high', usd(sum(d(r['spend_high_usd']) for r in own)), 'google.tsv', 'whose = the nonprofit, own account; spend_high_usd', 'the column summed')
oth = [r for r in gt if 'in the account of' in r['whose']]
N('google_other_low', usd(sum(d(r['spend_low_usd']) for r in oth)), 'google.tsv', "whose = the nonprofit's film, in the account of a super PAC; spend_low_usd", 'the column summed')
N('google_other_high', usd(sum(d(r['spend_high_usd']) for r in oth)), 'google.tsv', "whose = the nonprofit's film, in the account of a super PAC; spend_high_usd", 'the column summed')
tx = [r for r in gt if r['ad_type'] == 'TEXT'][0]
N('text_low', usd(tx['spend_low_usd']), 'google.tsv', 'ad_type = TEXT, spend_low_usd', 'the cell')
N('text_high', usd(tx['spend_high_usd']), 'google.tsv', 'ad_type = TEXT, spend_high_usd', 'the cell')
mn = [r for r in mt if r['member'] != 'names no member']
N('meta_named', len(mn), 'meta.tsv', 'member is not "names no member"', 'rows counted')
N('meta_low', usd(sum(d(r['spend_low_usd']) for r in mn)), 'meta.tsv', 'the rows that name a member, spend_low_usd', 'the column summed')
N('meta_high', usd(sum(d(r['spend_high_usd']) for r in mn)), 'meta.tsv', 'the rows that name a member, spend_high_usd', 'the column summed')
N('meta_unnamed', len(mt) - len(mn), 'meta.tsv', 'member = names no member', 'rows counted')
N('meta_named_and_not', len(mt), 'meta.tsv', 'all rows', 'rows counted')
N('fec_usd', usd(sum(d(r['amount_usd']) for r in fl)), 'fec.tsv', 'the one row, amount_usd', 'the cell')
MONTH = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
md = lambda x: f'{MONTH[int(x[5:7]) - 1]} {int(x[8:10])}'
us = lambda x: f'{md(x)}, {x[:4]}'
wf = [r for r in win if r['on_a_2026_ballot'] == 'seat held' and r['tv_days_from'] == 'station papers']
assert all(r['days_from_the_primary_to_the_first_tv_day'] > 0 and r['tv_last_day'] < r['sixty_days_before_the_general'] for r in wf)
N('win_flights', len(wf), 'windows.tsv', 'on_a_2026_ballot = seat held, tv_days_from = station papers; every one after the primary and over before the 60 days', 'rows counted')
N('win_billed', sum(r['shown_to_have_run'].startswith('yes') for r in wf), 'windows.tsv', 'the same rows, shown_to_have_run begins with yes', 'rows counted')
N('win_next_day', sum(r['days_from_the_primary_to_the_first_tv_day'] == 1 for r in wf), 'windows.tsv', 'the same rows, days_from_the_primary_to_the_first_tv_day = 1', 'rows counted')
N('win_last_day', us(max(r['tv_last_day'] for r in wf)), 'windows.tsv', 'the same rows, tv_last_day', 'the latest')
N('win_sixty', us((GENERAL - dt.timedelta(60)).isoformat()), 'windows.tsv', 'sixty_days_before_the_general', 'the same in every row')
wn, = [r for r in win if r['in_an_fec_report'] == 'yes']
N('win_notice_member', wn['member'], 'windows.tsv', 'in_an_fec_report = yes', 'the one row')
N('win_notice_day', us(wn['tv_first_day']), 'windows.tsv', 'in_an_fec_report = yes', 'tv_first_day')
N('win_notice_primary', us(wn['primary_day'][:10]), 'windows.tsv', 'in_an_fec_report = yes', 'primary_day')
WF = 'on_a_2026_ballot = seat held, tv_days_from = station papers'
iv = [r for r in sp if r['paper'] == 'invoice']
civ = [r for r in iv if r['member'] in cand]
moo = [r for r in iv if r['member'] == 'Ashley Moody']
N('spots_moody', f'{len(moo):,}', 'tv_spots.tsv', 'member = Ashley Moody, paper = invoice', 'rows counted')
N('spots_moody_first', us(min(r['day'] for r in moo)), 'tv_spots.tsv', 'member = Ashley Moody, paper = invoice, day', 'the earliest')
N('spots_moody_last', us(max(r['day'] for r in moo)), 'tv_spots.tsv', 'member = Ashley Moody, paper = invoice, day', 'the latest')
N('spots_congress', f'{len(civ):,}', 'windows.tsv', WF + '; spots_on_invoices', 'the column summed')
N('spots_congress_members', len({r['member'] for r in civ}), 'windows.tsv', WF + ', spots_on_invoices above 0', 'rows counted')
N('spots_congress_cable', f"{sum(KIND(r['station']) == 'cable' for r in civ):,}", 'windows.tsv', WF + '; of_these_on_cable', 'the column summed')
N('spots_congress_stations', f"{sum(KIND(r['station']) != 'cable' for r in civ):,}", 'windows.tsv', WF + '; spots_on_invoices less of_these_on_cable', 'the two columns summed')
N('spots_congress_after_sept1', sum(r['day'] > '2026-09-01' for r in civ), 'tv_spots.tsv', 'the members of windows.tsv with ' + WF + ', paper = invoice, day after 2026-09-01', 'rows counted')
N('spots_affidavit', sum(r['paper'] == 'affidavit' for r in sp), 'tv_spots.tsv', 'paper = affidavit', 'rows counted')
N('spots_banks', sum(r['member'] == 'Jim Banks' for r in iv), 'tv_spots.tsv', 'member = Jim Banks, paper = invoice', 'rows counted')
N('spots_all', f'{len(iv):,}', 'tv_spots.tsv', 'paper = invoice', 'rows counted')
N('invoices_once', sum(r['paper'] == 'invoice' and r['in_tv_spots'] == 'yes' for r in bi), 'tv_spots_by_invoice.tsv', 'paper = invoice, in_tv_spots = yes', 'rows counted')
N('invoices_twice', sum(r['in_tv_spots'] != 'yes' for r in bi), 'tv_spots_by_invoice.tsv', 'in_tv_spots = no, filed twice', 'rows counted')
N('invoices_agree', sum(r['counts_agree'] == 'yes' for r in bi), 'tv_spots_by_invoice.tsv', 'counts_agree = yes', 'rows counted')
N('papers_counted', len(bi), 'tv_spots_by_invoice.tsv', 'all rows', 'rows counted')
N('invoices_card_price', sum(d(r['difference_usd']) != 0 for r in bi), 'tv_spots_by_invoice.tsv', 'difference_usd is not 0.00', 'rows counted')
N('invoices_by_eye', sum(r['how_read'].startswith('by eye') for r in bi), 'tv_spots_by_invoice.tsv', 'how_read starts with by eye', 'rows counted')
for m, k in (('Mike Rogers', 'rogers'), ('Christopher H. Smith', 'smith')):
    x = [r for r in civ if r['member'] == m and KIND(r['station']) == 'cable']
    N(f'cable_{k}', f'{len(x):,}', 'tv_spots.tsv', f'member = {m}, the cable papers', 'rows counted')
    N(f'cable_{k}_zones', len({r['channel_network_or_zone'].split(' / ')[1] for r in x}), 'tv_spots.tsv', f'member = {m}, the cable papers, the zone in channel_network_or_zone', 'zones counted')
w2 = [r for r in wc if r['part'].startswith('2')]
w1 = [r for r in wc if r['part'].startswith('1')]
N('control_stations', len(w2), 'window_control.tsv', 'part 2', 'rows counted')
N('control_seen', sum(r['other_sponsors_issue_papers_filed_from_sept4'] > 0 for r in w2), 'window_control.tsv', 'part 2, other_sponsors_issue_papers_filed_from_sept4 above 0', 'rows counted')
N('control_nothing', sum(r['other_sponsors_issue_papers_filed_from_sept4'] == 0 for r in w2), 'window_control.tsv', 'part 2, other_sponsors_issue_papers_filed_from_sept4 = 0', 'rows counted')
N('control_papers', f"{sum(r['other_sponsors_issue_papers_filed_from_sept4'] for r in w2):,}", 'window_control.tsv', 'part 2, other_sponsors_issue_papers_filed_from_sept4', 'the column summed')
ol = rec('stations/index_this_sponsor_from_sept4.tsv')
assert all(r['document_id'] in {x['document_id'] for x in rows(os.path.join(OUT, 'tv_documents.tsv'))} for r in ol), 'a paper of this sponsor from Sept. 4 is not in tv_documents.tsv'
for k, v in (('own_late', len(ol)), ('own_late_banks', sum(r['label'] == 'IN-Banks' for r in ol)), ('own_late_summer', sum(r['label'] != 'IN-Banks' for r in ol))):
    num.append(dict(key=k, value=v, table='record/stations/index_this_sponsor_from_sept4.tsv', row='label' if k != 'own_late' else 'all rows', how='rows counted'))
wd = {r['member']: r for r in win}
for k, n in (('mast_first_spot', 'Brian J. Mast'), ('moolenaar_first_spot', 'John R. Moolenaar')):
    N(k, us(wd[n]['first_spot_day']).rsplit(',', 1)[0], 'windows.tsv', 'member = ' + n, 'first_spot_day')
assert str(wd['John R. Moolenaar']['spots_on_invoices']) == '1'
N('control_unnamed', sum(int(r['issue_papers_with_no_sponsor_named']) for r in w2), 'window_control.tsv', 'part 2, issue_papers_with_no_sponsor_named', 'the column summed')
N('control_banks', len(w1), 'window_control.tsv', 'part 1', 'rows counted')
N('control_banks_seen', sum(int(r['this_sponsors_papers_filed_from_sept4']) > 0 for r in w1), 'window_control.tsv', 'part 1, this_sponsors_papers_filed_from_sept4 above 0', 'rows counted')
N('index_lacks', lack, 'tv_documents.tsv', 'in_the_index_dec24 = no', 'rows counted')
W = {r['member']: r for r in win}
B = {r['member']: r for r in bal}
N('banks_first', md(W['Jim Banks']['tv_first_day']), 'windows.tsv', 'member = Jim Banks, tv_first_day', 'the cell')
N('banks_last', md(W['Jim Banks']['tv_last_day']), 'windows.tsv', 'member = Jim Banks, tv_last_day', 'the cell')
N('baird_ordered', usd(tv['James R. Baird']['ordered_no_invoice_usd']), 'members.tsv', 'member = James R. Baird, tv_ordered_no_invoice_usd', 'the cell')
N('baird_orders', tv['James R. Baird']['orders_with_no_invoice'], 'tv_by_label.tsv', 'member = James R. Baird, orders_with_no_invoice', 'the cell')
N('moody_ordered', usd(tv['Ashley Moody']['ordered_no_invoice_usd']), 'members.tsv', 'member = Ashley Moody, tv_ordered_no_invoice_usd', 'the cell')
N('donalds_first', md(B['Byron Donalds']['first_run_day']), 'ballot.tsv', 'member = Byron Donalds, first_run_day', 'the cell')
N('donalds_last', us(B['Byron Donalds']['last_run_day']), 'ballot.tsv', 'member = Byron Donalds, last_run_day', 'the cell')
N('donalds_primary', md(B['Byron Donalds']['primary_day']), 'ballot.tsv', 'member = Byron Donalds, primary_day', 'the cell')
late = sorted((r['last_day_seen'] for r in mem), reverse=True)
N('second_last_day', us(late[1]), 'members.tsv', 'last_day_seen, all but Jim Banks', 'the latest')
assert [r['member'] for r in mem if r['last_day_seen'] == late[0]] == ['Jim Banks']
G = {r['member']: r for r in mem}
for m, k in (('Brian J. Mast', 'mast'), ('John R. Moolenaar', 'moolenaar')):
    N(f'{k}_seen', md(G[m]['first_day_seen']), 'members.tsv', f'member = {m}, first_day_seen', 'the cell')
    N(f'{k}_primary', md(G[m]['primary_day']), 'members.tsv', f'member = {m}, primary_day', 'the cell')
phone = [a for a in rd if re.search(r'\(?202\)?[ -]\d{3}-\d{4}', a['closing_card'])]
billn = [a for a in rd if re.search(r'\b(?:S\.|H\.R\.) \d+', a['closing_card'])]
N('cards_phone', len(phone), 'ads.tsv', 'counted = yes, a 202 number in closing_card', 'rows counted')
N('cards_bill', len(billn), 'ads.tsv', 'counted = yes, a bill number in closing_card', 'rows counted')
N('cards_bill_members', len({a['member'] for a in billn}), 'ads.tsv', 'counted = yes, a bill number in closing_card', 'members counted')
N('pacs_with_money', len({r['pac_id'] for r in pac if d(r['usd'])}), 'super_pacs.tsv', 'every row with a candidate and usd above 0', 'PACs counted')
N('pac_usd', usd(sum(d(r['usd']) for r in pac)), 'super_pacs.tsv', 'every row with a candidate, usd', 'the column summed')
N('pac_reported', usd(sum(d(r['as_reported_usd']) for r in pac)), 'super_pacs.tsv', 'every row with a candidate, as_reported_usd', 'the column summed')
N('pac_taken_back', usd(sum(d(r['taken_back_usd']) for r in pac)), 'super_pacs.tsv', 'every row with a candidate, taken_back_usd', 'the column summed')
tb, = rows(os.path.join(HERE, 'taken_back.tsv'))
for k, c, v in (('pac_notice', 'amended_notice', tb['amended_notice']), ('pac_notice_usd', 'notice_usd', usd(d(tb['notice_usd']))), ('pac_report', 'report', tb['report']),
                ('pac_refund_day', 'refund_day', f"{dt.date.fromisoformat(tb['refund_day']):%B %-d, %Y}")):
    num.append(dict(key=k, value=v, table='build/taken_back.tsv', row='the one row', how=c))
N('pac_candidates', len({r['candidate_id'] for r in pac if d(r['usd'])}), 'super_pacs.tsv', 'every row with a candidate and usd above 0', 'candidates counted')
N('pac_of_the_20', sum(r['one_of_the_20'] != 'no' for r in pac), 'super_pacs.tsv', 'one_of_the_20 is not "no"', 'rows counted')
st = rec('stations/stations_looked_at.tsv')
N('index_docs', sum(r['in_the_index_dec24'] == 'yes' for r in docs), 'tv_documents.tsv', 'in_the_index_dec24 = yes', 'rows counted')
N('tv_docs', len(docs), 'tv_documents.tsv', 'all rows', 'rows counted')
num.append(dict(key='stations_asked', value=len(st), table='record/stations/stations_looked_at.tsv', row='all rows', how='rows counted'))
num.append(dict(key='index_first_row', value=min(r['first_row'] for r in st if r['first_row']), table='record/stations/stations_looked_at.tsv', row='first_row, the earliest', how='the smallest date'))
num.append(dict(key='early_rows', value=sum(int(r['sponsor_rows_in_window'] or 0) for r in st if r['window'].endswith('2026-04-15')), table='record/stations/stations_looked_at.tsv', row='window ends 2026-04-15, sponsor_rows_in_window', how='the column summed'))
no_inv = rec('stations/orders_without_invoice_checked.tsv')
num.append(dict(key='orders_looked_again', value=sum(r['invoice_or_affidavit_now'] == 'none in the index' for r in no_inv), table='record/stations/orders_without_invoice_checked.tsv', row='invoice_or_affidavit_now = none in the index', how='rows counted'))
write('numbers.tsv', num)
print('tables made:', len(mem), 'members;', len(ads), 'ads;', dict(cl))
