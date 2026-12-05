"""Rebuild the two blind batches and check the whole-window partition."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
IDENTITY = ("bioguide", "handle", "url", "date", "is_repost")


def tsv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        return reader.fieldnames, list(reader)


def write_topics(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def selection(topic, posts, out, label, prefix, seed):
    blind = out / f"posts_blind_{label}.tsv"
    key = out / f"posts_key_{label}.tsv"
    subprocess.run([sys.executable, "-I", str(HERE / "select_for_coding.py"), str(topic),
                    str(posts), str(blind), str(key), prefix, str(seed)], check=True)
    return key


def counts(path):
    return Counter(row["url"] for row in tsv(path)[1])


def is_partition(whole, e, f):
    return not (e.keys() & f.keys()) and e + f == whole and all(n == 1 for n in whole.values())


def select_batches(topic, posts, early_order, out, e_seed, f_seed):
    out.mkdir(parents=True, exist_ok=False)
    fields, topic_rows = tsv(topic)
    def identity(row):
        return tuple(row[k] for k in IDENTITY)
    index = {identity(row): row for row in topic_rows}
    order = [identity(row) for row in tsv(early_order)[1]]
    if len(index) != len(topic_rows) or len(set(order)) != len(order):
        raise ValueError("Repeated topic row identity")
    early = out / "topic_at_first_collection.tsv"
    write_topics(early, fields, (index[key] for key in order))
    e = counts(selection(early, posts, out, "e", "E", e_seed))
    whole = counts(selection(topic, posts, out, "whole", "W", f_seed))
    remaining = whole.keys() - e.keys()
    added = out / "topic_added_to_coding.tsv"
    write_topics(added, fields, (row for row in topic_rows if row["url"] in remaining))
    f = counts(selection(added, posts, out, "f", "F", f_seed))
    if not is_partition(whole, e, f):
        raise ValueError("Batches E and F do not partition the whole-window selection")
    print(f"Second-window selection: {whole.total()} posts, E {e.total()}, F {f.total()}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", type=Path)
    parser.add_argument("posts", type=Path)
    parser.add_argument("early_order", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("e_seed", type=int)
    parser.add_argument("f_seed", type=int)
    args = parser.parse_args()
    select_batches(args.topic, args.posts, args.early_order, args.out, args.e_seed, args.f_seed)
