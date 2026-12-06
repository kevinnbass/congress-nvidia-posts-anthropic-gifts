"""Read the frozen congressional roster, contribution records, and post files."""
import csv
import hashlib
import html
import re
import unicodedata
from datetime import timedelta
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data"
MONEY = DATA / "money"
POSTS = DATA / "posts"
STUDY = DATA / "coding"
MEMBERS = DATA / "members"
REPLAY = MONEY
COMMITTEES = {
    "house_china": "House Select Committee on the CCP",
    "senate_banking": "Senate Banking",
    "house_foreign_affairs": "House Foreign Affairs",
    "house_intelligence": "House Intelligence",
}
MONEY_FIELDS = {
    "anthropic_employee_all": "Anthropic employees, frozen cards, all on file",
    "anthropic_employee_since_2025": "Anthropic employees, frozen cards, since Jan. 1, 2025",
    "anthropic_employee_since_2026": "Anthropic employees, frozen cards, since Jan. 1, 2026",
    "anthropic_pac": "AnthroPAC, frozen cards, net on file",
    "anthropic_pac_since_2025": "AnthroPAC, frozen cards, since Jan. 1, 2025",
    "anthropic_pac_since_2026": "AnthroPAC, frozen cards, since Jan. 1, 2026",
    "anthropic_lobbyist": "Named Anthropic lobbyists, frozen cards, all on file",
    "anthropic_lobbyist_since_2025": "Named Anthropic lobbyists, since Jan. 1, 2025",
    "anthropic_lobbyist_since_2026": "Named Anthropic lobbyists, since Jan. 1, 2026",
    "nvidia_employee_all": "Nvidia employees, matched filing replay, 2021 onward",
    "nvidia_employee_since_2025": "Nvidia employees, matched filing replay, since Jan. 1, 2025",
    "nvidia_employee_since_2026": "Nvidia employees, matched filing replay, since Jan. 1, 2026",
    "nvidia_lobbyist_since_2025": "Named Nvidia lobbyists, since Jan. 1, 2025",
    "nvidia_lobbyist_since_2026": "Named Nvidia lobbyists, since Jan. 1, 2026",
    "anthropic_employee_replay_all": "Anthropic employees, matched filing replay, 2021 onward",
    "anthropic_employee_replay_since_2025": "Anthropic employees, matched filing replay, since Jan. 1, 2025",
    "anthropic_employee_replay_since_2026": "Anthropic employees, matched filing replay, since Jan. 1, 2026",
}
WINDOWS = {"since_2025": "2025-01-01", "since_2026": "2026-01-01"}
MODES = ("consensus", "coder_a", "coder_b", "either", "coder_c", "unanimous", "two_of_three")
MODE_CODERS = {
    "consensus": "ab", "coder_a": "a", "coder_b": "b", "either": "ab",
    "coder_c": "c", "unanimous": "abc", "two_of_three": "abc",
}
W2_START = "2026-11-27"
W2_END = "2026-12-04"
W2_UTC_START = datetime(2026, 11, 27, 6, tzinfo=timezone.utc)
W2_UTC_END = datetime(2026, 12, 5, 0, 44, 10, tzinfo=timezone.utc)
CHICAGO = ZoneInfo("America/Chicago")
POST_FIELDS = ("accounts_collected", "accounts_with_posts", "accounts_unreachable", "posts_all",
               "posts_original", "posts_reposts", "reposts_placed_by_timeline", "posts_selected")
COVERAGE_FIELDS = ("handles_in_register", "handles_finished_both_passes", "official_handle_finished",
                   "every_handle_finished", "posts_exported", "posts_on_topic")
OUTSIDE_TARGET = {"unreachable", "rejected"}
NEGATIVE = ("critical", "hostile")
STANCES = ("hostile", "critical", "neutral", "supportive", "unclear")
TARGETS = ("huang", "nvidia", "administration", "china", "process", "other")
CODE_FIELDS = ("about", "names_huang", "target", "stance_hn", "intensity",
               "stance_admin", "calls_for", "own_words")
METRICS = ("about", "names_huang", "critical", "hostile", "critical_hostile",
           "own_critical_hostile", "supportive", "neutral", "max_intensity",
           "sum_intensity", "admin_critical", "hn_and_admin_critical",
           "admin_critical_without_hn", "explicit_huang_critical_hostile",
           "person_targeted_huang_critical_hostile",
           "critical_hostile_with_inferred_repost_day",
           "first_critical_hostile", "last_critical_hostile")
