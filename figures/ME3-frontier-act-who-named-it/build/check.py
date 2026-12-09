"""A second route to every counted row of record.tsv, and the tests of its texts.

Recounts each row of kind number in record.tsv from tables of record/ (the 26 clients and their issue areas from the bill searches'
own records, not from the table of clients; each company's filings, in-house and outside, from the filings one by one; the forms
of the name from the counts each filing's row carries: no script of this folder applies a form to a filing's text, except to the
two fourth-quarter filings, whose issue texts are in record/fourth_quarter_filings.tsv; the positions from the clients' words; the
associations by the association rule recomputed in its order from record/descriptions.tsv and record/kind_rule_words.tsv);
compares Anthropic's counts with the control; tests every text of elements.tsv against its frame and record.tsv, and the card's
word rules; tests each sentence of LIMITS.md in which a test's key stands, and fails on a sentence that says every, only, none,
most, largest or first with no key, and on a key that stands in no sentence; tests every number of LIMITS.md outside quotations,
dates, ids and bill numbers against the values of record.tsv; then plants faults, each of which must be refused by its own test
(the test's words are printed beside it). An exception stops the run and fails it; it is never counted as a fault refused.

Usage: python3 -I -B build/check.py      Prints one line per part and PASS or FAIL last; exit 0 only on PASS. Writes nothing.
"""
import copy
import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
TABLES = ['companies', 'company_filings', 'name_forms', 'bill_searches', 'bill_search_hits', 'ai_words', 'ai_passages', 'clients_naming',
          'clients_listed_apart', 'positions', 'associations', 'forum_filings', 'card', 'fixed_rows', 'ai_candidates', 'anthropic_bills',
          'like_names', 'like_name_searches', 'passage_rule_words', 'like_named_bill', 'descriptions', 'kind_rule_words', 'fourth_quarter_filings']
KEY = {'Anthropic': 'ant', 'OpenAI': 'oai', 'Google (and Alphabet)': 'goo', 'Microsoft': 'msf', 'Meta': 'met', 'Amazon': 'amz',
       'Apple': 'apl', 'IBM': 'ibm', 'xAI': 'xai', 'X Corp.': 'xco'}
FORMS = ['H.R. 9925', 'H.R.9925', 'HR 9925', 'HR9925', '9925 (any form)', 'FRONTIER Act', 'FRONTEIR', 'Frontier Risk Oversight', 'H.R. 9924', '9924']
LEFT_OUT = ['Nvidia', 'Oracle', 'Salesforce', 'Intel', 'Qualcomm', 'Adobe', 'Tesla', 'Palantir', 'SpaceX']
# a second route to the forms of the name, written here and not read from the tables: 9925 in any form, the short and long titles, the misprint
NAME_RX = re.compile(r'(?<!\d)9925(?!\d)|\bFRONTIER Act\b|\bFRONTEIR\b|Frontier Risk Oversight', re.I)
# step 3 of the association rule: the printed name, for a client whose filings print no description
NAME_RULE = re.compile(r'\b(ASSOCIATION|ALLIANCE|CHAMBER|COUNCIL|FEDERATION)\b')
SIX_RX = re.compile(r'\b(ANTHROPIC|OPENAI|GOOGLE|ALPHABET|MICROSOFT|META|FACEBOOK|AMAZON)\b', re.I)


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def load():
    T = {t: tsv(FOLDER / 'record' / f'{t}.tsv') for t in TABLES}
    T['record'] = tsv(FOLDER / 'record.tsv')
    T['elements'] = tsv(FOLDER / 'elements.tsv')
    T['limits'] = (FOLDER / 'LIMITS.md').read_text()
    T['claims'] = tsv(FOLDER / 'claims.tsv')
    return T


def rule_words(T):
    return {r['kind']: re.compile(r['pattern'], re.I if r['flags'] == 'i' else 0) for r in T['passage_rule_words']}


def near(item, a_rx, b_rx, n=6):
    toks = item.split()
    ai = [i for i in range(len(toks)) if (m := a_rx.search(' '.join(toks[i:i + 2]))) and m.start() == 0]
    sb = [i for i, x in enumerate(toks) if b_rx.search(x)]
    return any(abs(i - j) <= n for i in ai for j in sb)


def tier(W, item, own):
    """The rule of the passages, recomputed from the words of record/passage_rule_words.tsv."""
    if not W['ai'].search(item):
        return 0
    if W['tie'].search(item) or W['preempt'].search(item) or (W['bill'].search(item) and near(item, W['ai'], W['subject'])):
        return 1
    return 2 if own and W['tier2'].search(item) else 0


def passage_faults(T, co):
    """The drawn passage is the item the rule gives, a run of whole items, word for word in its issue area's text."""
    W = rule_words(T)
    bad = []
    cands = [x for x in T['ai_candidates'] if x['company'] == co]
    texts = {(w['filing_uuid'], w['activity']): w['text_whole_white_space_folded'] for w in T['ai_words'] if w['company'] == co}
    for x in cands:
        txt = texts.get((x['filing_uuid'], x['activity']), '')
        if txt[int(x['start']):int(x['end'])] != x['item_text']:
            bad.append(f'{co}: item {x["item"]} of issue area {x["activity"]} is not at its place in the text')
        if str(tier(W, x['item_text'], x['in_house_or_outside'] == 'in-house')) != x['tier']:
            bad.append(f'{co}: item {x["item"]} of issue area {x["activity"]}: tier {x["tier"]}, the rule gives another')
    pick = None
    for tr in ('1', '2'):
        pool = [x for x in cands if x['tier'] == tr]
        if pool:
            pick = min(pool, key=lambda x: (x['in_house_or_outside'] != 'in-house', x['dt_posted'], int(x['activity']), int(x['item'])))
            break
    chosen = [x for x in cands if x['chosen'] == 'yes']
    ps = [p for p in T['ai_passages'] if p['company'] == co and p['order'] == '1']
    if len(ps) != 1 or len(chosen) != 1 or chosen[0] is not pick:
        return bad + [f'{co}: the chosen item is not the one the rule gives']
    # the added line: an outside firm's tier-1 item on preemption, drawn after the first where the first does not speak of preemption
    want2 = None
    if not W['preempt'].search(pick['item_text']):
        extra = [x for x in cands if x['in_house_or_outside'] == 'outside firm' and x['tier'] == '1' and W['preempt'].search(x['item_text'])]
        if extra:
            want2 = min(extra, key=lambda x: (x['dt_posted'], int(x['activity']), int(x['item'])))
    chosen2 = [x for x in cands if x['chosen'] == 'yes, the added line']
    ps2 = [p for p in T['ai_passages'] if p['company'] == co and p['order'] == '2']
    if (want2 is None) != (not chosen2) or len(chosen2) > 1 or len(ps2) != len(chosen2) or (want2 is not None and chosen2[0] is not want2):
        return bad + [f'{co}: the added line of the rule is not applied as written']
    return bad + whole_items(T, W, co, ps[0], chosen[0], '') + (whole_items(T, W, co, ps2[0], chosen2[0], '2') if ps2 else [])


