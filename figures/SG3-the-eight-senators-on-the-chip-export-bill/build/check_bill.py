"""Recount the S.6088 roster and compare the two requests from the included record, offline."""
import csv
import hashlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / "record" / "bill"
# The two private-sector originals are identified by their full-file hashes in
# statements.tsv. Only their own passages, names and links appear here.
FIXED = {
    "originals.tsv": "d9960400fca1aac49c7266858e552ca9fb264de463df11375c30768eed532359",
    "letter.tsv": "e3c9e09781a1a54614ffe0e4ccde085649059651683c8f8b1505cf796ce8bc7d",
    "statements.tsv": "97e8ff5278acac13353465a04d4881c1515499f95ed1140b93899a414179c4b6",
    "amodei_request.txt": "2b845e6a1c29d6a8ea5873b71a1cd96ec3a11de7a53f206beaf746d40d20afe0",
    "actions.tsv": "6ed242ba14c2665e8bf884ea462a2a0d934de96c618f7d048a201ec4213c41b0",
    "proposals.tsv": "4ff0bbb072ed274b85a51412207b54f5842933e127389efeeec9070f6e447890",
    "CARD_ROSTER.tsv": "28ba7df64ed7f3e7c1dd42c58ccc01f27b3a08ca6d1fc417c2e17659f4c74eb6",
    "BILL_AMENDMENTS.tsv": "9e4e9bbaaeab90297d695505c0b04212ccc8ad7268dc15166090ce590f54a4d0",
    "amendments.tsv": "c1992341ec7f9e67d30eacf2b8f6e54ca9ae5c896a321f0a694328ff2d579d95",
}


class Mismatch(ValueError):
    """An identified difference in the record."""


def need(condition, item):
    if not condition:
        raise Mismatch(item)


def table(data, name):
    rows = list(csv.DictReader(data.decode("utf-8").splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE))
    need(rows and all(None not in r and all(r.values()) for r in rows), name + " has missing cells")
    return rows


def index(rows, key):
    result = {r[key]: r for r in rows}
    need(len(rows) == len(result), "Duplicate " + key)
    return result


def compact(text):
    return " ".join(text.split())


def block(source, first, last):
    return compact(" ".join(source.split("\n")[first - 1:last]))


def cited(row, source):
    return all(row[f] == source[f] for f in ("address", "accessed_utc", "sha256"))


def originals(rows):
    sources = index(rows, "source")
    need(len(index(rows, "file")) == 12, "Government file list")
    docs = {}
    for key, r in sources.items():
        data = (ROOT / r["file"]).read_bytes()
        need(len(data) == int(r["bytes"]) and hashlib.sha256(data).hexdigest() == r["sha256"], r["file"])
        need(r["address"].endswith("/" + r["file"]) and r["capture_utc"][:10] == r["accessed_utc"], key)
        docs[key] = data.decode("utf-8")
    return sources, docs


def procedure(docs):
    bill = docs["engrossed"]
    need("S. 6088 Engrossed in Senate" in bill and "119th Congress" in bill, "Bill number")
    need("Export Controls Modernization Act of 2026" in block(bill, 51, 54), "Short title")
    date = "Passed the Senate December 20 (legislative day, December 19), 2026."
    need(block(bill, 2207, 2208) == date, "Calendar and legislative dates")
    need("Saturday, December 19, 2026" in block(docs["intro"], 3, 3), "Issue date")
    floor = docs["floor"]
    pieces = floor.split('<div class="docnum">')
    def business(number):
        parts = [p for p in pieces if f'/senate-bill/{number}"' in p]
        need(len(parts) == 1, "Floor entry for S." + str(number))
        return compact(parts[0])

    chip, defense = business(6088), business(4784)
    heading = floor.split('/senate-bill/6088"')[0].rsplit("<h2", 1)[-1].split("</h2>")[0]
    need("Legislative Business (Sunday, December 20)" in heading, "Floor date")
    need("(Sen. Cotton)" in chip and "Introduced in the Senate" in chip
         and "passed without amendment by Unanimous Consent." in chip, "Consent")
    record = block(docs["passage"], 14, 33)
    need(record.count("Mr. CURTIS. Mr. President, I ask unanimous consent") == 2
         and "immediate consideration of S. 6088" in record and "Without objection, it is so ordered." in record
         and "was read the third time, and passed" in record, "Senate proceedings")
    votes = re.compile(r"Record Vote Number|roll_call_vote|Rollcall Vote No\.|Yea-Nay Vote|yeas \d+", re.I)
    other = block(docs["separate_vote"], 49, 65)
    need(votes.search(defense) and "56 - 42" in defense and "vote=00340" in defense
         and "cloture on the motion to proceed" in defense and votes.search(other)
         and "S. 4784" in other and "Rollcall Vote No. 340" in other, "Control vote on S.4784")
    need(not votes.search(chip) and not votes.search(record), "Roll call attached to S.6088")
    extra = docs["additional"]
    need("added as a cosponsor of S. 6061" in extra and "Mr. Crapo" in extra and "6088" not in extra,
         "Separate additional cosponsor item")
    need("shall require a license" in block(bill, 64, 73)
         and "semiconductor manufacturing equipment" in block(bill, 341, 351)
         and "seek to secure agreements" in block(bill, 406, 416)
         and "illegally diverted" in block(bill, 960, 978)
         and "feasible and appropriate" in block(bill, 960, 978), "Policy subjects in S.6088")


