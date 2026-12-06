"""Export Round 3 and compare it with the frozen Round 2 receipts and coding keys."""
from __future__ import annotations

import csv
import gzip
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from urllib.parse import parse_qs, urlsplit

import collect as c
import export_round2 as e2
import finalize as f
import harvest as h
import resume as r
import retry_round3 as rr

OUTSIDE_TARGET = {"unreachable", "rejected"}


def json_cell(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def post_index(rows):
    result = {f.source_id(row): row for row in rows}
    assert len(rows) == len(result) and all(result)
    return result


def account_pair(row):
    return row["bioguide"], h.norm(row["handle"])


def finished_handles(registry, walks):
    walk_index = {account_pair(row): row for row in walks}
    result = defaultdict(set)
    for row in registry:
        bio, handle = account_pair(row)
        walk = walk_index.get((bio, handle), {})
        if walk.get("status") == "done":
            stops = dict(part.split("=", 1) for part in walk["stop_reason"].split(";"))
            if set(stops) == set(r.PHASES) and all(reason in f.SUCCESS_STOPS for reason in stops.values()):
                result[bio].add(handle)
    return result


def coverage_by_rule(roster, registry, walks):
    finished = finished_handles(registry, walks)
    by_member = defaultdict(set)
    targets = defaultdict(set)
    for row in registry:
        bio, handle = account_pair(row)
        by_member[bio].add(handle)
        if row["decision"] not in OUTSIDE_TARGET:
            targets[bio].add(handle)
    strict = {bio for bio in roster if by_member[bio] and by_member[bio] <= finished[bio]}
    accepted = {bio for bio in roster if targets[bio] <= finished[bio]}
    return strict, accepted, {bio for bio in roster if not targets[bio]}


def retention(old, new, results):
    fields = "status_id fields round2_url round3_url round2_date round3_date round2_text round3_text".split()

    def compare(before, after):
        diff = []
        for sid, previous in before.items():
            current = after.get(sid, {})
            changed = ["missing_status_id"] if not current else [
                key for key in ("date", "time_utc", "text", "url", "bioguide", "handle")
                if previous[key] != current[key]
            ]
            if changed:
                diff.append({"status_id": sid, "fields": ";".join(changed), **{
                    f"round{round_no}_{key}": row.get(key, "")
                    for round_no, row in ((2, previous), (3, current)) for key in ("url", "date", "text")
                }})
        return diff

    diff = compare(old, new)
    f.write_tsv(f.OUT / "round2_post_differences.tsv", fields, diff)
    witness = {field: "saved" for field in ("date", "time_utc", "text", "url", "bioguide", "handle")}
    first_id, first = next(iter(old.items()), ("example", witness))
    canary = {first_id: first}
    controls = (not compare(canary, canary) and bool(compare(canary, {}))
                and compare(canary, {first_id: {**first, "text": "planted diff"}})[0]["fields"] == "text"
                and compare(canary, {first_id: {**first, "date": "planted date"}})[0]["fields"] == "date")
    e2.check(results, not diff, "Round 2 IDs, dates, text and attribution retained",
             f"round2={len(old)} unchanged={len(old) - len(diff)} differences={len(diff)}", controls)
    return diff


def new_posts(old, new, topics, results):
    topic_ids = set(post_index(topics))
    additions = [
        {"status_id": sid, "url": row["url"], "bioguide": row["bioguide"], "member": row["name"],
         "handle": row["handle"], "date": row["date"], "on_topic": "yes" if sid in topic_ids else "no"}
        for sid, row in new.items() if sid not in old
    ]
    fields = "status_id url bioguide member handle date on_topic".split()
    f.write_tsv(f.OUT / "new_in_round3.tsv", fields, additions)
    output_fields, output = e2.tsv(f.OUT / "new_in_round3.tsv")
    ids = {row["status_id"] for row in output}
    control = {"new"} == {"old", "new"} - {"old"} and {"old"} != {"old", "new"} - {"old"}
    e2.check(results, output_fields == fields and ids == new.keys() - old.keys() and output == additions,
             "Round 3 status additions read back",
             f"added={len(additions)} on_topic={sum(row['on_topic'] == 'yes' for row in additions)}", control)
    return additions


def audit_events(events, plan, phase_before, phase_now, results):
    target_keys = {(row["handle"], row["phase"]) for row in plan}
    begun = Counter()
    clock_by_handle = {}
    finished_at = {}
    pending = {}
    opens = 0
    minimum_handle = float("inf")
    scope_ok = True
    request_meta_ok = True
    request_rows = []
    for row in events:
        handle, phase, number = row["handle"], row["phase"], row["attempt"]
        key = handle, phase
        attempt = handle, phase, number
        scope_ok &= key in target_keys
        if row["event"] == "begin":
            begun[key] += 1
            at = rr.stamp(row["utc"])
            if handle in clock_by_handle:
                minimum_handle = min(minimum_handle, at - clock_by_handle[handle])
            clock_by_handle[handle] = at
            opens += (handle in pending)
            pending[handle] = attempt
            scope_ok &= begun[key] == number
        elif row["event"] == "request":
            url = urlsplit(row["request_url"])
            query = parse_qs(url.query)
            request_meta_ok &= url.scheme == "https" and url.netloc == "api.fxtwitter.com"
            request_meta_ok &= row["kind"] == "profile" or (query.get("with_replies") == ["true"]) == (phase == "replies")
            path = c.ROOT / row["response"]
            request_meta_ok &= path.is_file() and path.resolve().is_relative_to(rr.RECEIPTS)
            if path.is_file():
                with gzip.open(path, "rb") as stream:
                    raw = stream.read()
                try:
                    body = json.loads(raw)
                except (ValueError, UnicodeError):
                    body = {}
                request_meta_ok &= all(row[k] == v for k, v in rr.response_info(row["status"], body).items())
                row["body_account_id"] = rr.numeric(body.get("id")) if isinstance(body, dict) else ""
            request_rows.append(row)
            clock_by_handle[handle] = max(clock_by_handle.get(handle, 0), rr.stamp(row["utc"]))
        elif row["event"] == "finish":
            scope_ok &= pending.pop(handle, None) == attempt
            finished_at[key] = row
            clock_by_handle[handle] = rr.stamp(row["utc"])
    starts = sorted(datetime.fromisoformat(row["started"]) for row in request_rows)
    minimum_requests = min(((after - before).total_seconds() for before, after in zip(starts, starts[1:])), default=float("inf"))
    settled = {key: item for key, item in phase_before.items() if r.completed(item)}
    changes = sum(phase_now.get(key) != row for key, row in settled.items())
    max_n = max(begun.values(), default=0)
    good_gap = lambda elapsed: elapsed >= rr.GAP_SECONDS
    req_gap = lambda elapsed: elapsed >= 3
    e2.check(results, scope_ok and changes == 0 and max_n <= rr.MAX_ATTEMPTS
             and not pending and not opens and good_gap(minimum_handle),
             "retry scope, previous pass receipts, attempt limit and spacing",
             f"target_passes={len(target_keys)} attempted_passes={len(begun)} attempts={begun.total()} "
             f"preserved_completed={len(settled) - changes}/{len(settled)} max_per_pass={max_n} "
             f"minimum_same_handle_gap_seconds={minimum_handle:.3f} unclosed_attempts={len(pending)}",
             good_gap(600) and not good_gap(599) and not ({("control", "timeline")} <= target_keys))
    e2.check(results, request_meta_ok and req_gap(minimum_requests),
             "FxTwitter request receipts and global spacing",
             f"receipts={len(request_rows)} minimum_request_gap_seconds={minimum_requests:.6f}",
             req_gap(3) and not req_gap(2.99) and urlsplit("https://example.invalid/").netloc != "api.fxtwitter.com")
    duration = Counter(str(row["status"]) for row in request_rows)
    return duration, begun, finished_at


def show_request(row, *, with_actors=True):
    url = urlsplit(row["request_url"])
    route = url.path + ("?with_replies=true" if "with_replies=true" in url.query else "")
    entry = {
        "phase": row["phase"], "attempt": row["attempt"], "kind": row["kind"], "started_utc": row["started"],
        "route": route, "http": row["status"], "detail": row["detail"], "response": row["response"],
    }
    if with_actors:
        entry["identities"] = (
            [row["profile"]] if row["kind"] == "profile" and row["profile"] else row["actors"]
        )
        entry["result_count"] = row["result_count"]
    if row["retry_after"]:
        entry["retry_after"] = row["retry_after"]
    if row.get("body_account_id"):
        entry["reported_account_id"] = row["body_account_id"]
    return entry


def case_tables(registry, walks, posts, unfinished, index, events, plan, results):
    plan_by_handle = defaultdict(list)
    for row in plan:
        plan_by_handle[row["handle"]].append(row)
    by_handle = defaultdict(list)
    for row in events:
        by_handle[row["handle"]].append(row)
    by_bio = defaultdict(list)
    for row in registry:
        by_bio[row["bioguide"]].append(row)
    registry_by_handle = {h.norm(row["handle"]): row for row in registry}
    history = {row["handle"]: row for row in h.read_tsv(rr.HISTORY)}
    walk_index = {h.norm(row["handle"]): row for row in walks}
    posts_by_handle = Counter(account_pair(row) for row in posts)

    def observations(handle):
        return [row for row in by_handle[handle] if row["event"] == "request"]

    def raw_ids(row):
        return {actor["account_id"] for actor in json.loads(row["study_raw_folder_actors"])} | (
            set(filter(None, row["study_exact_ids"].split(";")))
        )

    def known_ids(row):
        handle = h.norm(row["handle"])
        recent = history.get(handle, {"study_exact_ids": "", "round2_exact_ids": ""})
        current = [
            actor["account_id"] for obs in observations(handle)
            for actor in [obs["profile"], *obs["actors"]]
            if actor.get("account_id") and h.norm(actor["screen_name"]) == handle
        ]
        planned = [item["id_route"].split(":")[1] for item in plan_by_handle[handle] if item["id_route"]]
        evidence = current + planned + recent["round2_exact_ids"].split(";") + recent["study_exact_ids"].split(";")
        return set([*evidence, row["user_id"]]) - {""}

    case_rows = {}
    report_rows = {}
    remaining_handles = {h.norm(row["handle"]) for row in unfinished}
    identity_handles = {r["handle"] for r in plan if r["prior_stop"] == "unverified_timeline_identity"}
    requested = identity_handles | remaining_handles
    if not requested:
        return [], []
    for handle in sorted(requested):
        reg = registry_by_handle[handle]
        bio = reg["bioguide"]
        hist = history.get(handle, {
            "study_posts": "", "study_raw_folder_actors": "[]",
            "study_exact_ids": "", "study_exact_evidence": "{}",
        })
        requests = observations(handle)
        profiles = [row for row in requests if row["kind"] == "profile"]
        timelines = [row for row in requests if row["kind"] == "timeline" and row["first_page"]]
        numeric_routes = [row for row in timelines if "/profile/id:" in row["request_url"]]
        screen_routes = [row for row in timelines if "/profile/id:" not in row["request_url"]]
        ids = raw_ids(hist)
        prior_ids = ids | ({reg["user_id"]} if reg["user_id"] else set())
        if not prior_ids:
            prior_ids = known_ids(reg)
        live = { (actor["screen_name"], actor["account_id"])
                 for response in requests if response["status"] == 200
                 for actor in [response["profile"], *response["actors"]] if actor.get("screen_name") }
        matches = []
        companion = []
        for sibling in by_bio[bio]:
            sibling_handle = h.norm(sibling["handle"])
            if sibling_handle == handle:
                continue
            walk = walk_index[sibling_handle]
            shared = prior_ids & known_ids(sibling)
            data = {
                "handle": sibling["handle"], "decision": sibling["decision"],
                "both_passes_finished": walk["status"] == "done",
                "passes": walk["stop_reason"], "exported_posts": posts_by_handle[bio, sibling_handle],
            }
            companion.append(data)
            if shared:
                matches.append({**data, "shared_ids": sorted(shared), "same_id_live_actor": any(
                    h.norm(screen) == sibling_handle and uid in shared for screen, uid in live),
                    "companion_study_id_evidence": json.loads(history.get(sibling_handle, {}).get("study_exact_evidence", "{}")),
                    "companion_round2_id_evidence": json.loads(history.get(sibling_handle, {}).get("round2_exact_evidence", "{}")),
                })
        stops = {phase: index.get((handle, phase), {}).get("stop_reason", "") for phase in r.PHASES}
        different_profile_id = any(
            (uid := obs.get("body_account_id")) and uid not in prior_ids
            and prior_ids and obs["detail"] == "User is suspended" for obs in profiles
        )
        if different_profile_id or any("identity_conflict" in reason for reason in stops.values()):
            reading = "reassigned"
        elif any(uid in prior_ids and h.norm(screen) != handle for screen, uid in live):
            reading = "renamed"
        elif "account_suspended" in stops.values() or any(
            re.search(r"\baccount\b.*\b(deactivated|deleted)\b", row["detail"], re.I) for row in requests
        ):
            reading = "gone"
        elif any(h.norm(screen) == handle and uid in prior_ids for screen, uid in live) and any(
            row["status"] != 200 or row["empty_page"] for row in requests
        ):
            reading = "intermittent"
        else:
            reading = "unknown"
        latest_profile = profiles[-1] if profiles else {}
        profile = latest_profile.get("profile") or {}
        attempts = {}
        for evt in by_handle[handle]:
            key = evt["phase"], evt["attempt"]
            attempt = attempts.setdefault(key, {"phase": key[0], "attempt": key[1], "requests": []})
            if evt["event"] == "begin":
                attempt.update(started_utc=evt["utc"], timeline_route=evt["route"])
            elif evt["event"] == "finish":
                attempt.update(finished_utc=evt["utc"], status=evt["status"], stop_reason=evt["reason"],
                               observed_stop=evt["observed_reason"], pages=evt["pages"], saved_posts=evt["saved"])
            else:
                attempt["requests"].append(show_request(evt, with_actors=evt["first_page"]))
        row = {
            "bioguide": bio, "member": reg["name"], "register_handle": reg["handle"],
            "register_decision": reg["decision"], "register_account_id": reg["user_id"],
            "first_window_posts": hist["study_posts"], "first_window_raw_account_ids": ";".join(sorted(ids)),
            "first_window_raw_folder_actors": hist["study_raw_folder_actors"],
            "first_window_exact_actor_evidence": hist["study_exact_evidence"],
            "profile_http": latest_profile.get("status", ""),
            "profile_account_id": profile.get("account_id") or latest_profile.get("body_account_id", ""),
            "profile_screen_name": profile.get("screen_name", ""), "profile_name": profile.get("name", ""),
            "profile_detail": latest_profile.get("detail", ""),
            "profile_response": latest_profile.get("response", ""),
            "profile_responses": json_cell([show_request(row) for row in profiles]),
            "screen_timeline_responses": json_cell([show_request(row) for row in screen_routes]),
            "numeric_timeline_responses": json_cell([show_request(row) for row in numeric_routes]),
            "same_account_companions": json_cell(matches),
            "companion_same_id_both_passes_finished": (
                "yes" if any(item["both_passes_finished"] for item in matches) else "no" if matches else "none"
            ),
            "timeline_latest_stop": stops["timeline"], "replies_latest_stop": stops["replies"],
            "reading": reading,
        }
        case_rows[handle] = row
        report_rows[handle] = (row, matches, live)
        if handle in remaining_handles:
            row = {
                **row, "companion_passes_finished": ";".join(phase for phase in r.PHASES if
                                                            r.completed(index.get((handle, phase), {}))),
                "companion_register_handles": json_cell(companion),
                "routes_tried": ";".join(dict.fromkeys(show_request(item)["route"] for item in requests)),
                "round3_attempts": json_cell(list(attempts.values())),
                "round2_failed_passes": json_cell({row["phase"]: {"stop": row["prior_stop"], "utc": row["prior_utc"]}
                                                   for row in plan_by_handle[handle]}),
                "retry_disposition": ("same ID returned another registered handle"
                                      if any(item["same_id_live_actor"] for item in matches) else
                                      "source stopped this account" if any(reason in rr.STOP_HANDLE for reason in stops.values()) else
                                      "public passes incomplete"),
            }
            case_rows[handle] = row
    identity = [report_rows[handle][0] for handle in sorted(identity_handles)]
    still = [case_rows[handle] for handle in sorted(remaining_handles)]
    base_fields = list(next(iter(report_rows.values()))[0])
    still_fields = [*base_fields, *"companion_passes_finished companion_register_handles routes_tried round3_attempts round2_failed_passes retry_disposition".split()]
    f.write_tsv(f.OUT / "identity_cases.tsv", base_fields, identity)
    f.write_tsv(f.OUT / "still_failed.tsv", still_fields, still)
    actual_identity = [h.norm(row["register_handle"]) for row in h.read_tsv(f.OUT / "identity_cases.tsv")]
    actual_failed = [h.norm(row["register_handle"]) for row in h.read_tsv(f.OUT / "still_failed.tsv")]
    valid = lambda actual, expected: len(actual) == len(expected) and set(actual) == expected
    e2.check(results, valid(actual_identity, identity_handles) and valid(actual_failed, remaining_handles),
             "identity and open-handle tables cover the requested cases",
             f"identity_cases={len(identity)} still_failed={len(still)}",
             valid(["canary"], {"canary"}) and not valid([], {"canary"}) and not valid(["canary"] * 2, {"canary"}))
    return [report_rows[handle] for handle in sorted(identity_handles)], still


def build():
    rr.configure()
    if not (rr.BASE / "ready").is_file():
        raise ValueError("The retry has no saved pre-retry snapshot")
    registry, _, _, _ = h.inputs()
    prior = post_index(h.read_tsv(rr.BASE / "posts_all_ext.tsv"))
    records, _, topics, walks, unfinished, overlap, _, _, _, results, _, _, _ = f.make_exports(
        prior, write_checks=False)
    exported = post_index(records)
    retention(prior, exported, results)
    additions = new_posts(prior, exported, topics, results)
    e2.member_coverage(walks, records, topics, results)
    if c.PRIOR_POSTS and not c.ONLY_HANDLE:
        e2.overlap_checks(overlap, results)
    _, accepted, _ = coverage_by_rule(
        {row["bioguide"] for row in e2.tsv(f.OUT / "coverage_members.tsv")[1]}, registry, walks)
    if rr.PLAN.is_file():
        plan = h.read_tsv(rr.PLAN)
        events = list(f.json_lines(rr.EVENTS))
        observed = h.walk_index()
        audit_events(events, plan, rr.phase_index(rr.BASE / "pass_walks.tsv"), observed, results)
        case_tables(registry, walks, records, unfinished, observed, events, plan, results)
    (c.ROOT / "check.txt").write_text("\n".join(results) + "\n", encoding="utf-8")
    print(f"{len(records)} exported posts, {len(additions)} added, {len(accepted)} covered members "
          f"under the accepted-handle rule and {len(unfinished)} unfinished target handles", flush=True)
    return int(bool(unfinished) or c.SERVICE_STOP.is_set() or any(line.startswith("FAIL") for line in results))