def whole_items(T, W, co, p, x, n):
    """One drawn passage: a run of whole items ending in the chosen one, word for word in its issue area's text, and whose report it is."""
    bad = []
    texts = {(w['filing_uuid'], w['activity']): w['text_whole_white_space_folded'] for w in T['ai_words'] if w['company'] == co}
    txt = texts[(x['filing_uuid'], x['activity'])]
    core = p['passage'].removeprefix('...').removesuffix('...')
    end = int(x['end'])
    span = txt[:end].rstrip(';,')
    starts = [int(x['start'])] + [m.start() for m in re.finditer(r'(?:^|(?<=; ))', txt[:int(x['start'])]) if W['no_legislation'].search(txt[m.start():int(x['start'])].strip().rstrip(';').strip())]
    if not any(core == span[s:] or core == span[s:].rstrip('.') for s in starts):
        bad.append(f'{co}: the passage is not a run of whole items ending in the chosen one, word for word')
    own = x['in_house_or_outside'] == 'in-house'
    whose = next(r['value'] for r in T['record'] if r['id'] == {'OpenAI': 'oai', 'Google (and Alphabet)': 'goo', 'Microsoft': 'msf', 'Meta': 'met', 'Amazon': 'amz'}[co] + f'.ai{n}_whose')
    drawn = next(r['value'] for r in T['record'] if r['id'] == {'OpenAI': 'oai', 'Google (and Alphabet)': 'goo', 'Microsoft': 'msf', 'Meta': 'met', 'Amazon': 'amz'}[co] + f'.ai{n}_passage')
    if drawn != p['passage']:
        bad.append(f'{co}: the drawn passage {n or 1} is not the passage of the table')
    if (own and whose != 'Its own report') or (not own and x['registrant'] not in whose):
        bad.append(f'{co}: whose report the passage is in is not said right')
    return bad