def identities(docs):
    people = {}
    for member in ET.fromstring(docs["senators"]).findall("member"):
        key = member.findtext("bioguide_id")
        name = member.findtext("first_name") + " " + member.findtext("last_name")
        line = "<member_full>" + member.findtext("member_full") + "</member_full>"
        number = docs["senators"].split(line, 1)[0].count("\n") + 1
        people[key] = (name, "Senate", member.findtext("party"), member.findtext("state"),
                       "senators", "member_full line " + str(number))
    for member in ET.fromstring(docs["house"]).findall(".//member-info"):
        key = member.findtext("bioguideID")
        if key:
            people[key] = (member.findtext("official-name"), "House", member.findtext("party"),
                           member.find("state").get("postal-code"), "house", "member-info/bioguideID=" + key)
    return people


def roster(rows, letter, docs, sources):
    people = identities(docs)
    bill = [r for r in rows if r["document"] == "S.6088"]
    recipients = [r for r in rows if r["document"] == "FY2027 NDAA letter"]
    need(len(index(rows, "bioguide")) == 12 and len(bill) == 8 and len(recipients) == 4, "Comparison sizes")
    for r in rows:
        name, chamber, party, state, source, loc = people[r["bioguide"]]
        need((name, chamber, party, state, loc) == tuple(r[k] for k in
             ("member_name", "chamber", "party", "state", "identity_locator")), "Directory row " + name)
        need((r["identity_url"], r["identity_sha256"]) ==
             (sources[source]["address"], sources[source]["sha256"]), "Directory reference " + name)
    intro = block(docs["intro"], 61, 68)
    names = re.findall(r"\b(?:Mr|Ms|Mrs)\. ([A-Za-z]+)", intro.split("S. 6088.")[0])
    need(intro.startswith("By Mr. COTTON") and "S. 6088. A bill" in intro and len(names) == len(bill),
         "Printed introduction")
    for i, (name, row) in enumerate(zip(names, bill)):
        candidates = [k for k, v in people.items() if v[1] == "Senate" and v[0].split()[-1].lower() == name.lower()]
        need(candidates == [row["bioguide"]] and row["member_key"] == name.lower(), "Introduction name " + name)
        need(row["role"] == ("sponsor" if i == 0 else "original cosponsor")
             and row["calendar_date"] == "2026-12-20" and row["role_locator"] == "S6822 lines 61-68",
             "Introduction role " + name)
        need(row["role_url"] == sources["intro"]["address"] and row["role_sha256"] == sources["intro"]["sha256"],
             "Introduction reference")
    sponsors = index(bill, "bioguide")
    to = index([r for r in letter if r["kind"] == "Direct addressee"], "key")
    cc = index([r for r in letter if r["kind"] == "Copy"], "key")
    signed = index([r for r in letter if r["kind"] == "Signer"], "key")
    need(len(index(letter, "key")) == 18 and len(to) == 4 and len(cc) == 9
         and set(signed) == {"ITI", "CCIA", "CTA", "TIA", "USCIB"}, "Letter groups")
    for row in recipients:
        key = row["bioguide"]
        need(key in to and key not in cc, "Direct addressee")
        x = to[key]
        need(row["role"] == "direct addressee, " + x["role"] and row["role_locator"] == x["locator"]
             and row["role_url"] == x["address"] and row["role_sha256"] == x["sha256"]
             and row["calendar_date"] == x["date"], "Letter role " + key)
    for key in to.keys() | cc.keys():
        n = people[key][0].split()
        nick = "Chuck" if key == "S000148" else n[0]
        need((to.get(key) or cc[key])["name"] == nick + " " + n[-1], "Letter name " + key)
    overlap = cc.keys() & sponsors.keys()
    need({cc[k]["name"] for k in overlap} == {"Chuck Schumer", "Elizabeth Warren"}, "Copy overlap")
    return sponsors


