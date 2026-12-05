"""Make one bounded follow-up on incomplete passes with a supported public route."""
import csv
import json
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import collect as c
import finalize as f
import harvest as h
import resume as r

TRANSIENT = {"timeline_408", "timeline_500", "timeline_502", "timeline_503",
             "timeline_504", "timeline_transport_error"}


def matching_id(post, handle):
    actor = post.get("reposted_by") or post.get("author") or {}
    if h.norm(actor.get("screen_name") or "") == handle:
        return str(actor.get("id") or "")
    return ""


def known_id(member, plan, *, incomplete):
    if member["user_id"]:
        return member["user_id"]
    handle = h.norm(member["handle"])
    raw = plan["id_evidence"]
    if c.HISTORICAL_RAW and raw and raw != "study register":
        envelope = json.loads((c.HISTORICAL_RAW / raw).read_text(encoding="utf-8"))
        uid = matching_id(envelope["post"], handle)
        if uid:
            return uid
    response = c.STATE / "probe404" / f"{handle}.body"
    if response.is_file():
        payload = json.loads(response.read_bytes())
        for post in payload.get("results") or []:
            uid = matching_id(post, handle)
            if uid:
                return uid
    if incomplete:
        saved = sorted((c.RAW / member["bioguide"] / member["handle"]).glob("*.json"), reverse=True)
        for path in saved:
            if c.is_saved_post(path):
                uid = matching_id(json.loads(path.read_bytes())["post"], handle)
                if uid:
                    return uid
    return ""


def select_route(old, by_handle, by_id, handle, uid, other_proved):
    """Use observed results to pick one meaningful follow-up, without rotating routes."""
    reason = old.get("stop_reason", "")
    if reason in r.BLOCKED:
        return "", ""
    if uid and reason == "unverified_timeline_identity" and by_id and not by_handle:
        return handle, "try the registered name after the ID route could not establish identity"
    if uid and reason == "timeline_404" and by_handle and not by_id:
        return f"id:{uid}", "use the study public-ID route after a name-route 404"
    if reason in TRANSIENT:
        handle_answered = any(row["status"] == 200 for row in by_handle)
        id_answered = uid and any(row["status"] == 200 for row in by_id)
        if id_answered or handle_answered:
            return (f"id:{uid}" if id_answered else handle), "one follow-up after a transient error on an answering route"
        if uid and by_id and not by_handle:
            return handle, "try the registered name after the ID route returned a transient error"
    if reason == "timeline_404" and not uid and int(old.get("pages") or 0) > 0:
        return handle, "one follow-up after the name route answered but a later page returned 404"
    if reason in {"timeline_404", "empty_page"} and other_proved:
        if by_handle and not by_id:
            return handle, "one follow-up after the other pass established public timeline coverage"
        if by_id and not by_handle:
            return f"id:{uid}", "one follow-up after the other pass established public timeline coverage"
    return "", ""