def recount(T):
    bad, n = [], 0
    R = {r['id']: r for r in T['record']}

    def eq(i, want, field='value'):
        nonlocal n
        n += 1
        if i not in R or str(R[i][field]) != str(want):
            bad.append(f'{i}: record {R.get(i, {}).get(field)!r}, recount {want!r}')
    # the 26 clients, a second route: the bill searches' own records
    hits = [h for h in T['bill_search_hits'] if h['filing_year'] == '2026' and h['filing_period'] == 'third_quarter' and h['filing_type'] != 'RR']
    ids = {h['client_id'] for h in hits}
    eq('N.clients', len(ids))
    eq('N.acts', len(hits))
    n += 1
    if ids != {c['client_id'] for c in T['clients_naming']}:
        bad.append('the clients of the bill searches differ from the table of clients')
    ant = [h for h in hits if h['client_id'] == '59201']
    n += 1
    if len(ant) != 2:
        bad.append(f'control: the forms find {len(ant)} of Anthropic\'s issue areas, not 2')
    # each company, from its filings one by one
    others = set()
    for c in T['companies']:
        k = KEY[c['company']]
        own = [f for f in T['company_filings'] if f['company'] == c['company']]
        eq(f'{k}.filings', len(own))
        eq(f'{k}.inhouse', sum(f['in_house_or_outside'] == 'in-house' for f in own))
        eq(f'{k}.outside', sum(f['in_house_or_outside'] == 'outside firm' for f in own))
        eq(f'{k}.acts', sum(int(f['activities']) for f in own))
        for form in FORMS:
            n += 1
            got = sum(int(f['acts_with ' + form]) for f in own)
            row = [x for x in T['name_forms'] if x['company'] == c['company'] and x['form'] == form]
            if len(row) != 1 or int(row[0]['activities_with_the_form']) != got:
                bad.append(f'name form {form!r} of {c["company"]}: table {row[0]["activities_with_the_form"] if row else None}, filings {got}')
        named = sum(int(f['acts_with 9925 (any form)']) + int(f['acts_with FRONTIER Act']) + int(f['acts_with FRONTEIR']) + int(f['acts_with Frontier Risk Oversight']) for f in own)
        want = 'yes' if named else ('no' if own else 'no third-quarter filing found')
        eq(f'{k}.names', want)
        if c['company'] != 'Anthropic':
            others |= {f['client_id'] for f in own}
            n += 1
            if want == 'yes':
                bad.append(f'{c["company"]}: a form of the name found in its filings')
        eq(f'{k}.firms', len({f['registrant'] for f in own if f['in_house_or_outside'] == 'outside firm'}))
        if want == 'no':
            words = [w for w in T['ai_words'] if w['company'] == c['company']]
            eq(f'{k}.ai_n', len(words))
        if want == 'no' and c['rule_A_forum_member'] == 'yes':
            n += 1
            bad += passage_faults(T, c['company'])
    n += 1
    if others & ids:
        bad.append('a client id of another company is among the clients that name the bill')
    # control rows of the forms
    anth = {x['form']: int(x['activities_with_the_form']) for x in T['name_forms'] if x['company'] == 'Anthropic'}
    n += 1
    if anth.get('H.R.9925') != 2 or anth.get('FRONTIER Act') != 2:
        bad.append('control: the forms do not find Anthropic\'s two issue areas in its own filings')
    # the rules
    members = [m.strip() for m in R['F.members']['value'].split(';')]
    eq('R.A_n', len(members))
    n += 1
    if sorted(members) != sorted(c['short_name'] for c in T['companies'] if c['rule_A_forum_member'] == 'yes'):
        bad.append('rule A: the Forum\'s members differ from the companies marked for rule A')
    if not all(m in R['F.sentence']['value'] for m in members):
        bad.append('rule A: a member is not in the Forum\'s sentence')
    eq('R.B_n', len([m for m in R['RB.list']['value'].split('; ') if m]))
    eq('R.A_naming', sum(c['names_the_bill'] == 'yes' for c in T['companies'] if c['rule_A_forum_member'] == 'yes'))
    eq('R.B_naming', sum(c['names_the_bill'] == 'yes' for c in T['companies']))
    # the Forum's own filings: every search of its name, and the control
    own = [f for f in T['forum_filings'] if not f['search'].startswith('fmf_control')]
    eq('FF.filings', sum(int(f['records_held']) for f in own))
    eq('FF.searches', len(own))
    n += 1
    if not any(f['search'].startswith('fmf_control') and int(f['records_held']) > 0 for f in T['forum_filings']):
        bad.append('the control search of the Forum returns nothing')
    n += 1
    if any(re.search(r'FRONTIER MODEL FORUM', c['client'], re.I) for c in T['clients_naming']):
        bad.append('the Forum is among the clients that named the bill')
    # associations and membership
    na = [c for c in T['clients_naming'] if c['association'].startswith('yes')]
    n += 1
    if len(na) != len(T['associations']):
        bad.append('the associations differ in number between the two tables')
    n += 1
    if {c['client_id'] for c in na} != {a['client_id'] for a in T['associations']}:
        bad.append('the associations differ between the two tables')
    eq('N.member_read', sum(a['result'] != 'membership not read' for a in T['associations']))
    # the association rule recomputed in its order: step 1 the word association in the description, step 2 the kind rule, step 3 the name
    kinds = [(r['kind'], re.compile(r['pattern'], re.I)) for r in sorted(T['kind_rule_words'], key=lambda r: int(r['order']))]
    D = {d['client_id']: d for d in T['descriptions']}
    got = {}
    for c in T['clients_naming']:
        d = D.get(c['client_id'])
        n += 1
        if d:
            kd = next((k for k, rx in kinds if rx.search(d['description_as_printed'])), 'other')
            if kd != d['kind_by_the_kind_rule']:
                bad.append(f'{c["client"]}: the kind rule gives {kd!r}, the table {d["kind_by_the_kind_rule"]!r}')
            want = 'yes, by its description' if re.search(r'\bassociation\b', d['description_as_printed'], re.I) or kd == 'trade or professional association' else 'no'
        else:
            want = 'yes, by its printed name' if NAME_RULE.search(c['client']) else 'unclear'
        got[c['client_id']] = want
        if c['association'] != want or (d and d['association'] != want):
            bad.append(f'{c["client"]}: the association rule gives {want!r}, the tables {c["association"]!r}')
    eq('N.assoc', sum(v.startswith('yes') for v in got.values()))
    eq('N.assoc_desc', sum(v == 'yes, by its description' for v in got.values()))
    eq('N.assoc_name', sum(v == 'yes, by its printed name' for v in got.values()))
    eq('N.unclear', sum(v == 'unclear' for v in got.values()))
    eq('N.desc', len(T['descriptions']))
    eq('N.desc_reg', sum(d['printed_where'].startswith('its registration') for d in T['descriptions']))
    n += 1
    if {d['client_id'] for d in T['descriptions']} - ids:
        bad.append('a description of a client that is not among the 26')
    aiic = next(a for a in T['associations'] if a['client'] == 'AI INTEGRATORS COUNCIL')
    eq('A.aiic_affiliated', len(aiic['affiliated_organizations_listed'].split('; ')))
    for a in T['associations']:
        n += 1
        if SIX_RX.search(a['affiliated_organizations_listed']) or a['affiliated_of_the_six'] != 'none':
            bad.append(f'{a["client"]}: an affiliated organization is one of the six, or the table says so')
    # the fourth quarter: the fixed row's api_count is the search's own, every filing it holds is in the table, none names the bill
    q4 = next(s for s in T['bill_searches'] if s['search'] == 's_frontier_word_fourth_quarter')
    n += 1
    m = re.search(r'api_count (\d+)', R['P.later']['source_words'])
    if not m or m.group(1) != q4['api_count'] or q4['api_count'] != q4['records_held'] or int(q4['api_count']) != len(T['fourth_quarter_filings']):
        bad.append(f'P.later: api_count {m.group(1) if m else None!r} in its row, the search {q4["api_count"]!r}, filings in the table {len(T["fourth_quarter_filings"])}')
    eq('P.later', f'none of {len(T["fourth_quarter_filings"])}')
    eq('P.q4_read', q4['first_page_read_utc'])
    for f in T['fourth_quarter_filings']:
        n += 1
        if f['filing_period'] != 'fourth_quarter' or NAME_RX.search(f['issue_text']) or f['activities_with_a_form_of_the_name'] != '0':
            bad.append(f'fourth quarter: {f["client"]} names the bill, or is not of the fourth quarter')
    n += 1
    if any(h['filing_period'] == 'fourth_quarter' for h in T['bill_search_hits']):
        bad.append('a fourth-quarter row among the bill searches\' records')
    # other counted rows: each company's in-house issue areas and those that carry 9925; the Forum's control; the bill searches
    for c in T['companies']:
        k = KEY[c['company']]
        own = [f for f in T['company_filings'] if f['company'] == c['company']]
        eq(f'{k}.acts_inhouse', sum(int(f['activities']) for f in own if f['in_house_or_outside'] == 'in-house'))
        eq(f'{k}.acts_naming', sum(int(f['acts_with 9925 (any form)']) for f in own))
    eq('FF.control', sum(int(f['records_held']) for f in T['forum_filings'] if f['search'].startswith('fmf_control')))
    eq('N.bill_searches', len(T['bill_searches']))
    eq('LNB.ant_areas_of', T['like_named_bill'][0]['anthropic_issue_areas_of_the_report'])
    pw = [c['position_words'] for c in T['clients_naming']]
    # the rest of the counted rows: the same counts in words, the outside firms' issue areas that name the bill, the like-name search, BSA's page
    eq('R.A_n_words', sum(c['rule_A_forum_member'] == 'yes' for c in T['companies']))
    eq('R.B_n_words', sum(c['rule_B_fixed_list'] == 'yes' for c in T['companies']))
    eq('R.B_nofiling', sum(not [f for f in T['company_filings'] if f['company'] == c['company']] for c in T['companies']))
    for c in T['companies']:
        k = KEY[c['company']]
        own = [f for f in T['company_filings'] if f['company'] == c['company']]
        eq(f'{k}.outside_words', sum(f['in_house_or_outside'] == 'outside firm' for f in own))
        eq(f'{k}.outside_naming', sum(int(f['acts_with 9925 (any form)']) + int(f['acts_with FRONTIER Act']) + int(f['acts_with Frontier Risk Oversight']) > 0 for f in own if f['in_house_or_outside'] == 'outside firm'))
    eq('N.opposed_words', sum(w.startswith('opposed:') for w in pw))
    eq('N.opposed_words_cap', sum(w.startswith('opposed:') for w in pw))
    eq('N.support_words', sum(bool(re.search(r'\bsupport', w, re.I)) for w in pw))
    eq('LS.bills', T['like_name_searches'][0]['searched_n'])
    eq('LS.found', T['like_name_searches'][0]['found'])
    eq('A.bsa_status', next(a['home_status'] for a in T['associations'] if a['client'] == 'BUSINESS SOFTWARE ALLIANCE'))
    WORDS = {0: 'none', 1: 'one', 2: 'two', 6: 'six', 10: 'ten'}  # a count printed in words is that count's word
    for i in ('R.A_n_words', 'R.B_n_words', 'N.opposed_words', 'N.opposed_words_cap', 'N.support_words'):
        n += 1
        if R[i]['printed'].lower() != WORDS.get(int(R[i]['value']), '?'):
            bad.append(f'{i}: printed {R[i]["printed"]!r} for {R[i]["value"]}')
    for c in T['companies']:
        i = KEY[c['company']] + '.outside_words'
        n += 1
        if R[i]['printed'] != f'{R[i]["value"]} outside firm' + ('' if R[i]['value'] == '1' else 's'):
            bad.append(f'{i}: printed {R[i]["printed"]!r} for {R[i]["value"]}')
    # positions
    pw = [c['position_words'] for c in T['clients_naming']]
    eq('N.opposed', sum(w.startswith('opposed:') for w in pw))
    eq('N.changes', sum(w.startswith('sought changes or provisions:') for w in pw))
    eq('N.support', sum(bool(re.search(r'\bsupport', w, re.I)) for w in pw))
    for p in T['positions']:
        n += 1
        if p['words_as_filed'] not in ' '.join(pw):
            bad.append(f'position of {p["client"]} not among the clients\' words')
    eq('N.only', sum(w == 'names the bill only' for w in pw))
    eq('N.like', len(T['like_names']))
    for ab in T['anthropic_bills']:
        n += 1
        if len(ab['numbers'].split()) != int(R['ant.bills_n']['value']) or len(set(ab['numbers'].split())) != len(ab['numbers'].split()):
            bad.append(f'Anthropic issue area {ab["activity"]}: {len(ab["numbers"].split())} bill numbers listed, record {R["ant.bills_n"]["value"]}')
    for ln in T['like_names']:
        n += 1
        if ln['why'] != 'a like name with no number; not counted' or ln['client_id'] in ids or re.search(r'(?<!\d)9925(?!\d)', ln['words_as_filed']):
            bad.append(f'like name of {ln["client"]}: its reason, or it is counted, or it prints the number')
    days = sorted(c['dt_posted'][:10] for c in T['clients_naming'])
    eq('N.posted_first', days[0])
    eq('N.posted_last', days[-1])
    # companies left out by rule B: none among the clients that named the bill
    for name in LEFT_OUT:
        n += 1
        if any(re.search(r'\b' + name + r'\b', c['client'], re.I) for c in T['clients_naming']):
            bad.append(f'{name} is among the clients that named the bill')
    # the like-named bill: its title holds no "frontier" (recomputed from the bill record's words), and the issue areas that name it
    lb = T['like_named_bill'][0]
    eq('LNB.ant_areas', len(lb['anthropic_issue_areas'].split()))
    eq('LNB.title', lb['title'])
    n += 1
    if lb['holds_the_word_frontier'] != ('yes' if re.search(r'frontier', lb['title'] + ' ' + lb['official_title'], re.I) else 'no'):
        bad.append('like_named_bill.tsv: holds_the_word_frontier is not what its title and official title say')
    return n, bad


