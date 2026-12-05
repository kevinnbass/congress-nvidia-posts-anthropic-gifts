"""Walk the Round 1 remainder with four workers sharing the collector's clock."""
import csv
import json
from collections import Counter, defaultdict
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

import collect as c
import finalize as f
import harvest as h

BLOCKED = {
    "timeline_401", "timeline_403", "timeline_429", "timeline_access_check",
    "profile_401", "profile_403", "profile_429", "profile_access_check",
    "account_private", "account_suspended",
}
PHASES = ("timeline", "replies")


def study_ids(targets):
    """Recover omitted register IDs only from a matching historical author."""
    if not c.HISTORICAL_RAW or not c.PRIOR_POSTS:
        return {}
    wanted = {h.norm(m["handle"]): m["bioguide"] for m in targets if not m["user_id"]}
    row_paths = defaultdict(list)
    with (c.PRIOR_POSTS).open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            handle = h.norm(row["handle"])
            if row["is_repost"] == "no" and row["bioguide"] == wanted.get(handle):
                row_paths[handle].append((row["date"], f.source_id(row)))
    ids = {}
    for handle, bio in wanted.items():
        for _, sid in sorted(row_paths[handle], reverse=True)[:10]:
            if not sid:
                continue
            for path in (c.HISTORICAL_RAW / bio).glob(f"*/{sid}.json"):
                if h.norm(path.parent.name) != handle:
                    continue
                env = json.loads(path.read_text(encoding="utf-8"))
                post = env["post"]
                actor = post.get("reposted_by") or post.get("author") or {}
                uid = str(actor.get("id") or "")
                if h.norm(actor.get("screen_name") or "") == handle and uid.isascii() and uid.isdigit():
                    ids[handle] = (uid, path.relative_to(c.HISTORICAL_RAW).as_posix())
                    break
            if handle in ids:
                break
    return ids


def completed(row):
    return row.get("status") == "ok" and row.get("stop_reason") in f.SUCCESS_STOPS


def group_of(m, priority):
    if m["account_type"] == "official":
        return 0
    return 1 if m["bioguide"] in priority else 2


def request_walk(member, index, sample, probe, launch):
    handle = h.norm(member["handle"])
    if any(index.get((handle, pass_name), {}).get("stop_reason") in BLOCKED
           for pass_name in (*PHASES, "timeline_overlap", "replies_overlap")):
        return
    initial_key = member["timeline_key"]
    for phase in PHASES:
        if c.time_left() < 3 or c.SERVICE_STOP.is_set():
            return
        extension = index.get((handle, phase), {})
        base_ok = completed(extension)
        overlap = handle in sample
        applicable = index.get((handle, f"{phase}_overlap"), {}) if overlap else extension
        if completed(applicable):
            continue
        if applicable.get("utc", "") >= launch and applicable.get("stop_reason") != "timeline_deadline":
            continue
        if applicable.get("stop_reason") in BLOCKED:
            continue
        first_page = None
        if probe and probe["phase"] == phase:
            response = probe["http"]
            if response in {"access_check", "401", "403", "429"}:
                c.record_walk(member, phase, "failed", f"timeline_{response}", None, None, 0, 0)
                return
            if probe["finding"] in {"source_reports_private", "source_reports_suspension", "same_id_different_handle"}:
                reason = {
                    "source_reports_private": "account_private",
                    "source_reports_suspension": "account_suspended",
                    "same_id_different_handle": "account_renamed",
                }[probe["finding"]]
                c.record_walk(member, phase, "failed", reason, None, None, 0, 0)
                return
            if (response in {"200", "404"} and probe["saved_body"]
                    and (response == "200" or member["timeline_key"] == member["handle"])):
                first_page = int(response), json.loads((c.ROOT / probe["saved_body"]).read_bytes())
                member["timeline_key"] = member["handle"]
        result = c.fetch_one(member, with_replies=phase == "replies", overlap=overlap,
                             first_page=first_page, preserve_extension=base_ok)
        if result["observed_reason"] in BLOCKED:
            return
        if result["reason"] == "unverified_timeline_identity":
            # A successful HTTP response alone does not establish this route's identity.
            member["timeline_key"] = initial_key