def main():
    csv.field_size_limit(10**9)
    if (c.STATE / "closing_plan.tsv").is_file() or c.time_left() < 90:
        return
    runlog = c.LOG.read_text(encoding="utf-8") if c.LOG.is_file() else ""
    if "access_check=True" in runlog or "RESUME held by access check" in runlog:
        return
    renamed = {h.norm(value) for value in re.findall(r"ACCOUNT @([A-Za-z0-9_]+) matched registered account ID", runlog)}
    launch = (c.STATE / "second_pass_utc.txt").read_text().strip()
    plan = {h.norm(row["handle"]): row for row in h.read_tsv(c.STATE / "walk_plan.tsv")}
    _, members, _, sample = h.inputs()
    registry = {h.norm(m["handle"]): m for m in members}
    index = h.walk_index()
    incomplete = {
        handle for handle in plan if any(
            not r.completed(index.get((handle, phase + ("_overlap" if handle in sample else "")), {}))
            for phase in r.PHASES
        )
    }
    ids = {handle: known_id(registry[handle], row, incomplete=handle in incomplete)
           for handle, row in plan.items()}
    owners = defaultdict(set)
    for m in members:
        handle = h.norm(m["handle"])
        uid = m["user_id"] or ids.get(handle)
        if uid:
            owners[uid].add(handle)
    names = set(registry)
    requests = defaultdict(list)
    for row in f.json_lines(c.STATE / "requests.jsonl"):
        if row["utc"] < launch or not row["path"].startswith("/2/profile/"):
            continue
        route = row["path"].split("/")[3].lower()
        requests[route, "replies" if row.get("with_replies") else "timeline"].append(row)
    by_group = defaultdict(list)
    selectors = []
    for handle, item in plan.items():
        if handle in renamed or any(index.get((handle, key), {}).get("stop_reason") in r.BLOCKED
                                   for key in ("timeline", "replies", "timeline_overlap", "replies_overlap")):
            continue
        member = registry[handle]
        uid = ids[handle]
        if not uid.isascii() or not uid.isdigit() or owners[uid] != {handle}:
            uid = ""
        choices = []
        for phase in r.PHASES:
            overlap = handle in sample
            extension = index.get((handle, phase), {})
            old = index.get((handle, phase + "_overlap"), {}) if overlap else extension
            if r.completed(old) or old.get("utc", "") < launch:
                continue
            screen_req = requests[handle, phase]
            id_req = requests[f"id:{uid}", phase] if uid else []
            if any(entry["status"] in {401, 403, 429, "access_check"} for entry in screen_req + id_req):
                continue
            other_phase = "replies" if phase == "timeline" else "timeline"
            other_proved = r.completed(index.get((handle, other_phase), {}))
            route, why = select_route(old, screen_req, id_req, member["handle"], uid, other_proved)
            if not route:
                continue
            choices.append((phase, overlap, r.completed(extension), route))
            selectors.append({"priority": item["priority"], "handle": member["handle"], "phase": phase,
                              "route_key": route, "reason": why, "previous_stop": old["stop_reason"]})
        if choices:
            member["user_id"] = uid
            member["other_registered_handles"] = names
            member["allow_id_route"] = False  # The plan names the one route to use for each pass.
            by_group[int(item["priority"])].append((member, choices))
    fields = "priority handle phase route_key reason previous_stop".split()
    f.write_tsv(c.STATE / "closing_plan.tsv", fields, selectors)
    c.log(f"CLOSING supported follow-ups={len(selectors)} handles={sum(map(len, by_group.values()))}")
    network_deadline = c.DEADLINE
    c.DEADLINE -= 60

    def close_one(item):
        member, choices = item
        for phase, overlap, preserve, route in choices:
            if c.SERVICE_STOP.is_set() or c.time_left() < 3:
                return
            member["timeline_key"] = route
            result = c.fetch_one(member, with_replies=phase == "replies", overlap=overlap,
                                 preserve_extension=preserve)
            if result["observed_reason"] in r.BLOCKED:
                return

    if selectors:
        with c.acquire_lock(), ThreadPoolExecutor(max_workers=c.WORKERS) as pool:
            newest_walk = (c.STATE / "walks.tsv").stat().st_size
            for group in sorted(by_group):
                for _ in pool.map(close_one, by_group[group]):
                    pass
            c.DEADLINE = network_deadline
            if (c.STATE / "walks.tsv").stat().st_size > newest_walk:
                f.parents_and_known(members)
    c.log(f"CLOSING finished access_check={c.SERVICE_STOP.is_set()} seconds_left={c.time_left():.0f}")


