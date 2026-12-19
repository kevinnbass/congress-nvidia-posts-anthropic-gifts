#!/usr/bin/env python3
"""Read the sponsors and cosponsors of the three pause bills (and the Power for the People Act)
from api.congress.gov with the public DEMO_KEY, and save every response with its address and the
time it was read. Skips a response already saved (idempotent)."""
import hashlib, json, os, sys, time, urllib.request, datetime

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'congress_gov')
BASE = 'https://api.congress.gov/v3'
CALLS = [
    ('hr9442_bill', '/bill/119/hr/9442'),
    ('hr9442_cosponsors', '/bill/119/hr/9442/cosponsors'),
    ('s4214_bill', '/bill/119/s/4214'),
    ('s4214_cosponsors', '/bill/119/s/4214/cosponsors'),
    ('s5889_bill', '/bill/119/s/5889'),
    ('s5889_cosponsors', '/bill/119/s/5889/cosponsors'),
    ('s3682_bill', '/bill/119/s/3682'),
    ('s3682_cosponsors', '/bill/119/s/3682/cosponsors'),
    ('s3682_text', '/bill/119/s/3682/text'),
]

def main():
    only = set(sys.argv[1:])  # optional: names of the calls to make
    os.makedirs(OUT, exist_ok=True)
    idx_path = os.path.join(OUT, 'responses.tsv')
    have = set()
    if os.path.exists(idx_path):
        for line in open(idx_path, encoding='utf-8').read().splitlines()[1:]:
            c = line.split('\t')
            if c[3] == '200':
                have.add(c[0])
    else:
        with open(idx_path, 'w', encoding='utf-8') as f:
            f.write('name\taddress\tread_utc\thttp_status\tbytes\tsha256\tfile\n')
    for name, path in CALLS:
        if name in have or (only and name not in only):
            continue
        url = f'{BASE}{path}?format=json&limit=250&api_key=DEMO_KEY'
        req = urllib.request.Request(url, headers={'User-Agent': 'records-reader/1.0', 'Accept': 'application/json'})
        t = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read(); status = r.status
        except urllib.error.HTTPError as e:
            body = e.read(); status = e.code
        fn = f'{name}.json' if status == 200 else f"{name}.http{status}.{t.replace('-', '').replace(':', '')}.json"
        rec = name if status == 200 else f'{name}_http{status}'
        with open(os.path.join(OUT, fn), 'wb') as f:
            f.write(body)
        with open(idx_path, 'a', encoding='utf-8') as f:
            f.write(f'{rec}\t{url}\t{t}\t{status}\t{len(body)}\t{hashlib.sha256(body).hexdigest()}\t{fn}\n')
        print(name, status, len(body), t)
        if status != 200:
            print('STOP: non-200', file=sys.stderr); sys.exit(2)
        time.sleep(1.5)

if __name__ == '__main__':
    main()
