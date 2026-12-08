#!/usr/bin/env python3
"""The figure's check, by a second route: reads the seat table in record/ directly (not record.tsv), recomputes every drawn
number in integer cents, and compares with elements.tsv (what was drawn) and render_log.tsv (tile fill, order, bar pixel
lengths). Then the committee's recount against summary.tsv and the all-committees row, the required and forbidden
wordings (in the figure and in claims.tsv), straight quotation marks, and planted faults, each of which must be rejected
for its own reason (a plant whose run stops with an error is counted as not rejected). Read only; writes nothing.
It does not look at the picture's pixels: it compares the tables with what the draw calls logged.
Usage: python3 -I -B build/check.py [--dir DIR]   (DIR holds elements.tsv and render_log.tsv; default: this folder)
       python3 -I -B build/check.py --list-plants   (prints the planted faults, one per line, and runs nothing)
Exit 0 only on PASS."""
import copy, csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # this folder
OWN = ROOT / "record"
_ARGS = [a for a in sys.argv[1:] if a not in ('--list-plants',)]   # every option must be one this script takes, each followed by its value
if len(_ARGS) % 2 or any(a not in ('--dir',) for a in _ARGS[::2]):
    sys.exit('unknown or incomplete option in: ' + ' '.join(sys.argv[1:]) + ' (this script takes --dir DIR, or --list-plants)')
DIR = Path(sys.argv[sys.argv.index("--dir") + 1]) if "--dir" in sys.argv else ROOT
LIST = "--list-plants" in sys.argv


def rows(p):
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def cents(s):
    a, _, b = s.partition(".")
    return int(a) * 100 + int((b + "00")[:2])


