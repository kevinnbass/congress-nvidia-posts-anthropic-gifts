"""Summarize named coverage variants by reading the register and walk ledger."""
from collections import defaultdict

from inputs import indexed, require, rows


def handle_key(row):
    return row["bioguide"], row["handle"].casefold().lstrip("@")


def summarize(coverage, register_path, walks_path, ruling_path, previous_path, variants):
    register = {handle_key(row): row for row in rows(register_path)}
    walks = {handle_key(row): row for row in rows(walks_path)}
    require(register.keys() == walks.keys(), "coverage_counts.tsv: register and walks differ")
    aliases = {(r["bioguide"], r["alias_handle"].casefold().lstrip("@"))
               for r in rows(ruling_path)}
    previous = set(indexed(rows(previous_path), "bioguide"))
    failed = defaultdict(set)
    accepted_failed = defaultdict(set)
    registered, official, unfinished_official = set(), set(), set()
    for (bio, handle), row in register.items():
        registered.add(bio)
        is_official = row["account_type"] == "official"
        if is_official:
            official.add(bio)
        if walks[bio, handle]["status"] == "done":
            continue
        failed[bio].add(handle)
        if is_official:
            unfinished_official.add(bio)
        if row["decision"] not in {"unreachable", "rejected"}:
            accepted_failed[bio].add(handle)
    covered = (
        {bio for bio in coverage if all((bio, handle) in aliases for handle in accepted_failed[bio])},
        {bio for bio in coverage if not accepted_failed[bio]},
        registered - set(failed),
        previous,
        official - unfinished_official,
    )
    require(covered[0] - covered[1] == {bio for bio, _ in aliases},
            "coverage_counts.tsv: the ruling and the additional covered members differ")
    for (field, label), group in zip(variants.items(), covered, strict=True):
        from_table = {bio for bio, row in coverage.items() if row[field] == "yes"}
        require(from_table == group, f"coverage_counts.tsv: coverage differs for {label}")
        yield dict(rule=field, variant=label, coverage_table=len(from_table),
                   raw_register_and_walks=len(group),
                   excluded=" | ".join(coverage[bio]["name"] for bio in sorted(coverage.keys() - group)))
