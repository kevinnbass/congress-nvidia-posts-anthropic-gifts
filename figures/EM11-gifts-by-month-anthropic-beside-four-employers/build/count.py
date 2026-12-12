#!/usr/bin/env python3
"""Counts the gifts by month of five employers' people to the sitting members of Congress, on the study's second count as corrected.

The lines: data/controls/employee_lines/part-01.tsv to part-04.tsv, less the rows of
figures/SD6-same-day-employer-bars/record/lines_went.tsv, plus the rows of lines_came.tsv of the same entry.
The rule: net dollars (a refund line is negative and stands at its own date), lines dated 2025-01-01 or later,
a member whose net from an employer is at or below zero left out, each line in the month of its date.
One base for every number: the rule. One line is taken out of the picture's count: the gift of $7,000.00 of 2026-09-20 to Lisa Blunt Rochester that
the conduit refunded the same day (record/open_row.tsv; the entry BR1 holds both of its lines).

Usage: python3 -I -B build/count.py [--repo <the repository>] [--out <folder>]
Writes record/lines_recipe.tsv, record/open_row.tsv, record/left_out.tsv, record/months.tsv, record/totals.tsv,
record/every_line_count.tsv (the same count with no member left out, for comparing only), record/employers_on_the_rule.tsv
(every employer of the corrected lines on the rule) and record/cells.tsv into the folder given (default: this entry). Refuses a file that exists. Removes nothing.
"""
import argparse, collections, hashlib, os, statistics, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIVE = ["anthropic", "google", "microsoft", "goldman_sachs", "amazon"]
FOUR = FIVE[1:]
JPM = "jpmorgan_chase"  # for the margin of Amazon above JPMorgan Chase only
SHOWN = {"anthropic": "Anthropic", "google": "Google", "microsoft": "Microsoft", "goldman_sachs": "Goldman Sachs", "amazon": "Amazon"}
FIRST, LAST = "2025-01", "2026-11"
OPEN_ROW = {"company": "anthropic", "member_key": "bluntrochester", "date": "2026-09-20", "dollars": "7000.00", "giver": "MARKOV, TODOR"}
LINES_REL = "data/controls/employee_lines"
SD6_REL = "figures/SD6-same-day-employer-bars/record"
BR1_REL = "figures/BR1-blunt-rochester-campaign-refunds/record/conduit_lines.tsv"
MAIN_REL = "data/money/frozen_employee_gifts.tsv"


def months():
    out, y, m = [], 2025, 1
    while True:
        k = "%04d-%02d" % (y, m)
        out.append(k)
        if k == LAST:
            return out
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def read_lines(path):
    with open(path, "rb") as f:
        data = f.read()
    text = data.decode("utf-8")
    rows = text.split("\n")
    head = rows[0]
    body = [r for r in rows[1:] if r]
    return head, body, hashlib.sha256(data).hexdigest()


def cents(x):
    return int(round(float(x) * 100))


