#!/usr/bin/env python3
"""Recompute the XP1 results from this entry's local tables. No network or packages."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

CATEGORIES = ("employees", "AnthroPAC", "named lobbyists")
DOLLARS = ("employee_since_2025_usd", "pac_since_2025_usd", "named_lobbyists_since_2025_usd")
INDICATORS = ("A_employee", "A_PAC", "A_named_lobbyist")
ROSTER = ("employees", "anthropac", "lobbyists")
GROUPS = {"111": 12, "101": 10, "100": 14, "110": 3, "011": 1, "010": 1, "001": 8, "000": 13}
START = "2026-12-18T02:25:31Z"
STOP = "2026-12-20T02:25:31Z"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(folder, name):
    with (folder / (name + ".tsv")).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t", strict=True)
        fields = reader.fieldnames
        require(fields and len(fields) == len(set(fields)), name + " header")
        rows = list(reader)
    require(rows and all(None not in r and None not in r.values() for r in rows), name + " shape")
    return rows


def index(folder, name, key, size=None):
    rows = table(folder, name)
    result = {r[key]: r for r in rows}
    require("" not in result and len(result) == len(rows), name + " duplicate or empty " + key)
    require(size is None or len(rows) == size, name + " count")
    return result


def check_ids(values, expected, label):
    # Sorted IDs, one per line, including the final newline.
    payload = ("\n".join(sorted(values)) + "\n").encode("utf-8")
    require(hashlib.sha256(payload).hexdigest() == expected, label + " ID set")


def cents(value):
    n = Decimal(value) * 100
    require(n.is_finite() and n == n.to_integral_value(), "Amount needs whole cents")
    return int(n)


def same(row, fields, expected, label):
    require(tuple(row[k] for k in fields) == tuple(str(x) for x in expected), label)


def captions(folder, members):
    posts = index(folder, "posts", "post_id", 94)
    topics = index(folder, "post_topics", "post_id", 94)
    check_ids(posts, "695093769e68f9fb011b44cb9d85f7953698e5507f8bcecbec65e00042d24608", "Post")
    require(posts.keys() == topics.keys(), "Post and topic IDs")
    by_person = defaultdict(set)
    distinct = set()
    for pid, post in posts.items():
        info = topics[pid]
        b = info["bioguide"]
        require(post["address"].endswith("/status/" + pid), "Post address")
        require(post["author"] == info["member"] == members[b]["member"], "Caption author")
        require(START <= post["time_utc"] < STOP, "Caption outside the 48-hour window")
        dt = datetime.strptime(post["time_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        central = dt.astimezone(timezone(timedelta(hours=-6)))
        require(central.strftime("%Y-%m-%d %H:%M:%S CST") == info["time_cst"], "Caption time")
        require(hashlib.sha256(post["text"].encode()).hexdigest() == info["word_sha256"], "Caption text")
        by_person[b].add(pid)
        distinct.add((b, post["text"]))
    require(by_person.keys() == members.keys() and len(distinct) == 93, "Distinct captions or members")
    for b, row in members.items():
        ids = row["post_ids"].split("|")
        require(len(ids) == len(by_person[b]) == int(row["post_count"]) and set(ids) == by_person[b],
                "Member and post IDs")
    # Search the exact caption field, including links. Count matching posts, not occurrences.
    hits = [sum(word in r["text"].casefold() for r in posts.values()) for word in ("anthropic", "nvidia")]
    require(hits == [0, 12], "Caption substring counts")
    return topics


def coverage(folder, topics, members):
    c = index(folder, "coverage", "measure")
    for measure, value in (
        ("Window opens, inclusive", START), ("Window closes, exclusive", STOP),
        ("Registered targets", 981), ("Reached with replies requested", 930),
        ("Plain timeline only", 7), ("Unresolved", 44), ("Among unresolved, errors only", 37),
        ("Among unresolved, empty timelines", 7), ("Members on the study roster", 533),
        ("Every target reached with replies requested", 486), ("Partial coverage", 44),
        ("No matched account", 3), ("Screened", 1619), ("Excluded", 1525),
        ("Included", len(topics)), ("Distinct wordings by author", 93), ("Members found", len(members)),
        ("Members found with incomplete coverage", 6),
    ):
        require(c[measure]["value"] == str(value), "Coverage figure for " + measure)
    require(Counter(r["member_coverage"] for r in members.values()) ==
            {"partial": 6, "all targets reached with replies": 56}, "Coverage by member")
    exclusions = table(folder, "exclusions")
    require(all(int(r["posts"]) > 0 for r in exclusions), "Excluded count must be positive")
    require(sum(int(r["posts"]) for r in exclusions) + len(topics) == 1619, "Screening balance")


def gifts(folder, members):
    keys = index(folder, "gift_keys", "gift_id", 331)
    check_ids(keys, "ef95e6da1b2f68ccfea92a60c1de8d1b8f0bfe227ca779fdaaf01ad9d6737d83", "Gift")
    files = ("employee_gifts", "anthropac_gifts", "anthropic_lobbyist_gifts")
    records = [table(folder, name) for name in files]
    require([len(rows) for rows in records] == [257, 19, 55], "Gift source sizes")
    fec = defaultdict(dict)
    seen = set()
    for r in table(folder, "fec_lines"):
        signature = (r["file"], r["transaction"])
        k, role = r["gift_id"], r["role"]
        require(signature not in seen and role not in fec[k], "Repeated FEC transaction or role")
        require(r["bioguide"] == keys[k]["bioguide"], "FEC member")
        seen.add(signature)
        fec[k][role] = r
    require(len(seen) == 281, "FEC transaction count")
    lobbying = index(folder, "lobbyist_filings", "gift_id", 55)
    clients = index(folder, "lobbying_reports", "filing_uuid", 27)
    totals = {b: [0, 0, 0] for b in members}
    employees = {}
    refs = set()
    for k, row in keys.items():
        b, cat = row["bioguide"], row["category"]
        require(cat in CATEGORIES, "Unknown gift category")
        i = CATEGORIES.index(cat)
        ref = int(row["entry_record"])
        require(row["entry_file"] == "record/" + files[i] + ".tsv"
                and row["study_file"].endswith("/" + files[i] + ".tsv"), "Category and source table")
        require(2 <= ref <= len(records[i]) + 1 and (i, ref) not in refs, "Gift source record")
        refs.add((i, ref))
        source = records[i][ref - 2]
        require(source.get("bioguide", source.get("member_bioguide")) == b and
                source["member_key"] == members[b]["member_key"] and row["member"] == members[b]["member"],
                "Gift recipient identity")
        require(row["date"] == source["date"] >= "2025-01-01", "Gift date")
        tx = row["transaction_or_item"]
        lines = fec.get(k, {})
        if i == 2:
            form = lobbying[k]
            require(form["bioguide"] == b and form["member"] == row["member"], "Lobbyist gift member")
            require(k == source["item"] and row["giver"] == form["lobbyist"] == source["lobbyist"],
                    "Personal gift identity")
            require(row["recipient"] == form["payee"] == source["payee"] and form["contributor"] == "SELF",
                    "Personal gift recipient")
            require(row["date"] == form["date"] <= "2026-06-30" and row["source"] == form["url"]
                    and tx == "item " + form["item_in_filing"], "LD-203 reference")
            for addr in form["client_filing"].split("|"):
                report = clients[addr.rstrip("/").split("/")[-1]]
                require(form["lobbyist_id"] in report["matched_lobbyist_ids"].split("|")
                        and form["quarter"] == report["quarter"], "Named lobbyist and quarter")
            require(set(lines) in (set(), {"member allocation"}), "Personal gift allocation")
            if lines:
                share = lines["member allocation"]
                require(row["second_record_role"] == "member share" and row["second_source"] == share["address"]
                        and row["second_transaction"] == share["transaction"], "Personal gift share")
            gross = cents(form["reported_usd"])
            net = cents(lines["member allocation"]["reported_usd"]) if lines else gross
            require(net == cents(form["counted_usd"]) and 0 < net <= gross, "Personal gift amount")
        else:
            require(set(lines) in ({"reported"}, {"reported", "refund"}), "Receipt and refund roles")
            reported = lines["reported"]
            require(tx == reported["transaction"] and row["source"] == reported["address"]
                    and row["date"] == reported["date"], "FEC gift reference")
            gross = cents(reported["reported_usd"])
            if "refund" in lines:
                refund = lines["refund"]
                require(row["second_record_role"] == "refund" and row["second_source"] == refund["address"]
                        and row["second_transaction"] == refund["transaction"], "Refund reference")
            net = gross - (cents(lines["refund"]["reported_usd"]) if "refund" in lines else 0)
            if i == 1:
                require(reported["form"] == source["line"] == "SB23" and reported["filed_by"] == "C00946111"
                        and reported["file"] == source["file"] and tx == source["tran"]
                        and reported["linked_committee_id"] == source["recipient_id"], "AnthroPAC transaction")
            else:
                require(row["giver"] == source["name_as_filed"] and row["recipient"] == source["committee"]
                        and reported["linked_committee_id"] == source["committee_as_filed_id"], "Employee gift")
                pn = row["study_record"]
                require(pn not in employees, "Duplicated employee study record")
                employees[pn] = (b, net, source, row, reported)
        require(cents(row["reported_usd"]) == gross and
                cents(source[("usd", "amount", "amount_usd")[i]]) == net == cents(row["counted_usd"]),
                "Signed net gift disagrees with source")
        totals[b][i] += net
    require(len(refs) == 331 and len(employees) == 257, "Gift completeness")
    return totals, employees


def compare_roster(folder, members, totals):
    roster = index(folder, "roster", "bioguide", 62)
    require(roster.keys() == members.keys(), "Roster IDs")
    labels = index(folder, "labels", "label")
    bits, groups = {}, Counter()
    for b, amounts in totals.items():
        m, art = members[b], roster[b]
        require(tuple(cents(m[k]) for k in DOLLARS) == tuple(amounts), "Member category totals")
        flags = tuple(int(v > 0) for v in amounts)
        bits[b] = flags
        same(m, INDICATORS + ("A_any",), flags + (int(any(flags)),), "Member positive categories")
        same(art, ROSTER, flags, "Card category labels")
        require(art["member"] == m["member"] and art["post_ids"].split("|") == m["post_ids"].split("|"),
                "Card name or post IDs")
        groups["".join(map(str, flags))] += 1
    require(groups == GROUPS, "Card row group counts")
    values = [sum(x[i] for x in bits.values()) for i in range(3)] + [sum(any(x) for x in bits.values())]
    require(values == [39, 17, 31, 49], "Positive category and distinct member counts")
    expected_labels = {
        "111": "All three", "101": "Employees + lobbyists", "110": "Employees + PAC",
        "011": "PAC + lobbyists", "100": "Employees only", "010": "PAC only",
        "001": "Lobbyists only", "000": "No gift on these lines",
    }
    for group, wording in expected_labels.items():
        require(labels[group]["wording"] == wording, "Roster group label")
    params = dict(zip(ROSTER, values))
    params.update(members=len(members), posts=sum(int(r["post_count"]) for r in members.values()))
    for name, fields in (("kicker", ("posts",)), ("lead", ("members",)), ("counts", ROSTER)):
        wording = labels[name]["wording"]
        require(all("{" + k + "}" in wording for k in fields), "Card label substitutions")
        wording.format(**params)
    return bits


def joint(folder, members, amounts, employees, bits):
    """Separate the original receipts, the destination memos and the routed notices."""
    j = folder / "joint"
    whole = index(j, "gifts", "pn3_row", 86)
    context = index(j, "notice_and_share_context", "pn3_row", 13)
    routes = index(j, "route_sources", "pn3_row", 13)
    require(context.keys() == routes.keys() and not (whole.keys() & routes.keys()), "Joint gift overlap")
    require(set(whole) == {k for k, (_, _, s, _, _) in employees.items()
                           if s["kind"] == "joint fundraising committee"}, "Whole joint gifts")
    groups = index(j, "groups", "gift", 81)
    parts = defaultdict(Counter)
    group_amounts = Counter()
    for pn, g in whole.items():
        b, net, source, link, filed = employees[pn]
        require(g["bioguide"] == b and g["member_key"] == source["member_key"]
                and g["transaction"] == filed["transaction"] and g["file_number"] == filed["file"]
                and net == cents(g["usd"]) == cents(g["as_filed_amount"]) - cents(g["refund_usd"]),
                "Joint receipt or refund")
        require(groups[g["group"]]["member_key"] == g["member_key"], "Receipt grouping")
        parts[g["member_key"]]["whole"] += net
        group_amounts[g["group"]] += net
    require(all(group_amounts[k] == cents(r["counted_whole"]) for k, r in groups.items()),
            "Grouped joint amounts")
    memos = table(j, "allocations")
    require(len(memos) == len({(r["file_number"], r["transaction_id"]) for r in memos}) == 177,
            "Unique allocation memos")
    for r in memos:
        require(r["memo_flag"] == "X" and r["class"] in {"own_campaign", "own_other", "party", "pac"}
                and r["member_key"] == groups[r["gift_or_group"]]["member_key"], "Allocation classification")
        require(cents(r["amount"]) == cents(r["as_filed_amount"]), "Memo amount")
        if r["class"] in {"own_campaign", "own_other"}:
            parts[r["member_key"]]["own"] += cents(r["amount"])
    allocation_totals = index(j, "by_member", "member_key", 19)
    require(parts.keys() == allocation_totals.keys(), "Members with whole receipts")
    for mk, row in allocation_totals.items():
        require(parts[mk]["whole"] == cents(row["counted_whole"]) and
                parts[mk]["own"] == cents(row["own_committees"]), "Whole and traced receipts")

    require(Counter(r["counted_as"] for r in context.values()) == {"notice": 4, "share": 9},
            "Routed notices and shares")
    for pn, c in context.items():
        b, net, src, link, reported = employees[pn]
        kind, r = c["counted_as"], routes[pn]
        require(r["gift_id"] == link["gift_id"] and r["bioguide"] == b
                and r["member_key"] == c["member_key"] == src["member_key"]
                and kind == r["counted_as"] == src["allocation_type"]
                and net == cents(c["usd"]) == cents(r["amount_usd"]), "Route source")
        require(c["transaction"] == r["first_transaction"] == r["allocation_transaction"]
                == reported["transaction"] and c["report"] == reported["file"]
                and r["allocation_memo_flag"] == "X" and r["allocation_schedule"] == "SA12"
                and r["parent_transfer_transaction"], "Route transactions")
        if kind == "notice":
            require(r["first_schedule"] == "F65" and r["fundraiser_line"] == c["joint_line"]
                    and r["fundraiser_record"].endswith("/" + c["joint_filing"] + ".fec"),
                    "Routed notice")
        parts[c["member_key"]][kind] += net

    rules = ("study", "traced_own", "drop_whole", "drop_whole_and_routed_notices", "drop_those_and_share")
    main = index(j, "membership_checks", "member_key", 62)
    alternate = index(j, "alternative_scope", "member_key", 62)
    detail = index(j, "joint_treatments_by_member", "member_key", 62)
    summary = index(j, "joint_treatments", "rule", 5)
    require(main.keys() == alternate.keys() == detail.keys() ==
            {r["member_key"] for r in members.values()}, "Joint membership keys")
    counts = {r: [0, 0] for r in rules}
    for b, m in members.items():
        k = m["member_key"]
        base = amounts[b][0]
        other = any(bits[b][1:])
        p = parts[k]
        direct = base - p["whole"]
        no_notice = direct - p["notice"]
        vals = (base, direct + p["own"], direct, no_notice, no_notice - p["share"])
        row = detail[k]
        require(row["bioguide"] == main[k]["bioguide"] == b and row["member"] == m["member"],
                "Joint member identity")
        require(tuple(cents(row[f]) for f in ("employee_study_usd", "counted_whole_usd", "traced_own_usd",
                                              "notice_usd", "share_usd")) ==
                (base, p["whole"], p["own"], p["notice"], p["share"]), "Joint member amounts")
        same(row, ("A_PAC", "A_named_lobbyist"), bits[b][1:], "Fixed categories")
        for i, (rule, value) in enumerate(zip(rules, vals)):
            flags = (int(value > 0), int(value > 0 or other))
            fields = ("emp_" + rule, "any_" + rule)
            same(row, fields, flags, "Joint alternative by member")
            if rule != "traced_own":
                same(alternate[k], fields, flags, "Alternative scope")
            if i < 3:
                field = "no_joint" if rule == "drop_whole" else rule
                same(main[k], ("employee_" + field, "any_" + field), flags, "Allocation alternative")
            for pos, v in enumerate(flags):
                counts[rule][pos] += v
    require(list(counts.values()) == [[39, 49], [38, 49], [31, 48], [30, 47], [30, 47]],
            "Joint fundraiser alternatives")
    for rule, (employee, union) in counts.items():
        same(summary[rule], ("members", "employees", "AnthroPAC", "named_lobbyists", "any_positive"),
             (62, employee, 17, 31, union), "Joint summary")


def subsets(folder, members, topics, bits):
    def summary(records, omit_stanton=False):
        ids = {r["bioguide"] for r in records}
        flags = [bits[b] if not (omit_stanton and b == "S001211") else (0,) + bits[b][1:] for b in ids]
        return ids, (len(records), len(ids), *(sum(x[i] for x in flags) for i in range(3)),
                     sum(any(x) for x in flags))

    subjects = index(folder, "subjects", "subject", 13)
    for subject, row in subjects.items():
        group = [x for x in topics.values() if subject == "Any topic" or subject in x["subjects"].split("|")]
        ids, nums = summary(group)
        require(ids == set(filter(None, row["bioguides"].split("|"))), "Subject members")
        same(row, ("posts", "members") + INDICATORS + ("A_any_member",), nums, "Subject totals")
    all_posts = list(topics.values())
    samples = [
        all_posts,
        [r for r in all_posts if members[r["bioguide"]]["member_coverage"] == "all targets reached with replies"],
        [r for r in all_posts if r["mention_qualification"] != "brief or listed"
         and not r["scope_detail"].startswith(("Micron advanced packaging", "S. 4281 MATCH Act"))],
        [r for r in all_posts if not r["mention_qualification"]],
        all_posts,
    ]
    results = table(folder, "sensitivity")
    require(len(results) == len(samples), "Sensitivity rows")
    for i, (rows, result) in enumerate(zip(samples, results)):
        ids, nums = summary(rows, omit_stanton=(i == 4))
        require(ids == set(result["bioguides"].split("|")), "Sensitivity members")
        same(result, ("posts", "members") + INDICATORS + ("A_any",), nums, "Sensitivity totals")
    require(nums == (94, 62, 38, 17, 31, 48), "Stanton sensitivity")


def verify(folder):
    members = index(folder, "by_member", "bioguide", 62)
    check_ids(members, "de2985265e3a47643b6b0d94a60995e0c92f68d4763fabad9c9704a7811d2ed2", "Member")
    topics = captions(folder, members)
    coverage(folder, topics, members)
    amounts, employees = gifts(folder, members)
    bits = compare_roster(folder, members, amounts)
    joint(folder, members, amounts, employees, bits)
    subsets(folder, members, topics, bits)


def main():
    try:
        verify(Path(__file__).resolve().parents[1] / "record")
    except (OSError, KeyError, IndexError, InvalidOperation, TypeError, csv.Error, UnicodeError):
        print("FAILED. A required table, field or amount is unreadable.", file=sys.stderr)
        return 1
    except ValueError as exc:
        print("FAILED.", exc, file=sys.stderr)
        return 1
    print("PASS. 94 posts by 62 members. 331 gift entries. Employees 39, AnthroPAC 17, lobbyists 31, any 49.")
    print("Caption substring matches, ignoring case and including links. Anthropic 0. Nvidia 12.")
    print("Employee and union counts. Traced to own committees 38/49. Drop whole gifts only 31/48.")
    print("Also drop four routed notices 30/47. Also drop nine allocations 30/47.")
    print("Coverage, member and post IDs, gift records, categories, roster and alternatives agree.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
