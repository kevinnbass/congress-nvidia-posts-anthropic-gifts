#!/usr/bin/env python3
"""Read each bill's text as introduced from govinfo.gov (the Government Publishing Office's published XML) and save it
with its address and the time it was read (govinfo_texts/responses.tsv). Skips a file already saved with HTTP 200."""
import hashlib, os, sys, time, urllib.request, urllib.error, datetime

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'govinfo_texts')
PKGS = ['BILLS-119hr9925ih', 'BILLS-119s2938is', 'BILLS-119s5576is', 'BILLS-119s5856is', 'BILLS-119hr9965ih',
        'BILLS-119s5061is', 'BILLS-119hr10981ih', 'BILLS-119hr11157ih']


def main():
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
            f.write('package\taddress\tread_utc\thttp_status\tbytes\tsha256\tfile\n')
    bad = 0
    for p in PKGS:
        if p in have:
            continue
        url = f'https://www.govinfo.gov/content/pkg/{p}/xml/{p}.xml'
        req = urllib.request.Request(url, headers={'User-Agent': 'records-reader/1.0'})
        t = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read(); status = r.status
        except urllib.error.HTTPError as e:
            body = e.read(); status = e.code
        fn = f'{p}.xml' if status == 200 else f'{p}.xml.http{status}'
        with open(os.path.join(OUT, fn), 'wb') as f:
            f.write(body)
        with open(idx, 'a', encoding='utf-8') as f:
            f.write(f'{p}\t{url}\t{t}\t{status}\t{len(body)}\t{hashlib.sha256(body).hexdigest()}\t{fn}\n')
        print(p, status, len(body), t)
        bad += status != 200
        time.sleep(1.0)
    sys.exit(2 if bad else 0)


if __name__ == '__main__':
    main()
