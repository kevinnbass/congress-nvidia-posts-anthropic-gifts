"""Rebuild the three hearing-week blind batches from the recorded snapshots."""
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


def is_partition(whole, *batches):
    return sum(batches, Counter()) == whole and all(n == 1 for n in whole.values())


def select_batches(topic, posts, early_order, followup_order, out, e_seed, f_seed, g_seed):
    out.mkdir(parents=True, exist_ok=False)
    fields, topic_rows = tsv(topic)
    def identity(row):
        return tuple(row[k] for k in IDENTITY)
    index = {identity(row): row for row in topic_rows}
    if len(index) != len(topic_rows):
        raise ValueError("Repeated topic row identity")

    def snapshot(order_path, topic_path):
        order = [identity(row) for row in tsv(order_path)[1]]
        if len(set(order)) != len(order) or not set(order) <= index.keys():
            raise ValueError(f"{order_path.name}: repeated or missing topic row identity")
        records = [index[key] for key in order]
        write_topics(topic_path, fields, records)
        return records

    early, followup = (out / name for name in ("topic_at_first_collection.tsv", "topic_before_retry.tsv"))
    snapshot(early_order, early)
    followup_rows = snapshot(followup_order, followup)
    e = counts(selection(early, posts, out, "e", "E", e_seed))
    before_retry = counts(selection(followup, posts, out, "before_retry", "W", f_seed))
    f_topics = out / "topic_added_before_retry.tsv"
    write_topics(f_topics, fields, (row for row in followup_rows if row["url"] in before_retry.keys() - e.keys()))
    f = counts(selection(f_topics, posts, out, "f", "F", f_seed))
    if not is_partition(before_retry, e, f):
        raise ValueError("The E and F selections differ from the pre-retry snapshot")
    whole = counts(selection(topic, posts, out, "whole", "W", g_seed))
    g_topics = out / "topic_added_on_retry.tsv"
    remaining = whole.keys() - before_retry.keys()
    write_topics(g_topics, fields, (row for row in topic_rows if row["url"] in remaining))
    g = counts(selection(g_topics, posts, out, "g", "G", g_seed))
    if not is_partition(whole, e, f, g):
        raise ValueError("The E, F and G selections differ from the full hearing-week snapshot")
    print(f"Second-window selection: {whole.total()} posts, E {e.total()}, F {f.total()}, G {g.total()}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", type=Path)
    parser.add_argument("posts", type=Path)
    parser.add_argument("early_order", type=Path)
    parser.add_argument("followup_order", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("e_seed", type=int)
    parser.add_argument("f_seed", type=int)
    parser.add_argument("g_seed", type=int)
    args = parser.parse_args()
    select_batches(args.topic, args.posts, args.early_order, args.followup_order, args.out,
                   args.e_seed, args.f_seed, args.g_seed)