def proposals(rows, statements, raw, docs, sources):
    pieces = index(statements, "item")
    opening = pieces["letter_open"]["passage"]
    closing = pieces["letter_close"]["passage"]
    need("urge you to reject the addition" in opening and "Senate manager’s package" in opening
         and "urge you to reject inclusion" in closing and "NDAA" in closing, "Associations’ request")
    sentence = ET.fromstring("<sentence>" + raw + "</sentence>")
    links = [(a.text, a.get("href")) for a in sentence.findall("a")]
    request = "".join(sentence.itertext())
    need(request == pieces["essay_request"]["passage"] and "I urge Congress to pass" in request
         and "as part of the National Defense Authorization Act" in request
         and "Anthropic’s CEO" in pieces["essay_role"]["passage"], "Essay request and role")
    pairs = re.findall(r"(Chip Security|AI OVERWATCH|MATCH) Act \(S\.Amdt\. (\d+)\)", opening)
    need(len(links) == len(pairs) == len(rows) == 3, "Proposal count")
    targets = {"Chip Security": ("3447", 744, 744), "AI OVERWATCH": ("6875", 56, 57), "MATCH": ("8170", 338, 339)}
    for r, (label, number) in zip(rows, pairs):
        num, start, end = targets[label]
        xml = "hr" + num
        hr = ET.fromstring(docs[xml]).find("bill")
        need(r["letter_amendment"] == "S.Amdt." + number and label + " Act" in closing
             and r["letter_sha256"] == pieces["letter_open"]["sha256"], "Amendment named in letter")
        need((hr.findtext("type"), hr.findtext("congress"), hr.findtext("number")) == ("HR", "119", num)
             and hr.findtext("title") == r["house_title"] == label + " Act"
             and r["house_bill"] == "H.R." + num and r["house_status_source"] == xml
             and r["house_status_sha256"] == sources[xml]["sha256"], "House bill " + num)
        position = int(r["essay_link_order"])
        need(1 <= position <= 3 and links[position-1] == (label, hr.findtext("legislationUrl"))
             == (r["essay_link_text"], r["essay_link_address"])
             and r["essay_sha256"] == pieces["essay_request"]["sha256"], "Essay link " + num)
        need(block(docs["engrossed"], start, end) == r["s6088_heading"]
             and r["s6088_sha256"] == sources["engrossed"]["sha256"], "Separate Senate section")
    return {n for _, n in pairs}


def amendments(rows, matches, numbers, sponsors, docs, sources, letter):
    bill = ET.fromstring(docs["ndaa"]).find("bill")
    need(bill.findtext("number") == "4784" and bill.findtext("congress") == "119"
         and bill.findtext("title") == "National Defense Authorization Act for Fiscal Year 2027", "Defense bill")
    expected = {}
    for a in bill.findall("amendments/amendment"):
        number = a.findtext("number")
        if number not in numbers:
            continue
        need(a.findtext("type") == "SAMDT" and a.findtext("amendedBill/number") == "4784", "Amendment identity")
        sponsor = a.findall("sponsors/item")
        others = a.findall("cosponsors/item")
        need(len(sponsor) == 1 and len(others) == int(a.findtext("cosponsors/count"))
             == int(a.findtext("cosponsors/countIncludingWithdrawnCosponsors")), "Amendment counts")
        for person in sponsor + others:
            key = ("S.Amdt." + number, person.findtext("bioguideId"))
            need(key not in expected, "Duplicate member on one amendment")
            if person in others:
                need(person.findtext("isOriginalCosponsor") == "True", "Original cosponsorship")
                role, date = "original cosponsor", person.findtext("sponsorshipDate")
            else:
                role, date = "sponsor", a.findtext("submittedDate")[:10]
            need(date < "2026-09-01", "Role before September")
            expected[key] = (person.findtext("fullName"), role, date)
    actual = {(r["amendment"], r["bioguide"]): (r["name"], r["role"], r["date"]) for r in rows}
    need(expected == actual and len(actual) == len(rows) == 25, "All amendment roles")
    earlier = {person for _, person in actual}
    need(len(earlier) == 22 and sponsors.keys() <= earlier, "Overlap in both directions")
    matched = {(r["earlier_amendment"], r["bioguide"]): r for r in matches}
    need(matched.keys() == {k for k in actual if k[1] in sponsors}
         and len(matched) == len(matches) == 11, "Every link to the S.6088 roster")
    lines = docs["ndaa"].split("\n")
    for r in rows:
        key = r["bioguide"]
        line = int(r["locator"].split()[-1])
        start = lines.index("        <number>" + r["amendment"].split(".")[-1] + "</number>")
        stop = lines.index("      </amendment>", start)
        need(start < line-1 < stop, "Wrong amendment block")
        need(lines[line-1].strip() == "<fullName>" + r["name"] + "</fullName>"
             and lines[line-2].strip() == "<bioguideId>" + key + "</bioguideId>", "Amendment locator")
        need(r["amended_bill"] == "S.4784" and cited(r, sources["ndaa"])
             and r["introduction_sha256"] == sources["intro"]["sha256"], "Amendment source")
        need(r["s6088_role"] == sponsors.get(key, {}).get("role", "Outside the introduction"), "Roster inclusion")
        if key in sponsors:
            link, member = matched[r["amendment"], key], sponsors[key]
            need((link["earlier_role"], link["earlier_date"], link["amendment_locator"]) ==
                 (r["role"], r["date"], r["locator"]) and link["member_name"] == member["member_name"]
                 and link["s6088_role"] == member["role"], "Earlier and later roles")
            for field, source in [("amendment", sources["ndaa"]), ("introduction", sources["intro"]), ("letter", letter)]:
                need(link[field + "_sha256"] == source["sha256"] and link[field + "_url"] == source["address"],
                     "Linked source " + field)
    return len(earlier)


