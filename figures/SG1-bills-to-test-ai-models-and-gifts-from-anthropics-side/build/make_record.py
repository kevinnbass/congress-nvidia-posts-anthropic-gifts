#!/usr/bin/env python3
"""Make record/x_post_2134151355094782252.tsv (a one-row table of Elon Musk's reply, its own fields) and
record/pages.tsv (one row for Anthropic's page: address, title, date, time read, sha256, the two sentences quoted)
from the saved reader answer and the saved page. Neither saved file is held in this entry; each is named by its sha256
and this script refuses another.

    python3 -I build/make_record.py --post PATH/TO/reader_answer.json --page PATH/TO/saved_page.html

Tables are plain tab-separated text without quoting.
"""
import datetime as dt, hashlib, html, json, os, re, sys
from zoneinfo import ZoneInfo
HERE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
POST_SHA = 'b5f59068ba739a19f8890ff85d6008552522a242848e80776333e3344634ee74'
PAGE_SHA = '5b305a6c1b8b9bd4e36080be3a810126594ccbc5fd652d19e4c3d766db2fac94'
S1 = 'These steps are voluntary.'
S2 = ('We would prefer them not to be: we support laws that would apply to every frontier developer, including us, with '
      'waiting periods of perhaps 60–90 days and government power to block training runs or model releases.')
POST_COLS = ['address', 'id', 'author_handle', 'posted_utc', 'posted_central', 'kind', 'in_reply_to_id',
             'in_reply_to_author_handle', 'text_as_returned_json', 'reader_answer_sha256']
PAGE_COLS = ['address', 'title', 'date_on_the_page', 'read_utc', 'saved_page_sha256', 'sentence_1', 'sentence_2']


def norm(t):
    return re.sub(r'\s+', ' ', t).strip()


def main(a):
    if '--post' not in a or '--page' not in a:
        print(__doc__, file=sys.stderr); return 2
    post, page = a[a.index('--post') + 1], a[a.index('--page') + 1]
    raw = open(post, 'rb').read()
    if hashlib.sha256(raw).hexdigest() != POST_SHA:
        print('not the reader answer named here', file=sys.stderr); return 1
    r = json.loads(raw)
    t = dt.datetime.fromtimestamp(r['t'], dt.timezone.utc)
    c = t.astimezone(ZoneInfo('America/Chicago'))
    row = [r['link'], r['id'], 'elonmusk', t.strftime('%Y-%m-%dT%H:%M:%SZ'),
           c.strftime('%Y-%m-%d %H:%M:%S %Z'), r['kind'], '', r['other_author'],
           json.dumps(r['text'], ensure_ascii=False), POST_SHA]
    pb = open(page, 'rb').read()
    if hashlib.sha256(pb).hexdigest() != PAGE_SHA:
        print('not the saved page named here', file=sys.stderr); return 1
    s = pb.decode('utf-8')
    title = norm(html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)))
    body = norm(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S))))
    for x in (S1, S2):
        if x not in body:
            print('sentence not in the page: ' + x[:40], file=sys.stderr); return 1
    prow = ['https://www.anthropic.com/news/expanding-safeguards-ai-research', title, '2026-12-18',
            '2026-12-19T05:32:21Z', PAGE_SHA, S1, S2]
    for x in row + prow:
        assert '\t' not in x and '\n' not in x
    os.makedirs(os.path.join(HERE, 'record'), exist_ok=True)
    with open(os.path.join(HERE, 'record', 'x_post_2134151355094782252.tsv'), 'w', encoding='utf-8') as f:
        f.write('\t'.join(POST_COLS) + '\n' + '\t'.join(row) + '\n')
    with open(os.path.join(HERE, 'record', 'pages.tsv'), 'w', encoding='utf-8') as f:
        f.write('\t'.join(PAGE_COLS) + '\n' + '\t'.join(prow) + '\n')
    print('make_record:', row[3], row[4], '; page', title)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
