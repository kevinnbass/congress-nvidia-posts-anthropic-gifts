#!/usr/bin/env python3
"""Walk the settled account list, using the copied and adapted collector."""
import csv
import random
import re
from collections import defaultdict
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timedelta, timezone

import collect as c

SEED = 20261205
PRIORITY_HANDLES = {
    "rokhanna", "reprokhanna", "repmoolenaar", "repmast", "repbrianmast",
    "brianmastfl", "repgregorymeeks", "congressmanraja", "senatortimscott", "senwarren",
}
KNOWN_ID = "2128628644096688617"


def read_tsv(path):
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def norm(handle):
    return handle.lstrip("@").lower()


def inputs():
    registry = read_tsv(c.ACCOUNTS)
    if c.ONLY_HANDLE:
        registry = [row for row in registry if norm(row["handle"]) == c.ONLY_HANDLE]
        if not registry:
            raise ValueError(f"Handle not in the account register: {c.ONLY_HANDLE}")
    never_seen = {norm(row["handle"]) for row in registry if row["decision"] == "unreachable"}
    with c.ROSTER.open(encoding="utf-8", newline="") as fh:
        member_data = {row["bioguide"]: row for row in csv.DictReader(fh)}
    active = [row for row in registry if row["decision"] not in {"unreachable", "rejected"}]
    siblings = defaultdict(list)
    for row in active:
        assert re.fullmatch(r"[A-Za-z0-9_]{1,15}", row["handle"].lstrip("@")), row["handle"]
        assert re.fullmatch(r"[A-Z][0-9]{6}", row["bioguide"]), row["bioguide"]
        siblings[row["bioguide"]].append(row["handle"].lstrip("@"))
    members = []
    for row in active:
        meta = member_data[row["bioguide"]]
        handle = row["handle"].lstrip("@")
        members.append({
            **meta, **row, "handle": handle,
            "sibling_handles": [h for h in siblings[row["bioguide"]] if norm(h) != norm(handle)],
        })
    handles = sorted(norm(row["handle"]) for row in active)
    sample = set(random.Random(SEED).sample(handles, min(60, len(handles)))) if c.PRIOR_POSTS and not c.ONLY_HANDLE else set()
    return registry, members, never_seen, sample


def overlap_study(sample):
    if not sample:
        return []
    return [row for row in read_tsv(c.PRIOR_POSTS)
            if norm(row["handle"]) in sample
            and c.OVERLAP_START.date().isoformat() <= row["date"] < c.START.date().isoformat()]


def walk_index():
    path = c.STATE / "walks.tsv"
    if not path.is_file():
        return {}
    return {(norm(row["handle"]), row["pass"]): row for row in read_tsv(path)}


def needs_walk(index, handle, phase, sample, retry):
    use = phase + "_overlap" if handle in sample else phase
    existing = index.get((handle, use), {})
    if existing and not retry:
        return existing.get("stop_reason") in {"timeline_deadline", "profile_deadline"}
    return not (existing.get("status") == "ok"
                or existing.get("stop_reason") in {"profile_401", "profile_403", "profile_429",
                                                    "timeline_401", "timeline_403", "timeline_429",
                                                    "timeline_access_check", "profile_access_check",
                                                    "unverified_timeline_identity"})


def walk_group(pool, members, sample, index, *, retry=False):
    deadline = c.DEADLINE - 150
    if c.SERVICE_STOP.is_set() or datetime.now(timezone.utc).timestamp() >= deadline:
        return
    for phase in ("timeline", "replies"):
        pending = [m for m in members if needs_walk(index, norm(m["handle"]), phase, sample, retry)]
        c.log(f"PASS {phase} pending={len(pending)}")
        def walk(member):
            return c.fetch_one(member, with_replies=phase == "replies",
                               overlap=norm(member["handle"]) in sample)

        queue = iter(pending)
        futures = {pool.submit(walk, member) for member in (next(queue, None) for _ in range(c.WORKERS))
                   if member is not None}
        while futures:
            finished, futures = wait(futures, return_when=FIRST_COMPLETED)
            for task in finished:
                task.result()
                if c.SERVICE_STOP.is_set() or datetime.now(timezone.utc).timestamp() >= deadline:
                    continue
                member = next(queue, None)
                if member is not None:
                    futures.add(pool.submit(walk, member))



def main():
    _, members, _, sample = inputs()
    priority_bios = set()
    priority = [m for m in members if m["account_type"] == "official" or m["bioguide"] in priority_bios]
    rest = [m for m in members if m not in priority]
    for group in (priority, rest):
        group.sort(key=lambda row: (norm(row["handle"]) not in PRIORITY_HANDLES,
                                    norm(row["handle"]) not in sample, norm(row["handle"])))
    lock = c.acquire_lock()
    try:
        c.log(f"COLLECT cutoff={c.END.isoformat()} priority={len(priority)} remaining={len(rest)} sampled={len(sample)}")
        index = walk_index()
        with ThreadPoolExecutor(max_workers=c.WORKERS) as pool:
            # Give the early controls and each priority batch both passes
            # before releasing work on the next batch.
            early = [m for m in priority if norm(m["handle"]) in PRIORITY_HANDLES | sample]
            later = [m for m in priority if m not in early]
            walk_group(pool, early, sample, index)
            for offset in range(0, len(later), 80):
                walk_group(pool, later[offset:offset+80], sample, index)
            for offset in range(0, len(rest), 80):
                walk_group(pool, rest[offset:offset+80], sample, index)
            remaining_index = walk_index()
            if not c.SERVICE_STOP.is_set() and c.time_left() > 450:
                walk_group(pool, priority, sample, remaining_index, retry=True)
                walk_group(pool, rest, sample, remaining_index, retry=True)
        c.log(f"COLLECT passes ended access_check={c.SERVICE_STOP.is_set()} seconds_left={c.time_left():.0f}")
        # The same global request clock remains in use for the limited parent fetch.
        from finalize import parents_and_known
        parents_and_known(members)
    finally:
        lock.close()
    return 0
