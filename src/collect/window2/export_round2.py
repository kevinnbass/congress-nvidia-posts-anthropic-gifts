"""Rebuild the frozen extension, measure coverage, and prepare the second coding batch."""
import csv
from collections import Counter, defaultdict

import collect as c
import finalize as f
import harvest as h

MEMBER_FIELDS = (
    "bioguide name handles_in_register handles_finished_both_passes official_handle_finished "
    "every_handle_finished posts_exported posts_on_topic"
).split()
DIFF_FIELDS = (
    "handle status_id comparison note direct_status_http study_date study_url "
    "extension_date extension_url both_passes_done"
).split()


def tsv(path):
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        rows = list(reader)
        return reader.fieldnames, rows


def check(results, passed, what, detail, control):
    results.append(f"{'PASS' if passed else 'FAIL'} | {what} | {detail} | control: {'PASS' if control else 'FAIL'}")


def member_row(member, handles, posts, topics):
    done = sum(row["status"] == "done" for row in handles)
    official = [row for row in handles if row["account_type"] == "official"]
    official_done = "none" if not official else "yes" if all(row["status"] == "done" for row in official) else "no"
    return {
        "bioguide": member["bioguide"], "name": member["name"],
        "handles_in_register": len(handles), "handles_finished_both_passes": done,
        "official_handle_finished": official_done,
        "every_handle_finished": "yes" if handles and done == len(handles) else "no",
        "posts_exported": posts, "posts_on_topic": topics,
    }


def member_coverage(walks, posts, topics, results):
    by_member = defaultdict(list)
    for row in walks:
        by_member[row["bioguide"]].append(row)
    post_counts = Counter(row["bioguide"] for row in posts)
    topic_counts = Counter(row["bioguide"] for row in topics)
    with c.ROSTER.open(encoding="utf-8", newline="") as fh:
        members = list(csv.DictReader(fh))
    rows = [
        member_row(member, by_member[member["bioguide"]], post_counts[member["bioguide"]],
                   topic_counts[member["bioguide"]])
        for member in members
    ]
    f.write_tsv(f.OUT / "coverage_members.tsv", MEMBER_FIELDS, rows)
    _, delivered = tsv(f.OUT / "coverage_members.tsv")
    roster = Counter(row["bioguide"] for row in members)
    actual = Counter(row["bioguide"] for row in delivered)
    sample = {"bioguide": "control", "name": "Canary"}
    good = {"account_type": "official", "status": "done"}
    other = {"account_type": "official", "status": "failed"}
    uncertain = member_row(sample, [good, other], 0, 0)
    control = (
        member_row(sample, [good], 0, 0)["every_handle_finished"] == "yes"
        and uncertain["official_handle_finished"] == uncertain["every_handle_finished"] == "no"
        and member_row(sample, [], 0, 0)["official_handle_finished"] == "none"
        and Counter(row["bioguide"] for row in delivered[1:]) != roster
    )
    check(results, actual == roster and len(roster) == len(delivered)
          and sum(int(row["posts_exported"]) for row in delivered) == len(posts)
          and sum(int(row["posts_on_topic"]) for row in delivered) == len(topics)
          and sum(int(row["handles_in_register"]) for row in delivered) == len(walks)
          and sum(int(row["handles_finished_both_passes"]) for row in delivered) == sum(
              row["status"] == "done" for row in walks),
          "member roster and coverage totals",
          f"serving={len(delivered)} registered_handles={len(walks)} posts={len(posts)} topic={len(topics)}",
          control)
    return rows


def overlap_checks(overlap, results):
    _, records = tsv(f.OUT / "overlap_differences.tsv")
    one_sided = [row for row in records if row["both_passes_done"] == "True" and row["comparison"] != "both"]
    f.write_tsv(f.OUT / "overlap_one_sided.tsv", DIFF_FIELDS, one_sided)
    _, complete, counts, _, _, _ = overlap
    union = counts.total()
    percent = f"{counts['both'] / union:.2%}" if union else "n/a"
    def agrees(passes, compared):
        return (
            passes > 0 and compared["both"] > 0
            and not (compared["study_only"] or compared["new_only"])
        )
    check(results, agrees(complete, counts), "overlap on seeded handles with both overlap passes complete",
          f"handles={complete}/60 matched={counts['both']} study_only={counts['study_only']} "
          f"rewalk_only={counts['new_only']} Jaccard={percent}",
          agrees(1, Counter(both=1)) and not agrees(0, Counter(both=1))
          and not agrees(1, Counter(both=1, new_only=1)))
    _, bounds = tsv(f.OUT / "repost_date_bounds.tsv")
    positions = {(h.norm(row["handle"]), row["sid"]) for row in bounds}
    position_sided = sum((row["handle"], row["status_id"]) in positions for row in one_sided)
    return complete, counts, percent, Counter(row["note"] for row in one_sided), position_sided




def build(first_export=None):
    """Export from local capture receipts and keep prior status attribution when available."""
    baseline = None
    if first_export and first_export.is_file():
        _, prior = tsv(first_export)
        baseline = {f.source_id(row): row for row in prior}
        if len(baseline) != len(prior) or "" in baseline:
            raise ValueError("The first export has invalid or repeated source IDs")
    rows, _, topics, walks, unfinished, overlap, _, _, _, results, _, _, _ = f.make_exports(
        baseline, write_checks=False)
    member_coverage(walks, rows, topics, results)
    if c.PRIOR_POSTS and not c.ONLY_HANDLE:
        overlap_checks(overlap, results)
    (c.ROOT / "check.txt").write_text("\n".join(results) + "\n", encoding="utf-8")
    print(f"{len(rows)} exported posts; {len(topics)} topic rows; {len(unfinished)} unfinished target handles",
          flush=True)
    return int(bool(unfinished) or c.SERVICE_STOP.is_set()
               or any(line.startswith("FAIL") for line in results))