def strings(T):
    bad = []
    R = {r['id']: r['printed'] for r in T['record']}
    cards = {c['element_id']: c for c in T['card']}
    for e in T['elements']:
        c = cards.get(e['element_id'])
        if not c:
            bad.append(f'{e["element_id"]}: no frame')
            continue
        parts = re.split(r'(\[\[[^\]]+\]\])', c['frame'])
        want = ''.join(R.get(p[2:-2], '\x00MISSING') if p.startswith('[[') else p for p in parts)
        if e['text'] != want or '\x00' in want:
            bad.append(f'{e["element_id"]}: text differs from its frame and the record')
        if int(e['length_chars']) != len(e['text']):
            bad.append(f'{e["element_id"]}: length')
        for i in [x.strip() for x in e['rests_on'].split(';') if x.strip()]:
            if i not in R:
                bad.append(f'{e["element_id"]}: rests on {i}, not in the record')
    return len(T['elements']), bad


REFUSED = [r'describe[sd]? (it|itself|them) as building', r'builds? AI models', r'the only AI company', r'the only one that lobbied',
           r'\bgifts?\b', r'\bdonat', r'\bcontribution', r'\bbecause\b', r'\bin order to\b', r'\bwants?\b', r'\bmotive', r'\bto win\b', r'\bfavou?r\b']


def words(T):
    """The card's word rules. The repository's own address is the one place its name may stand."""
    global REPO
    REPO = next(r['value'] for r in T['record'] if r['id'] == 'Q_REPO')
    bad, n = [], 0
    for e in T['elements']:
        for rx in REFUSED:
            n += 1
            if re.search(rx, e['text'].replace(REPO, ' '), re.I):
                bad.append(f'{e["element_id"]}: refused words /{rx}/')
        n += 1
        if re.search(r'\bsupport', e['text'], re.I) and 'A report need not state a position.' not in e['text']:
            bad.append(f'{e["element_id"]}: "support" without the sentence that a report need not state a position')
        n += 1
        counts_every_kind = all(re.search(x, e['text']) for x in (r'\bopposed\b', r'sought changes', r'supports', r'name it only'))
        if re.search(r'\boppos', e['text'], re.I) and not re.search(r'"[^"]*oppos[^"]*"', e['text']) and not counts_every_kind:
            bad.append(f'{e["element_id"]}: a position neither word for word nor in the sentence that counts every kind')
    lim = T['limits']
    for a in RULE_REASONS:  # the reasons of this folder's own rules, and the kind rule's names, are not words about a company
        lim = lim.replace(a, ' ')
    for rx in REFUSED[:4] + REFUSED[4:5] + REFUSED[6:]:
        n += 1
        if re.search(rx, lim.replace(REPO, ' '), re.I):
            bad.append(f'LIMITS.md: refused words /{rx}/')
    # no sentence says or implies that the other companies did not lobby on the bill or on its subject
    texts = [(e['element_id'], e['text']) for e in T['elements']] + [('LIMITS.md', lim)] + [('claims.tsv', c['sentence']) for c in T.get('claims', [])]
    for where, text in texts:
        n += 1
        for rx in NOT_LOBBIED:
            if re.search(rx, text, re.I):
                bad.append(f'{where}: says or implies that a company did not lobby on it /{rx}/')
    return n, bad


