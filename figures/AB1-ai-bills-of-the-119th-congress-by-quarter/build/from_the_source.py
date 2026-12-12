"""Reads the status files of Congress again and compares them with this folder's tables. The status files are the public zips named in
sources.tsv (one XML file a measure); put the eight zips in one folder and name it with --zips.
1. Each zip's sha256 beside sources.tsv. The public address serves a newer zip every day, so a zip fetched later differs; the script
   says so and goes on, leaving out every measure introduced after the newest date of record/all_bills.tsv.
2. Every bill and joint resolution: its two titles, its introduced date and its sponsor's party against record/all_bills.tsv; every simple
   and concurrent resolution the same way against record/all_resolutions.tsv.
3. Every row of record/ai_bills.tsv: title, official title, introduced date, sponsor, party, latest action, and that it became no law.
   Every row of record/read_and_left_out.tsv: whether a summary of it names AI, and its public law.
4. The word search of the title rule over both titles of every measure of all eight kinds: each measure with a word of the rule must stand in
   record/ai_bills.tsv or in record/read_and_left_out.tsv.
5. The AI bills counted by month and party straight from the XML against record/months.tsv.
Usage: python3 -I -B build/from_the_source.py --zips <folder>   Reads only; its last line is PASS or FAIL (with newer zips, a FAIL lists
what changed since Dec. 8, 2026).
"""
import argparse
import collections
import csv
import hashlib
import html
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

F = Path(__file__).resolve().parent.parent
NAME = {'hr': 'H.R.', 's': 'S.', 'hjres': 'H.J.Res.', 'sjres': 'S.J.Res.', 'hres': 'H.Res.', 'sres': 'S.Res.', 'hconres': 'H.Con.Res.', 'sconres': 'S.Con.Res.'}
RULE = re.compile(r'(?i:artificial[\s-]+intelligen|machine[\s-]+learning|deep[\s-]+learning|neural net|language model|foundation(?:al)? model|frontier|\bgenerative|super-?\s?intelligen'
                  r'|chat\s?-?bot|companion bot|\bbots?\b|deep\s?-?fake|digital(?:ly)? (?:replica|forger)|\bsynthetic|automated[\s-]+(?:employment[\s-]+)?decision)'
                  r'|(?<![A-Za-z])A\.?I\.?(?![A-Za-z])|(?<![A-Za-z])(?:[A-Z][a-z]+AI|AI[A-Z][a-z]+|[a-z]+AI)(?![a-z])')

SUMMARY = re.compile(r'(?i:artificial[\s-]+intelligen|machine[\s-]+learning|large language model|generative (?:ai|model)|chatbot|deep\s?-?fake|automated[\s-]+decision|digital replica'
                     r'|superintelligen|deep learning|neural network|foundation model)|(?<![A-Za-z])A\.?I\.?(?![A-Za-z/])')


def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def text(e, path):
    return ' '.join((e.findtext(path) or '').split())


def as_printed(e, path):
    """A title as the status file prints it, a double space inside it kept."""
    return (e.findtext(path) or '').strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--zips', required=True)
    Z = Path(ap.parse_args().zips)
    every = {r['bill']: r for r in tsv(F / 'record' / 'all_bills.tsv')}
    other = {r['bill']: r for r in tsv(F / 'record' / 'all_resolutions.tsv')}
    ai = {r['bill']: r for r in tsv(F / 'record' / 'ai_bills.tsv')}
    left = {r['bill']: r for r in tsv(F / 'record' / 'read_and_left_out.tsv')}
    last = max(r['introduced'] for r in every.values())
    bad, seen, rest, hits, months = [], 0, 0, 0, collections.Counter()
    for s in tsv(F / 'sources.tsv'):
        z = Z / s['public_address'].rsplit('/', 1)[1]
        h = hashlib.sha256()
        with open(z, 'rb') as f:
            for block in iter(lambda: f.read(1 << 20), b''):
                h.update(block)
        if h.hexdigest() != s['sha256']:
            bad.append(f'{z.name}: not the file saved on {s["saved"][:10]}')
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                if not n.endswith('.xml'):
                    continue
                x = ET.fromstring(zf.read(n)).find('bill')
                kind = text(x, 'type').lower()
                bill, day, sp = NAME[kind] + ' ' + text(x, 'number'), text(x, 'introducedDate'), x.find('sponsors/item')
                if day > last:
                    continue
                party = text(sp, 'party')
                title = as_printed(x, 'title')
                official = next((as_printed(t, 'title') for t in x.findall('titles/item') if text(t, 'titleType') == 'Official Title as Introduced'), '')
                is_bill = kind in ('hr', 's', 'hjres', 'sjres')
                seen, rest = seen + is_bill, rest + (not is_bill)
                r = (every if is_bill else other).get(bill)
                have, want = r and (r['title'], r['official_title'], r['introduced'], r['party']), (title, official, day, party)
                if have != want:
                    bad.append(f'{bill}: {"all_bills.tsv" if is_bill else "all_resolutions.tsv"} has {have}, the status file {want}')
                if RULE.search(title + ' | ' + official):
                    hits += 1
                    if bill not in ai and bill not in left:
                        bad.append(f'{bill}: a word of the rule in a title, and the bill is in neither table')
                if bill in left:
                    words = ' '.join(re.sub(r'<[^>]+>', ' ', html.unescape(s.findtext('text') or s.findtext('cdata/text') or '')) for s in x.findall('summaries/summary'))
                    have = (left[bill]['summary_names_ai'], left[bill]['public_law'])
                    want = ('yes' if SUMMARY.search(words) else 'no', '; '.join(text(i, 'type') + ' ' + text(i, 'number') for i in x.findall('laws/item')) or 'no')
                    if have != want:
                        bad.append(f'{bill}: read_and_left_out.tsv has {have}, the status file {want}')
                elif bill not in ai and SUMMARY.search(' '.join(re.sub(r'<[^>]+>', ' ', html.unescape(s.findtext('text') or s.findtext('cdata/text') or '')) for s in x.findall('summaries/summary'))):
                    bad.append(f'{bill}: its summary names AI, and the bill is in neither table')
                if bill in ai:
                    months[day[:7], party] += 1
                    r = ai[bill]
                    have = (r['title'], r['official_title'], r['introduced'], r['sponsor'], r['party'], r['latest_action'])
                    want = (title, official, day, text(sp, 'fullName'), party, text(x, 'latestAction/text'))
                    if have != want:
                        bad.append(f'{bill}: {[(a, b) for a, b in zip(have, want) if a != b]}')
                    if x.findall('laws/item'):
                        bad.append(f'{bill}: became law')
    if seen != len(every):
        bad.append(f'{seen} bills and joint resolutions in the status files, {len(every)} in all_bills.tsv')
    if rest != len(other):
        bad.append(f'{rest} other resolutions in the status files, {len(other)} in all_resolutions.tsv')
    for r in tsv(F / 'record' / 'months.tsv'):
        for c, p in (('democratic', 'D'), ('republican', 'R'), ('independent', 'I')):
            if int(r[c]) != months[r['month'], p]:
                bad.append(f"{r['month']} {c}: months.tsv {r[c]}, the status files {months[r['month'], p]}")
    for b in bad[:40]:
        print('  DIFFERS', b)
    print(f'from_the_source: {seen} bills and joint resolutions and {rest} other resolutions read, both titles of each compared; {hits} measures with a word of the rule in a title, each ruled on; {sum(months.values())} AI bills compared; {len(bad)} differences')
    print('from_the_source:', 'FAIL' if bad else 'PASS')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
