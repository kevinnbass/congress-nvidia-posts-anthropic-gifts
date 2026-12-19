#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the two specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv and record/sound_reading_of_record_3_lh7.tsv (held unchanged from the entry LH7),
       record/senate_vote_119_2_00011.xml (the Senate's roll call 11 of Jan. 15, 2026, whole),
       record/banking_membership.html (the Banking Committee's roster), record/sac_members.html and
       record/sac_cjs_subcommittee.html (the Appropriations Committee's own pages of its members and of its Commerce,
       Justice, Science subcommittee), the held texts of the laws, budgets, report and print, record/fy26_cjs_jes_bis_lines.tsv,
       the two release pages, record/lake_senate_rollcalls_20260112_15.tsv (a lead), record/crops.tsv, build/spec.json and
       build/quotes_spec.tsv.
Writes record/turns.tsv, record/roll_24.tsv, quotes.tsv, record.tsv, elements.tsv, claims.tsv.
Every number is read here from a held file by its sentence or counted from a held page; nothing is typed.
"""
import csv, hashlib, html as H, json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
SOUND = "record/sound_reading_of_record_3_lh7.tsv"
VOTE = "record/senate_vote_119_2_00011.xml"
ROSTER, SAC, SUB = "record/banking_membership.html", "record/sac_members.html", "record/sac_cjs_subcommittee.html"
LAKE = "record/lake_senate_rollcalls_20260112_15.tsv"
JES = "record/fy26_cjs_jes_bis_lines.tsv"
STATES = {"Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
          "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY",
          "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO",
          "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
          "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI",
          "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
          "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY"}
B26, B27, LAW = "BUDGET-2026-APP-2-6.txt", "BUDGET-2027-APP-2-6.txt", "PLAW-119publ74.txt"
SR, C27, REL27, REL82 = "fy26_cjs_senate_report_p1_p14.txt", "cjsfy2027_p1_p4_p5.txt", "sac_five_fy27_bills.html", "sac_82_15_release.html"
PARA = r"For necessary expenses for export administration and national security activities of the Department of Commerce, [^$]*?\$13,500 [^$]*?"
# key, file, the sentence as the file prints it (white space aside), and where its numbers stand
PASSAGES = [
    ("B26.year", B26, r"Identification code 013–0300–0–1–999 (?P<b26y1>2024) actual (?P<b26y2>2025) est\. (?P<b26y3>2026) est\."),
    ("B26.amount", B26, PARA + r"otherwise established by law, \$(?P<b26>303,000,000), of which \$(?P<b26n>122,000,000) shall remain available until expended"),
    ("B27.year", B27, r"Identification code 013–0300–0–1–999 (?P<b27y1>2025) actual (?P<b27y2>2026) est\. (?P<b27y3>2027) est\."),
    ("B27.amount", B27, PARA + r"otherwise established by law, \$(?P<b27>450,000,000), of which \$(?P<b27n>180,000,000) shall remain available until expended"),
    ("L.title", LAW, r"Public Law (?P<lno>119–74) 119th Congress An Act Making consolidated appropriations for the fiscal year ending September 30, (?P<lfy>2026), and for other purposes\."),
    ("L.hr", LAW, r"Jan\. (?P<lhday>23), (?P<lhyear>2026) \[H\.R\. (?P<lhr>6938)\]"),
    ("L.date", LAW, r"PUBLIC LAW 119–74—JAN\. (?P<lday>23), (?P<lyear>2026)"),
    ("L.short", LAW, r"This Act may be cited as the ‘‘Commerce, Justice, Science; Energy and Water Development; and Interior and Environment Appropriations Act, 2026’’\."),
    ("L.heading", LAW, r"BUREAU OF INDUSTRY AND SECURITY OPERATIONS AND ADMINISTRATION For necessary expenses"),
    ("L.history", LAW, r"LEGISLATIVE HISTORY—H\.R\. (?P<lhh>6938): CONGRESSIONAL RECORD, Vol\. (?P<lcr>172) \((?P<lcry>2026)\): Jan\. (?P<lhouse>8), considered and passed House\. Jan\. (?P<ls1>13)–(?P<ls2>15), considered and passed Senate\."),
    ("L.amount", LAW, PARA + r"otherwise established by law, \$(?P<l>235,000,000), of which \$(?P<ln>94,000,000) shall remain available until expended"),
    ("SR.no", SR, r"(?P<srno>119–44) DEPARTMENTS OF COMMERCE AND JUSTICE, SCIENCE, AND RELATED AGENCIES APPROPRIATIONS BILL, (?P<srfy>2026) JULY (?P<srday>17), (?P<sryear>2025)\.—Ordered to be printed"),
    ("SR.table", SR, r"BUREAU OF INDUSTRY AND SECURITY OPERATIONS AND ADMINISTRATION Appropriations, (?P<srt1y>2025) \.+ \$(?P<srt1>191,000,000) Committee recommendation \.+ (?P<srt2>211,000,000)"),
    ("SR.amount", SR, r"The Committee’s recommendation provides \$(?P<sr>211,000,000) for the Bureau of Industry and Security \[BIS\]\. The recommendation is \$(?P<sr20>20,000,000) above the fiscal year (?P<sr25>2025) enacted level\."),
    ("JES.head", JES, r"COMMERCE , JUSTICE , SCIENCE , ANO RELATED AGENCIES APPROPRIATIONS ACT , (?P<jfy>2026) \(Amounts in thousands\) FY (?P<jy1>2025) FY (?P<jy2>2026) Final Bill Final Bill Enacted Request Final Bill vs Enacted vs Request"),
    ("JES.total", JES, r"Total , Bureau of Industry and Security \.+ (?P<j25>\d+ , \d+) (?P<jreq>\d+ , \d+) (?P<jfin>\d+ , \d+) (?P<jd1>\+\d+ , \d+) (?P<jd2>-\d+ , \d+)"),
    ("C27.notice", C27, r"\[COMMITTEE PRINT\] NOTICE: This bill is a draft for use of the Committee and its Staff only, in preparation for markup\."),
    ("C27.title", C27, r"Making appropriations for the Departments of Commerce and Justice, Science, and Related Agencies for the fiscal year ending September (?P<c27fy>30, 2027), and for other purposes\."),
    ("C27.date", C27, r"November (?P<c27day>12), (?P<c27year>2026) \(1:47 p\.m\.\)"),
    ("C27.amount", C27, r"BUREAU OF INDUSTRY AND SECURITY \d+ OPERATIONS AND ADMINISTRATION \d+ For necessary expenses for export administration and(?:(?!For necessary expenses).)*?established by law, \$(?P<c27>414,189,000), of"),
    ("REL27", REL27, r"November (?P<r27day>12), (?P<r27year>2026) Senate Appropriations Committee Releases Five FY 2027 Funding Bills Committee Posts Text of Commerce, Justice, and Science; Energy and Water; Homeland; Interior; and Legislative Branch Bills"),
    ("REL82", REL82, r"Today, the Senate, in a (?P<r82y>82)-(?P<r82n>15) vote, passed three bicameral, bipartisan fiscal year appropriations bills: the Commerce, Justice, Science, and Related Agencies; Energy and Water Development; and Interior, Environment, and Related Agencies bills\."),
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def write(path, cols, rows):
    out = ["\t".join(cols)]
    for r in rows:
        vals = [str(r.get(c, "")) if isinstance(r, dict) else str(r[i]) for i, c in enumerate(cols)]
        assert all("\t" not in v and "\n" not in v for v in vals), vals
        out.append("\t".join(vals))
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")


def committee_turns():
    lines = [r for r in csv.reader((REC / "committee_captions_lines.tsv").open(encoding="utf-8"), delimiter="\t") if len(r) >= 3]
    turns = []
    for t, seg, text in lines:
        m = LABEL.match(text.strip())
        if m:
            raw = m.group(1).strip()
            turns.append({"start": t[:8], "end": t[:8], "label": raw, "speaker": FIX.get(raw, raw), "parts": [m.group(2).strip()]})
        elif turns:
            turns[-1]["parts"].append(text.strip()); turns[-1]["end"] = t[:8]
    return lines, [dict(t, turn=i, text=" ".join(x for x in t["parts"] if x)) for i, t in enumerate(turns, 1)]


def html_lines(name):
    """The text of a held web page, one line a text node, scripts and styles left out."""
    t = (HERE / name).read_text(encoding="utf-8")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return [" ".join(H.unescape(x).replace("\xad", "").split()) for x in re.split(r"<[^>]+>", t) if H.unescape(x).strip()]


def pages_of(name, letters=False):
    """The held text as pages, each flattened (white space to one space; curly apostrophes made straight unless letters is
    true: then every mark stays as the file prints it, for the sentences record.tsv copies letter for letter)."""
    st = (lambda s: s) if letters else (lambda s: s.replace("’", "'"))
    if name.endswith(".html"):
        return [st(" ".join(" ".join(html_lines("record/" + name)).split()))]
    if name.endswith(".tsv"):
        return [" ".join(" ".join(r["text"] for r in tsv(HERE / name)).split())]
    raw = (REC / name).read_text(encoding="utf-8")
    return [st(" ".join(p.split())) for p in raw.split("\f")]


def passages():
    """Each passage found in its held text (pages joined, every mark as the file prints it): key -> (file, page or pages,
    sentence, numbers)."""
    out, cache = {}, {}
    for key, name, pat in PASSAGES:
        if name not in cache:
            pages = pages_of(name, letters=True); flat, starts = "", []
            for pg in pages:
                starts.append(len(flat)); flat += pg + " "
            cache[name] = (flat, starts)
        flat, starts = cache[name]
        m = re.search(pat, flat, re.S)
        assert m, f"{key}: the sentence is not in {name}"
        a = max(i for i, s in enumerate(starts) if s <= m.start()) + 1
        b = max(i for i, s in enumerate(starts) if s <= m.end() - 1) + 1
        f = name if name.startswith("record/") else "record/" + name
        out[key] = {"file": f, "page": str(a) if a == b else f"{a} to {b}", "sentence": m.group(0), "numbers": m.groupdict()}
    return out


def money(s):
    return int(s.replace(",", "").replace(" ", ""))


def roster():
    """The Banking Committee's members as its page lists them: (name, party word, state code), in the page's order."""
    L = html_lines(ROSTER)
    i = L.index("Majority Members") - 4          # the chairman's block stands just above: first name, family name, party line
    end = L.index("Minority Members") + 40
    out, name = [], []
    for x in L[i:end]:
        m = re.fullmatch(r"(Republican|Democrat|Independent) - ([A-Za-z ]+)", x)
        if m:
            out.append((" ".join(name), m.group(1), STATES[m.group(2)])); name = []
        elif x in ("Majority Members", "Minority Members", "Ranking Member", "Read Biography", "Visit Website", "Chairman"):
            name = []
        else:
            name.append(x)
    return out


def roll_call():
    x = ET.parse(HERE / VOTE).getroot()
    meta = {k: x.findtext(k) for k in ("congress", "session", "vote_number", "vote_date", "vote_question_text", "vote_result_text", "vote_title")}
    meta.update({k: x.findtext("count/" + k) for k in ("yeas", "nays", "absent")})
    members = [{k: m.findtext(k) for k in ("member_full", "last_name", "first_name", "party", "state", "vote_cast", "lis_member_id")} for m in x.iter("member")]
    return meta, members


def seat_list(name):
    """The members a page of the Appropriations Committee lists: (name, state code or ''), from its membership block."""
    L = html_lines(name)
    if name == SUB:
        a = len(L) - 1 - L[::-1].index("About & Membership"); b = L.index("News", a)
    else:
        a = L.index("Members", L.index("About the Committee")); b = next(i for i in range(a, len(L)) if L[i].startswith("Pursuant to"))
    out = []
    for x in L[a + 1:b]:
        m = re.fullmatch(r"\((?:R|D|I) - ([A-Z]{2})\)", x) or re.fullmatch(r"(?:Republican|Democratic|Democrat) - ([A-Za-z ]+)", x)
        if m:
            st = m.group(1)
            out[-1] = (out[-1][0], STATES.get(st, st))
        elif x not in ("Majority", "Minority", "Chair", "Ranking Member", "Biography", "(opens in a new tab)", "View biography"):
            out.append((x.split(",")[0], ""))
    return out


def on_list(member, lst):
    return any((n == member["roster_name"] or n.endswith(" " + member["last_name"])) and st in ("", member["state"]) for n, st in lst)


def the_24():
    """The 24 of the roster, each joined to its one row of the roll call (family name, party and state), with the seats."""
    _, members = roll_call()
    sac, sub = seat_list(SAC), seat_list(SUB)
    out = []
    for n, (name, party, st) in enumerate(roster(), 1):
        hit = [m for m in members if (name == m["last_name"] or name.endswith(" " + m["last_name"])) and m["state"] == st and m["party"] == party[0]]
        assert len(hit) == 1, f"{name}: {len(hit)} rows of the roll call"
        m = dict(hit[0], roster_name=name, n=n)
        m["on_appropriations"] = "yes" if on_list(m, sac) else "no"
        m["on_cjs_subcommittee"] = "yes" if on_list(m, sub) else "no"
        out.append(m)
    return out


def counts(rows):
    yea = [r for r in rows if r["vote_cast"] == "Yea"]; nay = [r for r in rows if r["vote_cast"] == "Nay"]
    nv = [r for r in rows if r["vote_cast"] == "Not Voting"]
    return {"members": len(rows), "yea": len(yea), "nay": len(nay), "nv": len(nv), "nay_names": ", ".join(r["last_name"] for r in nay),
            "nv_names": ", ".join(r["last_name"] for r in nv), "sub_names": ", ".join(r["last_name"] for r in rows if r["on_cjs_subcommittee"] == "yes"),
            "app_names": ", ".join(r["last_name"] for r in rows if r["on_appropriations"] == "yes"), "other": len(rows) - len(yea) - len(nay) - len(nv)}


def sound_rows():
    return {r["id"]: r for r in tsv(HERE / SOUND)}


def quote_specs():
    return list(tsv(HERE / "build" / "quotes_spec.tsv"))


def pieces_of_row(text):
    return [x.strip() for x in re.findall(r'"([^"]*)"', text.replace("[[", "").replace("]]", "")) if x.strip()]


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def figures(P):
    """The card's figures in dollars, read from the held texts; the differences of the note."""
    N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    th = lambda s: money(s) * 1000
    F = {"req26": money(N["b26"]), "sr": money(N["sr"]), "law26": money(N["l"]), "req27": money(N["b27"]), "c27": money(N["c27"]),
         "j25": th(N["j25"]), "jreq": th(N["jreq"]), "jfin": th(N["jfin"]), "jd1": th(N["jd1"].replace("+", "")), "jd2": th(N["jd2"].replace("-", ""))}
    F["raise"] = F["jfin"] - F["j25"]; F["gap"] = F["req26"] - F["law26"]
    return F


def ranking(name=None):
    """In the membership block of the held subcommittee page: the name directly under the line "Ranking Member" and the
    line under it; the control, the name directly under the line "Chair"."""
    L = html_lines(name or SUB)
    a = len(L) - 1 - L[::-1].index("About & Membership"); b = L.index("News", a); B = L[a:b]
    i, j = B.index("Ranking Member"), B.index("Chair")
    return {"ranking": B[i + 1], "ranking_party": B[i + 2], "chair": B[j + 1], "chair_party": B[j + 2]}


def secs(c):
    h, m, s = (int(x) for x in c.split(":"))
    return 3600 * h + 60 * m + s


def hm(s):
    return f"{s // 3600} hours {s % 3600 // 60} minutes" if s >= 3600 else f"{s // 60} minutes"


def hearing_times(turns, quoted_turn):
    """The webcast clock of the committee's captions: the first turn's start, the last turn's end (the start of its last
    caption line), the length between, and where the quoted turn starts in it. Uncorrected captions; the webcast's clock."""
    a, b = turns[0]["start"], turns[-1]["end"]
    q = next(t for t in turns if t["turn"] == quoted_turn)["start"]
    L, A, R = secs(b) - secs(a), secs(q) - secs(a), secs(b) - secs(q)
    return {"start": a, "end": b, "length": L, "quoted": q, "after": A, "before_end": R, "share": round(100 * A / L), "first_turn": turns[0], "last_turn": turns[-1]}


def text_record():
    return list(tsv(HERE / "build" / "text_record.tsv"))


def text_rows():
    return list(tsv(HERE / "build" / "text_rows.tsv"))


def mil(d):
    return d // 1_000_000


def lake_rows():
    return tsv(HERE / LAKE)


def fill(s, V):
    return re.sub(r"\{([A-Za-z0-9_.]+)\}", lambda m: str(V[m.group(1)]), s)


def values():
    """Every value the spec's templates name: the quotation, the counts, the figures and the dates read."""
    P = passages(); F = figures(P); N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    meta, _ = roll_call(); C = counts(the_24())
    Q = {q["id"]: q for q in quote_specs()}
    vd = re.match(r"(\w+) (\d+), (\d+)", meta["vote_date"])
    acts = len(re.search(r"‘‘(.*?)’’", P["L.short"]["sentence"]).group(1).split(";"))   # the Acts the short title names, parted by ";"
    V = {"L1.title": Q["L1"]["title_quote"], "yea": C["yea"], "nay": C["nay"], "nv": C["nv"], "members": C["members"], "nay_names": C["nay_names"],
         "nv_names": C["nv_names"], "sub_names": C["sub_names"], "roll": meta["vote_number"], "roll_day": f"{vd.group(1)[:3]}. {int(vd.group(2))}, {vd.group(3)}",
         "roll_yeas": meta["yeas"], "roll_nays": meta["nays"], "hr": N["lhr"], "lno": N["lno"].replace("–", "-"), "law_day": f"Jan. {N['lday']}, {N['lyear']}",
         "srno": N["srno"].replace("–", "-"), "sr_day": f"July {N['srday']}, {N['sryear']}", "fy": N["b26y3"],
         "acts": acts, "acts_word": {2: "two", 3: "three", 4: "four", 5: "five"}[acts], "req26": mil(F["req26"]), "sr": mil(F["sr"]), "law26": mil(F["law26"]), "raise": mil(F["raise"]), "gap": mil(F["gap"])}
    return V, P, F, N, meta, C


def resolved_spec():
    """build/spec.json with every {name} filled from the held files (build/quotes_spec.tsv for the hearing's words)."""
    V = values()[0]
    raw = json.loads((HERE / "build" / "spec.json").read_text(encoding="utf-8"))
    Q = {q["id"]: q for q in quote_specs()}
    def walk(x):
        if isinstance(x, str): return fill(x, V)
        if isinstance(x, list): return [walk(y) for y in x]
        if isinstance(x, dict): return {k: walk(v) for k, v in x.items()}
        return x
    spec = walk(raw)
    for r in spec["rows"]:
        if r.get("quote_id") in Q:
            r["text"] = Q[r["quote_id"]]["card_row"]
    F = values()[2]
    for x in spec["bars"]["items"]:
        x["value"] = mil(F[x["figure"]]); x["text"] = f"${x['value']} million"
    return spec


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    V, P, F, N, meta, C = values()
    rows24 = the_24()
    write(REC / "roll_24.tsv", ["n", "name_on_the_roster", "party", "state", "member_full_in_the_roll_call", "lis_member_id", "vote_cast", "on_appropriations", "on_cjs_subcommittee"],
          [[r["n"], r["roster_name"], r["party"], r["state"], r["member_full"], r["lis_member_id"], r["vote_cast"], r["on_appropriations"], r["on_cjs_subcommittee"]] for r in rows24])
    S = sound_rows(); spec = resolved_spec()
    capsha, soundsha = sha(REC / "committee_captions_lines.tsv"), sha(HERE / SOUND)
    quotes = []
    for q in quote_specs():
        cap = norm(q["caption_words"])
        turn = next(t for t in turns if cap in norm(t["text"])); prev = next(t for t in turns if t["turn"] == turn["turn"] - 1)
        ids = [x.strip() for x in q["sound_ids"].split("|")]
        quotes.append({"id": q["id"], "speaker": q["speaker"], "sound_ids": " | ".join(ids), "turn": turn["turn"], "turn_start": turn["start"], "turn_end": turn["end"],
                       "turn_before": f"{prev['turn']} ({prev['speaker']})", "committee_captions": cap, "sound_reading": " | ".join(S[i]["as_heard"] for i in ids),
                       "not_settled_by_the_sound": " | ".join(S[i]["not_settled_by_the_sound"] for i in ids),
                       "printed_on_the_card": " | ".join(pieces_of_row(q["card_row"]) + [q["title_quote"]]), "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)
    t1 = quotes[0]
    HT = hearing_times(turns, t1["turn"]); RK = ranking()

    def prow(key, value, note=""):
        p = P[key]
        return (key, value, f"{p['file']}, {'pages' if ' to ' in p['page'] else 'page'} {p['page']} of the file: \"{p['sentence']}\"" + (" " + note if note else ""), sha(HERE / p["file"]))
    vsha, rsha = sha(HERE / VOTE), sha(REC / "roll_24.tsv")
    lake = lake_rows()
    on_hr = [r for r in lake if r["bill_reference"] == f"H.R. {N['lhr']}"]
    amend = [r for r in lake if r["amendment_reference"].strip() or "Amendment" in r["vote_question"]]
    sub_list, sac_list = seat_list(SUB), seat_list(SAC)
    cr = next(r for r in rows24 if r["last_name"] == "Cramer")
    rec = [
        ("H.date", "2026-12-17", "the hearing's date", ""),
        ("T.quoted", f"turn {t1['turn']}", f"the Secretary's quoted turn, turn {t1['turn']} (webcast {t1['turn_start']} to {t1['turn_end']}), follows turn {t1['turn_before']} of the committee's captions", capsha),
        ("H.start", HT["start"], f"the start of the first turn of the committee's captions (turn {HT['first_turn']['turn']}, {HT['first_turn']['speaker']}: \"{HT['first_turn']['parts'][0]}\"), the webcast's clock; uncorrected captions", capsha),
        ("H.end", HT["end"], f"the start of the last caption line of the last turn (turn {HT['last_turn']['turn']}, {HT['last_turn']['speaker']}: \"{HT['last_turn']['parts'][-1]}\"), the webcast's clock; uncorrected captions", capsha),
        ("H.length", f"{HT['length']} seconds; {hm(HT['length'])}", "computed: H.end less H.start, on the webcast's clock (minutes rounded down)", capsha),
        ("H.quoted_at", f"{HT['quoted']}; {hm(HT['after'])} after H.start; {hm(HT['before_end'])} before H.end", f"the start of turn {t1['turn']} (row T.quoted) on the webcast's clock, less H.start; H.end less it (minutes rounded down)", capsha),
        ("H.quoted_share", f"{HT['share']}%", f"the share of H.length gone by at the start of turn {t1['turn']}: {HT['after']} of {HT['length']} seconds, rounded to the whole percent", capsha),
        ("S.L3", "LH7-L3", f"{SOUND}, row LH7-L3, as_heard: \"{S['LH7-L3']['as_heard']}\"", soundsha),
        ("S.L2", "LH7-L2", f"{SOUND}, row LH7-L2, as_heard: \"{S['LH7-L2']['as_heard']}\"", soundsha),
        ("ROLL.meta", f"{meta['vote_number']}; {meta['vote_date']}", f"{VOTE}: congress {meta['congress']}, session {meta['session']}, vote_number {meta['vote_number']}, vote_date \"{meta['vote_date']}\", "
         f"vote_question_text \"{meta['vote_question_text']}\", vote_result_text \"{meta['vote_result_text']}\", count yeas {meta['yeas']}, nays {meta['nays']}, absent {meta['absent']}", vsha),
        ("ROLL.members", str(C["members"]), f"the members the Banking Committee's page lists ({ROSTER}), each joined to its one row of the roll call by family name, party and state: record/roll_24.tsv", rsha),
        ("ROLL.yea", str(C["yea"]), "the rows of record/roll_24.tsv whose vote_cast is Yea", rsha),
        ("ROLL.nay", f"{C['nay']}; {C['nay_names']}", "the rows whose vote_cast is Nay, in the roster's order, family names as the roll call prints them", rsha),
        ("ROLL.nv", f"{C['nv']}; {C['nv_names']}", "the rows whose vote_cast is Not Voting", rsha),
        ("ROLL.other", str(C["other"]), "the rows with any other vote_cast (control: the three counts add up to the members)", rsha),
        ("ROLL.cramer", cr["vote_cast"], f"record/roll_24.tsv row {cr['n']}: {cr['member_full']}, {cr['lis_member_id']}", rsha),
        ("SEAT.sub", f"{C['sub_names'].count(',') + 1}; {C['sub_names']}", f"the members of the 24 that {SUB} lists in its block About & Membership ({len(sub_list)} names on the page: {', '.join(n for n, _ in sub_list)})", sha(HERE / SUB)),
        ("SEAT.ranking", f"Ranking Member; {RK['ranking']}; {RK['ranking_party']}", f"{SUB}, block About & Membership: the line \"Ranking Member\" stands directly above \"{RK['ranking']}\", and \"{RK['ranking_party']}\" under the name; "
         f"control: the line \"Chair\" stands directly above \"{RK['chair']}\" (\"{RK['chair_party']}\"); as fetched Dec. 19, 2026 (row SEAT.fetched)", sha(HERE / SUB)),
        ("SEAT.app", f"{C['app_names'].count(',') + 1}; {C['app_names']}", f"the members of the 24 that {SAC} lists ({len(sac_list)} names on the page)", sha(HERE / SAC)),
        ("SEAT.cramer", f"{cr['on_appropriations']}; {cr['on_cjs_subcommittee']}", "Senator Cramer on the committee's page of members; on the subcommittee's page", sha(HERE / SAC)),
        ("SEAT.fetched", "2026-12-19", "the day the Appropriations Committee's two pages and the Banking Committee's roster were fetched (sources.tsv)", ""),
        ("LAKE.rolls", f"{len(lake)}; {len(on_hr)}; {len(amend)}", f"{LAKE} (a lead: the database table lake.congress_rollcalls, Senate, 119th Congress, 2nd session, Jan. 12 to 15, 2026): "
         f"{len(lake)} roll calls ({', '.join(r['roll_number'] for r in lake)}); on H.R. {N['lhr']} {len(on_hr)} ({'; '.join(r['roll_number'] + ' ' + r['vote_question'] for r in on_hr)}); "
         f"on an amendment {len(amend)}; control: the list holds roll call {meta['vote_number']}, the passage vote", sha(HERE / LAKE)),
        prow("B26.year", f"{N['b26y1']}; {N['b26y2']}; {N['b26y3']}"), prow("B26.amount", f"{N['b26']}; {N['b26n']}"),
        prow("B27.year", f"{N['b27y1']}; {N['b27y2']}; {N['b27y3']}"), prow("B27.amount", f"{N['b27']}; {N['b27n']}"),
        prow("L.title", f"{N['lno']}; {N['lfy']}"), prow("L.hr", f"{N['lhr']}; {N['lhday']}; {N['lhyear']}"), prow("L.date", f"{N['lday']}; {N['lyear']}"),
        prow("L.history", f"{N['lhouse']}; {N['ls1']}; {N['ls2']}", "(the days of January 2026 the House and the Senate passed H.R. 6938)"),
        prow("L.short", "the law's short title: three Acts in one law"), prow("L.heading", "the paragraph's heading"), prow("L.amount", f"{N['l']}; {N['ln']}"),
        prow("SR.no", f"{N['srno']}; {N['srday']}; {N['sryear']}"), prow("SR.table", f"{N['srt1']}; {N['srt2']}"), prow("SR.amount", f"{N['sr']}; {N['sr20']}"),
        prow("JES.head", f"{N['jy1']}; {N['jy2']}", "(the table's columns, in thousands: FY 2025 enacted, FY 2026 request, final bill, final bill against enacted, final bill against request)"),
        prow("JES.total", f"{money(N['j25'])}; {money(N['jreq'])}; {money(N['jfin'])}; {N['jd1'].replace(' ', '')}; {N['jd2'].replace(' ', '')}", "(in thousands of dollars)"),
        prow("C27.notice", "a committee print, for markup"), prow("C27.title", N["c27fy"]), prow("C27.date", f"{N['c27day']}; {N['c27year']}"), prow("C27.amount", N["c27"]),
        prow("REL27", f"{N['r27day']}; {N['r27year']}"), prow("REL82", f"{N['r82y']}; {N['r82n']}"),
        ("F.gap", str(F["gap"]), f"computed: {N['b26']} (B26.amount) less {N['l']} (L.amount); the explanatory statement's own difference {N['jd2'].replace(' ', '')} thousand (JES.total)", ""),
        ("F.raise", str(F["raise"]), f"computed: {money(N['jfin'])} less {money(N['j25'])} thousand (JES.total: final bill less FY 2025 enacted); the statement's own difference {N['jd1'].replace(' ', '')} thousand", ""),
        ("F.whole", "yes" if F["jfin"] == F["law26"] and F["jreq"] == F["req26"] else "no", f"the statement's total for the whole Bureau, final bill {money(N['jfin'])} thousand and request {money(N['jreq'])} thousand, "
         f"equal the law's paragraph ({N['l']}) and the budget's ({N['b26']})", ""),
        ("F.sr25", "yes" if F["sr"] - money(N["sr20"]) == F["j25"] == money(N["srt1"]) else "no", f"the report's {N['sr']} less its {N['sr20']} is {F['sr'] - money(N['sr20'])}, the {N['srt1']} of its table and the statement's FY 2025 enacted {money(N['j25'])} thousand", ""),
    ]
    for x in text_record():
        rec.append((x["key"], x["string"], f"the texts posted with the card ({x['texts']}): the texts' own words, one run inside quotation marks", ""))
    for c in tsv(REC / "crops.tsv"):
        rec.append((f"C.{c['crop'].split('.')[0]}", f"page {c['page_of_the_file']} of {c['file']}, {c['lines_kept']} lines",
                    f"the crop shows whole lines from \"{c['first_line_kept']}\" to \"{c['last_line_kept']}\"; under the highlight: \"{c['words_under_the_highlight']}\"", sha(REC / "crops.tsv")))
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    el = [("kicker", "kicker", spec["kicker"], "H.date"), ("title.ink", "title", spec["headline"][0][0].strip(), "quote L1; S.L3; T.quoted"),
          ("title.accent", "title", spec["headline"][1][0].strip(), "ROLL.yea; ROLL.members; L.hr")]
    r = spec["rows"][0]
    el += [("row1.who", "row", r["who"], "quotes.tsv L1"), ("row1.when", "row", r["when"], "T.quoted; ROLL.cramer"),
           ("row1.text", "row", r["text"].replace("[[", "").replace("]]", ""), "quotes.tsv L1; S.L2; S.L3")]
    el += [(f"row1.highlight{j}", "highlight", h, "quotes.tsv L1; S.L3: the words the title rests on") for j, h in enumerate(highlights(r["text"]), 1)]
    b = spec["bars"]; top = max(x["value"] for x in b["items"])
    el.append(("bars.head", "bars", b["head"], "B26.amount; SR.amount; L.amount"))
    for i, x in enumerate(b["items"], 1):
        el += [(f"bars.{i}.label", "bars", x["label"], x["key"]), (f"bars.{i}.doc", "bars", x["doc"], x["key"]), (f"bars.{i}.value", "bars", x["text"], x["key"]),
               (f"bars.{i}.bar", "bars", f"(a bar {x['value']} long on the scale of {top}{', accent' if x.get('accent') else ', grey'})", x["key"])]
    ro = spec["roll"]
    el.append(("roll.head", "roll", ro["head"], "ROLL.meta; ROLL.members"))
    for rr in rows24:
        el.append((f"roll.mark{rr['n']}", "mark", f"(a mark: {rr['vote_cast']}{', with the key mark' if rr['on_cjs_subcommittee'] == 'yes' else ''})", f"record/roll_24.tsv row {rr['n']}"))
    for k, line in zip(("yea", "nay", "nv", "sub"), ro["lines"]):
        el.append((f"roll.{k}", "roll", line, {"yea": "ROLL.yea", "nay": "ROLL.nay", "nv": "ROLL.nv", "sub": "SEAT.sub"}[k]))
    el += [("big.rule", "big", "(the accent rule beside the number)", "ROLL.yea"), ("big.num", "big", spec["number"], "ROLL.yea; ROLL.members"),
           ("big.label", "big", spec["number_label"], "ROLL.meta; L.hr; L.title; L.short"), ("note", "note", spec["note"], "F.whole; F.raise; F.gap")]
    for c in spec["crops"]:
        n = c["image"].split(".")[0]
        el += [(f"{n}.picture", "crop", c["image"], "C." + n)]
        el += [(f"{n}.highlight1", "highlight", x["words_under_the_highlight"], "C." + n) for x in tsv(REC / "crops.tsv") if x["crop"] == c["image"]]
        el.append((f"{n}.caption", "crop", c["caption"], "SR.no; C." + n))
    el += [(f"foot.small{i}", "foot", x, "sources.tsv") for i, x in enumerate(spec["foot_small"], 1)]
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    claims = [
        (1, "CARD", "", f"At the hearing, answering Senator Cramer, the Secretary said: \"{V['L1.title']}\"", "quote L1; S.L3; T.quoted"),
        (2, "CARD", "", f"{C['yea']} of the {C['members']} senators on the Banking Committee voted yea on H.R. {N['lhr']}, which became Public Law {V['lno']} (Senate roll call {meta['vote_number']}, {V['roll_day']}); {C['nay']} voted nay ({C['nay_names']}) and {C['nv']} did not vote ({C['nv_names']}).", "ROLL.yea; ROLL.nay; ROLL.nv; ROLL.members; ROLL.meta; L.hr"),
        (3, "CARD", "", f"The President's Budget for fiscal {N['b26y3']} asked ${V['req26']} million for the Bureau of Industry and Security.", "B26.amount; B26.year"),
        (4, "CARD", "", f"The Senate Appropriations Committee's bill, in S. Rept. {V['srno']} of {V['sr_day']}, offered ${V['sr']} million.", "SR.amount; SR.no"),
        (5, "CARD", "", f"Congress enacted ${V['law26']} million in Public Law {V['lno']}, which the Senate passed {meta['yeas']} to {meta['nays']}.", "L.amount; L.title; ROLL.meta"),
        (6, "CARD", "", f"The enacted sum was ${V['raise']} million more than fiscal {N['jy1']}'s and ${V['gap']} million less than the budget asked; the paragraph funds the whole Bureau.", "F.raise; F.gap; F.whole"),
        (7, "CARD", "", f"Of the {C['members']}, {C['sub_names']} sit on the Appropriations Committee's subcommittee on Commerce, Justice, Science, by the committee's own page.", "SEAT.sub; SEAT.fetched"),
    ]
    claims += [(f"T{i}", "TEXT", x["texts"], x["sentence"], x["rests_on"]) for i, x in enumerate(text_rows(), 1)]
    write(HERE / "claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], claims)
    print(f"make_record: {len(turns)} turns; roll call {meta['vote_number']}: {C['yea']} yea, {C['nay']} nay, {C['nv']} not voting of {C['members']}; "
          f"subcommittee {C['sub_names']}; bars {V['req26']}, {V['sr']}, {V['law26']}; raise {V['raise']}, gap {V['gap']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