def reject(reason, function, *args):
    try:
        function(*args)
    except Mismatch as error:
        need(str(error) == reason, f"Expected {reason}, found {error}")
        return
    raise Mismatch("A changed example passed " + function.__name__)


def main():
    need(len(sys.argv) == 1, "Run without arguments")
    data = {name: (ROOT / name).read_bytes() for name in FIXED}
    tables = {k[:-4]: table(b, k) for k, b in data.items() if k.endswith(".tsv")}
    sources, docs = originals(tables["originals"])
    actions = tables["actions"]
    need(len(index(actions, "item")) == 12 and all(cited(r, sources[r["source"]]) for r in actions), "Action references")
    procedure(docs)
    names, letter = tables["CARD_ROSTER"], tables["letter"]
    statements = tables["statements"]
    for r in statements:
        need(r["date"] == {"letter": "2026-09-03", "essay": "2026-11"}[r["source"]], "Statement date")
    opening = index(statements, "item")["letter_open"]
    need(all(cited(r, opening) and r["date"] == opening["date"] for r in letter), "Letter source")
    bill = roster(names, letter, docs, sources)
    raw = data["amodei_request.txt"].decode("utf-8")
    links = tables["proposals"]
    numbers = proposals(links, statements, raw, docs, sources)
    earlier, crosswalk = tables["amendments"], tables["BILL_AMENDMENTS"]
    n = amendments(earlier, crosswalk, numbers, bill, docs, sources, opening)
    for name, digest in FIXED.items():
        need(hashlib.sha256(data[name]).hexdigest() == digest, "Changed copy of " + name)

    # Each change must fail a specific comparison even without the file hashes.
    floor = docs["floor"].split("\n")
    floor[756] += " Yea-Nay Vote."
    reject("Roll call attached to S.6088", procedure, dict(docs, floor="\n".join(floor)))
    wrong_day = docs["engrossed"].replace("Passed the Senate December 20", "Passed the Senate December 19")
    reject("Calendar and legislative dates", procedure, dict(docs, engrossed=wrong_day))
    wrong_role = [dict(names[0], role="original cosponsor")] + names[1:]
    reject("Introduction role COTTON", roster, wrong_role, letter, docs, sources)
    switch = {"W000437": "Copy", "S000148": "Direct addressee"}
    swapped = [dict(r, kind=switch.get(r["key"], r["kind"])) for r in letter]
    reject("Direct addressee", roster, names, swapped, docs, sources)
    reject("All amendment roles", amendments, earlier[:-1], crosswalk, numbers, bill, docs, sources, opening)
    reject("Every link to the S.6088 roster", amendments, earlier, crosswalk[:-1], numbers, bill, docs, sources, opening)
    changed = [dict(links[0], essay_link_address=links[1]["essay_link_address"])] + links[1:]
    reject("Essay link 3447", proposals, changed, statements, raw, docs, sources)
    print("The Senate passed S.6088 by unanimous consent on Dec. 20, 2026 (legislative day Dec. 19), with no roll-call tally.")
    print(f"The {len(bill)} senators have {len(crosswalk)} matches among {len(earlier)} earlier amendment roles for {n} senators.")
    print(f"The letter lists 4 direct addressees, 9 copies and 5 signers. The essay links to {len(links)} House bills.")
    print(f"PASS — {len(sources)} government files, retained passages and 7 changed examples checked offline.")


if __name__ == "__main__":
    try:
        main()
    except (Mismatch, OSError, ET.ParseError, KeyError, IndexError, ValueError) as error:
        raise SystemExit(f"Bill check failed — {error}") from error