RULE_REASONS = ["because the sponsor's press release ties that framework to H.R. 9925", "because the sponsor's own sentence ties", 'because the cut splits', 'kind rule: builds AI models',
                'deciding: builds AI models']
NOT_LOBBIED = [r"\b(?:did|does|do)(?: not|n't) lobby", r'\bnot lobb(?:y|ied|ying)\b', r'\bnever lobb', r'\bno lobbying (?:on|about|for|over)\b',
               r'\bonly [^.]{0,60}\blobbied\b', r'\bnone of [^.]{0,60}\blobbied\b', r'\b(?:stayed|kept) (?:out|away|silent)', r'\bsilent on\b',
               r'\bignored the\b', r'\babsent from\b', r'\bonly [^.]{0,40}\b(?:worked|engaged|weighed in)\b', r'\bother (?:five|companies) (?:did|do)n?.?t\b']


def limits(T):
    """Every sentence of LIMITS.md that says every, only, none, most, largest or first is tested by a test of its own."""
    R = {r['id']: r for r in T['record']}
    C = {c['company']: c for c in T['companies']}
    hits = [h for h in T['bill_search_hits'] if h['filing_year'] == '2026' and h['filing_period'] == 'third_quarter' and h['filing_type'] != 'RR']
    tests = {
        'No lobbying filing was found under its name': lambda: all(f['records_held'] == '0' for f in T['forum_filings'] if not f['search'].startswith('fmf_control')),
        'Of the ten, only Anthropic': lambda: [c['company'] for c in T['companies'] if c['names_the_bill'] == 'yes'] == ['Anthropic'],
        'Of the six, only Anthropic': lambda: [c['company'] for c in T['companies'] if c['names_the_bill'] == 'yes' and c['rule_A_forum_member'] == 'yes'] == ['Anthropic'],
        'All six of the card are among the ten': lambda: all(c['rule_B_fixed_list'] == 'yes' for c in T['companies'] if c['rule_A_forum_member'] == 'yes'),
        'The forms found none of them in the filings of the nine': lambda: all(int(x['activities_with_the_form']) == 0 for x in T['name_forms'] if x['company'] not in ('Anthropic', 'every client of 2026 the bill searches returned')),
        'Every company of either rule but xAI has one in-house filing': lambda: all(c['in_house_filings'] == '1' for c in T['companies'] if c['company'] != 'xAI'),
        'Membership was not read for any of the': lambda: all(a['result'] == 'membership not read' for a in T['associations']),
        'None of the pages reached lists members by name': lambda: all(a['why'].startswith('the page its home page links') for a in T['associations'] if a['members_status'] == '200'),
        'the first was posted': lambda: R['N.posted_first']['printed'] in lim_text and R['N.posted_last']['printed'] in lim_text,
        'before the first search of the filings ran': lambda: R['RB.fixed']['value'] < R['RB.first_search']['value'],
        'lists each client name read for it as filed': lambda: all({x.split(':')[0] for x in c['client_names_read_as_filed'].split(' | ') if ':' in x} == {f['client_id'] for f in T['company_filings'] if f['company'] == c['company']} for c in T['companies']),
        'those subsidiaries are not named': lambda: 'VARIOUS SUBSIDIARIES' in R['met.filer']['value'] and all(f['affiliated_organizations'] == 'none listed' for f in T['company_filings'] if f['company'] == 'Meta'),
        'no filing of the third quarter of 2026 under the client names': lambda: not any(f['company'] == 'xAI' for f in T['company_filings']) and C['xAI']['filings_read'] == '0',
        'a name with none of those words': lambda: all(not re.search(r'\b(ASSOCIATION|ALLIANCE|CHAMBER|COUNCIL|FEDERATION)\b', c['client']) for c in T['clients_naming'] if c['association'] == 'unclear'),
        'every 2026 filing whatever its client': lambda: any(s['search'] == 's_hr9925_dots' for s in T['bill_searches']) and all('client' not in s['what_it_asks_for'] for s in T['bill_searches']),
        'Only client names that hold the company': lambda: all(any(re.sub(r'_(any|period|20\d\d).*$', '', w).replace('_', ' ') in f['client'].lower() for w in re.findall(r'fx_([a-z_0-9]+)', C[f['company']]['client_name_searches'])) for f in T['company_filings']),
        'by its printed name, one of the other five companies': lambda: not any(re.search(r'\b(OPENAI|GOOGLE|ALPHABET|MICROSOFT|META|FACEBOOK|AMAZON)\b', c['client'], re.I) for c in T['clients_naming']),
        'None of the reports of its': lambda: R['ant.outside_naming']['value'] == '0' and R['ant.firms']['value'] == str(len({f['registrant'] for f in T['company_filings'] if f['company'] == 'Anthropic' and f['in_house_or_outside'] == 'outside firm'})),
        'was not established': lambda: T['like_name_searches'][0]['found'] == '0' and T['like_name_searches'][1]['found'] == '0' and T['like_name_searches'][2]['found'] == '1' and any(r['where'].startswith('every 2026 filing') and r['which'] == 'OPENAI OPCO, LLC' for r in T['like_name_searches']),
        'applied by script to every third-quarter issue area': lambda: all(p['activities_read'] == C[p['company']]['activities_read'] for p in T['ai_passages']),
        'the company\'s own report comes first': lambda: not any(passage_faults(T, p['company']) for p in T['ai_passages']),
        'Each passage is one or more whole items': lambda: not any(passage_faults(T, p['company']) for p in T['ai_passages']),
        'the rule puts the company\'s own report first': lambda: any(x['company'].startswith('Google') and x['tier'] == '1' and x['in_house_or_outside'] == 'outside firm' for x in T['ai_candidates']) and next(x for x in T['ai_candidates'] if x['company'].startswith('Google') and x['chosen'] == 'yes')['in_house_or_outside'] == 'in-house',
        'The added line of the rule': lambda: [p['company'] for p in T['ai_passages'] if p['order'] == '2'] == ['Google (and Alphabet)'] and not any(passage_faults(T, p['company']) for p in T['ai_passages']),
        'A bill of a like name exists': lambda: T['like_named_bill'][0]['holds_the_word_frontier'] == 'no' and R['LNB.bill']['value'] == T['like_named_bill'][0]['bill'] and R['LNB.ant_areas']['value'] == T['like_named_bill'][0]['anthropic_issue_areas_naming_it'] == str(len(T['like_named_bill'][0]['anthropic_issue_areas'].split())),
        'the Uniform Law Commission, number only': lambda: all(c['how_the_bill_is_named'] == 'number only' for c in T['clients_naming'] if c['client_id'] in ('201038', '176236')),
        'No filing read lists any other organization': lambda: all(f['affiliated_organizations'] == 'none listed' for f in T['company_filings']),
        'neither names the bill': lambda: len(T['fourth_quarter_filings']) == 2 and not any(NAME_RX.search(f['issue_text']) for f in T['fourth_quarter_filings']) and not any(h['filing_period'] == 'fourth_quarter' for h in T['bill_search_hits']),
        'a script applies to every issue area': lambda: all(p['activities_read'] == C[p['company']]['activities_read'] for p in T['ai_passages']),
        'have no control of their own': lambda: [f['what_it_asks_for'] for f in T['forum_filings'] if f['search'].startswith('fmf_control')] == ['the control: client name `frontier`, 2026'] and any('every year' in f['what_it_asks_for'] for f in T['forum_filings']) and all(f['what_it_asks_for'].endswith(', 2026') for f in T['forum_filings'] if f['what_it_asks_for'].startswith('registrant')),
        'None of these nine is among the': lambda: len(LEFT_OUT) == 9 and not any(re.search(r'\b' + x + r'\b', c['client'], re.I) for x in LEFT_OUT for c in T['clients_naming']),
        'failing that, the most general words': lambda: not any(passage_faults(T, p['company']) for p in T['ai_passages']),
        'The first kind, in the rule': lambda: {'ai', 'bill', 'subject', 'preempt', 'tie'} <= set(rule_words(T)) and not any(passage_faults(T, p['company']) for p in T['ai_passages']),
        'also counts as the first kind': lambda: tie_only(T),
        'but none of the subject words': lambda: (lambda W, x: x['tier'] != '1' and W['ai'].search(x['item_text']) and W['bill'].search(x['item_text']) and not W['subject'].search(x['item_text']))(rule_words(T), next(x for x in T['ai_candidates'] if 'AI Foundation Model and Transparency Act' in x['item_text'])),
        'the first that matches deciding': lambda: all(next((r['kind'] for r in sorted(T['kind_rule_words'], key=lambda r: int(r['order'])) if re.search(r['pattern'], d['description_as_printed'], re.I)), 'other') == d['kind_by_the_kind_rule'] for d in T['descriptions']),
        'step 1 reads the word association first': lambda: [(d['kind_by_the_kind_rule'], d['association']) for d in T['descriptions'] if d['client'].startswith('UNIFORM LAW COMMISSION')] == [('advocacy, policy or other nonprofit group', 'yes, by its description')],
        'none of them one of the six companies of the card': lambda: all(a['affiliated_of_the_six'] == 'none' and not SIX_RX.search(a['affiliated_organizations_listed']) for a in T['associations']),
        'none says it supports it': lambda: R['N.support']['value'] == '0' and int(R['N.opposed']['value']) + int(R['N.changes']['value']) + int(R['N.only']['value']) == int(R['N.clients']['value']),
    }
    lim_text = T['limits']
    bad, n = [], 0
    for k in UNTESTED:
        if k not in lim_text:
            bad.append(f'LIMITS: the sentence listed as not tested is not there: {k!r}')
    sentences = [s.strip() for s in re.split(r'(?<=[.:])\s+(?=[A-Z"(])|\n', re.sub(r'"[^"\n]*"', '"Q"', lim_text)) if s.strip()]
    used = set()
    for s in sentences:  # a sentence a test's key stands in is tested; one with a word of the six and no key is a fault
        if s.startswith('#'):
            continue
        keys = [k for k in tests if k.lower() in s.lower()]
        if not keys:
            if re.search(r'\b(every|only|none|most|largest|first)\b', s, re.I) and not any(k in s for k in UNTESTED):
                n += 1
                bad.append(f'LIMITS sentence with no test: {s[:90]!r}')
            continue
        for k in keys:
            n += 1
            used.add(k)
            if not tests[k]():
                bad.append(f'LIMITS sentence fails its test ({k}): {s[:90]!r}')
    for k in tests:
        if k not in used:
            bad.append(f'LIMITS test with no sentence: {k!r}')
    # every number of LIMITS.md outside quotations, bill numbers, ids, times and days is a value of record.tsv
    vals = set()
    for r in T['record']:
        vals |= set(re.findall(r'\d+', r['value'] + ' ' + r['printed']))
    printed = ' | '.join(x['printed_lines'] for x in T['ai_passages'])
    for m in re.finditer(r'printed line (\d+ of \d+)', lim_text):  # the printed lines of a passage, from record/ai_passages.tsv
        n += 1
        if f'line {m.group(1)}' not in printed:
            bad.append(f'LIMITS printed line {m.group(1)} is no printed line of record/ai_passages.tsv')
    body = re.sub(r'"[^"\n]*"|`[^`]*`|\b(H\.R\.|S\.)\s?\d+|\b20\d\d\b|\b\d{1,2}:\d\d\b|[0-9a-f]{8}-[0-9a-f-]{27}|\b(Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? \d{1,2}\b|\bSec(tion)?\.? \d+|\(\w\)|\bQ\d\b|\bid \d+|\bissue areas? \d+|\bitems? \d+(?:-\d+)? of \d+|[0-9]{2}:[0-9]{2}:[0-9]{2}Z?|\b501\(c\)|printed line \d+ of \d+', ' ', lim_text)
    for num in re.findall(r'(?<![\w.])\d+(?![\w.])', body):
        n += 1
        if num not in vals and num not in ('12', '0', '1', '2', '3', '4', '5', '9925', '9924'):
            bad.append(f'LIMITS number {num} is no value of record.tsv')
    return n, bad


