#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the committee's captions, held unchanged from the entry LH17),
       record/sound_reading_of_record_7_lh15.tsv and record/sound_readings_public_7.tsv (model readings of the webcast,
       held unchanged), record/banking_membership.html (the Banking Committee's roster),
       record/BILLSTATUS-119s1705.xml and record/BILLSTATUS-119hr3447.xml (the bill-status files), record/BILLS-119s1705is.xml
       (the bill's text), record/BILLS-119s1705is_p1.txt (page 1 of its PDF), record/BILLSTATUS-119hr11244.xml (the House
       defense bill for fiscal 2027) and record/BILLS-119hr11244ih_subtitle_CIII_A.txt (its subtitle "Chip Security
       Act"), record/d15_text_searches.tsv and record/d15_markups_scan.tsv (term counts), record/banking_hearings.html,
       record/banking_markups.html, sources.tsv (search dates),
       record/senate_gov_list_as_returned.txt (a model transcript of the Senate list), record/read_at_utc.txt and the four searches of the Federal Register
       (record/fr_*.json), record/crops.tsv, build/spec.json, build/quotes_spec.tsv, build/text_rows.tsv, build/text_record.tsv.
Writes record/turns.tsv, record/roster_24.tsv, record/roster_100.tsv, quotes.tsv, record.tsv, elements.tsv, claims.tsv.
"""
import csv, datetime as dt, hashlib, html as H, json, re, sys
import xml.etree.ElementTree as ET
from collections import Counter
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
SOUND = "record/sound_reading_of_record_7_lh15.tsv"
CLIPS = "record/sound_readings_public_7.tsv"
ROSTER = "record/banking_membership.html"
SENATE = "record/senate_gov_list_as_returned.txt"
READ_AT = "record/read_at_utc.txt"
HEARINGS = "record/banking_hearings.html"
MARKUPS = "record/banking_markups.html"
SENATE_COLS = ["n", "last", "party", "state", "banking", "cosponsor_of_s1705", "sponsor_of_s1705",
               "sponsorship_date", "bioguide_id_in_the_status_file"]
S1705, HR3447, TEXT, P1 = "record/BILLSTATUS-119s1705.xml", "record/BILLSTATUS-119hr3447.xml", "record/BILLS-119s1705is.xml", "record/BILLS-119s1705is_p1.txt"
ND, SUB = "record/BILLSTATUS-119hr11244.xml", "record/BILLS-119hr11244ih_subtitle_CIII_A.txt"
D15T, D15M = "record/d15_text_searches.tsv", "record/d15_markups_scan.tsv"
SUB_SENT = {"ND.sec10301": r"SEC\. 10301\. SHORT TITLE\. This subtitle may be cited as the ``Chip Security Act''\.",
            "ND.sec10303_2": r"\(2\) Chip security mechanism\.--The term ``chip security mechanism'' means, with respect to a covered integrated circuit product, a software-, firmware-, or hardware-enabled security mechanism or a physical security mechanism, that the Under Secretary determines can verifiably demonstrate with significant confidence that the covered integrated circuit product has not been illegally diverted to a destination of concern, including--",
            "ND.sec10303_2C": r"\(C\) ping-based location verification through a trusted landmark server utilizing secure software- or firmware-enabled mechanisms; or \(D\) various other mechanism, or combinations of mechanisms\.",
            "ND.sec10303_3": r"\(3\) Covered integrated circuit product\.-- .*?(?= \(4\) Destination of concern\.--)",
            "ND.sec10304_2": r"Nothing in this subtitle may be construed to direct the Under Secretary-- .{0,400}?\(2\) to mandate the incorporation of a location verification mechanism on a covered integrated circuit product that requires physical changes to hardware;",
            "ND.sec10306_a1": r"\(1\) In general\.--Not later than one year after the date of the enactment of this Act, the Under Secretary, .*?(?= \(2\) Adaptation of requirement for geographical differences\.--)"}
SUB_LABEL = {"ND.sec10301": "Sec. 10301", "ND.sec10303_2": "Sec. 10303(2)", "ND.sec10303_2C": "Sec. 10303(2)(C)–(D)",
             "ND.sec10303_3": "Sec. 10303(3)", "ND.sec10304_2": "Sec. 10304, opening through (2)", "ND.sec10306_a1": "Sec. 10306(a)(1)"}
FR = {"FR.bis_window": "record/fr_bis_location_verification_20260601_20261219.json", "FR.bis_all": "record/fr_bis_location_verification_alltime.json",
      "FR.ctl_rules": "record/fr_bis_rules_202611_control.json", "FR.ctl_phrase": "record/fr_any_location_verification_alltime_control.json"}
STATES = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO",
    "Connecticut": "CT", "Delaware": "DE", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA",
    "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
    "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
    "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}
MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]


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


def day(iso):
    d = dt.date.fromisoformat(iso[:10])
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


def clock(c):
    h, m, s = c.split(":")
    return f"{int(h)}:{m}:{s}"


def committee_turns():
    # Quotes belong to the spoken text. Each physical line is one caption.
    with (REC / "committee_captions_lines.tsv").open(encoding="utf-8", newline="") as fh:
        lines = list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))
    turns = []
    for t, seg, text in lines:
        if any(c in text for c in "\t\n\r"):
            raise ValueError(f"Caption at {t} crosses a field or line boundary")
        m = LABEL.match(text.strip())
        if m:
            raw = m.group(1).strip()
            turns.append({"start": t[:8], "end": t[:8], "label": raw, "speaker": FIX.get(raw, raw), "parts": [m.group(2).strip()]})
        elif turns:
            turns[-1]["parts"].append(text.strip()); turns[-1]["end"] = t[:8]
    return lines, [dict(t, turn=i, text=" ".join(x for x in t["parts"] if x)) for i, t in enumerate(turns, 1)]


def html_lines(name):
    t = (HERE / name).read_text(encoding="utf-8")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return [" ".join(H.unescape(x).replace("\xad", "").split()) for x in re.split(r"<[^>]+>", t) if H.unescape(x).strip()]


def hearing_listing():
    """Date and title in the row for the webcast. The saved index covers one page."""
    page = (HERE / HEARINGS).read_text(encoding="utf-8")
    (current, last), = re.findall(r'data-page="(\d+)" data-max-page="(\d+)"', page)
    row, = [r for r in page.split('data-elementor-type="loop-item"')
            if '<a href="https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls/">' in r]
    dd = re.search(r'HearingRow__day.*?<p[^>]*>(\d+)</p>', row, re.S).group(1)
    mm = re.search(r'HearingRow__mon.*?<p[^>]*>([A-Za-z]+ \d+)</p>', row, re.S).group(1)
    title = H.unescape(re.search(r'HearingRow__title.*?<h3[^>]*><a[^>]*>([^<]+)</a>', row, re.S).group(1))
    witness = re.search(r'The witness will be: The Honorable ([^<\n]+)', row).group(1).strip()
    return {"date": dt.datetime.strptime(f"{dd} {mm}", "%d %b %Y").date(), "title": title, "witness": witness,
            "current": current, "last": last, "hits": {w: page.lower().count(w.lower()) for w in ("chip", "1705", witness)}}


LISTING = hearing_listing()
HEARING_DAY = LISTING["date"]


def roster():
    """The Banking Committee's members as its page lists them, in the page's order: name, party word, state code, role."""
    L = html_lines(ROSTER)
    i = L.index("Majority Members") - 5
    end = L.index("Minority Members") + 40
    out, name, role = [], [], ""
    for x in L[i:end]:
        m = re.fullmatch(r"(Republican|Democrat|Independent) - ([A-Za-z ]+)", x)
        if m:
            out.append({"name": " ".join(name), "party": m.group(1), "state": STATES[m.group(2)], "role": role}); name = []; role = ""
        elif x in ("Chairman", "Ranking Member"):
            name = []; role = x
        elif x in ("Majority Members", "Minority Members", "Read Biography", "Visit Website"):
            name = []
        else:
            name.append(x)
    return out


def bill(path):
    b = ET.parse(HERE / path).getroot().find("bill")
    acts = [{"date": a.findtext("actionDate"), "type": a.findtext("type"), "text": a.findtext("text")} for a in b.find("actions")]
    acts.sort(key=lambda a: a["date"])
    com = [(c.findtext("name"), [(x.findtext("name"), x.findtext("date")) for x in c.iter("item") if x.findtext("name") and x.findtext("date")]) for c in b.find("committees")]
    co = [{"last": c.findtext("lastName"), "full": c.findtext("fullName"), "state": c.findtext("state"), "party": c.findtext("party"),
           "date": c.findtext("sponsorshipDate"), "id": c.findtext("bioguideId"), "withdrawn": c.findtext("sponsorshipWithdrawnDate") or ""} for c in b.find("cosponsors")]
    sp = b.find("sponsors/item")
    return {"number": b.findtext("number"), "type": b.findtext("type"), "update": b.findtext("updateDate"), "introduced": b.findtext("introducedDate"),
            "title": next(x.findtext("title") for x in b.find("titles") if x.findtext("titleType") == "Short Title(s) as Introduced"), "actions": acts, "committees": com, "cosponsors": co, "sponsor": sp.findtext("fullName"),
            "sponsor_last": sp.findtext("lastName"), "sponsor_state": sp.findtext("state"), "sponsor_party": sp.findtext("party"),
            "sponsor_id": sp.findtext("bioguideId"), "reports": len(b.findall("committeeReports/item")),
            "related": [f"{'H.R.' if x.findtext('type') == 'HR' else x.findtext('type') + '.'} {x.findtext('number')}" for x in b.find("relatedBills")]}


def joined(B=None):
    """The 24 of the roster, each with whether S. 1705's status file lists the senator as a cosponsor (family name, party, state)."""
    B = B or bill(S1705); out = []
    for n, r in enumerate(roster(), 1):
        hit = [c for c in B["cosponsors"] if (r["name"] == c["last"] or r["name"].endswith(" " + c["last"])) and c["state"] == r["state"] and c["party"] == r["party"][0]]
        assert len(hit) <= 1
        c = hit[0] if hit else {}
        last = r["name"].split(" ", 1)[1].replace("R. ", "")     # the family name as the roster prints it ("Mark R. Warner": Warner)
        out.append(dict(r, n=n, last=last, cosponsor="yes" if hit else "no", signed=c.get("date", ""), bioguide=c.get("id", ""), withdrawn=c.get("withdrawn", "")))
    return out


def senate_rows(B, J):
    """Join only family name, state and party. Given names in a transcription can vary."""
    study = {}
    parties = {"Republican": "R", "Democratic": "D", "Independent": "I"}
    for line in (HERE / SENATE).read_text(encoding="utf-8").splitlines():
        last, given, party, state = (v.strip() for v in line.split("|"))
        key = (last, parties[party], STATES[state])
        if key in study:
            raise ValueError(f"Repeated senator in Senate list: {key}")
        study[key] = len(study) + 1
    if Counter(s for _, _, s in study) != Counter({s: 2 for s in STATES.values()}):
        raise ValueError("The Senate list must contain two senators for every state")
    banking = {(r["last"], r["party"][0], r["state"]): r for r in J}
    cosponsors = {(r["last"], r["party"], r["state"]): r for r in B["cosponsors"]}
    sponsor = (B["sponsor_last"], B["sponsor_party"], B["sponsor_state"])
    if len(banking) != len(J) or len(cosponsors) != len(B["cosponsors"]):
        raise ValueError("Ambiguous committee or cosponsor identities")
    if sponsor in cosponsors or any(r["withdrawn"] for r in cosponsors.values()):
        raise ValueError("The sponsor must be separate and all cosponsorships active")
    unmatched = (banking.keys() | cosponsors.keys() | {sponsor}) - study.keys()
    if unmatched:
        raise ValueError(f"Missing from the Senate list: {sorted(unmatched)}")
    out = []
    for key, n in study.items():
        last, party, state = key
        co = cosponsors.get(key, {})
        if key in banking and banking[key]["bioguide"] != co.get("id", ""):
            raise ValueError(f"Committee and Senate joins differ: {key}")
        out.append(dict(n=n, last=last, party=party, state=state, banking="yes" if key in banking else "no",
                        cosponsor_of_s1705="yes" if co else "no", sponsor_of_s1705="yes" if key == sponsor else "no",
                        sponsorship_date=co.get("date", ""),
                        bioguide_id_in_the_status_file=B["sponsor_id"] if key == sponsor else co.get("id", "")))
    return out


def comparison(rows):
    """Two-sided Fisher exact probability. Use integer weights to include ties exactly."""
    n = len(rows)
    committee = sum(r["banking"] == "yes" for r in rows)
    total = sum(r["cosponsor_of_s1705"] == "yes" for r in rows)
    observed = sum(r["banking"] == r["cosponsor_of_s1705"] == "yes" for r in rows)
    weights = {k: comb(committee, k) * comb(n - committee, total - k)
               for k in range(max(0, total - (n - committee)), min(committee, total) + 1)}
    denominator = comb(n, total)
    numerator = sum(w for w in weights.values() if w <= weights[observed])
    return {"senators": n, "total_co": total, "other_members": n - committee, "other_co": total - observed,
            "non_co": n - total, "fisher": format(numerator / denominator, ".9g"),
            "numerator": numerator, "denominator": denominator}


def bill_text():
    t = (HERE / TEXT).read_text(encoding="utf-8")
    flat = " ".join(re.sub(r"<[^>]+>", " ", t).split())
    m = re.search(r"Not later than 180 days after the date of the enactment of this Act, the Secretary shall require any covered integrated circuit product to be outfitted with chip security mechanisms that implement location verification, using techniques that are feasible and appropriate on such date of enactment, before it is exported, reexported, or in-country transferred to or in a foreign country\.", flat)
    assert m, "Sec. 4(a)(1) is not in the bill's text"
    head = flat[max(0, m.start() - 160):m.start()]
    assert re.search(r"\(a\) Primary requirements for chip security mechanisms \(1\) In general $", head), "the sentence is not Sec. 4(a)(1)"
    root = ET.fromstring(t)
    def paragraph(sec, num):
        p = root.find(f".//section[enum='{sec}.']/paragraph[enum='({num})']")
        return " ".join(" ".join(p.itertext()).split())
    return {"sec4a1": m.group(0), "incentive": len(re.findall(r"incentive", flat, re.I)),
            "advanced": paragraph(2, 5), "covered": paragraph(3, 3)}


def page1():
    p = " ".join((HERE / P1).read_text(encoding="utf-8").split())
    m = re.search(r"IN THE SENATE OF THE UNITED STATES (MAY \d+, \d{4}) Mr\. COTTON introduced the following bill; which was read twice and referred to the Committee on Banking, Housing, and Urban Affairs", p)
    assert m, "page 1 does not carry the referral"
    return m.group(0), m.group(1)


def nd():
    """H.R. 11244 as introduced, the motion to suspend the rules and pass the bill, and the subtitle."""
    b = ET.parse(HERE / ND).getroot().find("bill")
    acts = sorted(({"date": a.findtext("actionDate"), "text": a.findtext("text"), "roll": next((x.text for x in a.iter("rollNumber")), "")} for a in b.find("actions")), key=lambda a: a["date"])
    fail = [a for a in acts if a["text"].startswith("On motion to suspend the rules and pass the bill Failed by the Yeas and Nays")]
    assert len(fail) == 1, "the failed vote is not one action"
    m = re.search(r"Failed by the Yeas and Nays: \(2/3 required\): (\d+) - (\d+) \(Roll no\. (\d+)\)\.", fail[0]["text"])
    later = [a for a in acts if a["date"] > fail[0]["date"]]
    shorts = [x.findtext("title") for x in b.find("titles") if x.findtext("titleType", "").startswith("Short Title(s) as Introduced")]
    part_titles = [x.findtext("title") for x in b.find("titles") if x.findtext("titleType") == "Short Title(s) as Introduced for portions of this bill"]
    versions = [x.findtext("type") for x in b.find("textVersions")]
    sub = " ".join((HERE / SUB).read_text(encoding="utf-8").split())
    sent = {}
    for k, pat in SUB_SENT.items():
        hits = re.findall(pat, sub)
        assert len(hits) == 1, f"{k}: {len(hits)} places in the subtitle"
        sent[k] = hits[0]
    return {"number": b.findtext("number"), "introduced": b.findtext("introducedDate"), "update": b.findtext("updateDate"), "fail": fail[0], "yeas": m.group(1),
            "nays": m.group(2), "roll": m.group(3), "later": later, "reports": len(b.findall("committeeReports/item")), "shorts": shorts,
            "display": next(x.findtext("title") for x in b.find("titles") if x.findtext("titleType") == "Display Title"),
            "part_titles": part_titles, "versions": versions,
            "intro_text": next(a["text"] for a in acts if a["text"].startswith("Referred to")), "sent": sent,
            "sub_name": re.search(r"``(Chip Security Act)''", sent["ND.sec10301"]).group(1)}


def d15():
    T = tsv(HERE / D15T); M = tsv(HERE / D15M)
    page = (HERE / MARKUPS).read_text(encoding="utf-8")
    (first, last), = re.findall(r'data-page="(\d+)" data-max-page="(\d+)"', page)
    listed = re.findall(r'<h3[^>]*><a href="(https://www\.banking\.senate\.gov/hearings/[^"]+)">([^<]+)</a></h3>', page)
    included = {r["address"] for r in M}
    if Counter(u for u, title in listed if u in included) != Counter(r["address"] for r in M):
        raise ValueError("The notices and the markups list do not match")
    postponed = [u for u, title in listed if u in included and title.lower().startswith("postponed:")]
    omitted = [f"{title} ({u})" for u, title in listed if u not in included]
    terms = ("location verification", "chip security", "Chip Security Act")
    others = sorted({r["text_searched"] for r in T} - {"BILLS-119s1705is.htm", "BILLS-119hr11244ih.htm"})
    hit = lambda f, term: int(next(r["hits"] for r in T if r["text_searched"] == f and r["term"] == term))
    return {"others": others, "zero": all(hit(f, x) == 0 for f in others for x in terms), "terms": terms, "hit": hit, "pages": M,
            "first": first, "last": last, "listed": len(listed), "postponed": postponed, "omitted": omitted,
            "searches": len(T), "texts": len({r["text_searched"] for r in T}), "n_terms": len({r["term"] for r in T}),
            "m_hits": sum(int(r["chip"]) + int(r["1705"]) + int(r["location_verif"]) for r in M), "m_bills": [r["bills_named"] for r in M if r["bills_named"]]}


def fr():
    out = {}
    for k, f in FR.items():
        j = json.loads((HERE / f).read_text(encoding="utf-8"))
        out[k] = {"count": j["count"], "description": j["description"], "file": f}
    return out


def sound_rows():
    return {r["id"]: r for r in tsv(HERE / SOUND)}


def readings():
    clips = tsv(HERE / CLIPS)
    open_count = sum(bool(r[col]) for r in clips for col in r if col.startswith("open_reading_"))
    committee = sum(bool(r["committee_line_as_spoken"]) for r in clips)
    total = sum(int(r["readings"]) for r in clips)
    return open_count, committee, total - open_count - committee, total


def quote_specs():
    return list(tsv(HERE / "build" / "quotes_spec.tsv"))


def pieces_of_row(text):
    return [x.strip() for x in re.findall(r'"([^"]*)"', text.replace("[[", "").replace("]]", "")) if x.strip()]


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def secs(c):
    h, m, s = (int(x) for x in c.split(":"))
    return 3600 * h + 60 * m + s


def hm(s):
    return f"{s // 3600} hours {s % 3600 // 60} minutes" if s >= 3600 else f"{s // 60} minutes"


def hearing_times(turns, turn_no):
    a, b = turns[0]["start"], turns[-1]["end"]
    q = next(t for t in turns if t["turn"] == turn_no)["start"]
    L, A, R = secs(b) - secs(a), secs(q) - secs(a), secs(b) - secs(q)
    return {"start": a, "end": b, "length": L, "quoted": q, "after": A, "before_end": R, "share": round(100 * A / L), "first_turn": turns[0], "last_turn": turns[-1]}


def whole_months(a, b):
    m = (b.year - a.year) * 12 + b.month - a.month
    return m - (1 if b.day < a.day else 0)


def turn_of(turns, caption_words):
    hits = [t for t in turns if norm(caption_words) in norm(t["text"])]
    assert len(hits) == 1, f"{caption_words}: {len(hits)} turns"
    return hits[0]


def text_record():
    return list(tsv(HERE / "build" / "text_record.tsv"))


def text_rows():
    return list(tsv(HERE / "build" / "text_rows.tsv"))


def fill(s, V):
    return re.sub(r"\{([A-Za-z0-9_.]+)\}", lambda m: str(V[m.group(1)]), s)


def values(turns=None):
    B, HB = bill(S1705), bill(HR3447); J = joined(B); F = fr(); N = nd()
    intro = B["actions"][0]["date"]
    after = [a for a in B["actions"] if a["date"] > intro]
    co = [r for r in J if r["cosponsor"] == "yes"]
    chair = next(r for r in J if r["role"] == "Chairman"); rank = next(r for r in J if r["role"] == "Ranking Member")
    hr_ord = next(a for a in HB["actions"] if a["text"].startswith("Ordered to be Reported"))
    ym = re.search(r"Yeas and Nays: (\d+) - (\d+)\.", hr_ord["text"])
    fr_date = next(r["fetched_utc"] for r in tsv(HERE / "sources.tsv") if r["held_here"] == FR["FR.bis_all"])
    if turns is None:
        _, turns = committee_turns()
    Q = {q["id"]: q for q in quote_specs()}
    V = {"bno": B["number"], "btitle": B["title"], "intro_day": day(intro), "after": len(after), "upd_day": day(B["update"]), "members": len(J), "co": len(co),
         "co_names": ", ".join(r["last"] for r in co), "chair": chair["last"], "rank": rank["last"], "hrno": HB["number"], "hr_day": day(hr_ord["date"]),
         "hr_yeas": ym.group(1), "hr_nays": ym.group(2), "fr_day": day(fr_date), "fr_count": F["FR.bis_window"]["count"], "hearing_day": day(HEARING_DAY.isoformat()),
         "months": whole_months(dt.date.fromisoformat(intro), HEARING_DAY), "others": len(J) - len(co),
         "senate_day": day((HERE / READ_AT).read_text(encoding="utf-8").strip()), "hr_update_day": day(HB["update"]),
         "nd_update_day": day(N["update"]), "nd_roll": N["roll"], "fr_all": F["FR.bis_all"]["count"],
         **comparison(senate_rows(B, J)),
         "nd_no": N["number"], "nd_day": day(N["fail"]["date"]), "nd_yeas": N["yeas"], "nd_nays": N["nays"], "nd_sub": N["sub_name"], "nd_intro": day(N["introduced"])}
    for i, r in sound_rows().items():
        V["S." + i.replace("LH15-", "")] = r["as_heard"]
    for qid, q in Q.items():
        V[f"{qid}.clock"] = clock(turn_of(turns, q["caption_words"])["start"])
    return V, B, HB, J, F, turns


def resolved_spec(V=None):
    if V is None:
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
        r["text"] = Q[r["quote_id"]]["card_row"]
    return spec


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    V, B, HB, J, F, _ = values(turns); N = nd(); D = d15(); nsha, subsha = sha(HERE / ND), sha(HERE / SUB)
    write(REC / "roster_100.tsv", SENATE_COLS, senate_rows(B, J))
    write(REC / "roster_24.tsv", ["n", "name_on_the_roster", "party", "state", "role_on_the_roster", "cosponsor_of_s1705", "sponsorship_date", "bioguide_id_in_the_status_file"],
          [[r["n"], r["name"], r["party"], r["state"], r["role"], r["cosponsor"], r["signed"], r["bioguide"]] for r in J])
    S = sound_rows(); spec = resolved_spec(V); T = bill_text(); P1TEXT, P1DAY = page1()
    capsha, soundsha, clipsha = sha(REC / "committee_captions_lines.tsv"), sha(HERE / SOUND), sha(HERE / CLIPS)
    quotes = []
    for q in quote_specs():
        t = turn_of(turns, q["caption_words"]); prev = next(x for x in turns if x["turn"] == t["turn"] - 1)
        ids = [x.strip() for x in q["sound_ids"].split("|")]
        quotes.append({"id": q["id"], "speaker": q["speaker"], "sound_ids": " | ".join(ids), "turn": t["turn"], "turn_start": t["start"], "turn_end": t["end"],
                       "turn_before": f"{prev['turn']} ({prev['speaker']})", "committee_captions": norm(q["caption_words"]),
                       "sound_reading": " | ".join(S[i]["as_heard"] for i in ids), "not_settled_by_the_sound": " | ".join(S[i]["not_settled_by_the_sound"] for i in ids),
                       "printed_on_the_card": " | ".join(pieces_of_row(q["card_row"])), "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)
    q1 = next(q for q in quotes if q["id"] == "Q1")
    HT = hearing_times(turns, q1["turn"])
    rsha, s17, h34, tsha = sha(REC / "roster_24.tsv"), sha(HERE / S1705), sha(HERE / HR3447), sha(HERE / TEXT)
    intro = B["actions"][0]["date"]; after = [a for a in B["actions"] if a["date"] > intro]
    co = [r for r in J if r["cosponsor"] == "yes"]; by_date = sorted(co, key=lambda r: r["signed"])
    chair = next(r for r in J if r["role"] == "Chairman"); rank = next(r for r in J if r["role"] == "Ranking Member")
    cr = next(r for r in J if r["last"] == "Cramer")
    on_roster_sponsor = [r for r in J if r["last"] == B["sponsor_last"] and r["state"] == B["sponsor_state"]]
    hr_ord = next(a for a in HB["actions"] if a["text"].startswith("Ordered to be Reported"))
    hr_after = [a for a in HB["actions"] if a["date"] > hr_ord["date"]]
    hsha = sha(HERE / HEARINGS)
    senate_sha, stamp_sha = sha(HERE / SENATE), sha(HERE / READ_AT)
    joined_sha = sha(REC / "roster_100.tsv")
    text_sha = sha(HERE / "build/text_record.tsv")
    opened, committee, extra, total = readings()
    rec = [
        ("H.date", HEARING_DAY.isoformat(), f"{HEARINGS} (S19), Senate Banking hearing titled \"{LISTING['title']}\". The entry names {LISTING['witness']}", hsha),
        ("H.captions", f"{len(lines)} lines, {len(turns)} turns", "Each physical line of record/committee_captions_lines.tsv is one caption. A speaker label starts a turn. The following unlabelled lines continue it.", capsha),
    ]
    for q in quotes:
        rec.append((f"T.{q['id']}", f"turn {q['turn']}; {q['turn_start']}", f"the committee's captions: turn {q['turn']} ({q['speaker']}, webcast {q['turn_start']} to {q['turn_end']}) follows turn {q['turn_before']}; the card prints no clock", capsha))
    rec += [
        ("H.start", HT["start"], f"the start of the first turn of the committee's captions (turn {HT['first_turn']['turn']}, {HT['first_turn']['speaker']}: \"{HT['first_turn']['parts'][0]}\"), the webcast's clock; uncorrected captions", capsha),
        ("H.end", HT["end"], f"the start of the last caption line of the last turn (turn {HT['last_turn']['turn']}, {HT['last_turn']['speaker']}: \"{HT['last_turn']['parts'][-1]}\"), the webcast's clock; uncorrected captions", capsha),
        ("H.length", f"{HT['length']} seconds; {hm(HT['length'])}", "computed: H.end less H.start, on the webcast's clock (minutes rounded down)", capsha),
        ("H.asked_at", f"{HT['quoted']}; {hm(HT['after'])} after H.start; {hm(HT['before_end'])} before H.end; {HT['share']}%", f"the start of turn {q1['turn']} (row T.Q1), the senator's question, less H.start; H.end less it; the share of H.length gone by, rounded to the whole percent", capsha),
    ]
    for i, r in S.items():
        rec.append((f"S.{i.replace('LH15-', '')}", i, f"{SOUND}, row {i}, as_heard: \"{r['as_heard']}\"" + (f"; not settled by the sound: {r['not_settled_by_the_sound']}" if r["not_settled_by_the_sound"] else ""), soundsha))
    rec += [
        ("S.model", "gemini-3.8-flash; no person has listened", "See sources.tsv S2 for the model and the limits of these readings.", sha(HERE / "sources.tsv")),
        ("S.readings", f"{opened} open, {committee} committee, {extra} count only, {total} total", f"{CLIPS} (S3). Count nonempty open_reading_1, open_reading_2 and committee_line_as_spoken cells. The readings column includes an additional comparison for LH15-L1 by count only.", clipsha),
        ("BILL.title", f"S. {B['number']}; {B['title']}", f"{S1705}: bill/number \"{B['number']}\"; bill/titles, the item \"Short Title(s) as Introduced\": \"{B['title']}\"", s17),
        ("BILL.sponsor", B["sponsor"], f"{S1705}: bill/sponsors/item/fullName \"{B['sponsor']}\"", s17),
        ("BILL.sponsor_on_roster", "no" if not on_roster_sponsor else "yes", f"Compare the sponsor's family name and state ({B['sponsor_last']}, {B['sponsor_state']}, BILL.sponsor) with record/roster_24.tsv. Cramer's words are in S.C2b.", rsha),
        ("BILL.actions", f"{len(B['actions'])}; " + "; ".join(f"{a['date']} {a['text']}" for a in B["actions"]), f"{S1705}: bill/actions, every item, as the file prints it: " + "; ".join(f"{x['date']} \"{x['text']}\"" for x in B["actions"]), s17),
        ("BILL.after", f"{len(after)}", f"{S1705} as of {B['update']}. Count bill/actions dated after the {intro} referral. Cosponsorships and related bills are separate fields. The same count on H.R. {HB['number']} after introduction finds {len([a for a in HB['actions'] if a['date'] > HB['actions'][0]['date']])} (HR.actions).", s17),
        ("BILL.committees", "; ".join(f"{n}: " + ", ".join(f"{a} {d}" for a, d in acts) for n, acts in B["committees"]), f"{S1705}: bill/committees, each committee's activities, as the file prints them: " + "; ".join(f"{n}: " + ", ".join(f"\"{x}\" {d}" for x, d in acts) for n, acts in B["committees"]), s17),
        ("BILL.reports", str(B["reports"]), f"{S1705}: the items of bill/committeeReports (none)", s17),
        ("BILL.related", "; ".join(B["related"]), f"{S1705}: bill/relatedBills", s17),
        ("BILL.update", B["update"], f"{S1705}: bill/updateDate, the day the file was last updated; an action after it would not show", s17),
        ("BILL.cosponsors", f"{len(B['cosponsors'])}; withdrawn {sum(1 for c in B['cosponsors'] if c['withdrawn'])}", f"{S1705}: the items of bill/cosponsors; those with a sponsorshipWithdrawnDate", s17),
        ("BILL.p1", P1DAY, f"record/BILLS-119s1705is_p1.txt (page 1 of the bill's PDF, its text layer): \"{P1TEXT}\"", sha(HERE / P1)),
        ("BILL.sec4a1", "Sec. 4(a)(1)", f"{TEXT}: \"{T['sec4a1']}\"", tsha),
        ("BILL.sec3_3", "Sec. 3(3)", f"{TEXT} defines the covered products. \"{T['covered']}\"", tsha),
        ("BILL.incentive", str(T["incentive"]), f"{TEXT}: the times the word incentive stands in the bill's text, any case (control: \"location verification\" stands in it {len(re.findall('location verification', ' '.join(re.sub(r'<[^>]+>', ' ', (HERE / TEXT).read_text(encoding='utf-8')).split()), re.I))} times)", tsha),
        ("BILL.advanced", "Sec. 2(5)", f"{TEXT}: \"{T['advanced']}\"", tsha),
        ("CO.members", str(len(J)), f"the members the Banking Committee's page lists ({ROSTER}), in its order: record/roster_24.tsv", rsha),
        ("CO.count", f"{len(co)}; {', '.join(r['last'] for r in co)}", f"the rows of record/roster_24.tsv joined to a cosponsor of {S1705} by family name, party and state, in the roster's order", rsha),
        ("CO.signed", "; ".join(f"{r['last']} {r['signed']}" for r in by_date), "the same 11 in the order they signed, with the sponsorshipDate of each", s17),
        ("CO.before", f"{sum(1 for r in co if r['signed'] < HEARING_DAY.isoformat())} of {len(co)}", "the 11 who signed before the hearing's date (row H.date)", s17),
        ("CO.party", f"{sum(1 for r in co if r['party'] == 'Republican')} Republican; {sum(1 for r in co if r['party'] == 'Democrat')} Democrat", "the party of each of the 11 on the roster page", rsha),
        ("CO.others", str(len(J) - len(co)), "the rows of record/roster_24.tsv not joined to a cosponsor", rsha),
        ("CO.senate_date", (HERE / READ_AT).read_text(encoding="utf-8").strip(), f"{READ_AT} (S18), UTC time of the Senate list reading in S17.", stamp_sha),
        ("CO.senate", str(V["senators"]), f"{SENATE} (S17). The model transcription of {V['senate_day']} has two names per state. The comparison uses family name, state and party. The given names play no role.", senate_sha),
        ("CO.comparison", f"{V['co']} of {V['members']} vs {V['other_co']} of {V['other_members']}",
         f"Count S. {B['number']} cosponsors among Banking members and among other senators in record/roster_100.tsv. Sources are the Senate list (CO.senate), Banking roster (S4, sha256 {sha(HERE / ROSTER)}) and S. {B['number']} status file (BILL.cosponsors).", joined_sha),
        ("CO.reverse", f"{V['co']} of {V['total_co']} vs {V['others']} of {V['non_co']}",
         f"Count Banking members among cosponsors and among senators who did not cosponsor in record/roster_100.tsv. The sponsor, {B['sponsor_last']}, appears once in the second group.", joined_sha),
        ("CO.fisher", V["fisher"],
         f"Two-sided Fisher exact test on record/roster_100.tsv. Fix both margins of CO.comparison and sum the tables no more probable than the observed table. Each table with k Banking cosponsors has weight C({V['members']}, k) × C({V['other_members']}, {V['total_co']} − k). Divide the included weights by C({V['senators']}, {V['total_co']}). Exact p = {V['numerator']}/{V['denominator']}. This describes association only.", joined_sha),
        ("CO.cramer", f"{cr['cosponsor']}; {cr['signed']}", f"record/roster_24.tsv row {cr['n']}, {cr['name']}", rsha),
        ("CO.chair", f"{chair['name']}; Chairman; cosponsor {chair['cosponsor']}", f"{ROSTER}: the name under \"Chairman\"; record/roster_24.tsv row {chair['n']} (the Sen. Scott among the cosponsors is {next(c['full'] for c in B['cosponsors'] if c['last'] == 'Scott')}, not on the roster)", rsha),
        ("CO.ranking", f"{rank['name']}; Ranking Member; cosponsor {rank['cosponsor']}; {rank['signed']}", f"{ROSTER}: the name under \"Ranking Member\"; record/roster_24.tsv row {rank['n']}", rsha),
        ("HR.actions", f"{len(HB['actions'])}; " + "; ".join(f"{a['date']} {a['text']}" for a in HB["actions"]), f"{HR3447}: bill/actions, every item", h34),
        ("HR.ordered", f"{hr_ord['date']}; {V['hr_yeas']} to {V['hr_nays']}", f"{HR3447}: \"{hr_ord['text']}\"; committees: " + "; ".join(f"{n}: " + ", ".join(f"{a} {d}" for a, d in acts) for n, acts in HB["committees"]), h34),
        ("HR.after", str(len(hr_after)), f"the actions of {HR3447} dated after {hr_ord['date']}; bill/updateDate {HB['update']}; committeeReports {HB['reports']}", h34),
        ("ND.bill", f"H.R. {N['number']}; introduced {N['introduced']}", f"{ND}: bill/number \"{N['number']}\"; Display Title \"{N['display']}\"; introducedDate {N['introduced']}; \"{N['intro_text']}\"", nsha),
        ("ND.version", ", ".join(N["versions"]), f"{ND} lists {len(N['versions'])} version in bill/textVersions as of {N['update']}.", nsha),
        ("ND.vote", f"{N['fail']['date']}; failed; {N['yeas']} to {N['nays']}; Roll no. {N['roll']}", f"{ND}: the action of {N['fail']['date']}: \"{N['fail']['text']}\"", nsha),
        ("ND.after", f"{len(N['later'])}", f"the actions of {ND} dated after {N['fail']['date']}; bill/updateDate {N['update']}; committeeReports {N['reports']}", nsha),
        ("ND.reports", str(N["reports"]), f"{ND}: the items of bill/committeeReports", nsha),
        ("ND.short_title", N["sub_name"] if N["sub_name"] in N["part_titles"] else "absent",
         f"{ND} lists \"{N['sub_name']}\" among {len(N['part_titles'])} short titles for portions of the bill. The full bill has {len(N['shorts']) - len(N['part_titles'])} short title. The list totals {len(N['shorts'])}.", nsha),
        ("ND.days_before", f"{(HEARING_DAY - dt.date.fromisoformat(N['fail']['date'])).days}",
         f"Subtract the vote date {N['fail']['date']} (ND.vote, {ND}) from the hearing date {HEARING_DAY.isoformat()} (H.date, {HEARINGS}, sha256 {hsha}).", nsha),
    ]
    for k, s_ in N["sent"].items():
        rec.append((k, SUB_LABEL[k], f"{SUB} (Title CIII, Subtitle A of H.R. {N['number']} as introduced, cut out of the page whose sha256 sources.tsv names): \"{s_}\"", subsha))
    rec += [
        ("ND.time_limits", f"S. {B['number']}: {T['sec4a1'].split('Not later than ')[1].split(' after the date')[0]}; H.R. {N['number']}: {N['sent']['ND.sec10306_a1'].split('Not later than ')[1].split(' after the date')[0]}",
         f"Both periods run from enactment. Compare BILL.sec4a1 ({TEXT}, sha256 {tsha}) with ND.sec10306_a1 ({SUB}). The two texts define covered products separately in BILL.sec3_3 and ND.sec10303_3.", subsha),
        ("D15.searches", f"{D['searches']} counts for {D['n_terms']} terms across {D['texts']} texts",
         f"{D15T} gives literal, case-insensitive counts after removing tags, decoding entities and joining white space. The table covers the listed texts only. It cannot settle the contents of all amendments.", sha(HERE / D15T)),
        ("D15.others", f"{len(D['others'])} texts; " + ("0 hits" if D["zero"] else "HITS") + " for " + ", ".join(D["terms"]), f"{D15T} records the term counts in " + ", ".join(D["others"]), sha(HERE / D15T)),
        ("D15.ctl_s1705", f"location verification {D['hit']('BILLS-119s1705is.htm', 'location verification')}; Chip Security Act {D['hit']('BILLS-119s1705is.htm', 'Chip Security Act')}", f"{D15T}: the control, the same search on the text of S. 1705", sha(HERE / D15T)),
        ("D15.ctl_hr11244", f"location verification {D['hit']('BILLS-119hr11244ih.htm', 'location verification')}; chip security {D['hit']('BILLS-119hr11244ih.htm', 'chip security')}; Chip Security Act {D['hit']('BILLS-119hr11244ih.htm', 'Chip Security Act')}", f"{D15T}: the control, the same search on the text of H.R. {N['number']}", sha(HERE / D15T)),
        ("D15.markups_listing", f"page {D['first']} of {D['last']}, {D['listed']} listings, {len(D['pages'])} notices examined, {len(D['postponed'])} marked postponed",
         f"{MARKUPS} (S20). Match the links to {D15M} (sha256 {sha(HERE / D15M)}). The excluded listing is " + ", ".join(D["omitted"]) + ". The index marks these notices postponed " + ", ".join(D["postponed"]), sha(HERE / MARKUPS)),
        ("D15.markups", f"{len(D['pages'])} pages; {D['m_hits']} hits", f"{D15M} counts \"chip\", \"1705\" and \"location verif\" on notices dated {min(D['pages'], key=lambda r: dt.datetime.strptime(r['date_on_the_page'], '%B %d, %Y'))['date_on_the_page']} through {max(D['pages'], key=lambda r: dt.datetime.strptime(r['date_on_the_page'], '%B %d, %Y'))['date_on_the_page']}. A notice alone does not establish that a meeting took place.", sha(HERE / D15M)),
        ("D15.markups_ctl", f"{len(D['m_bills'])} pages name a bill; " + "; ".join(sorted(set(D["m_bills"]))), f"{D15M}: the control, the bills the same scan finds named on those pages", sha(HERE / D15M)),
        ("D15.hearings_listing", f"page {LISTING['current']} of {LISTING['last']}",
         f"{HEARINGS} (S19). Case-insensitive counts in this page alone are {LISTING['hits']['chip']} for \"chip\", {LISTING['hits']['1705']} for \"1705\" and {LISTING['hits'][LISTING['witness']]} for \"{LISTING['witness']}\". This cannot rule out a hearing on the bill.", hsha),
        ("M.months", str(V["months"]), f"Whole months from referral on {intro} (BILL.actions, {S1705}) to {HEARING_DAY.isoformat()} (H.date, {HEARINGS}, sha256 {hsha}).", s17),
    ]
    for k, f in F.items():
        rec.append((k, str(f["count"]), f"{f['file']}. Federal Register search on {V['fr_day']} (sources.tsv S9–S12). {f['description']}. Count {f['count']}." + (" Other agencies and other wording fall outside this search." if k == "FR.bis_all" else ""), sha(HERE / f["file"])))
    for x in text_record():
        rec.append((x["key"], x["string"], f"Draft wording in build/text_record.tsv, row {x['key']} ({x['texts']}).", text_sha))
    for c in tsv(REC / "crops.tsv"):
        rec.append((f"C.{c['crop'].split('.')[0]}", f"page {c['page_of_the_file']} of {c['file']}, {c['lines_kept']} lines",
                    f"the crop shows whole lines from \"{c['first_line_kept']}\" to \"{c['last_line_kept']}\"; under the highlight: \"{c['words_under_the_highlight']}\"", sha(REC / "crops.tsv")))
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    # The heading describes the referral. The four spoken rows follow the hearing.
    referral = "BILL.actions; BILL.committees; BILL.p1"
    committee_vote = "BILL.related; HR.actions; HR.ordered"
    defense_vote = "ND.bill; ND.version; ND.vote; ND.short_title; ND.sec10301"
    provisions = ("BILL.sec3_3; BILL.sec4a1; ND.sec10303_3; ND.sec10303_2; ND.sec10303_2C; "
                  "ND.sec10304_2; ND.sec10306_a1; ND.time_limits")
    search = "FR.bis_window; FR.bis_all; FR.ctl_rules; FR.ctl_phrase"
    sponsors = "BILL.title; BILL.sponsor; BILL.cosponsors; BILL.update"
    status = "BILL.actions; BILL.after; BILL.update"
    quoted = {}
    passages = {}
    for q in quotes:
        qid = q["id"]
        passages[qid] = "; ".join("S." + key.removeprefix("LH15-") for key in q["sound_ids"].split(" | "))
        quoted[qid] = " ... ".join('"' + span + '"' for span in q["printed_on_the_card"].split(" | "))

    el = [
        ("kicker", "kicker", spec["kicker"], "H.date"),
        ("title.ink", "title", spec["headline"][0][0], "BILL.title; " + referral),
        ("title.accent", "title", spec["headline"][1][0], referral + "; CO.members; CO.cramer"),
    ]
    for i, r in enumerate(spec["rows"], 1):
        qid = r["quote_id"]
        speaker = "CO.cramer" if r["who"].endswith("Cramer") else "H.date"
        support = f"quotes.tsv {qid}; T.{qid}; {passages[qid]}"
        el.append((f"row{i}.who", "row", r["who"], f"quotes.tsv {qid}; T.{qid}; {speaker}"))
        if r.get("when"):
            sequence = "; ".join("T." + line["quote_id"] for line in spec["rows"][:i])
            el.append((f"row{i}.when", "row", r["when"], sequence))
        el.append((f"row{i}.text", "row", quoted[qid], support))
        for j, span in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", span, support))
    ct = spec["count"]
    el.append(("count.head", "count", ct["head"], sponsors))
    for r in J:
        fill_state = "filled, a cosponsor" if r["cosponsor"] == "yes" else "open"
        tick = ", with a tick for the " + r["role"] if r["role"] else ""
        el.append((f"count.mark{r['n']}", "mark", f"({r['name']}, {fill_state}{tick})",
                   f"record/roster_24.tsv row {r['n']}"))
    for i, (label, keys) in enumerate(zip(ct["legend"], ("CO.count", "CO.others", "CO.chair; CO.ranking")), 1):
        el.append((f"count.legend{i}", "count", label, keys))
    el += [
        ("big.rule", "big", "(the accent rule beside the number)", "CO.count"),
        ("big.num", "big", spec["number"], "CO.count; CO.members"),
        ("big.label", "big", spec["number_label"], "CO.count; CO.members; BILL.cosponsors; BILL.update"),
    ]
    timeline = [
        (referral, "BILL.title; " + referral),
        ("HR.ordered", committee_vote),
        ("ND.vote", defense_vote + "; BILL.title; " + provisions),
        ("H.date", "H.date; T.Q2; T.Q4"),
    ]
    for i, p in enumerate(spec["flow"]["points"], 1):
        date_keys, event_keys = timeline[i - 1]
        point = "(a point, accent)" if p.get("accent") else "(a point)"
        el += [(f"flow.{i}.date", "flow", p["date"], date_keys),
               (f"flow.{i}.what", "flow", p["what"], event_keys),
               (f"flow.{i}.point", "flow", point, date_keys)]
    el.append(("note", "note", spec["note"], status + "; " + search))
    for c in spec["crops"]:
        n = c["image"].split(".")[0]
        el.append((f"{n}.picture", "crop", c["image"], "C." + n + "; sources.tsv S8"))
        el += [(f"{n}.highlight1", "highlight", x["words_under_the_highlight"], "C." + n + "; BILL.p1") for x in tsv(REC / "crops.tsv") if x["crop"] == c["image"]]
        el.append((f"{n}.caption", "crop", c["caption"], "BILL.title; BILL.p1; C." + n))
    el += [(f"foot.small{i}", "foot", x, "sources.tsv") for i, x in enumerate(spec["foot_small"], 1)]
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    claims = [
        (1, "CARD", "",
         f"At the Senate Banking Committee's export controls hearing on {V['hearing_day']}, "
         f"Senator {cr['name']} asked Commerce Secretary Howard Lutnick, {quoted['Q1']} "
         'The spelling of "Chip" follows the bill.',
         f"H.date; CO.cramer; BILL.title; quote Q1; T.Q1; {passages['Q1']}"),
        (2, "CARD", "",
         f"Lutnick first answered, {quoted['Q2']} The readings differ on the word or words between the two passages.",
         f"quote Q2; T.Q2; {passages['Q2']}"),
        (3, "CARD", "",
         f"Cramer said the proposal {quoted['Q3']} Later in the exchange, Lutnick said, {quoted['Q4']} "
         "Lutnick then offered to review legislation.",
         f"quote Q3; T.Q3; {passages['Q3']}; quote Q4; T.Q4; {passages['Q4']}; S.L2d"),
        (4, "CARD", "",
         f"On {V['intro_day']}, the Senate referred S. {B['number']} to the Committee on Banking, Housing, and Urban Affairs. "
         f"{cr['name']} appears on that committee's roster. The {V['upd_day']} Senate status file lists "
         f"{len(after)} actions after referral.",
         f"BILL.title; {referral}; CO.members; CO.cramer; BILL.after; BILL.update; C.crop1"),
        (5, "CARD", "",
         f"Senator {B['sponsor_last']} sponsored the {B['title']} (S. {B['number']}). "
         f"The {V['upd_day']} status file lists {V['total_co']} cosponsors. "
         f"Of the {len(J)} Banking Committee members, {len(co)} appear on that list ({V['co_names']}). "
         f"The list includes ranking member {rank['name']} and omits chairman {chair['name']}.",
         f"{sponsors}; CO.members; CO.count; CO.others; CO.chair; CO.ranking"),
        (6, "CARD", "",
         f"On {V['hr_day']}, the House Foreign Affairs Committee ordered a substitute for H.R. {HB['number']} "
         f"reported by a vote of {V['hr_yeas']}–{V['hr_nays']}.",
         committee_vote),
        (7, "CARD", "",
         f"On {V['fr_day']}, a Federal Register search found {F['FR.bis_all']['count']} documents from the "
         f'Bureau of Industry and Security with the exact phrase "location verification" across all dates. '
         f"The June 1 through Dec. 19, 2026 search returned {F['FR.bis_window']['count']}. "
         f"Separate searches returned {F['FR.ctl_rules']['count']} Bureau rules published in November 2026 "
         f"and {F['FR.ctl_phrase']['count']} documents with the phrase across all agencies.",
         search),
        (8, "CARD", "",
         f'H.R. {N["number"]}, the defense bill introduced on {V["nd_intro"]}, included a subtitle named "{N["sub_name"]}". '
         f"On {V['nd_day']}, the House motion to suspend the rules and pass the bill failed "
         f"{N['yeas']}–{N['nays']} on roll call {N['roll']}. Passage required a two-thirds vote.",
         defense_vote),
        (9, "CARD", "",
         f"The two proposals differed on covered chip exports, reexports and in-country transfers abroad. "
         f"Section 4(a)(1) of S. {B['number']} would give the Secretary 180 days from enactment to require "
         'chip security mechanisms that "implement location verification" before those transfers. '
         f"Section 10306(a)(1) of H.R. {N['number']} would give the Under Secretary one year from enactment to require a "
         '"chip security mechanism that enables reliable verification of whether the product has been illegally diverted to destinations of concern" '
         "to the extent consistent with the recommendations under section 10305. "
         'Section 10303(2) lists "ping-based location verification through a trusted landmark server" as one option. '
         'Section 10304(2) says the subtitle does not direct the Under Secretary "to mandate the incorporation of a location verification mechanism on a covered integrated circuit product that requires physical changes to hardware".',
         "BILL.title; ND.bill; ND.version; ND.sec10301; " + provisions),
    ]
    claims += [(f"T{i}", "TEXT", x["texts"], x["sentence"], x["rests_on"]) for i, x in enumerate(text_rows(), 1)]
    write(HERE / "claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], claims)
    print(f"make_record: {len(turns)} turns; {len(co)} of {len(J)} cosponsors ({V['co_names']}); actions after {intro}: {len(after)}; "
          f"House {V['hr_yeas']} to {V['hr_nays']} on {V['hr_day']}; Federal Register {F['FR.bis_window']['count']}; months {V['months']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