csv.field_size_limit(32 * 1024 * 1024)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="," if path.suffix == ".csv" else "\t")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path}: wrong number of fields at input line {reader.line_num}")
            yield row


def record_check(checks, label, condition, detail, control):
    checks.append(("PASS" if condition else "FAIL", label, detail,
                   "PASS" if control else "FAIL"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def indexed(records, field):
    index = {}
    for row in records:
        key = row[field]
        require(key not in index and key != "", f"Missing or repeated {field}: {key!r}")
        index[key] = row
    return index


def cents(value):
    return int((Decimal(str(value or 0)) * 100).quantize(Decimal(1)))


def money_text(value):
    return f"{Decimal(int(value)) / 100:.2f}"


def add_money(totals, field, key, date, amount):
    totals[field][key] += amount
    for window, start in WINDOWS.items():
        if date >= start:
            totals[f"{field}_{window}"][key] += amount


def load_members(checks):
    members = indexed(rows(MEMBERS / "members.tsv"), "bioguide")
    ranking = {r["member_key"]: cents(r["counted"]) for r in rows(MONEY / "frozen_employee_totals.tsv")}
    totals = defaultdict(Counter)
    for row in rows(MONEY / "frozen_employee_gifts.tsv"):
        add_money(totals, "anthropic_employee", row["member_key"], row["date"], cents(row["usd"]))
    for row in rows(MONEY / "anthropic_lobbyist_gifts.tsv"):
        add_money(totals, "anthropic_lobbyist", row["member_key"], row["date"], cents(row["amount_usd"]))
    roster = indexed(rows(MEMBERS / "posts_roster.csv"), "bioguide")
    aligned = {bio for bio, member in members.items() if bio in roster and all(
        member[k] == roster[bio][k] for k in ("chamber", "party", "state"))}
    require(len(members) == 533 and members.keys() == roster.keys() and len(aligned) == len(members),
            f"Serving and posts rosters disagree: {len(members)}, {len(roster)}, {len(aligned)}")
    for row in rows(MONEY / "anthropac_gifts.tsv"):
        if row["member_key"] and not row["kind"].startswith("operating"):
            add_money(totals, "anthropic_pac", row["member_key"], row["date"], cents(row["amount"]))
    replay = indexed(rows(REPLAY / "by_member_all.tsv"), "bioguide")
    require(replay.keys() == members.keys(), "Serving roster differs from filing replay roster")
    for row in rows(REPLAY / "employee_lines.tsv"):
        add_money(totals, f"{row['company']}_replay", row["member_key"], row["date"], cents(row["dollars"]))
    for row in rows(REPLAY / "nvidia_lobbyist_gifts.tsv"):
        add_money(totals, "nvidia_lobbyist", row["member_key"], row["date"], cents(row["dollars"]))
    matches = [key for key, value in ranking.items() if totals["anthropic_employee"][key] == value]
    planted_key = next(iter(ranking))
    control = totals["anthropic_employee"][planted_key] + 1 != ranking[planted_key]
    record_check(checks, "employee dollars by member against rankings",
                 len(matches) == len(members) == len(ranking),
                 f"{len(matches)} of {len(members)} match to the cent; sum ${money_text(sum(ranking.values()))}",
                 control)
    for bio, member in members.items():
        key = member["member_key"]
        this_replay = replay[bio]
        require(key == this_replay["member_key"], f"Replay member-key mismatch for {bio}")
        member["anthropic_employee_all"] = ranking[key]
        member["nvidia_employee_all"] = totals["nvidia_replay"][key]
        member["anthropic_employee_replay_all"] = totals["anthropic_replay"][key]
        for field in MONEY_FIELDS:
            if field in member:
                continue
            if field.startswith("nvidia_") or field.startswith("anthropic_employee_replay_"):
                replay_field = field.replace("_replay_", "_") + "_dollars"
                member[field] = cents(this_replay[replay_field])
                dated_field = field.replace("anthropic_employee_replay", "anthropic_replay").replace(
                    "nvidia_employee", "nvidia_replay")
                require(member[field] == totals[dated_field][key],
                        f"by_member_all.tsv: {bio} {field} differs from the dated replay ledger")
            else:
                member[field] = totals[field][key]
        member["anthropic_any_channel"] = any(
            member[k] > 0 for k in ("anthropic_employee_all", "anthropic_pac", "anthropic_lobbyist"))
    checked = []
    for row in rows(REPLAY / "windows_all.tsv"):
        company, channel, window = row["company"], row["channel"], row["window"]
        if channel == "employees":
            prefix = "anthropic_employee_replay" if company == "anthropic" else "nvidia_employee"
        elif channel == "named lobbyists" or channel == "lobbyists":
            prefix = f"{company}_lobbyist"
        elif channel == "company PAC" and company == "anthropic":
            prefix = "anthropic_pac"
        else:
            continue
        field = f"{prefix}_{'all' if window == 'all_on_file' else window}"
        if field in MONEY_FIELDS:
            checked.append((field, sum(member[field] for member in members.values()), cents(row["dollars"])))
    mismatch = [name for name, actual, expected in checked if actual != expected]
    record_check(checks, "money-channel rollups against replay windows",
                 len(checked) >= 10 and not mismatch,
                 f"{len(checked)} comparable totals; discrepancies: {', '.join(mismatch) or '0'}",
                 bool(checked) and checked[0][1] + 1 != checked[0][2])
    published = indexed(rows(MONEY / "member_totals.tsv"), "bioguide")
    require(published.keys() == members.keys(), "member_totals.tsv: serving roster mismatch")
    for bio, member in members.items():
        reported = published[bio]
        for field in MONEY_FIELDS:
            require(member[field] == cents(reported[field]),
                    f"member_totals.tsv: {bio} {field}: calculated {money_text(member[field])}, published {reported[field]}")
        require(member["anthropic_any_channel"] == (reported["anthropic_any_channel"] == "yes"),
                f"member_totals.tsv: {bio}: any-channel flag differs")
    return members


def load_committees(members, checks):
    roster = list(rows(MEMBERS / "committee_rosters.tsv"))
    in_cohort = [(row["committee"], row["bioguide"], row["title"])
                 for row in roster if row["in_serving_cohort"] == "yes"]
    chairs = {"Chairman", "Chair", "Ranking Member"}
    full_committees = set(COMMITTEES.values())
    usable = tuple(key for key, label in COMMITTEES.items()
                   if any(group == label for group, _, _ in in_cohort))
    gaps = [COMMITTEES[key] for key in COMMITTEES if key not in usable]
    by_bio = defaultdict(dict)
    for group, bio, title in in_cohort:
        require(bio in members and group not in by_bio[bio],
                f"Unknown or repeated roster assignment for {group}: {bio}")
        by_bio[bio][group] = title
    for bio, member in members.items():
        assignments = by_bio[bio]
        member.update({key: COMMITTEES[key] in assignments if key in usable else None
                       for key in COMMITTEES})
        leaders = [(group, title) for group, title in assignments.items() if title in chairs]
        member["committee_leader"] = bool(leaders)
        member["committee_full_leader"] = any(group in full_committees for group, _ in leaders)
        member["committee_leader_roles"] = " / ".join(f"{group} {title}" for group, title in leaders)
    n_full = sum(member["committee_full_leader"] for member in members.values())
    n_leaders = sum(member["committee_leader"] for member in members.values())
    sizes = {key: sum(member[key] is True for member in members.values()) for key in usable}
    record_check(checks, "committee roster joins and leader flags",
                 len(in_cohort) == len(set(in_cohort)) and n_full == 2 * len(usable)
                 and (bool(gaps) or n_leaders == 12),
                 f"{sizes}; {n_full} full-committee leaders, {n_leaders} including subcommittee leaders",
                 len(in_cohort + in_cohort[:1]) != len(set(in_cohort + in_cohort[:1])))
    for row in roster:
        row["in_serving_cohort"] = row["in_serving_cohort"] == "yes"
    return usable, gaps, roster, n_full


def post_key(row):
    return tuple(row[key] for key in ("bioguide", "handle", "url", "date", "is_repost"))


def load_posts(members, key_paths, all_paths, account_paths, checks, *, topic_path=None, second_window=False):
    key = indexed((row for path in key_paths for row in rows(path)), "pid")
    require(bool(key), "At least one selected post is required")
    selected = indexed((dict(row, record_key=post_key(row)) for row in key.values()), "record_key")
    by_handle = defaultdict(Counter)
    seen = {}
    source = Counter()
    original = Counter()
    placed_reposts = Counter()
    found = set()
    topics_found = set()
    topic_counts = Counter()
    if topic_path:
        for row in rows(topic_path):
            identity = post_key(row)
            require(identity not in topics_found, f"Repeated topic export record: {identity}")
            topics_found.add(identity)
            topic_counts[row["bioguide"]] += 1
    window_errors = []
    collected_handles = defaultdict(set)
    for path in all_paths:
        for row in rows(path):
            identity = post_key(row)
            bio, handle, _, date, repost = identity
            require(bio in members and repost in {"yes", "no"} and handle,
                    f"Unknown member or missing post fields in {path}: {identity}")
            if identity in seen:
                require(seen[identity] == post_digest(row), f"Conflicting overlapping post: {identity}")
                continue
            seen[identity] = post_digest(row)
            source[bio] += 1
            original[bio] += repost == "no"
            by_handle[bio][handle.lower()] += 1
            basis = row.get("repost_time_basis", "")
            if second_window and not valid_w2_time(row):
                window_errors.append(identity)
            if repost == "yes" and basis == "position":
                placed_reposts[bio] += 1
            if identity in selected:
                found.add(identity)
                key[selected[identity]["pid"]]["repost_time_basis"] = basis
    require(len(found) == len(selected),
            f"Only {len(found)} of {len(selected)} selected posts are present in --posts-all")
    if topic_path:
        require(topics_found <= seen.keys() and selected.keys() <= topics_found,
                "Second-window topic export must contain the selected posts and match the all-post export")
        record_check(checks, "second-window selected and topic posts against the export", True,
                     f"{len(selected)} selected, {len(topics_found)} topic rows, {len(seen)} exported posts",
                     any((*identity[:2], identity[2] + '/missing', *identity[3:]) not in seen
                         for identity in topics_found))
    if second_window:
        require(not window_errors, f"Second-window posts outside the declared time bounds: {window_errors[:3]}")
        fixture = {"date": (W2_UTC_END - timedelta(seconds=1)).astimezone(CHICAGO).date().isoformat(), "time_utc": W2_UTC_END.isoformat(), "is_repost": "no"}
        record_check(checks, "second-window dates and exclusive cutoff", True,
                     f"{len(seen)} post identities within the Chicago window; inferred reposts use their saved placement",
                     not valid_w2_time(fixture) and valid_w2_time(dict(fixture, time_utc=(W2_UTC_END - timedelta(seconds=1)).isoformat())))
    base_key = STUDY / "key/posts_key.tsv"
    if any(path.resolve() == base_key for path in key_paths):
        topic_count = 0
        for row in rows(POSTS / "posts.tsv"):
            identity = post_key(row)
            topic_count += 1
            if identity in selected:
                topics_found.add(identity)
        base_selected = {post_key(row) for row in rows(base_key)}
        record_check(checks, "baseline coded selection against posts.tsv",
                     base_selected <= topics_found,
                     f"{len(base_selected & topics_found)} of {len(base_selected)} located in {topic_count} topic rows",
                     any((bio, handle, url + "/missing", date, repost) not in topics_found
                         for bio, handle, url, date, repost in base_selected))
    account_sets = defaultdict(lambda: defaultdict(set))
    for path in account_paths:
        for row in rows(path):
            if row["bioguide"] in members:
                account_sets[row["bioguide"]][row["decision"]].add(row["handle"].lower())
    selected_counts = Counter(row["bioguide"] for row in key.values())
    for bio, member in members.items():
        collected = account_sets[bio]["collected"]
        with_posts = set(by_handle[bio])
        collected_handles[bio].update(collected | with_posts)
        unreachable = account_sets[bio]["unreachable"] - collected - with_posts
        member.update(accounts_collected=len(collected | with_posts), accounts_with_posts=len(with_posts),
                      accounts_unreachable=len(unreachable), posts_all=sum(by_handle[bio].values()),
                      posts_original=original[bio], posts_reposts=source[bio] - original[bio],
                      reposts_placed_by_timeline=placed_reposts[bio],
                      posts_selected=selected_counts[bio])
    mismatches = [bio for bio in members if members[bio]["posts_all"] != source[bio] or
                  members[bio]["posts_original"] + members[bio]["posts_reposts"] != source[bio]]
    planted = next(iter(members))
    record_check(checks, "post counts and splits by serving member",
                 not mismatches and sum(m["posts_all"] for m in members.values()) == len(seen),
                 f"{len(members) - len(mismatches)} of {len(members)} match; {len(seen)} posts, "
                 f"{sum(original.values())} originals, {len(seen) - sum(original.values())} reposts, "
                 f"{sum(placed_reposts.values())} placed by timeline position",
                 members[planted]["posts_all"] + 1 != source[planted])
    return key, collected_handles, dict(by_handle), topic_counts


def valid_w2_time(row):
    if not W2_START <= row["date"] <= W2_END:
        return False
    if row["is_repost"] == "yes" and row.get("repost_time_basis") == "position":
        return True
    stamp = datetime.fromisoformat(row["time_utc"].replace("Z", "+00:00"))
    return (stamp.tzinfo is not None and W2_UTC_START <= stamp < W2_UTC_END
            and stamp.astimezone(CHICAGO).date().isoformat() == row["date"])


def handle_key(row):
    return row["bioguide"], row["handle"].casefold().lstrip("@")


def load_coverage(members, register_path, walks_path, coverage_path, topic_counts, handles, first_handles, checks,
                  alias_ruling=None):
    """Rebuild both coverage rules from the register and both-pass receipts."""
    register = indexed((dict(row, handle_key=handle_key(row)) for row in rows(register_path)), "handle_key")
    registered = defaultdict(set)
    targets = defaultdict(set)
    officials = defaultdict(set)
    for (bio, handle), row in register.items():
        require(bio in members, f"Register member is absent from the serving roster: {bio}")
        registered[bio].add(handle)
        if row["decision"] in OUTSIDE_TARGET:
            require(row["posts_in_window"] == "0", f"Excluded register row has first-window posts: {bio}, {handle}")
        else:
            targets[bio].add(handle)
        if row["account_type"] == "official":
            officials[bio].add(handle)
    walks = indexed((dict(row, handle_key=handle_key(row)) for row in rows(walks_path)), "handle_key")
    require(walks.keys() == register.keys(), "Walks and account register disagree on member-handle pairs")
    stops = {"window_start_reached", "timeline_end_profile_zero"}

    def complete(row):
        passes = [part.split("=", 1) for part in row["stop_reason"].split(";") if "=" in part]
        return len(passes) == 2 and {name for name, _ in passes} == {"timeline", "replies"} and all(
            value in stops for _, value in passes)

    finished = defaultdict(set)
    display_handles = {}
    for (bio, handle), row in walks.items():
        display_handles[bio, handle] = "@" + row["handle"].lstrip("@")
        require(row["account_type"] == register[bio, handle]["account_type"], "Walks and register disagree on account type")
        require((row["status"] == "done") == complete(row), f"Walk status disagrees with the pass stops: {bio}, {handle}")
        require((row["status"] != "not_collected") == (handle in targets[bio]),
                f"Walk target membership disagrees with the register: {bio}, {handle}")
        if row["status"] == "done":
            finished[bio].add(handle)
    n_done = sum(row["status"] == "done" for row in walks.values())
    record_check(checks, "second-window both-pass coverage agrees with walks", sum(map(len, finished.values())) == n_done,
                 f"{n_done} finished of {len(walks)} register member-handle pairs; all paired stop reasons checked",
                 not complete({"stop_reason": "timeline=window_start_reached;replies=not_attempted"}))

    def post_count(post_handles, bio, excluded):
        return sum(n for handle, n in post_handles.get(bio, {}).items() if handle.lstrip("@") in excluded)

    excluded_decisions = Counter()
    for bio in members:
        excluded = registered[bio] - targets[bio]
        require(post_count(first_handles, bio, excluded) == post_count(handles, bio, excluded) == 0,
                f"Posts were exported from a non-target register handle: {bio}")
        require(targets[bio] or not (first_handles.get(bio) or handles.get(bio)),
                f"Member with no target handles has recorded posts: {bio}")
        excluded_decisions.update(register[bio, handle]["decision"] for handle in excluded)
    record_check(checks, "non-target register handles have zero posts in both exports", True,
                 f"{excluded_decisions['unreachable']} unreachable, {excluded_decisions['rejected']} rejected",
                 post_count({"bio": {"@example": 1}}, "bio", {"example"}) == 1)

    replacement = indexed(rows(coverage_path), "bioguide") if coverage_path else None
    if replacement is not None:
        require(replacement.keys() == members.keys(), "Coverage export does not match the serving roster")
    aliases = defaultdict(set)
    for row in rows(alias_ruling) if alias_ruling else ():
        bio = row["bioguide"]
        alias = row["alias_handle"].casefold().lstrip("@")
        companion = row["companion_handle"].casefold().lstrip("@")
        require(alias in targets[bio] - finished[bio] and companion in finished[bio]
                and alias not in aliases[bio], f"Invalid or repeated ruled alias: {bio}, {alias}")
        require(register[bio, alias]["user_id"] == row["register_account_id"] and row["register_account_id"],
                f"Ruled alias ID disagrees with the register: {bio}, {alias}")
        aliases[bio].add(alias)
    result = {}
    for bio, member in members.items():
        n = len(registered[bio])
        done = len(finished[bio])
        office = "none" if not officials[bio] else "yes" if officials[bio] <= finished[bio] else "no"
        all_done = "yes" if n and n == done else "no"
        if replacement is not None:
            raw = {re.sub(r"[^a-z0-9]+", "_", key.casefold()).strip("_"): value
                   for key, value in replacement[bio].items()}

            def field(name, *aliases):
                for key in (name, *aliases):
                    if key in raw:
                        return raw[key]
                raise ValueError(f"Coverage export missing field {name}: {coverage_path}")

            supplied = (
                int(field("handles_in_register", "handles_registered", "handles_in_the_register", "handles_total")),
                int(field("handles_finished_both_passes", "handles_finished", "handles_done", "handles_complete")),
                field("official_handle_finished", "official_finished", "official_done", "official_complete"),
                field("every_handle_finished", "every_handle_done", "all_handles_finished", "all_handles_done", "all_handles_complete"),
                int(field("posts_exported", "posts_all", "exported_posts")),
                int(field("posts_on_topic", "posts_topic", "topic_posts", "on_topic_posts")),
            )
            expected = (n, done, office, all_done, member["posts_all"], topic_counts[bio])
            require(supplied == expected, f"{coverage_path.name}: disagrees with the register, walk receipts or posts for {bio}")
        coverage = dict(zip(COVERAGE_FIELDS, (n, done, office, all_done, member["posts_all"], topic_counts[bio])))
        failed = targets[bio] - finished[bio]
        reasons = " | ".join(f"{display_handles[bio, handle]} ({walks[bio, handle]['stop_reason']})"
                             for handle in sorted(failed))
        result[bio] = dict(bioguide=bio, name=member["name"], **coverage,
                           target_handles=len(targets[bio]), target_handles_finished=len(targets[bio] & finished[bio]),
                           every_target_handle_finished="no" if failed else "yes", uncovered_reason=reasons)
        if alias_ruling:
            result[bio].update(every_target_account_finished="no" if failed - aliases[bio] else "yes",
                               ruled_aliases=" | ".join(sorted(aliases[bio])))
        observed = {handle.lstrip("@") for handle in handles.get(bio, {})}
        member["accounts_collected"] = max(len(observed | finished[bio]), done)
        member["accounts_unreachable"] = n - done
    return result, finished


def post_digest(row):
    # Repeated input snapshots may overlap. Require the underlying row to match
    # field-for-field and keep only its digest while streaming the corpus.
    return hashlib.sha256(repr(sorted(row.items())).encode()).digest()


def load_codes(paths, key):
    if not paths:
        return {}
    result = indexed((row for path in paths for row in rows(path)), "pid")
    require(result.keys() == key.keys(), f"Coding coverage mismatch: missing {len(key.keys() - result.keys())}, "
            f"unexpected {len(result.keys() - key.keys())}")
    labels = {
        "names_huang": {"yes", "no"},
        "target": set(TARGETS),
        "stance_hn": set(STANCES),
        "intensity": set("0123"),
        "stance_admin": {"critical", "neutral", "supportive", "not_mentioned"},
        "calls_for": {"none", "testimony", "investigation", "halt_sales",
                      "resignation_or_removal", "legislation", "other"},
        "own_words": {"yes", "repost_only"},
    }
    for pid, row in result.items():
        require(row["about"] in {"yes", "no"}, f"{pid}: invalid about code")
        for field, valid in labels.items():
            require(row[field] in ({"na"} if row["about"] == "no" else valid),
                    f"{pid}: invalid {field} code {row[field]!r}")
        if row["about"] == "yes":
            require((row["intensity"] == "0") == (row["stance_hn"] not in NEGATIVE),
                    f"{pid}: intensity conflicts with Huang/Nvidia stance")
        require(row["confidence"] in {"high", "medium", "low"}, f"{pid}: invalid confidence")
    return result


def post_codes(codes, mode, repost):
    use_all = mode in {"consensus", "unanimous"}
    combine = all if use_all else any
    if mode == "two_of_three":
        combine = lambda values: sum(values) >= 2
    about = combine(row["about"] == "yes" for row in codes)
    negative = combine(row["stance_hn"] in NEGATIVE for row in codes)
    hostile = negative and combine(row["stance_hn"] == "hostile" for row in codes)
    intensities = [int(row["intensity"]) if row["stance_hn"] in NEGATIVE else 0 for row in codes]
    if mode == "two_of_three":
        intensity = sorted(intensities)[1]
    else:
        intensity = min(intensities) if use_all else max(intensities)
    admin = about and combine(row["stance_admin"] == "critical" for row in codes)
    names = about and combine(row["names_huang"] == "yes" for row in codes)
    return {
        "about": about,
        "names_huang": names,
        "critical": negative and not hostile,
        "hostile": hostile,
        "critical_hostile": negative,
        "own_critical_hostile": negative and not repost and combine(
            row["stance_hn"] in NEGATIVE and row["own_words"] == "yes" for row in codes),
        "supportive": about and combine(row["stance_hn"] == "supportive" for row in codes),
        "neutral": about and combine(row["stance_hn"] == "neutral" for row in codes),
        "intensity": intensity if negative else 0,
        "admin_critical": admin,
        "hn_and_admin_critical": negative and admin,
        "admin_critical_without_hn": admin and not negative,
        "explicit_huang_critical_hostile": negative and names,
        "person_targeted_huang_critical_hostile": negative and combine(
            row["stance_hn"] in NEGATIVE and row["target"] == "huang" for row in codes),
    }


def empty_metrics():
    return {key: "" if key.startswith(("first_", "last_")) else 0 for key in METRICS}


def tally(members, posts):
    summary = {bio: empty_metrics() for bio in members}
    for row in posts:
        fields = summary[row["bioguide"]]
        for key in METRICS:
            if key in row:
                fields[key] += int(row[key])
        fields["max_intensity"] = max(fields["max_intensity"], row["intensity"])
        fields["sum_intensity"] += row["intensity"]
        if row["critical_hostile"] and row.get("repost_time_basis") != "position":
            date = row["date"]
            first, last = "first_critical_hostile", "last_critical_hostile"
            fields[first] = min(fields[first] or date, date)
            fields[last] = max(fields[last], date)
    return summary


def one_per_day(posts):
    best = {}
    for row in posts:
        if row.get("repost_time_basis") == "position":
            continue
        key = row["bioguide"], row["date"]
        order = (-row["intensity"], -int(row["hostile"]), -int(row["own_critical_hostile"]),
                 row["time_utc"], row["pid"])
        if key not in best or order < best[key][0]:
            best[key] = (order, row)
    return [row for _, row in best.values()]


def dataset(members, key, coders):
    active = [mode for mode in MODES if set(MODE_CODERS[mode]) <= coders.keys()]
    analysis = {mode: [] for mode in active}
    post_records = []
    for pid, source in sorted(key.items()):
        repost = source["is_repost"] == "yes"
        out = {k: source.get(k, "") for k in (
            "pid", "bioguide", "name", "handle", "date", "url", "is_repost", "repost_time_basis", "time_utc")}
        out["member_key"] = members[source["bioguide"]]["member_key"]
        for mode in ("coder_a", "coder_b", "coder_c"):
            code = coders.get(mode[-1])
            for field in CODE_FIELDS + ("confidence",):
                out[f"{mode}_{field}"] = code[pid][field] if code else ""
        for mode in active:
            code = [coders[coder][pid] for coder in MODE_CODERS[mode]]
            fields = post_codes(code, mode, repost)
            fields["critical_hostile_with_inferred_repost_day"] = (
                fields["critical_hostile"] and source.get("repost_time_basis") == "position")
            analysis[mode].append(dict(source, **fields))
            if mode in {"consensus", "either", "unanimous", "two_of_three"}:
                out.update({f"{mode}_{k}": v for k, v in fields.items()})
        post_records.append(out)
    return analysis, post_records
