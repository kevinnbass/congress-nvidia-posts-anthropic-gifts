"""Stream the reference ActBlue and WinRed filings and keep employer-label hits."""
import hashlib
import json
import os
import re
import subprocess
import threading
import zipfile
from multiprocessing import Pool
from pathlib import Path

from common import ARCHIVE, DATA, WORK, tsv, write
from employer_rules import PATTERNS, STEMS, matches

CONDUITS = {'C00401224': 'ActBlue', 'C00694323': 'WinRed'}
STEM_SEARCH = '|'.join(re.escape(s) for s in STEMS if s not in ('ATT', 'AT&T', 'AT T', 'AT.', 'AT-'))
STEM_SEARCH += r'|\bAT[ &.\-]*T\b'
METHOD = hashlib.sha256(Path(__file__).read_bytes() + (Path(__file__).parents[1] / 'employer_rules.py').read_bytes()).hexdigest()
FIELDS = {0, 2, 3, 5, 6, 7, 8, 9, 14, 15, 16, 17, 19, 20, 22, 23, 24, 25, 42, 43}


def parsed(raw):
    fields = raw.decode('latin-1').rstrip('\r\n').split('\x1c')
    if not fields[0].lstrip('"').startswith('SA') or len(fields) < 26 or fields[5] != 'IND':
        return
    if not matches(fields[23], fields[24]):
        return
    return [s if n in FIELDS else '' for n, s in enumerate(fields)]


def filtered_lines(stream):
    """Emit original numbered physical lines, keeping the broad prefilter in native code."""
    with subprocess.Popen(
        ['rg', '--no-config', '--no-unicode', '--text', '--ignore-case', '--line-number',
         '--no-heading', '--no-filename', '--color', 'never', '-e', STEM_SEARCH, '-'],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=dict(os.environ, LC_ALL='C'),
    ) as proc:
        errors = []
        def feed():
            try:
                with proc.stdin:
                    while chunk := stream.read(4 << 20):
                        proc.stdin.write(chunk)
            except Exception as exc:
                errors.append(exc)
        feeder = threading.Thread(target=feed)
        feeder.start()
        for raw in proc.stdout:
            number, line = raw.split(b':', 1)
            yield int(number), line
        feeder.join()
        if errors:
            raise errors[0]
        if (code := proc.wait()) not in (0, 1):
            raise RuntimeError(f'conduit prefilter exited {code}')


def scan(meta):
    path = WORK / f"conduit-{meta['file_number']}.jsonl"
    tmp = path.with_suffix('.pending')
    with zipfile.ZipFile(ARCHIVE / f"{meta['day']}.zip") as archive:
        info = archive.getinfo(meta['member'])
        fingerprint = dict(source=f"{meta['day']}.zip!{meta['member']}", bytes=info.file_size,
                           crc=info.CRC, method=METHOD)
        assert info.file_size == int(meta['usize'])
        if path.exists():
            with path.open() as stream:
                if json.loads(next(stream)) == fingerprint:
                    return dict(meta, result='cached')
        hits = 0
        with archive.open(info) as stream, tmp.open('w') as out:
            out.write(json.dumps(fingerprint) + '\n')
            for n, line in filtered_lines(stream):
                if fields := parsed(line):
                    out.write(json.dumps([n, fields], ensure_ascii=True) + '\n')
                    hits += 1
    tmp.replace(path)
    return dict(meta, result=f'{hits} label hits')


def main():
    jobs = sorted(tsv(DATA / 'controls/conduit_reports.tsv'), key=lambda r: -int(r['usize']))
    print('Conduit filings and uncompressed bytes:', len(jobs), sum(int(r['usize']) for r in jobs), flush=True)
    with Pool(4) as pool:
        results = []
        for result in pool.imap_unordered(scan, jobs):
            results.append(result)
            print(result['file_number'], result['cov_through'], result['result'], flush=True)
    write(WORK / 'conduit_reports.tsv', sorted(results, key=lambda r: int(r['file_number'])))


if __name__ == '__main__':
    main()
