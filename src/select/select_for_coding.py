#!/usr/bin/env python3
"""select_for_coding.py <topic posts tsv> <all posts tsv> <out blind tsv> <out key tsv> <pid prefix> <seed>
The selection rule of 2026-12-04 for posts to be coded (posts-vs-money): a topic row is selected when its topics name nvidia or
china (not china_general alone), or its own text or its quoted text matches the keyword pattern below. Writes the blind file
(pid, date, is_repost, is_reply, text, quoted_text) in shuffled order and the key apart. Never overwrites."""
import csv, random, re, sys
csv.field_size_limit(10**9)
topic_p, all_p, blind_p, key_p, prefix, seed = sys.argv[1:7]
KW = re.compile(r'\b(nvidia|huang|jensen|chips?|semiconductors?|export controls?|gpus?|megaspeed|lutnick)\b', re.I)
allrows = {(r['bioguide'], r['handle'], r['url']): r for r in csv.DictReader(open(all_p, encoding='utf-8', newline=''), delimiter='\t')}
sel = []
for r in csv.DictReader(open(topic_p, encoding='utf-8', newline=''), delimiter='\t'):
    a = allrows.get((r['bioguide'], r['handle'], r['url']), {})
    t = r['topics'].lower()
    if 'nvidia' in t or re.search(r'\bchina\b(?!_general)', t) or KW.search(r['text']) or KW.search(a.get('quoted_text', '')):
        sel.append((r, a))
random.Random(int(seed)).shuffle(sel)
clean = lambda s: ' '.join((s or '').split())
with open(blind_p, 'x', encoding='utf-8', newline='') as f, open(key_p, 'x', encoding='utf-8', newline='') as k:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); wk = csv.writer(k, delimiter='\t', lineterminator='\n')
    w.writerow(['pid', 'date', 'is_repost', 'is_reply', 'text', 'quoted_text'])
    wk.writerow(['pid', 'bioguide', 'name', 'handle', 'account_type', 'date', 'url', 'topics', 'is_repost', 'self_repost', 'time_utc'])
    for i, (r, a) in enumerate(sel, 1):
        pid = f'{prefix}{i:04d}'
        w.writerow([pid, r['date'], r['is_repost'], a.get('is_reply', ''), clean(r['text']), clean(a.get('quoted_text', ''))])
        wk.writerow([pid, r['bioguide'], r['name'], r['handle'], r['account_type'], r['date'], r['url'], r['topics'], r['is_repost'], r.get('self_repost', ''), a.get('time_utc', '')])
print(len(sel), 'rows selected')