UNTESTED = {  # sentences of LIMITS.md with one of the words that no table of this folder can test, and why
    'The rule was written after the filings had been read': 'the order in which the work was done; no table of this folder records when the rule was written',
}


def tie_only(T):
    """Google's chosen item is the first kind by the name the sponsor ties to the bill, and by nothing else of the rule."""
    W = rule_words(T)
    x = next(x for x in T['ai_candidates'] if x['company'].startswith('Google') and x['chosen'] == 'yes')
    t = x['item_text']
    return x['tier'] == '1' and bool(W['tie'].search(t)) and not W['preempt'].search(t) and not (W['bill'].search(t) and near(t, W['ai'], W['subject']))


def run(T):
    """The four parts. An exception is not caught here: it stops the run, which then fails (see main)."""
    out = []
    for name, f in (('recount', recount), ('strings', strings), ('words', words), ('limits', limits)):
        n, bad = f(T)
        out.append((name, n, bad))
    return out


def plant(T):
    """Each planted fault names the test that must refuse it: the part, and words of that test's fault line."""
    P = []

    def p(label, part, words, fn):
        U = copy.deepcopy(T)
        fn(U)
        P.append((label, part, words, U))

    def rec(i):
        return lambda U: next(r for r in U['record'] if r['id'] == i)

    def el(i):
        return lambda U: next(e for e in U['elements'] if e['element_id'] == i)
    p('the count of clients changed', 'recount', 'N.clients:', lambda U: rec('N.clients')(U).update(value='27'))
    p('a bill-search hit of Anthropic dropped', 'recount', "control: the forms find 1 of Anthropic's", lambda U: U['bill_search_hits'].remove(next(h for h in U['bill_search_hits'] if h['client_id'] == '59201')))
    p("a company's filing given a form of the name", 'recount', 'Meta: a form of the name found in its filings', lambda U: next(f for f in U['company_filings'] if f['company'] == 'Meta').update({'acts_with 9925 (any form)': '1'}))
    p('an in-house filing called outside', 'recount', 'goo.inhouse:', lambda U: next(f for f in U['company_filings'] if f['company'] == 'Google (and Alphabet)' and f['in_house_or_outside'] == 'in-house').update(in_house_or_outside='outside firm'))
    p('a name-form count changed', 'recount', "name form 'HR 9925' of Apple", lambda U: next(x for x in U['name_forms'] if x['company'] == 'Apple' and x['form'] == 'HR 9925').update(activities_with_the_form='1'))
    p('the control row of Anthropic emptied', 'recount', "control: the forms do not find Anthropic's", lambda U: [x.update(activities_with_the_form='0') for x in U['name_forms'] if x['company'] == 'Anthropic'])
    p('a passage changed by one letter', 'recount', 'Meta: the passage is not a run of whole items', lambda U: next(x for x in U['ai_passages'] if x['company'] == 'Meta').update(passage=next(x for x in U['ai_passages'] if x['company'] == 'Meta')['passage'].replace('preemption', 'premption')))
    p('a passage cut inside its item', 'recount', 'Amazon: the passage is not a run of whole items', lambda U: next(x for x in U['ai_passages'] if x['company'] == 'Amazon').update(passage='...incident reporting, and artificial intelligence...'))
    p('the chosen item moved to an outside firm', 'recount', 'Google (and Alphabet): the chosen item is not the one the rule gives', lambda U: [x.update(chosen='yes' if x['registrant'] == 'RYAN COSTELLO STRATEGIES' else ('no' if x['company'] == 'Google (and Alphabet)' else x['chosen'])) for x in U['ai_candidates']])
    p("the added line dropped (Google's second passage gone)", 'recount', 'Google (and Alphabet): the added line of the rule is not applied', lambda U: (U['ai_passages'].remove(next(x for x in U['ai_passages'] if x['order'] == '2')), [x.update(chosen='no') for x in U['ai_candidates'] if x['chosen'] == 'yes, the added line']))
    p('the added line applied where the first passage speaks of preemption (Meta)', 'recount', 'Meta: the added line of the rule is not applied', lambda U: U['ai_passages'].append(dict(next(x for x in U['ai_passages'] if x['company'] == 'Meta'), order='2')))
    p('the second passage changed by one letter', 'recount', 'Google (and Alphabet): the passage is not a run of whole items', lambda U: next(x for x in U['ai_passages'] if x['order'] == '2').update(passage=next(x for x in U['ai_passages'] if x['order'] == '2')['passage'].replace('preemption', 'premption')))
    p('the second passage drawn not as the table holds it', 'recount', 'the drawn passage 2 is not the passage of the table', lambda U: rec('goo.ai2_passage')(U).update(value='Advocate for Artificial Intelligence...'))
    p('the like-named bill said to hold the word frontier', 'recount', 'holds_the_word_frontier is not what', lambda U: U['like_named_bill'][0].update(holds_the_word_frontier='yes'))
    p('a tier changed', 'recount', 'Meta: item 2 of issue area 2: tier 2, the rule gives another', lambda U: next(x for x in U['ai_candidates'] if x['tier'] == '1' and x['company'] == 'Meta').update(tier='2'))
    p('an outside passage said to be its own', 'recount', 'Microsoft: whose report the passage is in', lambda U: rec('msf.ai_whose')(U).update(value='Its own report'))
    p("Microsoft's firms said equal to its filings", 'recount', 'msf.firms:', lambda U: rec('msf.firms')(U).update(value='20'))
    p('a like name counted', 'recount', 'like name of OPENAI OPCO', lambda U: U['like_names'][0].update(why='names a different act'))
    p('a sentence that says the others did not lobby (card)', 'words', 'u.general: says or implies that a company did not lobby', lambda U: el('u.general')(U).update(text='The other five did not lobby on the bill.'))
    p('a sentence that implies it (LIMITS)', 'words', 'LIMITS.md: says or implies that a company did not lobby', lambda U: U.update(limits=U['limits'] + '\n- Of the six, only Anthropic lobbied on AI safety.\n'))
    p('a sentence that implies it (claims)', 'words', 'claims.tsv: says or implies that a company did not lobby', lambda U: U['claims'][0].update(sentence='None of the other members lobbied on the bill.'))
    p('a position outside quotation marks without the other kinds', 'words', 'u.pos: a position neither word for word', lambda U: el('u.pos')(U).update(text='A report need not state a position. Two opposed the bill.'))
    p('a position not word for word', 'recount', 'position of GUARDRAILS ACTION', lambda U: U['positions'][0].update(words_as_filed=U['positions'][0]['words_as_filed'].replace('opposed', 'against')))
    p('a support count planted', 'recount', 'N.support:', lambda U: rec('N.support')(U).update(value='1'))
    p('a sought-changes count planted', 'recount', 'N.changes:', lambda U: rec('N.changes')(U).update(value='3'))
    p('an association read as a member list', 'recount', 'N.member_read:', lambda U: U['associations'][0].update(result='member list read'))
    p('a drawn text changed', 'strings', 'u.all: text differs from its frame', lambda U: el('u.all')(U).update(text=el('u.all')(U)['text'].replace('26', '27')))
    p('the refused sentence planted', 'words', 'u.general: refused words /describe', lambda U: el('u.general')(U).update(text='Anthropic is the only one whose filings describe it as building AI models.'))
    p('a gift on the card', 'words', 'u.assoc: refused words /\\bgifts', lambda U: el('u.assoc')(U).update(text='A company may also give gifts.'))
    p('"no report says support" without its sentence', 'words', 'u.pos: "support" without the sentence', lambda U: el('u.pos')(U).update(text='No report says it supports the bill.'))
    p('a LIMITS number changed', 'limits', 'LIMITS number 977 is no value', lambda U: U.update(limits=U['limits'].replace('26 clients', '977 clients', 1)))
    p('a LIMITS printed line changed', 'limits', 'LIMITS printed line 23 of 29', lambda U: U.update(limits=U['limits'].replace('printed line 24 of 29', 'printed line 23 of 29', 1)))
    p('a LIMITS only-sentence with no test', 'limits', 'LIMITS sentence with no test', lambda U: U.update(limits=U['limits'] + '\n- Only Anthropic named the bill twice.\n'))
    p('a LIMITS test whose sentence is gone', 'limits', "LIMITS test with no sentence: 'neither names the bill'", lambda U: U.update(limits=U['limits'].replace('neither names the bill', 'no one of them prints the bill', 1)))
    p('a Forum member dropped from the rule', 'recount', "rule A: the Forum's members differ", lambda U: next(c for c in U['companies'] if c['company'] == 'Amazon').update(rule_A_forum_member='no'))
    p('a filing of the Forum planted', 'recount', 'FF.filings:', lambda U: U['forum_filings'][0].update(records_held='1', filings_of_the_forum='1'))
    p('a left-out company among the clients', 'recount', 'Nvidia is among the clients', lambda U: U['clients_naming'][0].update(client='NVIDIA CORPORATION'))
    p('a motive word planted', 'words', 'u.general: refused words /\\bbecause', lambda U: el('u.general')(U).update(text='Anthropic named it because it wants the bill.'))
    p('"api_count 0" planted in the fixed row of the fourth quarter', 'recount', 'P.later: api_count', lambda U: rec('P.later')(U).update(source_words=rec('P.later')(U)['source_words'].replace('api_count 2', 'api_count 0')))
    p("the fourth-quarter search's own api_count changed", 'recount', 'P.later: api_count', lambda U: next(x for x in U['bill_searches'] if x['search'] == 's_frontier_word_fourth_quarter').update(api_count='3'))
    p('a fourth-quarter filing given the bill', 'recount', 'fourth quarter: SPACE FRONTIER FOUNDATION names the bill', lambda U: U['fourth_quarter_filings'][1].update(issue_text=U['fourth_quarter_filings'][1]['issue_text'] + ' | H.R. 9925'))
    p('the time the fourth-quarter search was read changed', 'recount', 'P.q4_read:', lambda U: rec('P.q4_read')(U).update(value='2026-12-09T00:23:35Z'))
    p('an association by the description called not one', 'recount', 'the association rule gives', lambda U: next(c for c in U['clients_naming'] if c['client'].startswith('UNIFORM LAW')).update(association='no'))
    p('a kind changed in the descriptions', 'recount', 'FEDEX CORPORATION: the kind rule gives', lambda U: next(d for d in U['descriptions'] if d['client'].startswith('FEDEX')).update(kind_by_the_kind_rule='cloud or chips'))
    p('the kind rule reordered (association before nonprofit)', 'recount', "the kind rule gives 'trade or professional association', the table 'advocacy", lambda U: next(r for r in U['kind_rule_words'] if r['kind'].startswith('trade')).update(order='0'))
    p('an affiliated organization of the six planted', 'recount', 'SOFTWARE & INFORMATION INDUSTRY ASSOCIATION: an affiliated organization', lambda U: next(a for a in U['associations'] if a['client'].startswith('SOFTWARE')).update(affiliated_organizations_listed='GOOGLE LLC'))
    p('a count of associations by name changed', 'recount', 'N.assoc_name:', lambda U: rec('N.assoc_name')(U).update(value='5'))
    return P