def walk_group(pool, candidates, index, sample, probes, launch):
    queue = iter(candidates)
    def submit(member):
        return pool.submit(request_walk, member, index, sample, probes.get(h.norm(member["handle"])), launch)
    pending = {submit(member) for member in (next(queue, None) for _ in range(c.WORKERS))
               if member is not None and c.time_left() > 3 and not c.SERVICE_STOP.is_set()}
    while pending:
        finished, pending = wait(pending, return_when=FIRST_COMPLETED)
        for task in finished:
            task.result()
            if c.time_left() > 3 and not c.SERVICE_STOP.is_set():
                member = next(queue, None)
                if member is not None:
                    pending.add(submit(member))


def main():
    csv.field_size_limit(10**9)
    launch = (c.STATE / "second_pass_utc.txt").read_text().strip()
    _, members, _, sample = h.inputs()
    remaining = {h.norm(row["handle"]) for row in h.read_tsv(c.ROOT / "first_export/remaining_handles.tsv")}
    probe_file = f.OUT / "probe404.tsv"
    probes = {h.norm(row["handle"]): row for row in h.read_tsv(probe_file)} if probe_file.is_file() else {}
    prior_bios = {row["bioguide"] for row in h.read_tsv(c.ROOT / "first_export/posts_ext_topic.tsv")}
    round1 = [row for row in f.json_lines(c.STATE / "requests.jsonl") if row["utc"] < launch]
    prior_404 = {
        row["path"].split("/")[3].lower() for row in round1
        if row["status"] == 404 and row["path"].startswith("/2/profile/")
    }
    index = h.walk_index()
    targets = [
        m for m in members
        if h.norm(m["handle"]) in remaining
        or (h.norm(m["handle"]) in sample and not all(
            completed(index.get((h.norm(m["handle"]), phase + "_overlap"), {})) for phase in PHASES))
    ]
    history = study_ids(targets)
    names = {h.norm(m["handle"]) for m in members}
    numeric = Counter(m["user_id"] for m in members if m["user_id"])
    numeric.update(uid for uid, path in history.values())
    candidates = defaultdict(list)
    plan = []
    for m in targets:
        handle = h.norm(m["handle"])
        uid, evidence = (m["user_id"], "study register") if m["user_id"] else history.get(handle, ("", ""))
        m["user_id"] = uid
        m["other_registered_handles"] = names
        m["allow_id_route"] = bool(uid and numeric[uid] == 1)
        route = m["handle"]
        if m["allow_id_route"] and handle in prior_404 and probes.get(handle, {}).get("http") != "200":
            route = f"id:{uid}"
        m["timeline_key"] = route
        group = group_of(m, prior_bios)
        candidates[group].append(m)
        plan.append({"priority": group + 1, "handle": m["handle"], "bioguide": m["bioguide"],
                     "initial_route_key": route, "id_evidence": evidence})
    for group in candidates.values():
        group.sort(key=lambda m: (
            h.norm(m["handle"]) not in sample,
            sum(not completed(index.get((h.norm(m["handle"]), phase), {})) for phase in PHASES),
            h.norm(m["handle"]),
        ))
    f.write_tsv(c.STATE / "walk_plan.tsv", "priority handle bioguide initial_route_key id_evidence".split(),
                sorted(plan, key=lambda row: (row["priority"], h.norm(row["handle"]))))
    c.log(f"RESUME window cutoff={c.END.isoformat()} plan={len(plan)} older_study_IDs={len(history)}")
    if any(row["http"] == "access_check" for row in probes.values()):
        c.log("RESUME held by access check during the probe")
        return
    deadline = c.DEADLINE
    c.DEADLINE -= 105
    with c.acquire_lock():
        with ThreadPoolExecutor(max_workers=c.WORKERS) as pool:
            for group in sorted(candidates):
                c.log(f"RESUME priority={group + 1} handles={len(candidates[group])} seconds_left={c.time_left():.0f}")
                walk_group(pool, candidates[group], index, sample, probes, launch)
        c.DEADLINE = deadline
        f.parents_and_known(members)
        c.log(f"RESUME finished access_check={c.SERVICE_STOP.is_set()} seconds_left={c.time_left():.0f}")
