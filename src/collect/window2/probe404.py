"""Sample first-page 404s from the frozen Round 1 walk ledger."""
import csv
import json
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

import collect as c
import finalize as f
import harvest as h

PROBE = c.STATE / "probe404"
PHASES = ("timeline", "replies")


def roster():
    _, members, _, _ = h.inputs()
    original_register = {h.norm(row["handle"]): row for row in h.read_tsv(c.ACCOUNTS)}
    remaining = {h.norm(row["handle"]) for row in h.read_tsv(f.OUT / "remaining_handles.tsv")}
    member_by_handle = {h.norm(m["handle"]): m for m in members if h.norm(m["handle"]) in remaining}
    index = h.walk_index()
    counts, most_recent = Counter(), {}
    with (c.PRIOR_POSTS).open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            handle = h.norm(row["handle"])
            if handle in member_by_handle and row["is_repost"] == "no":
                counts[handle] += 1
                if handle not in most_recent or row["date"] > most_recent[handle]["date"]:
                    most_recent[handle] = row
    sampled = {}
    for phase in PHASES:
        candidates = [
            handle for handle, member in member_by_handle.items()
            if handle not in sampled and handle in most_recent
            and original_register[handle]["bioguide"] == member["bioguide"]
            and original_register[handle]["decision"] == "collected"
            and index.get((handle, phase), {}).get("stop_reason") == "timeline_404"
            and index[(handle, phase)]["pages"] == "0"
        ]
        candidates.sort(key=lambda handle: (most_recent[handle]["date"] < "2026-11-24", handle))
        for handle in candidates[:6]:
            member = member_by_handle[handle]
            latest = most_recent[handle]
            sampled[handle] = {
                "handle": member["handle"], "bioguide": member["bioguide"], "phase": phase,
                "study_register_handle": original_register[handle]["handle"],
                "study_posts": counts[handle], "study_latest_date": latest["date"],
                "study_latest_handle": latest["handle"], "study_latest_id": f.source_id(latest),
                "study_latest_url": latest["url"],
                "request_url": c.timeline_request(member["handle"], None, phase == "replies"),
            }
    return list(sampled.values())


def response(row):
    handle = h.norm(row["handle"])
    meta = PROBE / f"{handle}.json"
    raw_path = PROBE / f"{handle}.body"
    if meta.is_file():
        return json.loads(meta.read_text(encoding="utf-8"))
    if raw_path.exists():
        raise RuntimeError(f"Probe receipt for {handle} was interrupted")
    started = datetime.now(c.timezone.utc).isoformat()

    def save(status, raw, headers, utc):
        with raw_path.open("xb") as fh:
            fh.write(raw)
        metadata = {
            "http": status, "utc": utc,
            "content_type": headers.get("Content-Type", ""),
            "retry_after": headers.get("Retry-After", ""),
        }
        with meta.open("x", encoding="utf-8") as fh:
            json.dump(metadata, fh)

    status, _ = c.http_json(row["request_url"], receipt=save)
    if not meta.is_file():
        return {"http": status, "utc": started}
    return json.loads(meta.read_text(encoding="utf-8"))


def describe(row, metadata):
    handle = h.norm(row["handle"])
    raw_path = PROBE / f"{handle}.body"
    payload = raw_path.read_bytes() if raw_path.is_file() else b""
    try:
        body = json.loads(payload)
    except (ValueError, UnicodeError):
        body = {}
    body = body if isinstance(body, dict) else {}
    posts = body.get("results")
    actors = {}
    for post in posts if isinstance(posts, list) else []:
        actor = post.get("reposted_by") or post.get("author") or {}
        if actor.get("screen_name"):
            actors[actor["screen_name"]] = str(actor.get("id", ""))
    problem = str(body.get("message") or body.get("error") or body.get("reason") or "")[:240]
    public_match = any(h.norm(screen) == handle for screen in actors)
    renamed = [screen for screen, uid in actors.items()
               if uid and uid == row.get("study_raw_user_id") and h.norm(screen) != handle]
    status = metadata["http"]
    if status == 200 and public_match:
        finding = "matching_timeline_returned"
    elif status == 200 and renamed:
        finding = "same_id_different_handle"
    elif re.search(r"\bsuspend", problem, re.I):
        finding = "source_reports_suspension"
    elif re.search(r"\b(?:private|protect)", problem, re.I):
        finding = "source_reports_private"
    elif status == 404:
        finding = "404_account_status_unresolved"
    else:
        finding = f"response_{status}"
    requested = urlsplit(row["request_url"]).path.split("/")[-2]
    raw_handle = row.get("study_raw_handle", "")
    spelling = ("identical" if requested == raw_handle else
                "case_only" if raw_handle and h.norm(requested) == h.norm(raw_handle) else
                "different_name" if raw_handle else "raw_missing")
    return {**row, **metadata, "body_keys": ",".join(sorted(body)),
            "body_note": problem or (payload[:90].decode("utf-8", "replace") if not body else ""),
            "posts_returned": len(posts) if isinstance(posts, list) else "",
            "response_actors": ";".join(actors), "spelling_comparison": spelling, "finding": finding,
            "saved_body": str(raw_path.relative_to(c.ROOT)) if raw_path.is_file() else ""}


def main():
    csv.field_size_limit(10**9)
    if not c.PRIOR_POSTS:
        return
    rows = roster()
    if not rows:
        return
    PROBE.mkdir(exist_ok=True)
    results = []
    with c.acquire_lock():
        for row in rows:
            if c.SERVICE_STOP.is_set():
                meta = {"http": "not_requested_after_access_check", "utc": ""}
            else:
                meta = response(row)
            result = describe(row, meta)
            results.append(result)
            c.log(f"PROBE @{row['handle']} {row['phase']} {meta['http']} {result['finding']}")
    fields = list(dict.fromkeys(key for row in results for key in row))
    f.write_tsv(c.ROOT / "out/probe404.tsv", fields, results)
    print(dict(Counter(str(row["http"]) for row in results)))
