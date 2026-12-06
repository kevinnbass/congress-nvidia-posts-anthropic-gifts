"""Retry only the previous snapshot’s failed passes and keep the source response for each request."""
from __future__ import annotations

import csv
import gzip
import json
import shutil
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlsplit

import collect as c
import finalize as f
import harvest as h
import resume as r

BASE = RUN = HISTORY = PLAN = EVENTS = RECEIPTS = None
GAP_SECONDS = 600
MAX_ATTEMPTS = 3
ACCESS = {401, 403, 429, "access_check"}
STOP_HANDLE = r.BLOCKED | {"profile_identity_conflict", "timeline_identity_conflict"}
event_lock = threading.Lock()


def now():
    return datetime.now(timezone.utc).isoformat()


def stamp(value):
    return datetime.fromisoformat(value).timestamp()


def append_event(record):
    with event_lock, EVENTS.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def configure():
    global BASE, RUN, HISTORY, PLAN, EVENTS, RECEIPTS
    RUN = c.STATE / "retry"
    BASE = RUN / "before"
    HISTORY, PLAN, EVENTS, RECEIPTS = (RUN / name for name in
                                      ("historical_accounts.tsv", "plan.tsv", "events.jsonl", "responses"))


def snapshot():
    configure()
    if (BASE / "ready").is_file():
        return
    BASE.mkdir(parents=True, exist_ok=True)
    for origin, name in ((c.STATE / "walks.tsv", "pass_walks.tsv"),
                         (f.OUT / "remaining_handles.tsv", "remaining_handles.tsv"),
                         (f.OUT / "posts_all_ext.tsv", "posts_all_ext.tsv"),
                         (f.OUT / "posts_ext_topic.tsv", "posts_ext_topic.tsv")):
        if not origin.is_file():
            raise ValueError(f"Finish the follow-up before retrying. Missing {origin.name}")
        target = BASE / name
        if not target.exists():
            temporary = target.with_suffix(".partial")
            shutil.copyfile(origin, temporary)
            temporary.replace(target)
    (BASE / "ready").write_text(now() + "\n", encoding="utf-8")


def phase_index(path):
    return {(h.norm(row["handle"]), row["pass"]): row for row in h.read_tsv(path)}


def target_pairs(index, remaining):
    return {(h.norm(row["handle"]), phase) for row in remaining for phase in r.PHASES
            if not r.completed(index.get((h.norm(row["handle"]), phase), {}))}


def numeric(value):
    value = str(value or "")
    return value if value.isascii() and value.isdigit() else ""


def actor_of(post):
    if not isinstance(post, dict):
        return {}
    actor = post.get("reposted_by") or post.get("author")
    return actor if isinstance(actor, dict) else {}


def actor_fields(actor):
    return {
        "account_id": numeric(actor.get("id")),
        "screen_name": str(actor.get("screen_name") or ""),
        "name": str(actor.get("name") or ""),
    }


def raw_id_evidence(root, members):
    actual = defaultdict(dict)
    directories = defaultdict(dict)
    for bio in sorted(members):
        for path in sorted((root / bio).glob("*/*.json")):
            if not c.is_saved_post(path):
                continue
            env = json.loads(path.read_bytes())
            actor = actor_fields(actor_of(env["post"]))
            key = actor["account_id"]
            handle = h.norm(actor["screen_name"])
            if key and handle:
                actual[bio, handle].setdefault(key, str(path))
                directories[bio, h.norm(path.parent.name)].setdefault((key, actor["screen_name"]), str(path))
    return actual, directories


def write_history(registry, bios):
    wanted = {(row["bioguide"], h.norm(row["handle"])) for row in registry if row["bioguide"] in bios}
    counts = Counter()
    if c.PRIOR_POSTS:
        with c.PRIOR_POSTS.open(newline="", encoding="utf-8") as stream:
            counts.update((row["bioguide"], h.norm(row["handle"]))
                          for row in csv.DictReader(stream, delimiter="\t") if row["bioguide"] in bios)
    historical, folders = raw_id_evidence(c.HISTORICAL_RAW, bios) if c.HISTORICAL_RAW else ({}, {})
    current, _ = raw_id_evidence(c.RAW, bios)
    rows = []
    for bio, handle in sorted(wanted):
        old = historical.get((bio, handle), {})
        recent = current[bio, handle]
        rows.append({
            "bioguide": bio, "handle": handle, "study_posts": counts[bio, handle],
            "study_exact_ids": ";".join(sorted(old)),
            "study_exact_evidence": json.dumps(old, ensure_ascii=False, sort_keys=True),
            "study_raw_folder_actors": json.dumps([{"account_id": uid, "screen_name": name, "raw": path}
                                                    for (uid, name), path in sorted(folders.get((bio, handle), {}).items())],
                                                   ensure_ascii=False),
            "round2_exact_ids": ";".join(sorted(recent)),
            "round2_exact_evidence": json.dumps(recent, ensure_ascii=False, sort_keys=True),
        })
    f.write_tsv(HISTORY, list(rows[0]), rows)


