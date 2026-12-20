"""Join the figure, source excerpts and words of the accompanying text."""
import csv
import hashlib
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def read(path):
    with (BASE / path).open(encoding="utf-8", newline="") as stream:
        source = csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
        fields = source.fieldnames
        rows = list(source)
    if not fields or not rows or any(None in row or None in row.values() for row in rows):
        raise ValueError(f"Incomplete table {path}")
    return fields, rows


def write(path, fields, rows):
    lines = ["\t".join(fields)]
    for row in rows:
        values = [str(row.get(key, "")) for key in fields]
        if any(c in value for value in values for c in "\t\n\r"):
            raise ValueError(f"Expected a single line in {path}")
        lines.append("\t".join(values))
    (BASE / path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    cols, rows = read("record.tsv")
    facts = [row for row in rows if not row["key"].startswith("W.")]
    ids = {row["key"] for row in facts}
    if len(ids) != len(facts):
        raise ValueError("Duplicate source key")
    wordfile = "build/text_record.tsv"
    words = read(wordfile)[1]
    word_hash = hashlib.sha256((BASE / wordfile).read_bytes()).hexdigest()
    word_ids = set()
    for word in words:
        key = word["key"]
        if not key.startswith("W.") or key in word_ids:
            raise ValueError(key)
        word_ids.add(key)
        facts.append(dict(key=key, value=word["string"],
                          basis=f'Words of the accompanying {word["texts"]} text, {wordfile} at {key}.',
                          read_from_sha256=word_hash))
    clauses = []
    cited = set()
    for kind, file in (("CARD", "card_rows.tsv"), ("TEXT", "text_rows.tsv")):
        for n, row in enumerate(read("build/" + file)[1], 1):
            references = set(row["rests_on"].split("; "))
            missing = references - ids - word_ids
            if missing:
                raise ValueError(f"{kind} {n} lacks a source for {sorted(missing)}")
            if kind == "CARD" and (not references or references & word_ids):
                raise ValueError(f"Picture row {n} requires direct support")
            if kind == "TEXT" and not references & word_ids:
                raise ValueError(f"Missing text passage at {n}")
            cited.update(references & word_ids)
            clauses.append(dict(row, n=("T" if kind == "TEXT" else "") + str(n), where=kind))
    if cited != word_ids:
        raise ValueError(f"Unlinked passages {sorted(word_ids - cited)}")
    locations = {
        "warning": "NY23.date NY23.speaker NY23.warning",
        "notice": "H.notice H.date",
        "q2": "J.period H.requirement H.charge H.zero H.outside",
        "licenses": "H.licenses H.restricted H.revenue50 H.revenue60 Q.period",
        "autumn": "O.period O.date Q.forecast",
        "annual": "A.period A.date A.past",
        "summer": "Q.period Q.date Q.foreclosure Q.scope Q.competitors",
    }
    columns, marks = read("elements.tsv")
    if len({row["id"] for row in marks}) != len(marks):
        raise ValueError("Repeated figure element")
    for mark in marks:
        keys = [key for name in mark["source"].split() for key in locations[name].split()]
        if not keys or not set(keys) <= ids:
            raise ValueError(mark["id"])
        mark.update(element_id=mark["id"], part=mark["kind"],
                    rests_on="; ".join(dict.fromkeys(keys)))
    columns = [key for key in columns if key not in ("element_id", "part", "rests_on")]
    write("elements.tsv", ["element_id", "part", *columns, "rests_on"], marks)
    excerpts = []
    for row in facts:
        if row.get("quote"):
            excerpts.append(dict(id=row["key"], source_id=row["source_id"],
                                  pdf_page=row["pdf_page"], excerpt=row["quote"]))
    write("quotes.tsv", ["id", "source_id", "pdf_page", "excerpt"], excerpts)
    write("record.tsv", cols, facts)
    write("claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], clauses)
    print(f"{len(clauses)} claims, {len(excerpts)} passages, {len(word_ids)} text pieces")


if __name__ == "__main__":
    main()