def refused_by(T, part, words):
    """(refused by its own test, what refused it). An exception is not a refusal."""
    try:
        res = run(T)
    except Exception as x:
        return False, f'an exception, not a refusal: {type(x).__name__}: {x}'
    hits = [b for name, _, bad in res if name == part for b in bad if words in b]
    if hits:
        return True, f'{part}: {hits[0][:100]}'
    other = [f'{name}: {b[:80]}' for name, _, bad in res for b in bad]
    return False, 'not by its own test' + (f'; refused elsewhere: {other[0]}' if other else '; refused by nothing')


def main():
    T = load()
    ok = True
    try:
        res = run(T)
    except Exception as x:  # a broken table or a crash fails the run; it is never counted as a fault caught
        print(f'the run stopped on an exception: {type(x).__name__}: {x}')
        print('check: FAIL')
        sys.exit(1)
    for name, n, bad in res:
        print(f'{name}: {n} items, {len(bad)} faults')
        for b in bad:
            print('  FAULT', b)
        ok &= not bad
    P = plant(T)
    caught = 0
    for label, part, words, U in P:
        yes, why = refused_by(U, part, words)
        caught += yes
        print(f'  planted: {label}: ' + ('refused by ' + why if yes else 'NOT REFUSED: ' + why))
    print(f'planted faults: {caught} of {len(P)} refused, each by its own test')
    # the control: a table missing a column makes the run stop on an exception, and that is not a refusal
    U = copy.deepcopy(T)
    for r in U['descriptions']:
        r.pop('kind_by_the_kind_rule')
    yes, why = refused_by(U, 'recount', 'the kind rule gives')
    print(f'control: a column taken out of record/descriptions.tsv: {why}')
    ok &= caught == len(P) and not yes and why.startswith('an exception')
    print('check: ' + ('PASS' if ok else 'FAIL'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