def profile_followup():
    """Resolve account status on open routes and walk only newly established public IDs."""
    csv.field_size_limit(10**9)
    notes_path = c.STATE / "profile_followup.tsv"
    if notes_path.is_file() or c.time_left() < 120:
        return
    if c.SERVICE_STOP.is_set():
        return
    launch = (c.STATE / "second_pass_utc.txt").read_text().strip()
    plan = {h.norm(row["handle"]): row for row in h.read_tsv(c.STATE / "walk_plan.tsv")}
    _, members, _, sample = h.inputs()
    registry = {h.norm(m["handle"]): m for m in members}
    index = h.walk_index()
    incomplete = {
        handle for handle in plan if any(
            not r.completed(index.get((handle, phase + ("_overlap" if handle in sample else "")), {}))
            for phase in r.PHASES
        )
    }
    ids = {handle: known_id(registry[handle], row, incomplete=handle in incomplete)
           for handle, row in plan.items()}
    owners = defaultdict(set)
    for m in members:
        handle = h.norm(m["handle"])
        uid = m["user_id"] or ids.get(handle)
        if uid:
            owners[uid].add(handle)
    names = set(registry)
    requests = defaultdict(list)
    for row in f.json_lines(c.STATE / "requests.jsonl"):
        if row["utc"] < launch or not row["path"].startswith("/2/profile/"):
            continue
        route = row["path"].split("/")[3].lower()
        requests[route, "replies" if row.get("with_replies") else "timeline"].append(row)
    by_group = defaultdict(list)
    selectors = []
    for handle, item in plan.items():
        if handle in renamed or any(index.get((handle, key), {}).get("stop_reason") in r.BLOCKED
                                   for key in ("timeline", "replies", "timeline_overlap", "replies_overlap")):
            continue
        member = registry[handle]
        uid = ids[handle]
        if not uid.isascii() or not uid.isdigit() or owners[uid] != {handle}:
            uid = ""
        choices = []
        for phase in r.PHASES:
            overlap = handle in sample
            extension = index.get((handle, phase), {})
            old = index.get((handle, phase + "_overlap"), {}) if overlap else extension
            if r.completed(old) or old.get("utc", "") < launch:
                continue
            screen_req = requests[handle, phase]
            id_req = requests[f"id:{uid}", phase] if uid else []
            if any(entry["status"] in {401, 403, 429, "access_check"} for entry in screen_req + id_req):
                continue
            other_phase = "replies" if phase == "timeline" else "timeline"
            other_proved = r.completed(index.get((handle, other_phase), {}))
            route, why = select_route(old, screen_req, id_req, member["handle"], uid, other_proved)
            if not route:
                continue
            choices.append((phase, overlap, r.completed(extension), route))
            selectors.append({"priority": item["priority"], "handle": member["handle"], "phase": phase,
                              "route_key": route, "reason": why, "previous_stop": old["stop_reason"]})
        if choices:
            member["user_id"] = uid
            member["other_registered_handles"] = names
            member["allow_id_route"] = False  # The plan names the one route to use for each pass.
            by_group[int(item["priority"])].append((member, choices))
    fields = "priority handle phase route_key reason previous_stop".split()
    f.write_tsv(c.STATE / "closing_plan.tsv", fields, selectors)
    c.log(f"CLOSING supported follow-ups={len(selectors)} handles={sum(map(len, by_group.values()))}")
    network_deadline = c.DEADLINE
    c.DEADLINE -= 60

    def close_one(item):
        member, choices = item
        for phase, overlap, preserve, route in choices:
            if c.SERVICE_STOP.is_set() or c.time_left() < 3:
                return
            member["timeline_key"] = route
            result = c.fetch_one(member, with_replies=phase == "replies", overlap=overlap,
                                 preserve_extension=preserve)
            if result["observed_reason"] in r.BLOCKED:
                return

    if selectors:
        with c.acquire_lock(), ThreadPoolExecutor(max_workers=c.WORKERS) as pool:
            newest_walk = (c.STATE / "walks.tsv").stat().st_size
            for group in sorted(by_group):
                for _ in pool.map(close_one, by_group[group]):
                    pass
            c.DEADLINE = network_deadline
            if (c.STATE / "walks.tsv").stat().st_size > newest_walk:
                f.parents_and_known(members)
    c.log(f"CLOSING finished access_check={c.SERVICE_STOP.is_set()} seconds_left={c.time_left():.0f}")


