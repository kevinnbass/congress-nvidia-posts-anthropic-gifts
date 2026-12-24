#!/usr/bin/env python3
"""Copies the sources of this entry into record/ and strips folder paths of the machine they were saved on.
Run once by the maker of the entry; a reader does not need it (record/ is held here whole).
  python3 -I -B build/collect.py PF1_FOLDER STATIONS_FOLDER LIBRARIES_FOLDER FEC_AND_BALLOT_FOLDER READINGS_OF_DEC_19 READINGS_OF_DEC_24 CONTROL_READING.json"""
import csv, hashlib, json, os, re, sys, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
REC = os.path.join(ROOT, 'record')
PF1, FCC, LIB, WHO, R19, R24, CONTROL = sys.argv[1:8]
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
src = []


def rows(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def put(rel, cols, rs):
    p = os.path.join(REC, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rs:
            f.write('\t'.join(re.sub(r'[\t\r\n]+', ' ', str(r.get(c, '') or '')) for c in cols) + '\n')


def clean(v):
    v = (v or '').replace('asked for the video: ', '')
    return re.sub(r'/(?:mnt|home|vault|staging)/\S*/([^/\s]+)', r'\1', v)


def flat(o):
    if isinstance(o, str):
        return [o]
    return [x for y in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else []) for x in flat(y)]


def table(folder, name, rel, what, drop=()):
    rs = rows(os.path.join(folder, name))
    cols = [c for c in rs[0] if c not in drop]
    put(rel, cols, [{c: clean(r[c]) for c in cols} for r in rs])
    src.append(dict(file='record/' + rel, what=what, rows=len(rs), sha256_of_the_file_copied=sha(os.path.join(folder, name))))


T1 = os.path.join(PF1, 'tables')
was = 'PF1 of this repository, its table of the same name, unchanged'
for n in ('ads', 'members_named', 'google_creatives_own_account', 'google_creatives_under_other_accounts', 'meta_ads', 'fec_notice', 'tv_documents', 'missouri_documents',
          'tv_by_label', 'tv_invoice_added_dec18', 'label_to_member', 'closing_frames', 'dollars_by_medium', 'subject_rule_matches'):
    table(T1, n + '.tsv', f'pf1/{n}.tsv', was)
table(FCC, 'tv_buys.tsv', 'stations/tv_buys.tsv', "the stations' buys outside Missouri, read again Dec. 24, 2026 (UTC)", ('helper',))
table(FCC, 'documents_new.tsv', 'stations/documents_new.tsv', 'the one station paper not in PF1')
table(FCC, 'banks.tsv', 'stations/banks.tsv', 'every Indiana paper of the Banks buys')
table(FCC, 'orders_without_invoice_checked.tsv', 'stations/orders_without_invoice_checked.tsv', "each order with no invoice, looked for again in the index")
table(FCC, 'stations_looked_at.tsv', 'stations/stations_looked_at.tsv', "268 stations' pages in the index: the sponsor's rows, and other issue sponsors as a control")
ids = set()
for f in glob.glob(os.path.join(FCC, 'pages/cha/pfa-*.html')):
    ids |= set(re.findall(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', open(f, encoding='utf-8', errors='replace').read()))
put('stations/index_document_ids.tsv', ['document_id'], [dict(document_id=x) for x in sorted(ids)])
src.append(dict(file='record/stations/index_document_ids.tsv', what="every document id on the index's pages of this sponsor, saved Dec. 24, 2026 (UTC); capitolhillaccess.com, a third party", rows=len(ids), sha256_of_the_file_copied=''))
table(LIB, 'google.tsv', 'libraries/google.tsv', "Google's political ads export, updated Dec. 23, 2026: the creatives that name a member")
table(LIB, 'films.tsv', 'libraries/films.tsv', 'the saved films: address, length, sha256', ('state', 'file'))
table(LIB, 'printed_words.tsv', 'libraries/printed_words.tsv', "words of the ads as others print them; the one text ad", ('file',))
table(LIB, 'who_paid.tsv', 'libraries/who_paid.tsv', 'the paid-for lines and the names on the station papers')
for n, w in (('ballot.tsv', 'the 2026 ballot, each row with its pages'), ('fec_lines.tsv', "the sponsor's one FEC filing"), ('super_pacs.tsv', "the three super PACs' independent expenditures"), ('double.tsv', 'the search for a dollar counted twice')):
    table(WHO, n, 'fec_and_ballot/' + n, w)
f = {r[0]: r for r in csv.reader(open(os.path.join(WHO, 'fetch.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)}
used = ' '.join(r['sources'] for r in rows(os.path.join(WHO, 'ballot.tsv')))
put('fec_and_ballot/pages_read.tsv', ['page', 'address', 'fetched_utc', 'bytes', 'sha256'],
    [dict(zip(['page', 'address', 'fetched_utc', 'bytes', 'sha256'], r)) for r in f.values() if len(r) >= 5 and (r[1] in used or r[0].startswith('fec-2026dates'))])
src.append(dict(file='record/fec_and_ballot/pages_read.tsv', what='the official and press pages behind the ballot rows, with time and sha256', rows='', sha256_of_the_file_copied=''))
# the readings
wanted = [r['item'][6:] for r in rows(os.path.join(T1, 'ads.tsv')) if r['item'].startswith('video')]
out = []
for v in wanted:
    p = os.path.join(R24 if os.path.exists(os.path.join(R24, v + '.json')) else R19, v + '.json')
    d = json.load(open(p, encoding='utf-8'))
    ok = lambda k: d[k]['answer']
    day = '2026-12-24' if p.startswith(R24) else '2026-12-19'
    r = dict(video=v, reader='Gemini 3.8 Flash (model as served: gemini-3.8-flash)', read_day_utc=day, film_sha256=d['open_1']['saved_sha256'],
             spoken_reading_1=' '.join(t['words'] for t in ok('open_1')['turns']), spoken_reading_2=ok('open_2')['text'],
             screen_reading_1=' | '.join(re.sub(r'\s+', ' ', x) for x in flat(ok('screen'))), screen_reading_2='', closing_card_reading_2='', answers_sha256=sha(p))
    if 'screen_2' in d:
        a = ok('screen_2')
        r['screen_reading_2'] = ' | '.join(re.sub(r'\s+', ' ', x) for x in flat(a))
        k = [k for k in a if 'card' in k][0]
        r['closing_card_reading_2'] = ' / '.join(x if isinstance(x, str) else x.get('text', '') for x in a[k])
    out.append(r)
put('readings/films_read.tsv', list(out[0]), out)
src.append(dict(file='record/readings/films_read.tsv', what='every film of the sponsor that names a member: its spoken words read twice, its screen text read twice (the two films of Dec. 24: once)', rows=len(out), sha256_of_the_file_copied=''))
c = json.load(open(CONTROL, encoding='utf-8'))
put('readings/control_film.tsv', ['video', 'sponsor', 'title', 'reader', 'spoken', 'screen_reader', 'screen', 'answers_sha256', 'address'],
    [dict(video='fMVIIPiEn00', sponsor='Defending Our Values PAC (a super PAC)', title='safe 30 sec', reader='faster-whisper, a speech-recognition program, Nov. 27, 2026', spoken=' '.join(t['text'] for t in c),
          screen_reader='Claude Opus 5.6, an AI model, from one frame every two seconds, Dec. 24, 2026',
          screen='Trump Endorsed / Carlos De La Cruz / for Congress / VOTE MAY 26TH / DEFENDING OUR VALUES PAC IS RESPONSIBLE FOR THE CONTENT OF THIS MESSAGE. PAID FOR BY DEFENDING OUR VALUES PAC. NOT AUTHORIZED BY ANY CANDIDATE OR CANDIDATE\'S COMMITTEE. WWW.DEFENDINGVALUESPAC.COM',
          answers_sha256=sha(CONTROL), address='https://www.youtube.com/watch?v=fMVIIPiEn00')])
src.append(dict(file='record/readings/control_film.tsv', what='the control: a saved ad of a super PAC that asks for a vote', rows=1, sha256_of_the_file_copied=''))
put('readings/other_cuts_looked_at.tsv', ['video', 'member', 'how_it_differs', 'reader', 'screen'], [
    dict(video='6SpoRiQKCGQ', member='Byron Donalds', how_it_differs='same sound to the byte as twHM9DlQaDg, another cut of the picture', reader='Claude Opus 5.6, an AI model, from one frame every two seconds, Dec. 24, 2026',
         screen='We look out for each other / We look out for our children / POLITICO "Republicans... creating safeguards" on Artificial Intelligence June 2, 2026 / NEW FEDERAL LAWS COULD STOP FLORIDA FROM PROTECTING US FROM ARTIFICIAL INTELLIGENCE / Byron Donalds agrees / "I think that the states do need to lead when it comes to setting a regulatory framework." - Byron Donalds MIAMI HERALD, 6/1/26 / Call Congressman Donalds: (202) 225-2536 Tell Him to Keep Standing with Florida / Tell Him to Keep Standing Against Washington Overreach / PAID FOR BY PUBLIC FIRST ACTION. WWW.PUBLICFIRSTACTION.US; signs in the picture: TRUMP WILL FIX IT'),
    dict(video='8H2DXN3tOys', member='Nathaniel Moran', how_it_differs='same sound to the byte as 52TSa714nAo, another cut of the picture', reader='Claude Opus 5.6, an AI model, from one frame every two seconds, Dec. 24, 2026',
         screen='LEADERS WHO WILL PUT AMERICANS AHEAD OF BIG TECH / AS AI GROWS MORE POWERFUL / FOX51.com / US Lawmaker Proposes bill to require AI companies to report critical incidents / NATHANIEL MORAN / NO TECHNOLOGY SHOULD BE MORE POWERFUL / THANK CONGRESSMAN NATHANIEL MORAN FOR PUTTING AMERICANS FIRST WITH H.R. 9477 THE AI INCIDENT REPORTING ACT (202) 225-3035 / PAID FOR BY PUBLIC FIRST ACTION. WWW.PUBLICFIRSTACTION.US')])
src.append(dict(file='record/readings/other_cuts_looked_at.tsv', what="two more cuts of films already read, whose picture differs", rows=2, sha256_of_the_file_copied=''))
put('SOURCES_COPIED.tsv', ['file', 'what', 'rows', 'sha256_of_the_file_copied'], src)
print(len(src), 'files in record/;', len(ids), 'ids in the index;', len(out), 'films')