def load_setup():
    registry, members, _, sample = h.inputs()
    reg_by_handle = {h.norm(row["handle"]): row for row in registry}
    members = {h.norm(member["handle"]): member for member in members}
    prior = phase_index(BASE / "pass_walks.tsv")
    remaining = h.read_tsv(BASE / "remaining_handles.tsv")
    bios = {row["bioguide"] for row in remaining}
    targets = target_pairs(prior, remaining)
    if not targets:
        return [], members, reg_by_handle
    if not HISTORY.exists():
        write_history(registry, bios)
    history = {row["handle"]: row for row in h.read_tsv(HISTORY)}
    priority = {row["bioguide"] for row in h.read_tsv(BASE / "posts_ext_topic.tsv")}
    staged = []
    for handle, phase in sorted(targets):
        member = members[handle]
        row = history[handle]
        register_id = numeric(member["user_id"])
        old = json.loads(row["study_exact_evidence"])
        recent = json.loads(row["round2_exact_evidence"])
        combined = {**recent, **old}
        if register_id:
            uid, evidence = register_id, "accounts_register.tsv"
        elif len(combined) == 1:
            uid, evidence = next(iter(combined.items()))
        else:
            uid, evidence = "", ""
        staged.append({
            "handle": handle, "screen_route": member["handle"], "bioguide": member["bioguide"], "phase": phase,
            "prior_stop": prior[handle, phase]["stop_reason"], "prior_utc": prior[handle, phase]["utc"],
            "id_route": f"id:{uid}" if uid else "", "id_evidence": evidence,
            "historical_identity_id": next(iter(old)) if len(old) == 1 else "",
            "priority": r.group_of(member, priority),
            "overlap": handle in sample and not r.completed(prior.get((handle, phase + "_overlap"), {})),
        })
    staged.sort(key=lambda item: (item["priority"], item["handle"], r.PHASES.index(item["phase"])))
    if not PLAN.exists() or h.read_tsv(PLAN) != [{key: str(value) for key, value in row.items()} for row in staged]:
        f.write_tsv(PLAN, list(staged[0]), staged)
    return staged, members, reg_by_handle


def response_info(status, body):
    if not isinstance(body, dict):
        body = {}
    results = body.get("results")
    user = body.get("user")
    actors = {}
    for post in results if isinstance(results, list) else ():
        fields = actor_fields(actor_of(post))
        key = (fields["account_id"], fields["screen_name"], fields["name"])
        if any(key):
            actors[key] = fields
    return {
        "actors": list(actors.values()), "profile": actor_fields(user) if isinstance(user, dict) else {},
        "profile_tweets": user.get("tweets") if isinstance(user, dict) else None,
        "detail": str(body.get("message") or body.get("error") or body.get("reason") or "")[:320],
        "result_count": len(results) if isinstance(results, list) else None,
        "empty_page": status == 204 or (status == 200 and results == []),
        "next_cursor": bool((body.get("cursor") or {}).get("bottom")) if isinstance(body.get("cursor"), dict) else False,
    }


class Attempt:
    def __init__(self, item, number):
        self.item = item
        self.number = number
        self.serial = 0
        self.requests = []

    def event(self, name, **fields):
        append_event({
            "event": name, "handle": self.item["handle"], "phase": self.item["phase"],
            "attempt": self.number, "utc": now(), **fields,
        })

    def request(self, url, kind="timeline"):
        self.serial += 1
        slot = self.serial
        route = urlsplit(url)
        path = RECEIPTS / f"{self.item['handle']}.{self.item['phase']}.{self.number}.{slot:02d}.body.gz"

        def receipt(status, raw, headers, started):
            try:
                body = json.loads(raw)
            except (ValueError, UnicodeError):
                body = {}
            with gzip.open(path, "xb", compresslevel=3) as stream:
                stream.write(raw)
            item = {
                "kind": kind, "phase": self.item["phase"], "status": status, "started": started, "request_url": url,
                "first_page": "cursor=" not in route.query,
                "response": str(path.relative_to(c.ROOT)), "retry_after": headers.get("Retry-After", ""),
                **response_info(status, body),
            }
            self.requests.append(item)
            self.event("request", **item)

        return c.http_json(url, tries=1, receipt=receipt)