def profile_followup():
    """Resolve account status on open routes and walk only newly established public IDs."""
    csv.field_size_limit(10**9)
    notes_path = c.STATE / "profile_followup.tsv"
    if notes_path.is_file() or c.time_left() < 120:
        return
    for name in ("collection-output.txt", "closing.stdout"):
        log_path = c.STATE / name
        if log_path.is_file() and any(
            note in log_path.read_text(encoding="utf-8") for note in ("access_check=True", "RESUME held by access check")
        ):
            return
    launch = (c.STATE / "second_pass_utc.txt").read_text().strip()
    plan = {h.norm(row["handle"]): row for row in h.read_tsv(c.STATE / "walk_plan.tsv")}
    _, members, _, sample = h.inputs()
    index = h.walk_index()
    recent = [row for row in f.json_lines(c.STATE / "requests.jsonl") if row["utc"] >= launch]
    routes = defaultdict(list)
    for row in recent:
        routes[row["path"].lower()].append(row)
    owners = defaultdict(set)
    known = {}
    for member in members:
        handle = h.norm(member["handle"])
        uid = (known_id(member, plan[handle], incomplete=False) if handle in plan else member["user_id"])
        known[handle] = uid
        if uid:
            owners[uid].add(handle)
    candidates = []
    for member in members:
        handle = h.norm(member["handle"])
        if handle not in plan:
            continue
        if any(index.get((handle, key), {}).get("stop_reason") in r.BLOCKED
               for key in ("timeline", "replies", "timeline_overlap", "replies_overlap")):
            continue
        history = [*routes[f"/{handle}"], *routes[f"/2/profile/{handle}/statuses"]]
        if known[handle]:
            history += routes[f"/2/profile/id:{known[handle]}/statuses"]
        if any(item["status"] in {401, 403, 429, "access_check"} for item in history):
            continue
        old = {}
        for phase in r.PHASES:
            row = index.get((handle, phase), {})
            if row.get("stop_reason") in {"timeline_404", "timeline_500", "unverified_timeline_identity", "empty_page"}:
                old[phase] = row
        if old:
            candidates.append((int(plan[handle]["priority"]), handle, member, old))
    candidates.sort(key=lambda item: (item[0], item[1]))
    c.log(f"PROFILE FOLLOW-UP candidate handles={len(candidates)}")
    notes = []
    def audit(item):
        priority, handle, member, old = item
        if c.SERVICE_STOP.is_set() or c.time_left() < 75:
            return None
        # Existing Round 2 profile attempts are already evidence. Do not repeat them.
        path = c.STATE / "profiles" / f"{member['bioguide']}_{member['handle']}.response.json"
        if routes[f"/{handle}"] and path.is_file():
            profile = json.loads(path.read_bytes())
            status, body = profile["status"], profile["body"]
        elif routes[f"/{handle}"]:
            return None
        else:
            status, body = c.canonical_profile(member)
        user = body.get("user") if isinstance(body, dict) else None
        user = user if isinstance(user, dict) else {}
        screen = str(user.get("screen_name") or "")
        uid = str(user.get("id") or "")
        restriction = c.account_restriction(body) if status != 200 else ""
        outcome = restriction or f"profile_{status}"
        if status == 200 and screen and h.norm(screen) != handle:
            outcome = "account_renamed" if uid and uid == known[handle] else "profile_identity_mismatch"
        elif status == 200 and h.norm(screen) == handle and uid:
            outcome = "profile_exact_name"
            if known[handle] and uid != known[handle]:
                outcome = "profile_id_differs_from_saved_identity"
        attempted = []
        if outcome in {"account_renamed", "account_private", "account_suspended",
                       "profile_401", "profile_403", "profile_429", "profile_access_check"}:
            for phase, prior in old.items():
                def bound(key):
                    return datetime.fromisoformat(prior[key]) if prior[key] else None
                c.record_walk(member, phase, "failed", outcome, bound("oldest_seen_utc"),
                              bound("newest_seen_utc"), int(prior["pages"]), int(prior["saved"]))
        if outcome == "profile_exact_name" and uid.isascii() and uid.isdigit() and owners[uid] <= {handle}:
            previous = routes[f"/2/profile/id:{uid}/statuses"]
            if not any(row["status"] in {401, 403, 429, "access_check"} for row in previous):
                member["timeline_key"] = f"id:{uid}"
                member["allow_id_route"] = False
                member["user_id"] = ""  # Confirm the exact screen name again in the timeline response.
                for phase in old:
                    with_replies = phase == "replies"
                    if any(row.get("with_replies") == with_replies for row in previous):
                        continue
                    attempted.append(phase)
                    result = c.fetch_one(member, with_replies=with_replies, overlap=handle in sample)
                    if result["observed_reason"] in r.BLOCKED:
                        break
        return {"priority": priority, "handle": member["handle"], "profile_http": status, "screen_name": screen,
                "user_id": uid, "public_tweet_count": user.get("tweets", ""), "outcome": outcome,
                "new_id_passes_requested": ";".join(attempted),
                "saved_profile": str(path.relative_to(c.ROOT)) if path.is_file() else ""}

    if candidates:
        with c.acquire_lock(), ThreadPoolExecutor(max_workers=c.WORKERS) as pool:
            for group in sorted({item[0] for item in candidates}):
                for note in pool.map(audit, (item for item in candidates if item[0] == group)):
                    if note is not None:
                        notes.append(note)
            if any(row["new_id_passes_requested"] for row in notes):
                f.parents_and_known(members)
    fields = ("priority handle profile_http screen_name user_id public_tweet_count outcome "
              "new_id_passes_requested saved_profile").split()
    f.write_tsv(notes_path, fields, notes)
    c.log(f"PROFILE FOLLOW-UP finished checked={len(notes)} access_check={c.SERVICE_STOP.is_set()} "
          f"seconds_left={c.time_left():.0f}")
