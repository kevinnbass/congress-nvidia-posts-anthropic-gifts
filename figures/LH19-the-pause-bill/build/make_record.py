#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the specs in build/.

    python3 -I -B build/make_record.py

Reads  record/BILLS-119s5493is.htm (S. 5493 as introduced, the Government Publishing Office's HTML text, whole),
       record/BILLS-119s5493is_p9_p18.txt (pages 9 and 18 of its PDF, made by build/make_pages.py),
       record/BILLSTATUS-119s5493.xml and record/BILLSTATUS-119hr10538.xml (the two bills' status files) with
       record/fetch_log.tsv (when they were fetched), record/x_post_2134033302059204714.tsv and
       record/x_post_2134065757109563484.tsv (the two posts), record/lh12_rows_cited.tsv and record/lh7_rows_cited.tsv
       (rows of two published entries, copied letter for letter), record/crops.tsv, build/spec.json, build/text_record.tsv,
       build/text_rows.tsv.
Writes quotes.tsv, record.tsv, elements.tsv, claims.tsv, sources.tsv, record/originals.tsv.
Post retrieval times come from the two matching reader log entries in POST_FETCHES.
"""
import csv, datetime as dt, hashlib, html as H, json, re, sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
BILL, PAGES, PDF = "BILLS-119s5493is.htm", "BILLS-119s5493is_p9_p18.txt", "BILLS-119s5493is.pdf"
STATUS, HR = "BILLSTATUS-119s5493.xml", "BILLSTATUS-119hr10538.xml"
XS, XV = "x_post_2134033302059204714.tsv", "x_post_2134065757109563484.tsv"
LH12, LH7 = "lh12_rows_cited.tsv", "lh7_rows_cited.tsv"
DIG_STATUS_SHA = "527a1b8170fbfdc9a34a27efcd24f854695e93a588027f693d62d7b1c95800e2"
MONTHS = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
# X_MANIFEST.tsv, successful requests, columns address (last component), sha256, utc.
# The reader log and the raw replies are outside this entry. Each one-row table
# carries both identifiers used here. The two posts have separate fetch times.
POST_FETCHES = {
    ("2134033302059204714", "abe237663e47a284efff64ccc376eed1eb09bdee44398a6cf33b82b1f12f7ae5"): "2026-12-19T21:44:54Z",
    ("2134065757109563484", "a3ad2e63e043a45817779d70fb6706c9e8ec82a01c660578c708e4bd6fafe120"): "2026-12-19T07:09:44Z",
}
# Each pattern matches one passage of the HTML bill after whitespace is joined.
PASSAGES = [
    ("B.title", r"This Act may be cited as the ``(?P<title>Ban Artificial Superintelligence Act of 2026)''\."),
    ("B.intro", r"IN THE SENATE OF THE UNITED STATES (?P<intro>September 23, 2026) Mr\. Sanders introduced the following bill; which was read twice and referred to the (?P<committee>Committee on Commerce, Science, and Transportation)"),
    ("B.s3_aais", r"the term ``advanced artificial intelligence system'' means an artificial intelligence system that is trained on computing power greater than or equal to"),
    ("B.s3_asi", r"\(2\) Artificial superintelligence\.--The term ``artificial superintelligence'' means an artificial intelligence system that exhibits, or can easily be modified to exhibit, either of the following capabilities: "
                 r"\(A\) The artificial intelligence system exceeds human cognitive performance and capabilities across most domains or tasks, including those related to decision making, learning, and adaptive behavior\. "
                 r"\(B\) The artificial intelligence system has sufficient capabilities to plan and execute the destruction or disempowerment of humanity, including by overthrowing or undermining the Federal Government\."),
    ("B.s3_department", r"\(3\) Department\.--The term ``Department'' means the Department of Artificial Intelligence established by section 4\."),
    ("B.s3_pause", r"\(4\) Mandatory pause\.--The term ``mandatory pause'' means, with respect to an artificial intelligence system, that the artificial intelligence system may not be trained, modified, or fine-tuned, including through recursive self-improvement, except to remove superintelligence precursor characteristics or to render inoperative the covered artificial intelligence system\."),
    ("B.s3_secretary", r"\(5\) Secretary\.--The term ``Secretary'' means the Secretary of Artificial Intelligence\."),
    ("B.s4a", r"\(a\) In General\.--There is an executive department of the United States to be known as the ``Department of Artificial Intelligence''\."),
    ("B.s5", r"There is a Secretary of Artificial Intelligence, who is the head of the Department and is appointed by the President, by and with the advice and consent of the Senate\."),
    ("B.s8a1", r"\(a\) In General\.--During the period set forth in subsection \(b\)-- \(1\) each advanced artificial intelligence system shall be subject to a mandatory pause; and"),
    ("B.s8a2", r"\(2\) no unreleased advanced artificial intelligence system may be deployed during this period\."),
    ("B.s8b", r"\(b\) Period\.--The period set forth in this subsection is the period beginning on the date of the enactment of this Act and ending on the date on which the Secretary determines that-- \(1\) the Department is fully staffed; and \(2\) the Department has promulgated the rules described in subsection \(c\)\."),
    ("B.s8c", r"\(c\) Rules Described\.--The rules described in this subsection are rules that the Secretary determines are clear and ensure safe and secure development and deployment of artificial intelligence\. Such rules shall include the following:"),
    ("B.s9a", r"\(a\) Prohibition on Artificial Superintelligence\.--No person may develop, deploy \(either internally or externally\), acquire, possess, fund, import, or transfer artificial superintelligence or artificial intelligence systems that display one or more superintelligence precursor characteristics"),
    ("B.s9d1", r"\(1\) Limitation\.--No person may deploy, release, import, or transfer an advanced artificial intelligence system before receiving a pre-deployment approval from the Department\."),
    ("B.s10a", r"\(a\) In General\.--The Secretary shall take such actions as may be necessary to ensure that any artificial intelligence system that the Secretary identifies as exhibiting superintelligence precursor characteristics is immediately subject to a mandatory pause and sequestered from the internet\."),
    ("B.s15a", r"\(a\) Coordination\.--The Secretary of Artificial Intelligence, in coordination with the Secretary of State shall pursue international agreements and allied coordination to prevent the development of artificial superintelligence\."),
    ("B.s15b", r"\(b\) Policy\.--It shall be the policy of the United States to prevent the development of artificial superintelligence globally, which may include export controls on artificial intelligence computing infrastructure\."),
]
WHERE = {
    "B.title": "section 1", "B.intro": "the head of the bill",
    "B.s3_aais": "section 3(1)(A), excerpt ending before the numerical threshold",
    "B.s3_asi": "section 3(2)", "B.s3_department": "section 3(3)",
    "B.s3_pause": "section 3(4)", "B.s3_secretary": "section 3(5)",
    "B.s4a": "section 4(a)", "B.s5": "section 5, first sentence",
    "B.s8a1": "section 8(a), opening and (a)(1)", "B.s8a2": "section 8(a)(2)",
    "B.s8b": "section 8(b)", "B.s8c": "section 8(c), opening before the list",
    "B.s9a": "section 9(a), excerpt ending before the clause on reconstruction",
    "B.s10a": "section 10(a)",
    "B.s9d1": "section 9(d)(1)", "B.s15a": "section 15(a)", "B.s15b": "section 15(b)",
}
COUNTRIES = ("Afghanistan Albania Algeria Andorra Angola Antigua Argentina Armenia Australia Austria Azerbaijan Bahamas Bahrain Bangladesh Barbados Belarus "
             "Belgium Belize Benin Bhutan Bolivia Bosnia Botswana Brazil Brunei Bulgaria Burkina Burundi Cambodia Cameroon Canada Canadian Chad Chile China Chinese "
             "Colombia Comoros Congo Croatia Cuba Cyprus Czech Czechia Denmark Djibouti Dominica Dominican Ecuador Egypt Salvador Eritrea Estonia Eswatini Ethiopia "
             "Fiji Finland France French Gabon Gambia Georgia Germany German Ghana Greece Grenada Guatemala Guinea Guyana Haiti Honduras Hungary Iceland India Indian "
             "Indonesia Iran Iraq Ireland Israel Italy Jamaica Japan Japanese Jordan Kazakhstan Kenya Kiribati Korea Korean Kosovo Kuwait Kyrgyzstan Laos Latvia Lebanon "
             "Lesotho Liberia Libya Liechtenstein Lithuania Luxembourg Madagascar Malawi Malaysia Maldives Mali Malta Marshall Mauritania Mauritius Mexico Micronesia "
             "Moldova Monaco Mongolia Montenegro Morocco Mozambique Myanmar Namibia Nauru Nepal Netherlands Zealand Nicaragua Niger Nigeria Macedonia Norway Oman "
             "Pakistan Palau Palestine Panama Papua Paraguay Peru Philippines Poland Portugal Qatar Romania Russia Russian Rwanda Samoa Marino Saudi Senegal Serbia "
             "Seychelles Sierra Singapore Slovakia Slovenia Solomon Somalia Spain Sri Sudan Suriname Sweden Switzerland Syria Taiwan Tajikistan Tanzania Thailand "
             "Timor Togo Tonga Trinidad Tunisia Turkey Turkmenistan Tuvalu Uganda Ukraine Emirates Kingdom Britain British Uruguay Uzbekistan Vanuatu Vatican "
             "Venezuela Vietnam Yemen Zambia Zimbabwe PRC Beijing Taiwan Moscow Tehran").split()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def write(path, cols, rows):
    out = ["\t".join(cols)]
    for r in rows:
        vals = [str(r.get(c, "")) for c in cols]
        assert all("\t" not in v and "\n" not in v for v in vals), vals
        out.append("\t".join(vals))
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")


def bill_text():
    raw = (REC / BILL).read_text(encoding="utf-8")
    body = H.unescape(re.search(r"<pre>(.*)</pre>", raw, re.S).group(1))
    return re.sub(r"\s+", " ", body).strip()


def section(n, text=None):
    t = text or bill_text()
    a = t.index(f"SEC. {n}. ")
    m = re.search(r"SEC\. %d\. |<all>" % (n + 1), t[a:])
    return t[a:a + m.start()].strip()


def pdf_text():
    """The held pages 9 and 18 of the PDF, joined: line numbers at the head of a line and the page's furniture taken out,
    a word broken over a line joined, small capitals joined (C OORDINATION)."""
    lines = []
    for ln in (REC / PAGES).read_text(encoding="utf-8").split("\n"):
        m = re.match(r"\s*(\d{1,2})\s+(\S.*)$", ln)
        if m: lines.append(m.group(2).strip())
    t = " ".join(lines)
    t = re.sub(r"(\w)- (\w)", r"\1\2", t)
    return re.sub(r"\s+", " ", t)


def passages():
    t = bill_text(); out = {}
    for key, pat in PASSAGES:
        hits = list(re.finditer(pat, t))
        assert len(hits) == 1, f"{key}: {len(hits)} places in the bill"
        out[key] = {"sentence": hits[0].group(0), "groups": hits[0].groupdict()}
    return out


def post(name):
    r = tsv(REC / name)
    assert len(r) == 1
    r = r[0]; r["text"] = json.loads(r["text_as_returned_json"])
    r["fetched_utc"] = POST_FETCHES[r["id"], r["reader_answer_sha256"]]
    assert r["posted_utc"] <= r["fetched_utc"], "post retrieval precedes the post"
    return r


def sentences_of(text):
    """Prose sentences of the two written posts. The checklist is preserved in the full text."""
    prose = [line.strip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("- ")]
    return [s for line in prose for s in re.split(r"(?<=[.?!])\s+(?=[A-Z])", line) if s]


def cosponsors(path):
    """The cosponsors a status file lists: the items under bill/cosponsors (none if the element is not there)."""
    b = ET.parse(path).getroot().find("bill")
    cs = b.find("cosponsors")
    return [] if cs is None else [i.findtext("fullName") for i in cs.findall("item")]


def status(path):
    b = ET.parse(path).getroot().find("bill")
    sp = b.find("sponsors").findall("item")
    rel = [(i.findtext("type"), i.findtext("number"), i.findtext("relationshipDetails/item/type")) for i in b.find("relatedBills").findall("item")]
    return {"number": b.findtext("type") + " " + b.findtext("number"), "update": b.findtext("updateDate"), "intro": b.findtext("introducedDate"),
            "sponsors": [s.findtext("fullName") for s in sp], "cosponsors": cosponsors(path), "related": rel,
            "referred": [(c.findtext("name"), c.findtext("activities/item/name"), c.findtext("activities/item/date")) for c in b.find("committees").findall("item")]}


def fetched(name):
    return next(r for r in tsv(REC / "fetch_log.tsv") if r["file"] == name)


def countries_named(text):
    """Distinct whole-word matches in the search list, with United States counted separately."""
    found = sorted(set(COUNTRIES).intersection(re.findall(r"\b\w+\b", text)))
    return found, len(re.findall(r"\bUnited States\b", text))


def day(iso):
    d = dt.date.fromisoformat(iso[:10])
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


def weekday(iso_utc, central=False):
    t = dt.datetime.strptime(iso_utc, "%Y-%m-%dT%H:%M:%SZ")
    if central: t -= dt.timedelta(hours=6)
    return t.strftime("%A")


def counts():
    t = bill_text(); P = passages()
    s15 = section(15, t)
    body15 = re.sub(r"\(\w\) [A-Z][a-z]+\.--", "", s15.split("POLICY. ", 1)[1])
    n15 = len(re.findall(r"\.(?=\s|$)", body15))
    s3 = section(3, t)
    term = "artificial intelligence computing infrastructure"
    found, us = countries_named(t)
    sanders = post(XS)["text"]
    found_c, _ = countries_named(sentences_of(sanders)[0])
    vh = post(XV)["text"]
    billword = re.compile(r"\b(bill|act|S\. ?\d+|H\.R\. ?\d+)\b", re.I)
    S, R = status(REC / STATUS), status(REC / HR)
    return {"t": t, "P": P, "n15": n15, "s15": s15, "term_s3": s3.count(term), "term_all": t.count(term), "aais_s3": s3.count("``advanced artificial intelligence system'' means"),
            "countries": found, "us": us, "control_countries": found_c,
            "commerce": len(re.findall(r"\bCommerce\b", t)), "doc": t.count("Department of Commerce"), "committee_commerce": t.count("Committee on Commerce, Science, and Transportation"),
            "chip": len(re.findall(r"\bchips?\b", t, re.I)), "semi": len(re.findall(r"semiconductor", t, re.I)), "lab": len(re.findall(r"\blab(s|oratory|oratories)?\b", t, re.I)),
            "doai": t.count("Department of Artificial Intelligence"), "export": t.count("export controls"),
            "vh_bill": len(billword.findall(vh)), "s_bill": len(billword.findall(sanders)),
            "control_title": len(billword.findall(P["B.title"]["groups"]["title"])),
            "control_bill": len(billword.findall(P["B.title"]["sentence"])), "S": S, "R": R}


def resolved_spec():
    C = counts(); S, R = C["S"], C["R"]; xs, xv = post(XS), post(XV)
    assert ("HR", R["number"].split()[1], "Identical bill") in S["related"], "the House file is not the bill's identical companion"
    v = {"bill": "S. " + S["number"].split()[1], "cos": str(len(S["cosponsors"])), "short_title": C["P"]["B.title"]["groups"]["title"],
         "hr_bill": "H.R. " + R["number"].split()[1], "hr_cos": str(len(R["cosponsors"])), "intro_day": day(S["intro"]), "update_day": day(S["update"]),
         "hr_update_day": day(R["update"]), "fetched_day": day(fetched(STATUS)["utc"]), "s_day": day(xs["posted_utc"]), "v_day": day(xv["posted_utc"]),
         "s_text": sentences_of(xs["text"])[-1], "v_text": sentences_of(xv["text"])[-1]}
    spec = json.loads((HERE / "build" / "spec.json").read_text(encoding="utf-8"))
    def fill(x):
        if isinstance(x, str):
            for k, val in v.items(): x = x.replace("{" + k + "}", val)
            return x
        if isinstance(x, list): return [fill(y) for y in x]
        if isinstance(x, dict): return {k: fill(y) for k, y in x.items()}
        return x
    out = fill(spec)
    assert not re.search(r"\{[a-z_]+\}", json.dumps(out)), "a name in the spec is not filled"
    return out


def quoted(t):
    return re.findall(r'"([^"]+)"', t.replace("[[", "").replace("]]", ""))


def highlights(t):
    return re.findall(r"\[\[(.*?)\]\]", t)


def main():
    C = counts(); P = C["P"]; S, R = C["S"], C["R"]; xs, xv = post(XS), post(XV); spec = resolved_spec()
    bsha, ssha, hsha, xssha, xvsha = sha(REC / BILL), sha(REC / STATUS), sha(REC / HR), sha(REC / XS), sha(REC / XV)
    rows = []
    add = lambda k, val, basis, s="": rows.append({"key": k, "value": val, "basis": basis, "read_from_sha256": s})
    # the posts
    assert xs["posted_utc"] < xv["posted_utc"], "the two written posts are out of order"
    for key, x, name, digest, source in (("X.s", xs, XS, xssha, "S1"), ("X.v", xv, XV, xvsha, "S2")):
        prose = sentences_of(x["text"])
        first, last = prose[0], prose[-1]
        assert x["text"].strip().startswith(first) and x["text"].strip().endswith(last)
        add(key + ".text", last, f'record/{name}, column text_as_returned_json, the last sentence of the written post: "{last}"', digest)
        if key == "X.s":
            add(key + ".first", first, f'record/{name}, column text_as_returned_json, the first sentence before the checklist: "{first}"', digest)
        add(key + ".utc", x["posted_utc"], f'record/{name}, column created_at_as_given: "{x["created_at_as_given"]}", author @{x["author_handle"]}', digest)
        add(key + ".fetched", x["fetched_utc"],
            f'sources.tsv {source}. Reader log UTC from build/make_record.py POST_FETCHES, matched by id and reader_answer_sha256 in record/{name}. The hash identifies the held post table.', digest)
    # quotes.tsv: the two posts' sentences as printed
    write(HERE / "quotes.tsv", ["id", "speaker", "address", "posted_utc", "whole_text_as_returned", "printed_on_the_card", "where_in_the_post"],
          [{"id": "X.s", "speaker": "Sen. Bernie Sanders", "address": xs["address"], "posted_utc": xs["posted_utc"], "whole_text_as_returned": xs["text_as_returned_json"],
            "printed_on_the_card": sentences_of(xs["text"])[-1], "where_in_the_post": "the last sentence of the post"},
           {"id": "X.v", "speaker": "Sen. Chris Van Hollen", "address": xv["address"], "posted_utc": xv["posted_utc"], "whole_text_as_returned": xv["text_as_returned_json"],
            "printed_on_the_card": sentences_of(xv["text"])[-1], "where_in_the_post": "the last sentence of the post"}])
    posted = [q["posted_utc"] for q in tsv(HERE / "quotes.tsv")]
    days = [weekday(stamp, central) for central in (False, True) for stamp in posted]
    add("N.friday", "; ".join(days),
        "Computed from X.s.utc and X.v.utc (sources.tsv S1 and S2), in that order in UTC and again in Central time (UTC less 6 hours). "
        "The hash identifies quotes.tsv, which holds both timestamps in posted_utc, rows X.s and X.v.", sha(HERE / "quotes.tsv"))
    lh12 = {r["key"]: r for r in tsv(REC / LH12)}
    add("N.thursday", dt.date.fromisoformat(lh12["H.date"]["value"]).strftime("%A"),
        f"Weekday calculated from H.date in record/{LH12} (sources.tsv S8, row LH12.H.date).", sha(REC / LH12))
    for suffix, name, senator, count, digest in (("s", XS, "Sanders", C["s_bill"], xssha), ("vh", XV, "Van Hollen", C["vh_bill"], xvsha)):
        add("N.no_bill_in_" + suffix, str(count),
            f"Case-insensitive count of the words bill or act and the patterns S. or H.R. followed by a number in Senator {senator}'s written post (record/{name}). "
            f"The same search finds Act {C['control_title']} time in the short title and {C['control_bill']} times in the full section 1 sentence (B.title).", digest)
    # the bill
    for key, _ in PASSAGES:
        g = P[key]["groups"]
        add(key, "; ".join(g.values()) if g else WHERE[key], f'record/{BILL}, {WHERE[key]}: "{P[key]["sentence"]}"', bsha)
    add("N.s15_sentences", str(C["n15"]), f'counted: the sentences of section 15 of record/{BILL}, its heading "SEC. 15. INTERNATIONAL COORDINATION AND POLICY." and the captions of (a) and (b) aside (a sentence ends at a full stop before a space or the end)', bsha)
    add("N.undefined", f'{C["term_s3"]}; {C["term_all"]}; {C["aais_s3"]}', f'counted in record/{BILL}: "artificial intelligence computing infrastructure" stands {C["term_s3"]} times in section 3 (the definitions) and {C["term_all"]} time in the bill (section 15(b)); control: the definition "``advanced artificial intelligence system\'\' means" stands {C["aais_s3"]} time in section 3', bsha)
    repeated = sorted(w for w, n in Counter(COUNTRIES).items() if n > 1)
    add("N.countries", f'{len(C["countries"])}; {C["us"]}; {", ".join(C["control_countries"])}',
        f'In record/{BILL}, {len(C["countries"])} distinct whole-word matches from build/make_record.py COUNTRIES, a case-sensitive list of '
        f'{len(COUNTRIES)} search terms ({len(set(COUNTRIES))} distinct, repeated term: {", ".join(repeated)}). '
        f'The list includes country names, name fragments, adjectives, cities and an abbreviation. A separate count finds "United States" {C["us"]} times with this capitalization. '
        f'The same list matches {", ".join(C["control_countries"])} in the first sentence of the Sanders post (X.s.first).', bsha)
    add("N.commerce", f'{C["commerce"]}; {C["committee_commerce"]}; {C["doc"]}; {C["chip"]}; {C["semi"]}; {C["lab"]}; {C["doai"]}; {C["export"]}',
        f'counted in record/{BILL}: the word Commerce {C["commerce"]} time, in the name of the "Committee on Commerce, Science, and Transportation" ({C["committee_commerce"]}); "Department of Commerce" {C["doc"]}; chip or chips {C["chip"]}; semiconductor {C["semi"]}; lab, labs, laboratory or laboratories {C["lab"]}; control: "Department of Artificial Intelligence" {C["doai"]}, "export controls" {C["export"]}', bsha)
    # the cross-check with the PDF
    pt = pdf_text()
    compared = ["(1) " + P["B.s8a1"]["sentence"].split("(1) ", 1)[1]]
    compared.extend(P[k]["sentence"].split("--", 1)[1] for k in ("B.s15a", "B.s15b"))
    add("B.pdf_same", "yes" if all(part in pt for part in compared) else "no",
        f"Comparison of section 8(a)(1) and the text of 15(a) and 15(b) after the headings (B.s8a1, B.s15a, B.s15b) with the PDF text on pages 9 and 18 (record/{PAGES}). "
        "Line numbers are omitted and words split across lines are joined. The comparison excludes section 3 and its numerical threshold.", sha(REC / PAGES))
    # the status files
    fs, fh = fetched(STATUS), fetched(HR)
    add("ST.cosponsors", str(len(S["cosponsors"])), f"counted: the items under cosponsors in record/{STATUS} (the element is not in the file); control: the same reading of record/{HR} finds {len(R['cosponsors'])} (row HR.cosponsors)", ssha)
    add("ST.update", S["update"], f"record/{STATUS}, field updateDate", ssha)
    add("ST.intro", S["intro"], f"record/{STATUS}, field introducedDate", ssha)
    add("ST.sponsor", "; ".join(S["sponsors"]), f"record/{STATUS}, the one item under sponsors", ssha)
    add("ST.referred", "; ".join(" ".join(x) for x in S["referred"]), f"record/{STATUS}, committees: the committee's name, its activity and the activity's date", ssha)
    add("ST.related", "; ".join(" ".join(x) for x in S["related"]), f"record/{STATUS}, relatedBills: type, number, relationship", ssha)
    add("ST.fetched", fs["utc"], f"record/fetch_log.tsv: {fs['address']}, http {fs['http']}, sha256 {fs['sha256']}", sha(REC / "fetch_log.tsv"))
    add("ST.same", "yes" if ssha == DIG_STATUS_SHA else "no", f"compared: the sha256 of record/{STATUS} with the copy the dig D12 saved from the same address on 2026-12-19T20:31:50Z ({DIG_STATUS_SHA})", ssha)
    add("HR.cosponsors", str(len(R["cosponsors"])), f"counted: the items under cosponsors in record/{HR}, the House companion's status file", hsha)
    add("HR.update", R["update"], f"record/{HR}, field updateDate", hsha)
    add("HR.sponsor", "; ".join(R["sponsors"]), f"record/{HR}, the one item under sponsors; updateDate {R['update']}; introducedDate {R['intro']}", hsha)
    add("HR.fetched", fh["utc"], f"record/fetch_log.tsv: {fh['address']}, http {fh['http']}, sha256 {fh['sha256']}", sha(REC / "fetch_log.tsv"))
    # crops
    for c in tsv(REC / "crops.tsv"):
        k = "C." + c["crop"].replace(".png", "")
        add(k, c["crop"], f'record/{PDF}, page {c["page_of_the_file"]} of the file, {c["lines_kept"]} lines from "{c["first_line_kept"]}" to "{c["last_line_kept"]}"; under the tint: "{c["words_under_the_tint"]}" (record/crops.tsv)', sha(HERE / c["crop"]))
    # rows cited from two published entries, copied letter for letter
    for name, pre, source in ((LH12, "LH12.", "S8"), (LH7, "LH7.", "S9")):
        for r in tsv(REC / name):
            basis = f'From {r["cited_from"]}, row {r["key"]} (this entry, sources.tsv {source}, record/{name}). Original basis: {r["basis"]}'
            digest = r["read_from_sha256"]
            if not digest:
                basis += f". The cited row has an empty hash field. This row gives the hash of record/{name}, the held copy."
                digest = sha(REC / name)
            add(pre + r["key"], r["value"], basis, digest)
    # the texts' own words
    text_table = HERE / "build" / "text_record.tsv"
    text_digest = sha(text_table)
    for w in tsv(text_table):
        add(w["key"], w["string"], f"Author's wording in build/text_record.tsv, row {w['key']} ({w['texts']}).", text_digest)
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rows)
    rec = {r["key"]: r for r in rows}
    # elements.tsv
    el = [{"element_id": "kicker", "part": "kicker", "text": spec["kicker"], "rests_on": "B.title; B.intro; ST.intro; ST.sponsor"},
          {"element_id": "title.ink", "part": "title", "text": spec["headline"][0][0], "rests_on": "X.s.utc; X.v.utc; X.s.text; X.v.text"},
          {"element_id": "title.accent", "part": "title", "text": spec["headline"][1][0], "rests_on": "B.title; N.no_bill_in_s; N.no_bill_in_vh; X.s.text; X.v.text"}]
    for i, r in enumerate(spec["rows"], 1):
        key = "X.s" if i == 1 else "X.v"
        el += [{"element_id": f"row{i}.who", "part": "row", "text": r["who"], "rests_on": f"quotes.tsv {key}"},
               {"element_id": f"row{i}.when", "part": "row", "text": r["when"], "rests_on": f"{key}.utc"},
               {"element_id": f"row{i}.text", "part": "row", "text": r["text"], "rests_on": f"{key}.text; quotes.tsv {key}"}]
        if r.get("note"): el.append({"element_id": f"row{i}.note", "part": "row", "text": r["note"], "rests_on": f"{key}.text: the last sentence of the post"})
    for i, f in enumerate(spec["flow"], 1):
        keys = "B.s8a1; B.s3_aais; C.crop1" if i == 1 else "B.s15a; B.s15b; B.s3_asi; B.s3_secretary; C.crop2"
        el += [{"element_id": f"flow{i}.head", "part": "flow", "text": f["head"], "rests_on": keys},
               {"element_id": f"flow{i}.said", "part": "flow", "text": f["said"].replace("[[", "").replace("]]", ""), "rests_on": keys}]
        el += [{"element_id": f"flow{i}.highlight{j}", "part": "highlight", "text": h, "rests_on": keys + ": the wording highlighted in this column"} for j, h in enumerate(highlights(f["said"]), 1)]
        if f.get("small"): el.append({"element_id": f"flow{i}.small", "part": "flow", "text": f["small"], "rests_on": "B.s8a1; B.s8a2; B.s8b; B.s8c; B.s3_pause; B.s3_department; B.s3_secretary; B.s4a; B.s5"})
        el += [{"element_id": f"flow{i}.picture", "part": "crop", "text": f["crop"], "rests_on": "C." + f["crop"][:-4]},
               {"element_id": f"flow{i}.crop_highlight", "part": "highlight", "text": next(c["words_under_the_tint"] for c in tsv(REC / "crops.tsv") if c["crop"] == f["crop"]), "rests_on": "C." + f["crop"][:-4]},
               {"element_id": f"flow{i}.caption", "part": "crop", "text": f["caption"], "rests_on": "C." + f["crop"][:-4]}]
    el += [{"element_id": "flow.arrow", "part": "flow", "text": spec["arrow"], "rests_on": "(a mark: the flow from the first column to the second)"},
           {"element_id": "big.rule", "part": "big", "text": "(the accent rule beside the number)", "rests_on": "ST.cosponsors"},
           {"element_id": "big.num", "part": "big", "text": spec["number"], "rests_on": "ST.cosponsors"},
           {"element_id": "big.label", "part": "big", "text": spec["number_label"], "rests_on": "ST.cosponsors; ST.sponsor; B.intro; ST.fetched; ST.update"},
           {"element_id": "big.bound", "part": "big", "text": spec["bound"], "rests_on": "ST.related; HR.cosponsors; HR.update; HR.fetched"}]
    el += [{"element_id": f"foot.small{i}", "part": "foot", "text": x, "rests_on": "sources.tsv S1 to S7; ST.fetched; HR.fetched; X.s.utc; X.v.utc; B.title"} for i, x in enumerate(spec["foot_small"], 1)]
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)
    # claims.tsv: the card's sentences, then the TEXT rows
    card = [
        (f'On {day(xs["posted_utc"])}, Senator Bernie Sanders ended a written post with "{rec["X.s.text"]["value"]}" Senator Chris Van Hollen later ended a written post with "{rec["X.v.text"]["value"]}"', "X.s.text; X.s.utc; X.v.text; X.v.utc; N.friday"),
        (f'Senator Sanders introduced S. 5493, the {P["B.title"]["groups"]["title"]}, on {day(S["intro"])}. Neither written post names this bill.', "B.title; B.intro; ST.sponsor; ST.intro; X.s.text; X.v.text; N.no_bill_in_s; N.no_bill_in_vh"),
        ("Section 8(a) would pause each advanced AI system and bar deployment of unreleased advanced AI systems during the pause. Section 3(4) bars training, modification and fine-tuning except to remove superintelligence precursor characteristics or disable the system.", "B.s8a1; B.s8a2; B.s3_aais; B.s3_pause; C.crop1"),
        ("Under section 8(b) the pause would run from enactment until the day the AI Secretary determines that the Department of Artificial Intelligence is fully staffed and has issued the required rules.", "B.s8b; B.s8c; B.s3_secretary; B.s3_department; B.s4a; B.s5"),
        ("Under section 15(a) the US Secretary of Artificial Intelligence must work with the Secretary of State to pursue international agreements and allied coordination to prevent the development of artificial superintelligence.", "B.s15a; B.s3_asi; B.s3_secretary"),
        ("Under section 15(b) US policy to prevent the development of artificial superintelligence globally may include export controls on AI computing infrastructure.", "B.s15b; N.undefined; C.crop2"),
        (f'The Senate status file updated {day(S["update"])} and fetched {day(fs["utc"])} lists Senator Sanders as sponsor and {len(S["cosponsors"])} cosponsors for S. 5493.', "ST.sponsor; ST.cosponsors; ST.update; ST.fetched"),
        (f'The House status file updated {day(R["update"])} and fetched {day(fh["utc"])} lists {len(R["cosponsors"])} cosponsors for the companion, H.R. {R["number"].split()[1]}.', "ST.related; HR.cosponsors; HR.update; HR.fetched")]
    cl = [{"n": str(i), "where": "CARD", "texts": "", "sentence": s, "rests_on": r} for i, (s, r) in enumerate(card, 1)]
    cl += [{"n": f"T{i}", "where": "TEXT", "texts": x["texts"], "sentence": x["sentence"], "rests_on": x["rests_on"]} for i, x in enumerate(tsv(HERE / "build" / "text_rows.tsv"), 1)]
    write(HERE / "claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], cl)
    # sources.tsv and record/originals.tsv
    src = [("S1", f"Senator Bernie Sanders's written post on X, id {xs['id']}, created_at {xs['created_at_as_given']}. One-row table made by build/make_x_post_table.py from the FxTwitter reply (sha256 {xs['reader_answer_sha256']}). Retrieval time from the reader log, as recorded in build/make_record.py POST_FETCHES. The reply itself is outside this entry.", xs["address"], xs["posted_utc"][:10], xs["fetched_utc"], f"record/{XS}"),
           ("S2", f"Senator Chris Van Hollen's written post on X, id {xv['id']}, created_at {xv['created_at_as_given']}. One-row table held unchanged from the published entry LH12-lutnick-hearing-one-day-apart of this repository (FxTwitter reply sha256 {xv['reader_answer_sha256']}). Retrieval time from the reader log, as recorded in build/make_record.py POST_FETCHES. The reply itself is outside this entry.", xv["address"], xv["posted_utc"][:10], xv["fetched_utc"], f"record/{XV}"),
           ("S3", "S. 5493, 119th Congress, Ban Artificial Superintelligence Act of 2026, as introduced in the Senate (the Government Publishing Office's HTML text, whole), saved by a dig of Dec. 19, 2026", "https://www.govinfo.gov/content/pkg/BILLS-119s5493is/html/BILLS-119s5493is.htm", "2026-09-23", "2026-12-19T20:31:51Z", f"record/{BILL}"),
           ("S4", "S. 5493 as introduced, the Government Publishing Office's PDF (19 pages, held whole), from the shared store of saved pages (page adj-tripwirec-377); pages 9 and 18 give the crops", "https://www.govinfo.gov/content/pkg/BILLS-119s5493is/pdf/BILLS-119s5493is.pdf", "2026-09-23", "2026-11-26T18:40:52Z", f"record/{PDF}"),
           ("S5", "The status file of S. 5493 (bill status, Government Publishing Office bulk data), fetched again for this entry; the same bytes as the dig's copy of the same day", fs["address"], S["update"][:10], fs["utc"], f"record/{STATUS}"),
           ("S6", "The Government Publishing Office status file of H.R. 10538, the House companion. The Senate status file calls it an identical bill. The House count on the card also serves as the control for the Senate count.", fh["address"], R["update"][:10], fh["utc"], f"record/{HR}"),
           ("S7", "The fetch log of the two status files (utc, address, http, sha256, file)", "", "2026-12-19", fs["utc"], "record/fetch_log.tsv"),
           ("S8", "Five rows from LH12 in this repository. The held table contains the hearing date, three lines from Senator Van Hollen and the committee caption text introducing a chart in turn 195. The source was read from the local copy at the linked commit.", "https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts/blob/6167c7d85839a6aaf6d5b7f6d8ac7d3d42432479/figures/LH12-lutnick-hearing-one-day-apart/record.tsv", "2026-12-19", "", f"record/{LH12}"),
           ("S9", "Two rows from LH7 in this repository on Public Law 119-74, the paragraph on the Bureau of Industry and Security. The source was read from the local copy at the linked commit.", "https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts/blob/6167c7d85839a6aaf6d5b7f6d8ac7d3d42432479/figures/LH7-lutnick-hearing-what-congress-gave/record.tsv", "2026-12-19", "", f"record/{LH7}")]
    write(HERE / "sources.tsv", ["source_id", "what", "public_address", "day_of_the_source", "fetched_utc", "sha256_of_the_saved_copy_read", "held_here"],
          [{"source_id": a, "what": b, "public_address": c, "day_of_the_source": d, "fetched_utc": e, "sha256_of_the_saved_copy_read": sha(HERE / f), "held_here": f} for a, b, c, d, e, f in src])
    orig = [(BILL, "https://www.govinfo.gov/content/pkg/BILLS-119s5493is/html/BILLS-119s5493is.htm"), (PDF, "https://www.govinfo.gov/content/pkg/BILLS-119s5493is/pdf/BILLS-119s5493is.pdf"),
            (PAGES, "https://www.govinfo.gov/content/pkg/BILLS-119s5493is/pdf/BILLS-119s5493is.pdf"), (STATUS, fs["address"]), (HR, fh["address"])]
    write(REC / "originals.tsv", ["file", "sha256", "address"], [{"file": f, "sha256": sha(REC / f), "address": a} for f, a in orig])
    print(f"make_record: {len(rows)} rows of record.tsv; {len(el)} elements; {len(card)} CARD rows and {len(cl) - len(card)} TEXT rows; cosponsors {len(S['cosponsors'])} (control {len(R['cosponsors'])})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