def choose_route(item, previous, requests):
    screen, uid = item["screen_route"], item["id_route"]
    if not previous or not uid:
        return screen
    by_route = {row["route"]: row for row in previous if row.get("route")}
    if uid not in by_route:
        return uid
    if screen not in by_route:
        return screen
    def score(route):
        finish = by_route[route]
        had_empty = any(row["kind"] == "timeline" and row["first_page"] and row["empty_page"]
                        and urlsplit(row["request_url"]).path.split("/")[3] == route for row in requests)
        return finish.get("matched_pages", 0), had_empty, route == screen
    return max((screen, uid), key=score)


def explicit_hold(status, body, kind):
    return c.account_restriction(body) or (f"{kind}_{status}" if status in ACCESS else "")


def attempt_pass(item, member, number, route, prior_requests):
    attempt = Attempt(item, number)
    attempt.event("begin", route=route)
    member = {
        **member, "timeline_key": route, "allow_id_route": False,
        # Raw evidence for a previously unlabeled alias permits the public ID
        # endpoint, with exact-screen attribution as in the previous snapshot’s profile follow-up.
        "user_id": numeric(member["user_id"]),
    }
    historical_id = item["historical_identity_id"]
    profile_result = None

    def profile(_member):
        nonlocal profile_result
        if profile_result is None:
            profile_result = attempt.request(f"{c.API}/{quote(member['handle'], safe='')}", "profile")
        return profile_result

    def stop(reason):
        c.record_walk(member, item["phase"], "failed", reason, None, None, 0, 0)
        if item["overlap"]:
            c.record_walk(member, item["phase"] + "_overlap", "failed", reason, None, None, 0, 0)
        return {"status": "failed", "reason": reason, "observed_reason": reason,
                "pages": 0, "matched_pages": 0, "saved": 0}

    def conflicts(fields):
        return (historical_id and fields.get("account_id") and historical_id != fields["account_id"]
                and h.norm(fields.get("screen_name") or "") == item["handle"])

    def page(url):
        status, data = attempt.request(url)
        if status == 200 and any(conflicts(actor) for actor in response_info(status, data)["actors"]):
            return "identity_conflict", {}
        return status, data

    first_url = c.timeline_request(route, None, item["phase"] == "replies")
    previous_empty = any(row["kind"] == "timeline" and row["request_url"] == first_url
                         and row["empty_page"] for row in prior_requests)
    # A current profile is requested once per handle. A second empty first
    # page uses the current attempt's profile to establish an actual empty account.
    reason = ""
    if not any(row["kind"] == "profile" for row in prior_requests):
        status, body = profile(member)
        reason = explicit_hold(status, body, "profile")
        if status == 200 and conflicts(response_info(status, body)["profile"]):
            reason = "profile_identity_conflict"
    result = stop(reason) if reason else c.fetch_one(
        member, with_replies=item["phase"] == "replies", overlap=item["overlap"],
        page_request=page, prior_empty_first=previous_empty, profile_lookup=profile,
    )
    attempt.event("finish", route=route, **result)
    return result, attempt.requests


def renamed_to_registered_sibling(item, requests, member):
    if not item["id_route"]:
        return False
    known_id = item["id_route"].split(":")[1]
    siblings = set(map(h.norm, member["sibling_handles"]))
    screen_url = c.timeline_request(item["screen_route"], None, item["phase"] == "replies")
    id_url = c.timeline_request(item["id_route"], None, item["phase"] == "replies")
    screen_failed = any(row["request_url"] == screen_url and row["status"] == 404 for row in requests)
    actors = [actor for row in requests if row["request_url"] == id_url and row["status"] == 200
              for actor in row["actors"]]
    return screen_failed and bool(actors) and all(
        actor["account_id"] == known_id and h.norm(actor["screen_name"]) in siblings for actor in actors
    )