def money(c):
    s = "-" if c < 0 else ""
    c = abs(c)
    return "%s%d.%02d" % (s, c // 100, c % 100)


def corrected(repo):
    """The corrected lines, and the recipe: every input file with its sha256 and row count."""
    recipe = []
    parts = sorted(f for f in os.listdir(os.path.join(repo, LINES_REL)) if f.startswith("part-") and f.endswith(".tsv"))
    if parts != ["part-01.tsv", "part-02.tsv", "part-03.tsv", "part-04.tsv"]:
        sys.exit("the line files are not part-01.tsv to part-04.tsv: %s" % parts)
    head, pub = None, []
    for p in parts:
        h, body, sha = read_lines(os.path.join(repo, LINES_REL, p))
        if head is None:
            head = h
        elif h != head:
            sys.exit("the header of %s differs" % p)
        pub += body
        recipe.append(("input", LINES_REL + "/" + p, sha, len(body), "the second count's lines as published"))
    hw, went, shaw = read_lines(os.path.join(repo, SD6_REL, "lines_went.tsv"))
    hc, came, shac = read_lines(os.path.join(repo, SD6_REL, "lines_came.tsv"))
    if hw != head or hc != head:
        sys.exit("lines_went.tsv or lines_came.tsv has another header")
    recipe.append(("taken out", SD6_REL + "/lines_went.tsv", shaw, len(went), "rows the study held twice: each found once among the published lines and taken out"))
    recipe.append(("put in", SD6_REL + "/lines_came.tsv", shac, len(came), "rows restored: each absent from the published lines and put in"))
    P = collections.Counter(pub)
    for w in went:
        if P[w] != 1:
            sys.exit("a row of lines_went.tsv is found %d times among the published lines" % P[w])
    for c in came:
        if P[c] != 0:
            sys.exit("a row of lines_came.tsv is already among the published lines")
    W = collections.Counter(went)
    if max(W.values()) != 1:
        sys.exit("lines_went.tsv holds a row twice")
    lines = [l for l in pub if l not in W] + came
    C = collections.Counter(lines)
    for w in went:
        if C[w] != 0:
            sys.exit("a went row is still present")
    for c in came:
        if C[c] < 1:
            sys.exit("a came row is absent")
    joined = ("\n".join([head] + sorted(lines)) + "\n").encode("utf-8")
    recipe.append(("result", "the corrected lines, sorted, with the header, joined by newlines", hashlib.sha256(joined).hexdigest(), len(lines), "the published rows less the taken-out rows plus the put-in rows"))
    return head.split("\t"), [l.split("\t") for l in lines], recipe, len(pub), len(went), len(came)


def count(repo):
    hdr, rows, recipe, npub, nwent, ncame = corrected(repo)
    ix = {n: i for i, n in enumerate(hdr)}
    for n in ("company", "member_key", "date", "dollars", "gift", "giver_id", "giver"):
        if n not in ix:
            sys.exit("column %s not found" % n)
    MO = months()
    # the open row: found once among the corrected lines, and among the entry BR1's conduit lines
    hits = [r for r in rows if all(r[ix[k]] == v for k, v in OPEN_ROW.items())]
    if len(hits) != 1:
        sys.exit("the open row is found %d times among the corrected lines" % len(hits))
    open_line = hits[0]
    br1 = [l.split("\t") for l in open(os.path.join(repo, BR1_REL), encoding="utf-8").read().split("\n") if l]
    bh = {n: i for i, n in enumerate(br1[0])}
    br1_hits = [r for r in br1[1:] if r[bh["last_name_as_filed"]] == "MARKOV" and r[bh["date"]] == OPEN_ROW["date"] and r[bh["amount"]] == OPEN_ROW["dollars"]]
    if len(br1_hits) != 2:
        sys.exit("the entry BR1 holds %d lines of the open row, not 2" % len(br1_hits))

    res = {}
    for basis in ("every line", "the rule", "the rule, open row out"):
        res[basis] = {}
        for c in FIVE + [JPM]:
            mine = [r for r in rows if r[ix["company"]] == c and r[ix["date"]] >= "2025-01-01"]
            if basis == "the rule, open row out":
                mine = [r for r in mine if r is not open_line]
            net = collections.defaultdict(int)
            for r in mine:
                net[r[ix["member_key"]]] += cents(r[ix["dollars"]])
            left = sorted(m for m, v in net.items() if v <= 0) if basis != "every line" else []
            kept = [r for r in mine if r[ix["member_key"]] not in set(left)]
            res[basis][c] = {"lines": kept, "left": left, "net": dict(net)}
    return hdr, ix, rows, recipe, (npub, nwent, ncame), open_line, br1_hits, bh, res, MO


def summarise(ix, lines, MO):
    by = {m: {"cents": 0, "lines": 0, "gifts": 0, "givers": set(), "committees": set()} for m in MO}
    for r in lines:
        m = r[ix["date"]][:7]
        if m not in by:
            sys.exit("a line dated %s falls outside %s to %s" % (r[ix["date"]], FIRST, LAST))
        by[m]["cents"] += cents(r[ix["dollars"]])
        by[m]["lines"] += 1
        by[m]["committees"].add(r[ix["committee_id"]])
        if r[ix["gift"]] == "1":
            by[m]["gifts"] += 1
            by[m]["givers"].add(r[ix["giver_id"]])
    return by


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(HERE)))
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args()
    hdr, ix, rows, recipe, (npub, nwent, ncame), open_line, br1_hits, bh, res, MO = count(a.repo)
    CL = "the corrected lines (sha256 %s; made as record/lines_recipe.tsv gives)" % recipe[-1][2]
    br1_sha = hashlib.sha256(open(os.path.join(a.repo, BR1_REL), "rb").read()).hexdigest()
    rec = os.path.join(a.out, "record")
    os.makedirs(rec, exist_ok=True)
    files = {}

    def put(name, header, body):
        p = os.path.join(rec, name)
        if os.path.exists(p):
            sys.exit("refused: %s exists" % p)
        for row in body:
            for cell in row:
                s = str(cell)
                if s == "" or "\t" in s or "\n" in s:
                    sys.exit("an empty cell or a tab in %s: %r" % (name, row))
        files[p] = "\t".join(header) + "\n" + "".join("\t".join(str(c) for c in row) + "\n" for row in body)

    put("lines_recipe.tsv", ["step", "file", "sha256", "rows", "what", "read_from"],
        [list(r) + ["the repository's file named in column file" if r[0] != "result" else "build/count.py, from the three steps above"] for r in recipe])
    put("open_row.tsv", ["where"] + hdr[:6] + ["giver", "recipient", "transaction", "read_from"],
        [["the corrected lines"] + [open_line[ix[h]] for h in hdr[:6]] + [open_line[ix["giver"]], open_line[ix["recipient"]], open_line[ix["transaction"]],
          CL + ", the one line of company anthropic, member_key bluntrochester, date 2026-09-20, dollars 7000.00, giver MARKOV, TODOR"]] +
        [["the entry BR1, " + r[bh["form_type"]], "anthropic", "employees", "bluntrochester", r[bh["date"]], r[bh["amount"]] if r[bh["form_type"]] != "SB28A" else "-" + r[bh["amount"]], "0" if r[bh["form_type"]] == "SB28A" else "1",
          r[bh["last_name_as_filed"]] + ", " + r[bh["first_name_as_filed"]], r[bh["memo_or_purpose"]], r[bh["transaction_id"]],
          BR1_REL + " (sha256 " + br1_sha + "), line_number_in_the_filing " + r[bh["line_number_in_the_filing"]]] for r in br1_hits])
    left_rows = []
    for c in FIVE:
        for m in res["the rule"][c]["left"]:
            left_rows.append([c, m, money(res["the rule"][c]["net"][m]), sum(1 for r in rows if r[ix["company"]] == c and r[ix["member_key"]] == m and r[ix["date"]] >= "2025-01-01"),
                              CL + ", the lines of this company and member dated 2025-01-01 or later, summed"])
    if not left_rows:
        left_rows.append(["none", "none", "0.00", 0, "no member is left out"])
    put("left_out.tsv", ["company", "member_key", "net_dollars", "lines", "read_from"], left_rows)

    mrows, trows, erows, cells = [], [], [], []
    for basis, tag in (("the rule, open row out", "drawn"), ("the rule", "rule"), ("every line", "every_line")):
        per = {c: summarise(ix, res[basis][c]["lines"], MO) for c in FIVE}
        groups = [(c, SHOWN[c], [c]) for c in FIVE] + [("the_four_together", "the four together", FOUR)]
        for key, shown, members in groups:
            tot = y25 = y26 = 0
            lines = gifts = 0
            givers_all, gifts_list = set(), []
            for c in members:
                for r in res[basis][c]["lines"]:
                    d = cents(r[ix["dollars"]])
                    tot += d
                    if r[ix["date"]] >= "2026-01-01":
                        y26 += d
                    else:
                        y25 += d
                    lines += 1
                    if r[ix["gift"]] == "1":
                        gifts += 1
                        givers_all.add((c, r[ix["giver_id"]]))
                        gifts_list.append(d)
            for m in MO:
                cc = sum(per[c][m]["cents"] for c in members)
                ln = sum(per[c][m]["lines"] for c in members)
                gv = len(set().union(*[{(c, g) for g in per[c][m]["givers"]} for c in members]))
                cm = len(set().union(*[{(c, g) for g in per[c][m]["committees"]} for c in members]))
                row = [tag, key, m, money(cc), ln, gv, cm, "%s, the lines of %s dated in %s, on the basis %s, summed" % (CL, " and ".join(members), m, basis)]
                if tag == "every_line":
                    erows.append(["month"] + row[1:4] + [row[7]])
                else:
                    mrows.append(row)
            mem_kept = sum(1 for c in members for mm, v in res[basis][c]["net"].items() if mm not in set(res[basis][c]["left"]))
            row = [tag, key, money(tot), money(y25), money(y26), "%.1f" % (100.0 * y26 / tot), lines, len(givers_all),
                   money(int(statistics.median(gifts_list))) if gifts_list else "0.00", mem_kept,
                   "%s, the lines of %s dated 2025-01-01 or later, on the basis %s, summed" % (CL, " and ".join(members), basis)]
            if tag == "every_line":
                erows.append(["total", key, "all", row[2], row[10]])
            else:
                trows.append(row)
    put("months.tsv", ["basis", "employer", "month", "net_dollars", "lines", "givers", "recipient_committees", "read_from"], mrows)
    put("totals.tsv", ["basis", "employer", "net_dollars", "dated_2025", "dated_2026", "share_dated_2026_pct",
                       "lines", "givers", "median_gift", "members", "read_from"], trows)
    put("every_line_count.tsv", ["kind", "employer", "month", "net_dollars_every_line_no_member_left_out", "read_from"], erows)
    newest = max(r[ix["date"]] for r in res["the rule, open row out"]["anthropic"]["lines"])
    TD = {(r[0], r[1]): r for r in trows}
    MD = {(r[0], r[1], r[2]): r for r in mrows}
    def half_up(c, unit):  # cents to a whole number of units, half up
        return (c + unit // 2) // unit
    def cc(x):
        return int(x.replace(".", "").replace("-", "")) * (-1 if x.startswith("-") else 1)
    tot_a, tot_4 = cc(TD[("drawn", "anthropic")][2]), cc(TD[("drawn", "the_four_together")][2])
    y25, y26 = cc(TD[("drawn", "anthropic")][3]), cc(TD[("drawn", "anthropic")][4])
    def mil(c):
        v = half_up(c, 10000000)
        return "%d.%d" % (v // 10, v % 10)
    src = CL + ", basis drawn (the rule, open row out)"
    cells += [["total_anthropic_millions", mil(tot_a), "Anthropic's net dollars in millions, to one decimal, half up", "record/totals.tsv, basis drawn, employer anthropic; " + src],
              ["total_four_millions", mil(tot_4), "the four together's net dollars in millions, to one decimal, half up", "record/totals.tsv, basis drawn, employer the_four_together; " + src],
              ["share_2026_anthropic", str((y26 * 200 + tot_a) // (2 * tot_a)), "Anthropic's share of net dollars dated 2026, whole percent, half up", "record/totals.tsv, basis drawn, employer anthropic; " + src],
              ["year_2025_millions", mil(y25), "Anthropic's net dollars dated 2025, in millions", "record/totals.tsv, basis drawn, employer anthropic, column dated_2025; " + src],
              ["year_2026_millions", mil(y26), "Anthropic's net dollars dated 2026, in millions", "record/totals.tsv, basis drawn, employer anthropic, column dated_2026; " + src],
              ["total_anthropic_exact", "{:,}".format(tot_a // 100) + ".%02d" % (tot_a % 100), "Anthropic's net dollars, to the cent", "record/totals.tsv, basis drawn, employer anthropic; " + src]]
    allnet = collections.defaultdict(lambda: collections.defaultdict(int))
    for r in rows:
        if r[ix["date"]] >= "2025-01-01":
            allnet[r[ix["company"]]][r[ix["member_key"]]] += cents(r[ix["dollars"]])
    emp = []
    for c in sorted(allnet):
        v = sum(x for x in allnet[c].values() if x > 0)
        emp.append([c, money(v), sum(1 for x in allnet[c].values() if x <= 0), CL + ", the lines of %s dated 2025-01-01 or later, on the basis the rule, members summed" % c])
    put("employers_on_the_rule.tsv", ["employer", "net_dollars", "members_left_out", "read_from"], emp)
    jn = sum(v for v in res["the rule"][JPM]["net"].values() if v > 0)
    an = cc(TD[("rule", "amazon")][2])
    jfrom = CL + ", the lines of %s dated 2025-01-01 or later, on the basis the rule, members summed" % JPM
    cells += [["jpmorgan_chase_rule_total", "{:,}".format(jn // 100) + ".%02d" % (jn % 100), "JPMorgan Chase's net dollars on the rule", jfrom],
              ["jpmorgan_chase_left_out", str(len(res["the rule"][JPM]["left"])), "JPMorgan Chase's members left out by the rule", jfrom],
              ["amazon_rule_total", "{:,}".format(an // 100) + ".%02d" % (an % 100), "Amazon's net dollars on the rule", "record/totals.tsv, basis rule, employer amazon; " + CL],
              ["employers_in_the_table", str(len(emp)), "employers of the corrected lines", "record/employers_on_the_rule.tsv, rows"],
              ["amazon_above_jpmorgan_chase", "{:,}".format((an - jn) // 100) + ".%02d" % ((an - jn) % 100), "Amazon's net dollars less JPMorgan Chase's, on the rule", "amazon_rule_total and jpmorgan_chase_rule_total of this table"]]
    # a giver is a name key (column giver_id) under one employer, on gift lines: the four together add the four employers' givers
    nm = {c: {r[ix["giver_id"]] for r in res["the rule"][c]["lines"] if r[ix["gift"]] == "1"} for c in FOUR}
    under = collections.Counter(g for c in FOUR for g in nm[c])
    gfrom = CL + ", the gift lines of %s dated 2025-01-01 or later, on the basis the rule, column giver_id"
    cells += [["givers_four_together", "{:,}".format(sum(len(nm[c]) for c in FOUR)), "givers of the four together: each employer's names on gift lines, the four counts added (record/totals.tsv, basis rule, employer the_four_together, column givers)", gfrom % "google, microsoft, goldman_sachs and amazon, each employer's names counted, the four counts added"],
              ["givers_four_names_in_all", "{:,}".format(len(under)), "names on gift lines of the four, each name once whatever its employer", gfrom % "google, microsoft, goldman_sachs and amazon, the names of the four in one set"],
              ["givers_four_names_under_two", str(sum(1 for v in under.values() if v == 2)), "names that stand under two of the four employers and count under each", gfrom % "google, microsoft, goldman_sachs and amazon, names found under exactly two of them"],
              ["givers_four_names_under_three_or_more", str(sum(1 for v in under.values() if v >= 3)), "names that stand under three or four of the four employers", gfrom % "google, microsoft, goldman_sachs and amazon, names found under three or four of them"]]
    for m in ("2026-09", "2026-10", "2026-11"):
        cells.append(["committees_anthropic_" + m.replace("-", "_"), str(MD[("rule", "anthropic", m)][6]), "recipient committees with an Anthropic line in %s (basis rule)" % m, "record/months.tsv, basis rule, employer anthropic, month %s, column recipient_committees" % m])
        cells.append(["committees_anthropic_drawn_" + m.replace("-", "_"), str(MD[("drawn", "anthropic", m)][6]), "the same with the open row out (basis drawn)", "record/months.tsv, basis drawn, employer anthropic, month %s, column recipient_committees" % m])
    for m in MO:
        c = cc(MD[("drawn", "anthropic", m)][3])
        cells.append(["anthropic_whole_" + m.replace("-", "_"), "{:,}".format(half_up(c, 100)), "Anthropic's net dollars of %s, rounded to the dollar, half up" % m, "record/months.tsv, basis drawn, employer anthropic, month %s; %s" % (m, src)])
    mh, mb, msha = read_lines(os.path.join(a.repo, MAIN_REL))
    mi = {n: i for i, n in enumerate(mh.split("\t"))}
    mnet = collections.defaultdict(int)
    m25 = m26 = 0
    for l in mb:
        c_ = l.split("\t")
        mnet[c_[mi["member_key"]]] += cents(c_[mi["usd"]])
        if c_[mi["date"]] >= "2025-01-01":
            m25 += cents(c_[mi["usd"]])
        if c_[mi["date"]] >= "2026-01-01":
            m26 += cents(c_[mi["usd"]])
    mfrom = "%s (sha256 %s), column usd summed over every row" % (MAIN_REL, msha)
    cells += [["main_total_exact", "{:,}".format(sum(mnet.values()) // 100) + ".%02d" % (sum(mnet.values()) % 100), "the study's main count for Anthropic, every year, to the cent", mfrom],
              ["main_members", str(sum(1 for v in mnet.values() if v > 0)), "members with a net above zero on the main count, every year", mfrom + ", by column member_key"],
              ["main_since_2025", "{:,}".format(m25 // 100) + ".%02d" % (m25 % 100), "the main count for Anthropic, rows dated 2025-01-01 or later", "%s (sha256 %s), column usd summed over rows dated 2025-01-01 or later" % (MAIN_REL, msha)],
              ["main_share_2026_pct", "%.1f" % (100.0 * m26 / m25), "the main count's share of the dollars dated 2025 or later that is dated 2026", "%s (sha256 %s), column usd, rows dated 2026 over rows dated 2025-01-01 or later" % (MAIN_REL, msha)]]
    cells += [["corrected_rows", len(rows), "rows of the corrected lines", "record/lines_recipe.tsv, step result"],
              ["published_rows", npub, "rows of part-01.tsv to part-04.tsv", "record/lines_recipe.tsv, steps input"],
              ["went_rows", nwent, "rows taken out", "record/lines_recipe.tsv, step taken out"],
              ["came_rows", ncame, "rows put in", "record/lines_recipe.tsv, step put in"],
              ["newest_anthropic_date", newest, "the newest date of a counted Anthropic line", src + ", employer anthropic, column date, largest"],
              ["newest_day", str(int(newest[8:])), "the day of the month of newest_anthropic_date", "newest_anthropic_date of this table"]]
    put("cells.tsv", ["id", "value", "what", "read_from"], cells)
    for p, text in files.items():
        with open(p, "x", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("count: corrected lines %d (published %d, taken out %d, put in %d); wrote %d files into record/" % (len(rows), npub, nwent, ncame, len(files)))


if __name__ == "__main__":
    main()
