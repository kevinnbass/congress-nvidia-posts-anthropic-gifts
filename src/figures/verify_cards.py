"""Check visible card facts against their ledgers and, optionally, the captured PNGs."""
import argparse
import csv
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
import sys


class Facts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.open_spans = []
        self.facts = []

    def handle_starttag(self, tag, attrs):
        if tag == "span":
            self.open_spans.append((dict(attrs).get("data-fact"), []))

    def handle_data(self, data):
        for fact, fragments in self.open_spans:
            if fact is not None:
                fragments.append(data)

    def handle_endtag(self, tag):
        if tag == "span" and self.open_spans:
            fact, fragments = self.open_spans.pop()
            if fact is not None:
                self.facts.append((fact, "".join(fragments)))


def visible_facts(path):
    parser = Facts()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    return parser.facts


def ledger_facts(path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.DictReader(stream, delimiter="\t")
        field = next(f for f in ("value as printed", "value", "printed") if f in rows.fieldnames)
        facts = {}
        for row in rows:
            fact_id = row.get("id", row.get("fact_id"))
            if not fact_id or fact_id in facts:
                raise ValueError(f"{path}: missing or repeated fact ID {fact_id!r}")
            facts[fact_id] = row[field]
    return facts


def check_png(path, width, scale):
    with path.open("rb") as png:
        header = png.read(24)
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError(f"{path}: invalid PNG header")
    px_w, px_h = struct.unpack(">II", header[16:])
    if px_w != round(int(width) * float(scale)) or px_h <= 0:
        raise ValueError(f"{path}: unexpected dimensions {px_w} × {px_h}")


def check(root, with_png=False):
    count = facts = 0
    for ledger in sorted(root.rglob("numbers.tsv")):
        reference = ledger_facts(ledger)
        collected = set()
        for page in sorted(ledger.parent.glob("*.html")):
            count += 1
            for fact, text in visible_facts(page):
                if text != reference.get(fact):
                    raise ValueError(f"{page}: displayed fact {fact} disagrees with the ledger")
                collected.add(fact)
        if collected != reference.keys():
            raise ValueError(f"{ledger}: {len(reference.keys() - collected)} fact IDs absent from the HTML")
        facts += len(reference)
    if not count or not facts:
        raise ValueError("No HTML pages and numeric ledgers were checked")
    if with_png:
        jobs = json.loads((root / "jobs.json").read_text())
        if len(jobs) != count:
            raise ValueError(f"Capture manifest has {len(jobs)} jobs for {count} pages")
        for job in jobs:
            check_png(root / job["png"], job["width"], job.get("scale", 3))
    return count, facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cards", required=True, type=Path)
    parser.add_argument("--require-png", action="store_true")
    args = parser.parse_args()
    count, facts = check(args.cards, args.require_png)
    print(f"{count} pages and {facts} displayed facts checked")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(str(error))
