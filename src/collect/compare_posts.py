"""Compare a new export with the frozen study by status identity and text hashes."""
import argparse
from collections import defaultdict
import csv
import hashlib
from pathlib import Path
import re
import sys

STATUS = re.compile(r"/status(?:es)?/(\d+)")
TEXT_FIELDS = ("text", "quoted_text")


def identifiers(row):
    provided = row.get("status_id")
    urls = (row.get("url", ""), row.get("original_url", ""))
    ids = {match[1] for url in urls if (match := STATUS.search(url))}
    if provided:
        ids.add(provided)
    return ids


def identity(row):
    return row["bioguide"], row["handle"].lstrip("@").lower(), row["is_repost"]


def load(path, handles):
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if not handles or identity(row)[1] in handles:
                yield row


def text_hash(row, field):
    supplied = row.get(f"{field}_sha256")
    if supplied:
        return supplied
    return hashlib.sha256(row[field].encode("utf-8")).hexdigest()


def label(row):
    return f"{row['bioguide']} {row['handle']} {row['url']} repost={row['is_repost']}"


def compare(old, new, handles):
    frozen = list(load(old, handles))
    keys = defaultdict(set)
    for i, row in enumerate(frozen):
        for status in identifiers(row):
            keys[(*identity(row), status)].add(i)
    used = set()
    new_only = changed = ambiguous = 0
    for row in load(new, handles):
        hits = set().union(*(keys[(*identity(row), status)] for status in identifiers(row)))
        if len(hits) > 1:
            ambiguous += 1
            print(f"AMBIGUOUS\t{label(row)}\t{len(hits)} matching frozen identities")
        elif not hits:
            new_only += 1
            print(f"RECOLLECTED ONLY\t{label(row)}")
        else:
            i = hits.pop()
            if i in used:
                ambiguous += 1
                print(f"DUPLICATE MATCH\t{label(row)}")
                continue
            used.add(i)
            mismatches = [f for f in TEXT_FIELDS if text_hash(frozen[i], f) != text_hash(row, f)]
            if mismatches:
                changed += 1
                print(f"TEXT HASH DIFFERS\t{label(row)}\t{', '.join(mismatches)}")
    for i, row in enumerate(frozen):
        if i not in used:
            print(f"FROZEN ONLY\t{label(row)}")
    missing = len(frozen) - len(used)
    print(f"Matched {len(used)} of {len(frozen)} frozen rows. "
          f"Frozen only {missing}, recollected only {new_only}, text differences {changed}, ambiguous {ambiguous}.")
    return int(bool(missing or new_only or changed or ambiguous))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen", type=Path)
    parser.add_argument("recollected", type=Path)
    parser.add_argument("--only-handle", action="append")
    args = parser.parse_args()
    return compare(args.frozen, args.recollected, {h.lstrip("@").lower() for h in args.only_handle or []})


if __name__ == "__main__":
    sys.exit(main())