def dollars_label(c):          # half-up to the dollar, from cents
    return "${:,}".format((c + 50) // 100)


def pct1(n, m):                 # half-up to 0.1, integers only
    q = (n * 1000 * 2 + m) // (2 * m)
    return f"{q // 10}.{q % 10}"


def state():
    return dict(table=rows(OWN / "ZS00_house-china-select.tsv"), summary=[r for r in rows(OWN / "summary.tsv") if r["code"] == "ZS00"][0],
                allc=[r for r in rows(OWN / "gifts_by_committee.tsv") if r["code"] == "ZS00"][0],
                pts=[r for r in rows(OWN / "points_vs_chamber.tsv") if r["code"] == "ZS00"][0],
                chambers=[r for r in rows(OWN / "chambers.tsv")],
                el={r["element_id"]: r for r in rows(DIR / "elements.tsv")},
                rl={r["element_id"]: r for r in rows(DIR / "render_log.tsv")},
                texts={p.name: p.read_text(encoding="utf-8") for p in [ROOT / "claims.tsv"]})


def run(S, out):
    fails = []
    def cmp(what, drawn, want, tag):
        ok = drawn == want
        out.append(f"{'OK  ' if ok else 'DIFF'} {what}: drawn {drawn!r}, table {want!r}")
        if not ok:
            fails.append(tag)
    t, el, rl = S["table"], S["el"], S["rl"]
    counted = [r for r in t if r["in_the_count"] == "yes"]
    # tiles: order, name, party-state, title, amount, fill, bar
    tiles = [k[:-5] for k in el if re.match(r"M\d\d\.tile$", k)]
    cmp("tile count", len(tiles), len(t), "tile count")
    order = sorted(tiles, key=lambda m: (int(rl[m + ".tile"]["y"]), int(rl[m + ".tile"]["x"])))
    big = max(cents(r["gifts_from_anthropic_employees_usd"]) for r in counted)
    for i, r in enumerate(t):
        m = order[i] if i < len(order) else None
        if m is None:
            fails.append("tile missing"); continue
        c = cents(r["gifts_from_anthropic_employees_usd"])
        cmp(f"seat {i + 1} name (reading order)", el[m + ".name"]["text"], r["name_as_the_page_prints_it"], "name/order")
        cmp(f"seat {i + 1} seat and party-state", el[m + ".top"]["text"], f"{r['seat_on_the_page']} · {r['party']}-{r['state']}", "party/state")
        cmp(f"seat {i + 1} title", el.get(m + ".title_src", {}).get("text", ""), r["title_as_printed"], "title")
        cmp(f"seat {i + 1} amount", el[m + ".amount"]["text"], dollars_label(c), "amount")
        cmp(f"seat {i + 1} fill", rl[m + ".tile"]["text"], "filled" if c > 0 else "dashed", "fill")
        bar_px = float(rl[m + ".bar"]["extra"].split("=")[1])
        track = float(rl["scale"]["x"])
        want = c / big * track
        okb = abs(bar_px - want) <= 0.01
        out.append(f"{'OK  ' if okb else 'DIFF'} seat {i + 1} bar: {bar_px:.2f} px, from table {want:.2f} px")
        if not okb:
            fails.append("bar")
        side_ok = (i < sum(1 for x in t if x["side"] == "majority")) == (r["side"] == "majority")
        if not side_ok:
            fails.append("side order")
    # committee numbers
    g = [r for r in counted if cents(r["gifts_from_anthropic_employees_usd"]) > 0]
    tot = sum(cents(r["gifts_from_anthropic_employees_usd"]) for r in counted)
    house = [r for r in S["chambers"] if r["chamber"] == "House"][0]
    hn, hm = int(house["with_any_gift"]), int(house["members"])
    cmp("headline", el["H.headline"]["text"], f"{len(g)} of the {len(counted)} members of the House China select committee received gifts from Anthropic's employees", "headline")
    cmp("strip N of M", el["F.s1_num"]["text"], f"{len(g)} of {len(counted)}", "strip count")
    cmp("strip share", el["F.s1_cap"]["text"], f"members of the committee have a gift ({pct1(len(g), len(counted))}%)", "strip share")
    cmp("strip House line", el["F.s2_num"]["text"], f"{hn} of {hm}", "House line")
    exp10 = (len(counted) * hn * 10 * 2 + hm) // (2 * hm)
    cmp("strip House caption", el["F.s2_cap"]["text"], f"House members have a gift ({pct1(hn, hm)}%): the House's line. At that share, {exp10 // 10}.{exp10 % 10} of the {len(counted)} would have one.", "House caption")
    cmp("strip together", el["F.s3_num"]["text"], dollars_label(tot), "together")
    for p, word, eid in (("D", "Democrats", "F.s4_d"), ("R", "Republicans", "F.s4_r")):
        s = [r for r in counted if r["party"] == p]
        sg = [r for r in s if cents(r["gifts_from_anthropic_employees_usd"]) > 0]
        cmp(f"party line {p}", el[eid]["text"], f"{word}: {len(sg)} of {len(s)}, {dollars_label(sum(cents(r['gifts_from_anthropic_employees_usd']) for r in s))}", "party")
    for side, eid in (("majority", "F.side_maj"), ("minority", "F.side_min")):
        s = [r for r in t if r["side"] == side]
        cmp(f"side label {side}", el[eid]["text"], f"{side.upper()} · {len(s)} {s[0]['party_as_printed'].upper()}S", "side label")
    late = sum(cents(r["of_it_dated_2025_or_later_usd"]) for r in counted)
    cmp("share dated 2025 or later (foot)", re.search(r"\(([\d.]+)% of these dollars", el["F.what"]["text"]).group(1), pct1(late, tot), "late share")
    # the summary row and the all-committees row of the input tables, against this recount
    sm, ac, pt = S["summary"], S["allc"], S["pts"]
    out.append("-- recount against summary.tsv and the all-committees row --")
    cmp("summary members_counted", sm["members_counted"], str(len(counted)), "summary")
    cmp("summary with_a_gift", sm["with_a_gift"], str(len(g)), "summary")
    cmp("summary with_10000_or_more", sm["with_10000_or_more"], str(sum(1 for r in counted if cents(r["gifts_from_anthropic_employees_usd"]) >= 1000000)), "summary")
    cmp("summary dollars (cents)", cents(sm["dollars"]), tot, "summary")
    cmp("summary pct_with_a_gift", sm["pct_with_a_gift"], pct1(len(g), len(counted)), "summary")
    cmp("summary chamber_line", sm["chamber_line"], f"{hn} of {hm}", "summary")
    cmp("summary by party", sm["by_party_with_a_gift_of_members_and_dollars"],
        "; ".join(f"{p}: {sum(1 for r in counted if r['party'] == p and cents(r['gifts_from_anthropic_employees_usd']) > 0)} of {sum(1 for r in counted if r['party'] == p)}, ${sum(cents(r['gifts_from_anthropic_employees_usd']) for r in counted if r['party'] == p) / 100:,.2f}" for p in ("D", "R")), "summary")
    cmp("summary largest_member", sm["largest_member"], max(counted, key=lambda r: cents(r["gifts_from_anthropic_employees_usd"]))["name_as_the_page_prints_it"], "summary")
    cmp("all-committees members_counted", ac["members_counted"], str(len(counted)), "all-committees")
    cmp("all-committees with_any_gift", ac["with_any_gift"], str(len(g)), "all-committees")
    cmp("all-committees dollars (cents)", cents(ac["dollars"]), tot, "all-committees")
    cmp("all-committees points", pt["points_vs_chamber_exact_then_rounded"], f"{((len(g) * hm - hn * len(counted)) * 1000 * 2 + len(counted) * hm) // (2 * len(counted) * hm) / 10:.1f}", "all-committees")
    # wordings
    out.append("-- wordings --")
    req = {"FOOT.1": "A record of gifts shows who received them, not why.", "FOOT.2": "A roster shows who sits on a committee."}
    for k, v in req.items():
        cmp(f"required foot line {k}", el.get(k, {}).get("text"), v, "required line")
    if "Dec. 7, 2026" not in el.get("FOOT.3", {}).get("text", ""):
        fails.append("roster date"); out.append("DIFF roster date missing from the foot")
    src = el.get("F.source", {}).get("text", "")
    if not (src.startswith("Counted by script from the filings and the chambers' committee pages.") and src.endswith("Built Dec. 8, 2026.")) or re.search(r"\bcheck|\bverif|\baudit", src, re.I):
        fails.append("source line"); out.append("DIFF source line")
    alltext = [e["text"] for e in el.values()] + list(S["texts"].values())
    for s in alltext:
        if re.search(r"\bfrom Anthropic\b(?!'s employees)", s) or re.search(r"Anthropic gave|\bbought\b|to the committee", s):
            fails.append("forbidden wording"); out.append(f"DIFF forbidden wording in: {s[:90]!r}")
        if re.search("[‘’“”]", s):
            fails.append("curly quote"); out.append(f"DIFF curly quotation mark in: {s[:60]!r}")
        if S["summary"]["chance_of_this_many_or_more_in_a_random_draw_of_the_chamber"] in re.findall(r"\d\.\d+", s):
            fails.append("chance column"); out.append("DIFF the chance column is printed")
    for k in el:
        if k.startswith("M") and el[k]["kind"] == "amount" and not el[k]["text"].startswith("$"):
            fails.append("amount format")
    out.append(f"-- elements drawn: {len(el)}; render rows: {len(rl)}")
    return fails


def main():
    out = []
    S = state()
    plants = []
    def plant(why, expect, f):
        s = copy.deepcopy(S); f(s); plants.append((why, expect, s))
    def tab(s, name, col, val):
        [r for r in s["table"] if r["name_as_the_page_prints_it"] == name][0][col] = val
    def elx(s, eid, val):
        s["el"][eid]["text"] = val
    plant("one member's figure changed in the seat table (Moran 60500 -> 60600)", "summary", lambda s: tab(s, "Nathaniel Moran", "gifts_from_anthropic_employees_usd", "60600.00"))
    plant("a $0 member given a gift in the table (Andy Barr 0 -> 250)", "fill", lambda s: tab(s, "Andy Barr", "gifts_from_anthropic_employees_usd", "250.00"))
    plant("a drawn amount changed ($39,287 -> $39,278)", "amount", lambda s: elx(s, [k for k, v in s["el"].items() if v["text"] == "$39,287"][0], "$39,278"))
    plant("headline count 13 -> 14", "headline", lambda s: elx(s, "H.headline", s["el"]["H.headline"]["text"].replace("13 of", "14 of")))
    plant("tile fill flipped for a $0 member", "fill", lambda s: s["rl"][[k[:-5] for k in s["el"] if s["el"][k]["text"] == "Andy Barr"][0] + ".tile"].update(text="filled"))
    plant("two tiles swapped in order", "name/order", lambda s: (lambda a, b: (s["rl"][a].update(x=s["rl"][b]["x"]), s["rl"][b].update(x=a and S["rl"][a]["x"])))("M03.tile", "M04.tile"))
    plant("forbidden wording 'from Anthropic' without employees", "forbidden wording", lambda s: elx(s, "F.s3_cap", "its 24 members together received from Anthropic"))
    plant("'to the committee' in a drawn string", "forbidden wording", lambda s: elx(s, "F.s3_cap", "gifts to the committee"))
    plant("House line changed 149 -> 150", "House line", lambda s: elx(s, "F.s2_num", "150 of 431"))
    plant("bar length altered by 5 px", "bar", lambda s: s["rl"]["M12.bar"].update(extra="len_px=475.00"))
    plant("required foot line missing", "required line", lambda s: s["el"].pop("FOOT.2"))
    plant("curly apostrophe in a drawn string", "curly quote", lambda s: elx(s, "F.leg_gift", "has a gift from Anthropic’s employees"))
    plant("'to the committee' in a sentence of claims.tsv", "forbidden wording", lambda s: s["texts"].update({"claims.tsv": s["texts"]["claims.tsv"] + "\nGifts to the committee.\n"}))
    plant("the chance column printed", "chance column", lambda s: elx(s, "F.what", s["el"]["F.what"]["text"] + " Chance 0.034."))
    plant("party line changed (7 of 11 -> 8 of 11)", "party", lambda s: elx(s, "F.s4_d", s["el"]["F.s4_d"]["text"].replace("7 of 11", "8 of 11")))
    plant("summary.tsv dollars altered", "summary", lambda s: s["summary"].update(dollars="329957.93"))
    plant("source line claims a check", "source line", lambda s: elx(s, "F.source", s["el"]["F.source"]["text"].replace("Counted by script", "Counted and checked by script")))
    plant("title dropped from the chairman's tile", "title", lambda s: s["el"].pop("M01.title_src"))
    if LIST:
        for why, expect, s in plants:
            print(why)
        return 0
    fails = run(S, out)
    print("\n".join(out))
    print(f"REAL RUN: {len(out)} lines; failures {len(fails)}")
    rej = 0
    for why, expect, s in plants:
        try:
            f = run(s, [])
        except Exception as ex:          # a plant that stops the check with an error is not a fault caught
            print(f"plant: {why}: CRASHED ({type(ex).__name__}), not counted as rejected")
            continue
        hit = expect in f
        rej += hit
        print(f"plant: {why}: {'REJECTED for its own reason' if hit else 'NOT REJECTED for its own reason'} ({expect}; failures {f[:4]})")
    ok = not fails and rej == len(plants)
    print(f"{'PASS' if ok else 'FAIL'}: real-run failures {len(fails)}; plants rejected {rej} of {len(plants)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
