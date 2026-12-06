"""Find collected quotes and reposts of the study author's X posts and recompute headline counts."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from inputs import indexed, load_codes, post_codes, post_key, require, rows

DATA = HERE.parents[1] / "data"
AUTHOR_HANDLE = "@kevinnbass"
AUTHOR_STATUS = re.compile(
    rf"https?://(?:(?:www|mobile)\.)?(?:x|twitter)\.com/{AUTHOR_HANDLE[1:]}/status/\d+/?(?:[?#].*)?",
    re.IGNORECASE,
)
COLLECTION = {
    "w1": ("posts/posts_all.tsv", ("",)),
    "w2": ("posts/window2/posts_all.tsv", ("_e", "_f", "_g")),
}
ANALYSES = ("w1", "w2", "both")
READER_FIELDS = tuple(f"coder_{reader}_{field}" for reader in "abc"
                      for field in ("about", "stance_hn", "intensity"))
OUTCOME_FIELDS = ("consensus_about", "consensus_critical_hostile")
POST_FIELDS = ("window", "member", "bioguide", "handle", "account_type", "date", "status_url", "kind",
               "author_handle", "author_status_url", "own_text", "pid", *READER_FIELDS, *OUTCOME_FIELDS,
               "member_outcome_changes_if_set_aside")
MEMBER_CELLS = ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")
CORE = {"coding": "consensus", "variant": "full recorded window", "stratum": "all"}
CODED_TALLIES = {
    "subject_posts": "consensus_about",
    "neutral_subject_posts": "consensus_neutral",
    "critical_subject_posts": "consensus_critical_hostile",
}


def write_tsv(path, fields, records):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def source_status(row):
    fields = ("original_url", "url", "quoted_url") if row["is_repost"] == "yes" else ("quoted_url",)
    return next((row[field] for field in fields if AUTHOR_STATUS.fullmatch(row[field])), "")


def corpus_matches(data):
    coding = data / "coding"
    restored = indexed((dict(row, identity=post_key(row)) for row in rows(
        data / "posts/window2/author_quote_text.tsv")), "identity")
    matches = {}
    collected = Counter()
    for window, (all_posts, batches) in COLLECTION.items():
        key = indexed((row for batch in batches for row in rows(coding / f"key/posts_key{batch}.tsv")), "pid")
        by_post = indexed((dict(row, identity=post_key(row)) for row in key.values()), "identity")
        codes = {reader: load_codes([coding / batch.removeprefix("_") / reader / "codes.tsv"
                                     for batch in batches], key) for reader in "abc"}
        for row in rows(data / all_posts):
            collected[window] += 1
            author_url = source_status(row)
            if not author_url:
                continue
            identity = post_key(row)
            require((window, identity) not in matches, f"Repeated collected author post: {identity}")
            text = row["text"]
            if window == "w2" and identity in restored:
                text = restored.pop(identity)["text"]
                require(row["text_retained"] == "no" and not row["text"] and
                        hashlib.sha256(text.encode()).hexdigest() == row["text_sha256"],
                        f"Collected text differs from its frozen hash: {identity}")
            record = {field: row[field] for field in ("bioguide", "handle", "account_type", "date")}
            repost = row["is_repost"] == "yes"
            record.update(window=window, member=row["name"], status_url=row["url"],
                          kind="repost" if repost else "quote", author_handle=AUTHOR_HANDLE,
                          author_status_url=author_url, own_text=text,
                          member_outcome_changes_if_set_aside="no")
            if identity in by_post:
                pid = record["pid"] = by_post[identity]["pid"]
                for reader in "abc":
                    for field in ("about", "stance_hn", "intensity"):
                        record[f"coder_{reader}_{field}"] = codes[reader][pid][field]
                consensus = post_codes([codes[r][pid] for r in "ab"], "consensus", repost)
                for field in OUTCOME_FIELDS:
                    record[field] = "yes" if consensus[field.removeprefix("consensus_")] else "no"
            matches[window, identity] = record
    require(not restored, "Supplemental quote text did not match a collected author post")
    return list(matches.values()), collected


def member_counts(coded_posts):
    subject, critical = Counter(), Counter()
    for post in coded_posts:
        bio = post["bioguide"]
        subject[bio] += post["consensus_about"] == "yes"
        critical[bio] += post["consensus_critical_hostile"] == "yes"
    return subject, critical


def headline_cells(members, subject, critical):
    about, criticism, conditional = Counter(), Counter(), Counter()
    for bio, exposed in members.items():
        has_subject, has_criticism = subject[bio] > 0, critical[bio] > 0
        about[exposed, has_subject] += 1
        criticism[exposed, has_criticism] += 1
        if has_subject:
            conditional[exposed, has_criticism] += 1
    order = ((True, True), (True, False), (False, True), (False, False))
    return {outcome: tuple(counts[cell] for cell in order)
            for outcome, counts in (("any_about", about), ("any_critical_hostile", criticism),
                                    ("critical_given_about", conditional))}


def count_cell_changes(before, after):
    return sum(a != b for outcome in before for a, b in zip(before[outcome], after[outcome], strict=True))


def retain_window(matches, analysis):
    return [row for row in matches if analysis == "both" or row["window"] == analysis]


def window_sensitivity(folder, analysis, matches, collection_size):
    members = indexed(rows(folder / "member_table.tsv"), "bioguide")
    exposed = {bio: Decimal(row["anthropic_employee_all"]) > 0 for bio, row in members.items()}
    coded = indexed(rows(folder / "coded_posts.tsv"), "pid")
    active = [row for row in matches if row["bioguide"] in members]
    removed = {}
    for post in active:
        pid = post.get("pid", "")
        if not pid:
            continue
        require(pid in coded and coded[pid]["bioguide"] == post["bioguide"] and
                all(coded[pid][field] == post[field] for field in (*READER_FIELDS, *OUTCOME_FIELDS)),
                f"Author post coding differs from the primary analysis: {pid}")
        removed[pid] = post

    subject, critical = member_counts(coded.values())
    baseline = headline_cells(exposed, subject, critical)
    published = {row["outcome"]: tuple(int(row[f]) for f in MEMBER_CELLS)
                 for row in rows(folder / "results_or.tsv")
                 if row["outcome"] in baseline and row["exposure"] == "anthropic_employee_any"
                 and all(row[key] == value for key, value in CORE.items())}
    require(baseline == published, f"Recomputed headline cells differ in {analysis}")
    for pid, post in removed.items():
        bio = post["bioguide"]
        for field, count in zip(OUTCOME_FIELDS, (subject, critical), strict=True):
            if coded[pid][field] == "yes" and count[bio] == 1:
                post["member_outcome_changes_if_set_aside"] = "yes"
    remaining = {pid: post for pid, post in coded.items() if pid not in removed}
    after = headline_cells(exposed, *member_counts(remaining.values()))
    result = {"analysis": analysis, "headline_cells_changed": count_cell_changes(baseline, after)}
    totals = dict(collected_posts=(collection_size, len(matches)), selected_posts=(len(coded), len(removed)))
    for field, kind in (("posts_all", None), ("posts_original", "quote"), ("posts_reposts", "repost")):
        totals[field] = (sum(int(row[field]) for row in members.values()),
                         sum(kind is None or post["kind"] == kind for post in active))
    for tally, field in CODED_TALLIES.items():
        totals[tally] = (sum(row[field] == "yes" for row in coded.values()),
                         sum(coded[pid][field] == "yes" for pid in removed))
    decomp, = (r for r in rows(folder / "results_decomposition.tsv") if r["group"] == "all"
               and all(r[key] == value for key, value in CORE.items()))
    require(all(int(decomp[field]) == totals[field if field != "all_posts" else "posts_all"][0]
                for field in ("subject_posts", "critical_subject_posts", "all_posts")),
            f"Recomputed post tallies differ in {analysis}")
    for field, (before, excluded) in totals.items():
        result.update({f"{field}_before": before, f"{field}_after": before - excluded,
                       f"{field}_change": -excluded})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analyses", required=True, nargs=3, type=Path, metavar=("FIRST", "HEARING", "BOTH"))
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    matches, collected = corpus_matches(DATA)
    collected["both"] = collected["w1"] + collected["w2"]
    sensitivity = [window_sensitivity(folder, window, retain_window(matches, window), collected[window])
                   for window, folder in zip(ANALYSES, args.analyses, strict=True)]
    write_tsv(args.out / "author_posts_in_collection.tsv", POST_FIELDS, matches)
    write_tsv(args.out / "author_posts_sensitivity.tsv", tuple(sensitivity[0]), sensitivity)


if __name__ == "__main__":
    main()