def collect_round():
    snapshot()
    if (RUN / "network.done").is_file():
        return
    plan, members, registered = load_setup()
    for member in members.values():
        member["other_registered_handles"] = set(registered)
    RECEIPTS.mkdir(exist_ok=True)
    begun = RUN / "started"
    if not begun.is_file():
        begun.write_text(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "\n", encoding="utf-8")
    before = begun.read_text().strip()
    if not plan:
        (RUN / "network.done").write_text(now() + "\n", encoding="utf-8")
        return
    target_keys = {(item["handle"], item["phase"]) for item in plan}
    originals = phase_index(BASE / "pass_walks.tsv")
    c.log(f"RETRY cutoff={c.END.isoformat()} handles={len({h for h, _ in target_keys})} passes={len(target_keys)}")
    with c.acquire_lock(), ThreadPoolExecutor(max_workers=c.WORKERS) as pool:
        current = h.walk_index()
        begins = defaultdict(list)
        finishes = defaultdict(list)
        requests = defaultdict(list)
        last = defaultdict(float)
        held = set()
        held_ids = set()
        planned_ids = {item["handle"]: item["id_route"] for item in plan}
        global_stop = False
        for row in f.json_lines(EVENTS):
            handle, key, event = row["handle"], (row["handle"], row["phase"]), row["event"]
            last[handle] = max(last[handle], stamp(row["utc"]))
            if event == "begin":
                begins[key].append(row)
            elif event == "finish":
                finishes[key].append(row)
                if row["observed_reason"] in STOP_HANDLE:
                    held.add(handle)
                    if (row["observed_reason"] in r.BLOCKED and planned_ids[handle]):
                        held_ids.add(planned_ids[handle])
            elif event == "request":
                requests[handle].append(row)
                if row["status"] in ACCESS:
                    held.add(handle)
                    if planned_ids[handle]:
                        held_ids.add(planned_ids[handle])
                global_stop |= row["status"] == "access_check"
        if global_stop:
            c.SERVICE_STOP.set()

        active = {}
        while not c.SERVICE_STOP.is_set() and c.time_left() > 3:
            candidates = []
            busy = {item["handle"] for item in active.values()}
            busy_ids = {item["id_route"] for item in active.values() if item["id_route"]}
            for item in plan:
                handle = item["handle"]
                key = handle, item["phase"]
                if (handle in busy or (item["id_route"] and item["id_route"] in busy_ids)
                        or handle in held or item["id_route"] in held_ids
                        or len(begins[key]) >= MAX_ATTEMPTS or r.completed(current.get(key, {}))
                        or renamed_to_registered_sibling(item, requests[handle], members[handle])):
                    continue
                due = last[handle] + GAP_SECONDS
                candidates.append((due, len(begins[key]), item))
            ready = [candidate for candidate in candidates if candidate[0] <= time.time()]
            if ready and len(active) < c.WORKERS:
                _, attempts, item = min(ready, key=lambda pair: (
                    pair[2]["priority"], pair[1], pair[2]["handle"], r.PHASES.index(pair[2]["phase"]),
                ))
                handle, phase = item["handle"], item["phase"]
                key = handle, phase
                assert key in target_keys and not r.completed(originals[key])
                prior = list(requests[handle])
                route = choose_route(item, finishes[key], [row for row in prior if row["phase"] == phase])
                begins[key].append({"route": route})
                job = pool.submit(attempt_pass, item, members[handle], attempts + 1, route, prior)
                active[job] = item
                # One real attempt first, so an access check can halt before the bulk retry.
                if not EVENTS.is_file() or sum(len(rows) for rows in begins.values()) == 1:
                    wait([job])
                continue

            if not active and not candidates:
                break
            future_times = [due for due, _, _ in candidates if due > time.time()]
            interval = max(0, min(future_times, default=c.DEADLINE) - time.time())
            if active:
                timeout = min(interval, c.time_left()) if len(active) < c.WORKERS and future_times else c.time_left()
                completed, _ = wait(active, timeout=timeout, return_when=FIRST_COMPLETED)
                if completed:
                    for job in completed:
                        item = active.pop(job)
                        handle, phase = item["handle"], item["phase"]
                        key = handle, phase
                        result, completed_requests = job.result()
                        last[handle] = time.time()
                        requests[handle].extend(completed_requests)
                        finishes[key].append({**result, "route": begins[key][-1]["route"]})
                        current[key] = {"status": result["status"], "stop_reason": result["reason"]}
                        if result["observed_reason"] in STOP_HANDLE:
                            held.add(handle)
                            if result["observed_reason"] in r.BLOCKED and item["id_route"]:
                                held_ids.add(item["id_route"])
                        if any(row["status"] in ACCESS for row in requests[handle]):
                            held.add(handle)
                            if item["id_route"]:
                                held_ids.add(item["id_route"])
            else:
                c.SERVICE_STOP.wait(min(interval, c.time_left()))
        for job in active:
            job.result()
        f.parents_and_known(list(members.values()), new_since=before, probe_overlap=False)
    (RUN / "network.done").write_text(now() + "\n", encoding="utf-8")
    c.log(f"RETRY complete access_check={c.SERVICE_STOP.is_set()} seconds_left={c.time_left():.0f}")
