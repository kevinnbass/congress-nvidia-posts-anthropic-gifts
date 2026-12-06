#!/usr/bin/env python3
"""Export the two schemas and evaluate the coverage and comparison controls."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote as urlquote, urlsplit

import collect as c
import harvest as h

OUT = c.ROOT / "out"
WALK_FIELDS = (
    "bioguide handle account_type status stop_reason pages oldest_seen_utc newest_seen_utc posts_in_window utc"
).split()
LEADERS = {"repmoolenaar", "repbrianmast", "repgregorymeeks", "rokhanna", "senatortimscott", "senwarren"}
HEARING_DAYS = ("2026-12-01", "2026-12-02", "2026-12-03")
NAMES = re.compile(r"\b(?:nvidia|huang|jensen)\b", re.I)
STATUS_ID = re.compile(r"/status(?:es)?/([0-9]+)(?:/|$)")
SUCCESS_STOPS = {"window_start_reached", "timeline_end_profile_zero"}


def write_tsv(path, fields, rows):
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def json_lines(path):
    if path.is_file():
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                yield json.loads(line)


def saved_posts():
    for path in sorted(c.RAW.glob("*/*/*.json")):
        if c.is_saved_post(path):
            yield path, json.loads(path.read_text(encoding="utf-8"))


def window_date(envelope):
    original = c.post_dt(envelope["post"])
    if envelope.get("repost_time_basis") != "position":
        return original, None
    older = datetime.fromisoformat(envelope["repost_bound_older_utc"])
    newer = datetime.fromisoformat(envelope["repost_bound_newer_utc"])
    return older, newer


def keyword_pattern():
    code = c.SELECTOR.read_text(encoding="utf-8")
    line = next(line for line in code.splitlines() if line.startswith("KW = "))
    namespace = {"re": re}
    exec(line, namespace)
    return namespace["KW"]


def reply_matches(post, pattern):
    return bool((post.get("replying_to") or post.get("replying_to_status"))
                and not post.get("reposted_by")
                and pattern.search(c.post_text(post) + "\n" + c.quote_of(post)[0]))


def parents_and_known(members, *, new_since=None, probe_overlap=True):
    if c.SERVICE_STOP.is_set() or c.time_left() < 3:
        return
    saved = list(saved_posts())
    by_id = {path.stem: envelope["post"] for path, envelope in saved}
    pattern = keyword_pattern()
    remote = {}
    member = next((m for m in members if h.norm(m["handle"]) == "rokhanna"), None)
    if member and h.KNOWN_ID not in by_id:
        profile_path = c.STATE / "profiles" / f"{member['bioguide']}_{member['handle']}.response.json"
        profile = json.loads(profile_path.read_text()) if profile_path.is_file() else {}
        if profile.get("status") == 200:
            status, data = c.http_json(f"{c.API}/RoKhanna/status/{h.KNOWN_ID}", tries=1)
            tweet = data.get("tweet") if isinstance(data, dict) else None
            if (status == 200 and isinstance(tweet, dict) and str(tweet.get("id")) == h.KNOWN_ID
                    and h.norm((tweet.get("author") or {}).get("screen_name") or "") == "rokhanna"
                    and c.in_window(c.post_dt(tweet)) and c.save_post(member, tweet)):
                c.log(f"KNOWN recovered RoKhanna {h.KNOWN_ID} by the study's status lookup")
                path = c.RAW / member["bioguide"] / member["handle"] / f"{h.KNOWN_ID}.json"
                saved.append((path, json.loads(path.read_text(encoding="utf-8"))))
                by_id[h.KNOWN_ID] = tweet
    counts = Counter()
    for path, env in saved:
        if new_since is not None and env["fetched_at"] < new_since:
            continue
        when, _ = window_date(env)
        post = env["post"]
        if not c.in_window(when) or not reply_matches(post, pattern):
            continue
        sidecar = path.with_name(path.stem + ".parent.json")
        if sidecar.is_file():
            continue
        target = post.get("replying_to")
        reply_to = target if isinstance(target, dict) else {}
        sid = str(reply_to.get("status") or post.get("replying_to_status") or "")
        screen = str(reply_to.get("screen_name") or "i")
        parent_url = str(reply_to.get("url") or "")
        info = {}
        if sid in by_id:
            info = c._parent_from_post(by_id[sid])
        elif not sid.isascii() or not sid.isdigit():
            info = {"parent_fetch": "no_parent_id", "parent_url": parent_url, "parent_author": screen}
        elif sid in remote:
            info = remote[sid]
        elif c.time_left() >= 3 and not c.SERVICE_STOP.is_set():
            status, body = c.http_json(f"{c.API}/{urlquote(screen, safe='')}/status/{sid}", tries=1)
            tweet = body.get("tweet") if isinstance(body, dict) else None
            if status == 200 and isinstance(tweet, dict) and str(tweet.get("id") or "") == sid:
                info = c._parent_from_post(tweet)
            elif status not in ("deadline", "access_check"):
                info = {
                    "parent_url": parent_url,
                    "parent_author": screen if screen != "i" else "",
                    "parent_fetch": c._parent_fetch_label(status, body),
                    "http_status": status,
                }
            if info:
                remote[sid] = info
        if not info:
            continue
        info = dict(info)
        counts[info["parent_fetch"]] += 1
        # The study follows same-author threads. Follow locally available ancestors
        # without opening extra HTTP routes beyond the qualifying direct parent.
        author = h.norm((post.get("author") or {}).get("screen_name") or "")
        chain = info
        seen = {path.stem, sid}
        hops = 1
        while (chain.get("next_id") in by_id and chain["next_id"] not in seen
               and author and h.norm(chain.get("parent_author") or "") == author
               and h.norm(chain.get("next_author") or "") == author and hops < 12):
            seen.add(chain["next_id"])
            chain = c._parent_from_post(by_id[chain["next_id"]])
            hops += 1
        info.update(thread_hops=hops, thread_root_text=chain.get("parent_text") or "",
                    thread_root_author=chain.get("parent_author") or "",
                    thread_root_url=chain.get("parent_url") or "")
        c._write_parent_sidecar(path, info)
    c.log(f"PARENTS {dict(counts)}")
    if probe_overlap:
        probe_study_only(saved)


def probe_study_only(saved):
    """Use spare time to distinguish a live missing ID from an unavailable post."""
    if c.time_left() < 12 or c.SERVICE_STOP.is_set():
        return
    actual = set()
    for path, env in saved:
        when, _ = window_date(env)
        if when and c.OVERLAP_START <= when < c.START:
            actual.add((h.norm(env["queried_handle"]), path.stem))
    index = h.walk_index()
    candidates = h.overlap_study(h.inputs()[3])
    path = c.STATE / "overlap_status_receipts.tsv"
    previous = h.read_tsv(path) if path.is_file() else []
    seen = {(r["handle"], r["status_id"]) for r in previous}
    fields = "handle status_id http result utc".split()
    count = 0
    with path.open("a", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fields, delimiter="\t", lineterminator="\n")
        if not previous and path.stat().st_size == 0:
            writer.writeheader()
        for row in candidates:
            if count >= 12 or c.time_left() < 8 or c.SERVICE_STOP.is_set():
                break
            handle, sid = h.norm(row["handle"]), source_id(row)
            if (row["is_repost"] == "yes" or not sid or ((handle, sid) in actual or (handle, sid) in seen)
                or not all(index.get((handle, phase + "_overlap"), {}).get("status") == "ok"
                           for phase in ("timeline", "replies"))):
                continue
            status, body = c.http_json(f"{c.API}/{urlquote(row['handle'].lstrip('@'), safe='')}/status/{sid}")
            tweet = body.get("tweet") if isinstance(body, dict) else None
            if status == 200 and isinstance(tweet, dict) and str(tweet.get("id") or "") == sid:
                result = "status_still_available"
            else:
                result = c._parent_fetch_label(status, body)
            writer.writerow({"handle": handle, "status_id": sid, "http": status, "result": result,
                             "utc": datetime.now(timezone.utc).isoformat()})
            fh.flush()
            seen.add((handle, sid))
            count += 1
    c.log(f"OVERLAP direct checks attempted={count}")


def source_id(row):
    for url in (row["original_url"], row["url"]):
        match = STATUS_ID.search(urlsplit(url).path)
        if match:
            return match.group(1)
    return ""


def export_rows(members):
    rows = []
    overlap = []
    exclusions = []
    bounds = []
    actual_handles = defaultdict(set)
    for m in members:
        actual_handles[m["bioguide"]].add(h.norm(m["handle"]))
    pattern = keyword_pattern()
    for path, env in saved_posts():
        post = env["post"]
        when, newer = window_date(env)
        if when is None or not c.OVERLAP_START <= when < c.END:
            exclusions.append({"sid": path.stem, "handle": env["queried_handle"], "reason": "outside_or_missing_date"})
            continue
        in_extension = when >= c.START
        if newer and ((newer >= c.START) != in_extension or not when <= newer < c.END):
            exclusions.append({"sid": path.stem, "handle": env["queried_handle"], "reason": "uncertain_window"})
            continue
        row = c.export_row(path, env, when)
        sid = source_id(row)
        if sid != path.stem:
            exclusions.append({"sid": path.stem, "handle": env["queried_handle"], "reason": "status_id_mismatch"})
            continue
        if newer:
            bounds.append({
                "handle": env["queried_handle"], "sid": sid, "older_utc": when.isoformat(),
                "newer_utc": newer.isoformat(), "assigned_date": row["date"],
                "crosses_chicago_day": when.astimezone(c.CHI).date() != newer.astimezone(c.CHI).date(),
            })
        row["_sid"] = sid
        row["_uncertain_day"] = bool(newer and when.astimezone(c.CHI).date() != newer.astimezone(c.CHI).date())
        row["_parent_eligible"] = reply_matches(post, pattern)
        row["_raw_path"] = str(path.relative_to(c.ROOT))
        actual_handles[env["bioguide"]].add(h.norm(row["handle"]))
        (rows if in_extension else overlap).append(row)
    for row in rows:
        author = re.match(r"https://(?:x|twitter)\.com/([^/]+)/status/", row["original_url"] or row["url"])
        if row["is_repost"] == "yes" and author and h.norm(author.group(1)) in actual_handles[row["bioguide"]]:
            row["self_repost"] = "yes"
        else:
            row["self_repost"] = "no"
    write_tsv(OUT / "export_exclusions.tsv", ["sid", "handle", "reason"], exclusions)
    write_tsv(OUT / "repost_date_bounds.tsv",
              "handle sid older_utc newer_utc assigned_date crosses_chicago_day".split(), bounds)
    return rows, overlap, bounds, exclusions


def dedup(rows, baseline=None):
    baseline = baseline or {}
    by_id = defaultdict(list)
    for row in rows:
        by_id[row["_sid"]].append(row)
    chosen = []
    other = []
    for sid, group in by_id.items():
        previous = baseline.get(sid)
        keep = max(group, key=lambda row: (
            bool(previous and all(row[key] == previous[key] for key in
                 ("bioguide", "handle", "url", "date", "time_utc", "text", "is_repost"))),
            row["is_repost"] == "no",
            h.norm(row["handle"]) == h.norm(row["_queried"]),
            row["account_type"] == "official",
            len(row["quoted_text"]), len(row["text"]),
        ))
        chosen.append(keep)
        for row in group:
            if row is keep:
                continue
            other.append({
                **row, "sid": sid, "kept_handle": keep["handle"], "kept_url": keep["url"],
                "text_matches_kept": row["text"] == keep["text"], "raw_path": row["_raw_path"],
            })
    write_tsv(OUT / "repeated_status_occurrences.tsv",
              "sid bioguide handle account_type date url is_repost kept_handle kept_url text_matches_kept raw_path".split(),
              other)
    return sorted(chosen, key=lambda r: (r["date"], r["time_utc"], r["_sid"], r["handle"])), other


def aggregate_walks(registry, never_seen, index, rows):
    per_handle = Counter(h.norm(row["_queried"]) for row in rows)
    result = []
    for reg in registry:
        handle = h.norm(reg["handle"])
        timeline = index.get((handle, "timeline"))
        replies = index.get((handle, "replies"))
        attempts = [r for r in (timeline, replies) if r is not None]
        if handle in never_seen:
            status, reason = "not_collected", "study_never_seen"
        elif reg["decision"] != "collected":
            status, reason = "not_collected", f"study_{reg['decision']}"
        else:
            reason = ";".join(f"{name}={row['stop_reason'] if row else 'not_attempted'}"
                              for name, row in (("timeline", timeline), ("replies", replies)))
            if len(attempts) == 2 and all(r["status"] == "ok" and r["stop_reason"] in SUCCESS_STOPS for r in attempts):
                status = "done"
            elif attempts:
                status = "failed" if any(r["status"] != "ok" for r in attempts) else "unfinished"
            else:
                status = "not_walked"
        oldest = [r["oldest_seen_utc"] for r in attempts if r["oldest_seen_utc"]]
        newest = [r["newest_seen_utc"] for r in attempts if r["newest_seen_utc"]]
        result.append({
            "bioguide": reg["bioguide"], "handle": reg["handle"], "account_type": reg["account_type"],
            "status": status, "stop_reason": reason, "pages": sum(int(r["pages"]) for r in attempts),
            "oldest_seen_utc": min(oldest, default=""), "newest_seen_utc": max(newest, default=""),
            "posts_in_window": per_handle[handle], "utc": max((r["utc"] for r in attempts), default=""),
        })
    return result


def overlap_result(overlap, sample, index):
    old = h.overlap_study(sample)
    ids_for = lambda rows, key: {(h.norm(r[key]), source_id(r)): r for r in rows if source_id(r)}
    baseline = ids_for(old, "handle")
    new = ids_for(overlap, "_queried")
    complete = {
        handle for handle in sample
        if all(index.get((handle, f"{phase}_overlap"), {}).get("status") == "ok" for phase in ("timeline", "replies"))
    }
    old_keys, new_keys = set(baseline), set(new)
    receipts_path = c.STATE / "overlap_status_receipts.tsv"
    receipts = {(r["handle"], r["status_id"]): r for r in h.read_tsv(receipts_path)} if receipts_path.is_file() else {}
    records = []
    for handle, sid in sorted(old_keys | new_keys):
        key = (handle, sid)
        a, b = baseline.get(key), new.get(key)
        if a and b:
            category, explanation = "both", "same_status_id" if a["date"] == b["date"] else "same_status_id_date_differs"
        elif a:
            category = "study_only"
            explanation = "walk_unfinished" if handle not in complete else (
                "retweet_timing_unverified" if a["is_repost"] == "yes" else "missing_from_rewalk_cause_unknown")
        else:
            category = "new_only"
            explanation = "retweet_timing_unverified" if b["is_repost"] == "yes" else "new_to_collection_cause_unknown"
        receipt = receipts.get(key, {})
        if category == "study_only" and receipt:
            explanation = receipt["result"]
        records.append({
            "handle": handle, "status_id": sid, "comparison": category, "note": explanation,
            "direct_status_http": receipt.get("http", ""),
            "study_date": a["date"] if a else "", "study_url": a["url"] if a else "",
            "extension_date": b["date"] if b else "", "extension_url": b["url"] if b else "",
            "both_passes_done": handle in complete,
        })
    by_handle = defaultdict(Counter)
    for row in records:
        by_handle[row["handle"]][row["comparison"]] += 1
    sample_rows = []
    for handle in sorted(sample):
        sample_rows.append({"handle": handle, "both_passes_done": handle in complete, **{
            k: by_handle[handle][k] for k in ("both", "study_only", "new_only")
        }})
    write_tsv(OUT / "overlap_sample.tsv", "handle both_passes_done both study_only new_only".split(), sample_rows)
    write_tsv(OUT / "overlap_differences.tsv",
              "handle status_id comparison note direct_status_http study_date study_url extension_date extension_url both_passes_done".split(),
              records)
    return (Counter(r["comparison"] for r in records), len(complete),
            Counter(r["comparison"] for r in records if r["both_passes_done"]),
            Counter(r["note"] for r in records), len(baseline), len(new))


def valid_date(row, bounds):
    try:
        day = date.fromisoformat(row["date"])
        if not c.START.date() <= day <= c.END.astimezone(c.CHI).date():
            return False
        if row["time_utc"]:
            when = datetime.fromisoformat(row["time_utc"])
            return c.in_window(when) and when.astimezone(c.CHI).date() == day
        interval = bounds.get((h.norm(row.get("_queried") or row["handle"]), source_id(row)))
        if row["repost_time_basis"] != "position" or not interval:
            return False
        older = datetime.fromisoformat(interval["older_utc"])
        newer = datetime.fromisoformat(interval["newer_utc"])
        return c.START <= older <= newer < c.END and older.astimezone(c.CHI).date() == day
    except (TypeError, ValueError):
        return False


def check_results(walks, registry, rows, topics, bounds, overlap, known_status, *, write=True):
    results = []
    def check(passed, name, detail, control):
        results.append(f"{'PASS' if passed else 'FAIL'} | {name} | {detail} | control: {'PASS' if control else 'FAIL'}")

    expected = Counter((r["bioguide"], h.norm(r["handle"])) for r in registry)
    actual = Counter((r["bioguide"], h.norm(r["handle"])) for r in walks)
    control = actual - Counter({next(iter(actual)): 1}) != expected if actual else False
    check(actual == expected, "one walk row per register handle", f"registry={len(registry)} walks={len(walks)}", control)
    bound_index = {(h.norm(r["handle"]), r["sid"]): r for r in bounds}
    good = {
        "date": c.START.date().isoformat(), "time_utc": c.START.isoformat(),
        "repost_time_basis": "", "handle": "@control", "url": "", "original_url": "",
    }
    bad = {**good, "date": (c.START.date() - timedelta(days=1)).isoformat(),
           "time_utc": (c.START - timedelta(seconds=1)).isoformat()}
    after = {**good, "date": c.END.astimezone(c.CHI).date().isoformat(), "time_utc": c.END.isoformat()}
    date_ctl = valid_date(good, bound_index) and not valid_date(bad, bound_index) and not valid_date(after, bound_index)
    bad_count = sum(not valid_date(r, bound_index) for r in rows)
    check(bad_count == 0, "exported Chicago dates and cutoff", f"checked={len(rows)} outside_or_unverifiable={bad_count}", date_ctl)
    check(date_ctl, "planted dates rejected", "pre-window date and exact exclusive end rejected", date_ctl)

    def unique(items):
        keys = [source_id(r) for r in items]
        return all(keys) and len(set(keys)) == len(keys)
    duplicate = {**good, "url": "https://x.com/control/status/1234567890"}
    control = unique([duplicate]) and not unique([duplicate, {**duplicate, "url": "https://x.com/other/status/1234567890"}])
    check(unique(rows) and unique(topics), "no repeated status id",
          f"all={len(rows)} topic={len(topics)}", control)

    result, complete, _, _, old_n, new_n = overlap
    full_union = result.total()
    rate = result["both"] / full_union if full_union else 0
    def agrees(complete_count, hits, union):
        return complete_count == 60 and union > 0 and hits == union
    control = agrees(60, 1, 1) and not agrees(59, 1, 1) and not agrees(60, 1, 2)
    if c.PRIOR_POSTS and not c.ONLY_HANDLE:
        check(agrees(complete, result["both"], full_union), "60-handle study overlap",
          f"matched={result['both']} study_only={result['study_only']} new_only={result['new_only']} "
          f"study={old_n} rewalk={new_n} both_passes_done={complete}/60 Jaccard={rate:.2%}", control)

    def known(rows):
        return next((row for row in rows if source_id(row) == h.KNOWN_ID
                     and row["is_repost"] == "no" and h.norm(row["handle"]) == "rokhanna"
                     and row["date"] in ("2026-12-03", "2026-12-04") and matches_saved_quote(row)), None)
    planted = {**good, "handle": "@RoKhanna", "date": "2026-12-03",
               "url": f"https://x.com/RoKhanna/status/{h.KNOWN_ID}",
               "is_repost": "no",
               "text": "I’m calling for the impeachment of Trump’s Commerce Secretary Howard Lutnick. "
                       "He killed the investigations into NVIDIA after our most sensitive chips were found in China."}
    hit = known(rows)
    control = bool(known([planted])) and not known([{**planted, "text": "wrong text"}])
    if any(h.norm(row["handle"]) == "rokhanna" for row in walks) and (
            c.START.date().isoformat() <= "2026-12-03" <= c.END.date().isoformat()):
        check(bool(hit), "known Ro Khanna post",
              f"{hit['url']} {hit['date']} Chicago {hit['time_utc']}" if hit else known_status, control)

    leaders = defaultdict(Counter)
    for r in rows:
        handle = h.norm(r["handle"])
        if handle in LEADERS and r["date"] in HEARING_DAYS and not r["_uncertain_day"]:
            leaders[handle][r["date"]] += 1
    def all_three(by_day):
        return all(by_day.get(day) for day in HEARING_DAYS)
    complete_leaders = [handle for handle, by_day in leaders.items() if all_three(by_day)]
    control = all_three(dict.fromkeys(HEARING_DAYS, 1)) and not all_three({HEARING_DAYS[0]: 1})
    leader_info = " · ".join(f"@{handle} " + "/".join(str(leaders[handle][d]) for d in HEARING_DAYS)
                            for handle in sorted(LEADERS))
    if any(h.norm(row["handle"]) in LEADERS for row in walks) and (
            c.START.date().isoformat() <= HEARING_DAYS[0] <= c.END.date().isoformat()) and not c.ONLY_HANDLE:
        check(bool(complete_leaders), "committee leader posts on Dec. 1, 2 and 3",
          f"daily counts Dec. 1/2/3 {leader_info}", control)
    if write:
        (c.ROOT / "check.txt").write_text("\n".join(results) + "\n", encoding="utf-8")
    return hit, leader_info, complete_leaders, results


def matches_saved_quote(row):
    def normalize(value):
        return " ".join(value.replace("’", "'").split()).casefold()
    text = normalize(row["text"])
    return "i'm calling for the impeachment of trump's commerce secretary howard lutnick." in text and (
        "he killed the investigations into nvidia after our most sensitive chips were found in china." in text)


def make_exports(baseline=None, *, write_checks=True):
    registry, members, never_seen, sample = h.inputs()
    index = h.walk_index()
    all_rows, older, bounds, excluded = export_rows(members)
    rows, other_occurrences = dedup(all_rows, baseline)
    topics = [row for row in rows if row["topics"]]
    all_fields = ('bioguide name handle account_type date url text topics topic_basis stance stance_basis is_repost self_repost time_utc original_url quoted_text quoted_url link_urls is_reply repost_time_basis likes reposts replies quotes bookmarks views lang media_urls media_files media_types card_title card_description article_text parent_url parent_author parent_text parent_fetch').split()
    topic_fields = all_fields[:13]
    write_tsv(OUT / "posts_all_ext.tsv", all_fields, rows)
    write_tsv(OUT / "posts_ext_topic.tsv", topic_fields, topics)
    walks = aggregate_walks(registry, never_seen, index, all_rows)
    write_tsv(OUT / "walks.tsv", WALK_FIELDS, walks)
    unfinished = [r for r in walks if r["status"] not in {"done", "not_collected"}]
    write_tsv(OUT / "remaining_handles.tsv", WALK_FIELDS, unfinished)
    # Read the public TSVs back and check their serialized IDs and dates.
    for path, fields, expected in (
        (OUT / "posts_all_ext.tsv", all_fields, rows),
        (OUT / "posts_ext_topic.tsv", topic_fields, topics),
    ):
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh, delimiter="\t")
            assert reader.fieldnames == fields, path
            observed = list(reader)
        assert len(observed) == len(expected), path
        for raw_row, exported in zip(expected, observed, strict=True):
            assert all(str(raw_row[field]) == exported[field] for field in fields), path
    overlap = overlap_result(older, sample, index)
    known_status = next((r["stop_reason"] for r in walks if h.norm(r["handle"]) == "rokhanna"), "no row found")
    hit, leader_info, complete_leaders, checks = check_results(
        walks, registry, rows, topics, bounds, overlap, known_status, write=write_checks)
    return rows, all_rows, topics, walks, unfinished, overlap, hit, leader_info, complete_leaders, checks, bounds, excluded, other_occurrences
