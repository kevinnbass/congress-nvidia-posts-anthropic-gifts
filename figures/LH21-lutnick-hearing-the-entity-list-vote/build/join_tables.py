"""Link the committee vote and the hearing passages to the figure and accompanying text."""
import csv
from hashlib import sha256
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        table = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        rows = list(table)
    if not rows or any(None in row or None in row.values() for row in rows):
        raise ValueError(f"Incomplete table {name}")
    return list(table.fieldnames), rows


def write(name, fields, rows):
    with (ROOT / name).open("w", encoding="utf-8", newline="") as f:
        lines = csv.DictWriter(f, fields, delimiter="\t", quoting=csv.QUOTE_NONE,
                               quotechar=None, lineterminator="\n")
        lines.writeheader()
        lines.writerows(rows)


def combine(first, second, key):
    fields, left = read(first)
    columns, right = read(second)
    if columns != fields:
        raise ValueError(second)
    # A previous join ends with the hearing rows and then the quoted text.
    if first == "record.tsv":
        while left and left[-1][key].startswith("W.") and not left[-1]["source_id"]:
            left.pop()
    if left[-len(right):] == right:
        left = left[:-len(right)]
    merged = {row[key]: row for row in left + right}
    if len(merged) != len(left) + len(right):
        raise ValueError(f"Repeated {key}")
    return fields, merged


def long_text(evidence):
    """Keep the quoted passages separate from the source excerpts."""
    wordfile = "build/text_record.tsv"
    columns, pieces = read(wordfile)
    if columns != ["key", "texts", "string"]:
        raise ValueError(wordfile)
    digest = sha256((ROOT / wordfile).read_bytes()).hexdigest()
    words = {}
    for piece in pieces:
        key, value = piece["key"], piece["string"]
        if (not re.fullmatch(r"W\.l[0-9]{2,}[a-z]?", key) or key in words or key in evidence
                or piece["texts"] != "long" or not re.fullmatch(r'"[^"]+"', value)
                or not value[1:-1].strip()):
            raise ValueError(f"Invalid text passage {key}")
        words[key] = dict(key=key, value=value,
                          basis=f"Words of the accompanying long text, {wordfile} at {key}.",
                          read_from_sha256=digest, source_id="", pdf_page="", quote="")

    columns, rows = read("build/text_rows.tsv")
    if columns != ["texts", "sentence", "rests_on"]:
        raise ValueError("build/text_rows.tsv")
    claims = []
    cited = set()
    for n, row in enumerate(rows, 1):
        keys = row["rests_on"].split("; ")
        refs = set(keys)
        passages = refs & words.keys()
        if (row["texts"] != "long" or not row["sentence"].strip() or not passages
                or len(keys) != len(refs) or refs - passages - evidence.keys()):
            raise ValueError(f"Invalid text reference at T{n}")
        cited.update(passages)
        claims.append(dict(row, n=f"T{n}", where="TEXT"))
    if cited != words.keys():
        raise ValueError(f"Unlinked passages {sorted(words.keys() - cited)}")
    return list(words.values()), claims


def main():
    source_columns, sources = combine("sources.tsv", "hearing_sources.tsv", "source_id")
    record_columns, evidence = combine("record.tsv", "hearing_record.tsv", "key")
    for item in sources.values():
        if sha256((ROOT / item["held_here"]).read_bytes()).hexdigest() != item["sha256_of_the_saved_copy_read"]:
            raise ValueError(item["held_here"])
    for key, row in evidence.items():
        source = sources[row["source_id"]]
        if source["sha256_of_the_saved_copy_read"] != row["read_from_sha256"]:
            raise ValueError(key)
    origin_columns, originals = read("record/originals.tsv")
    for key in ("S12", "S14"):
        page = sources[key]
        listing = dict(file=Path(page["held_here"]).name,
                       sha256=page["sha256_of_the_saved_copy_read"],
                       address=page["public_address"])
        if listing not in originals:
            originals.append(listing)
    claims = []
    for i, row in enumerate(read("build/card_rows.tsv")[1], 1):
        keys = row["rests_on"].split("; ")
        if len(keys) != len(set(keys)) or any(k not in evidence for k in keys):
            raise ValueError(row["rests_on"])
        claims.append(dict(row, n=str(i), where="CARD"))
    for mark in read("elements.tsv")[1]:
        keys = mark["rests_on"].split("; ")
        if not keys or not set(keys) <= evidence.keys():
            raise ValueError(mark["element_id"])
    quotes = [dict(id=key, source_id=row["source_id"], pdf_page=row["pdf_page"], excerpt=row["quote"])
              for key, row in evidence.items() if row["quote"]]
    words, text_claims = long_text(evidence)
    claims.extend(text_claims)
    write("record/originals.tsv", origin_columns, originals)
    write("sources.tsv", source_columns, sources.values())
    write("record.tsv", record_columns, [*evidence.values(), *words])
    write("quotes.tsv", ["id", "source_id", "pdf_page", "excerpt"], quotes)
    write("claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], claims)
    print(f"{len(sources)} sources, {len(evidence)} evidence rows, {len(words)} text pieces, "
          f"{len(quotes)} passages, {len(claims)} claims")


if __name__ == "__main__":
    main()
