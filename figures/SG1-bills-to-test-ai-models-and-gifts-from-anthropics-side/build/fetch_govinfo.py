#!/usr/bin/env python3
"""Read each candidate bill's status file (sponsor, cosponsors with dates, withdrawals; the Library of
Congress's data as published by govinfo's bulk data service) and save it with its address and the time
it was read. api.congress.gov's public key answered "over rate limit" (congress_gov/responses.tsv); this
route needs no key. Skips a file already saved with HTTP 200. Pass names (hr9925 ...) to read only those."""
import hashlib, os, sys, time, urllib.request, urllib.error, datetime

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'govinfo')
BILLS = ['hr9925', 's2938', 's5576', 's5856', 'hr9965', 's5061', 'hr10981', 'hr11157']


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
    for b in BILLS:
        if b in have or (only and b not in only):
            continue
        kind = 'hr' if b.startswith('hr') else 's'
        fn = f'BILLSTATUS-119{b}.xml'
        url = f'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/{kind}/{fn}'
        req = urllib.request.Request(url, headers={'User-Agent': 'records-reader/1.0'})
        t = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read(); status = r.status
        except urllib.error.HTTPError as e:
            body = e.read(); status = e.code
        if status != 200:
            fn = f'{fn}.http{status}'
        with open(os.path.join(OUT, fn), 'wb') as f:
            f.write(body)
        with open(idx, 'a', encoding='utf-8') as f:
            f.write(f'{b}\t{url}\t{t}\t{status}\t{len(body)}\t{hashlib.sha256(body).hexdigest()}\t{fn}\n')
        print(b, status, len(body), t)
        if status != 200:
            sys.exit(2)
        time.sleep(1.0)


if __name__ == '__main__':
    main()
