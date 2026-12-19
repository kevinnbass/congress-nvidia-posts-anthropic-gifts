#!/usr/bin/env python3
"""Read the sponsor and cosponsors of each candidate bill (and the newest bills of two members) from
api.congress.gov with the public key DEMO_KEY, and save every response with its address and the time it
was read. Skips a call already saved with HTTP 200, so a second run reads nothing again. Pass call names
to read only those."""
import hashlib, os, sys, time, urllib.request, urllib.error, datetime

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'congress_gov')
BASE = 'https://api.congress.gov/v3'
BILLS = ['hr/9925', 's/2938', 's/5576', 's/5856', 'hr/9965', 's/5061', 'hr/10981', 'hr/11157']
CALLS = []
for b in BILLS:
    k = b.replace('/', '')
    CALLS += [(f'{k}_bill', f'/bill/119/{b}'), (f'{k}_cosponsors', f'/bill/119/{b}/cosponsors')]
CALLS += [('jacobs_sponsored', '/member/J000305/sponsored-legislation'),
          ('ryan_sponsored', '/member/R000579/sponsored-legislation'),
          ('harrigan_sponsored', '/member/H001101/sponsored-legislation')]


def main():
    only = set(sys.argv[1:])
    os.makedirs(OUT, exist_ok=True)
    idx = os.path.join(OUT, 'responses.tsv')
    have = set()
    if os.path.exists(idx):
        for line in open(idx, encoding='utf-8').read().splitlines()[1:]:
            c = line.split('\t')
            if c[3] == '200':
                have.add(c[0])
    else:
        with open(idx, 'w', encoding='utf-8') as f:
            f.write('name\taddress\tread_utc\thttp_status\tbytes\tsha256\tfile\n')
    for name, path in CALLS:
        if name in have or (only and name not in only):
            continue
        lim = 20 if name.endswith('_sponsored') else 250
        url = f'{BASE}{path}?format=json&limit={lim}&api_key=DEMO_KEY'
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
        with open(idx, 'a', encoding='utf-8') as f:
            f.write(f'{rec}\t{url}\t{t}\t{status}\t{len(body)}\t{hashlib.sha256(body).hexdigest()}\t{fn}\n')
        print(name, status, len(body), t)
        if status != 200:
            print('STOP: non-200', file=sys.stderr)
            sys.exit(2)
        time.sleep(1.2)


if __name__ == '__main__':
    main()
