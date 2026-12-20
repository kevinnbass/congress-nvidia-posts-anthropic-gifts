#!/usr/bin/env python3
"""Build the hearing rows from the Senate index and membership page, captions and short webcast readings."""
import csv
from datetime import datetime
import hashlib
import html
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CAPTIONS = "record/committee_captions_lines.tsv"
INDEX = "record/banking_hearings.html"
SOUND = "record/hearing_sound.tsv"
SITE = "https://www.banking.senate.gov/hearings"
LINK = SITE + "/oversight-of-u-s-export-controls"
SOURCE_FIELDS = ("source_id", "what", "public_address", "day_of_the_source", "fetched_utc",
                 "sha256_of_the_saved_copy_read", "held_here")
FIELDS = ("key", "value", "basis", "read_from_sha256", "source_id", "pdf_page", "quote")
TURN_FIELDS = ("turn", "start", "end", "speaker", "label_as_captioned", "text")
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST":"SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN":"SEN. VAN HOLLEN"}


def write(path, fields, rows):
    lines = ["\t".join(fields)]
    for row in rows:
        if len(row) != len(fields) or any(re.search(r"[\t\n\r]",cell) for cell in row):
            raise ValueError("Incomplete row in " + path.name)
        lines.append("\t".join(row))
    path.write_text("\n".join(lines)+"\n", encoding="utf-8")


def committee_turns():
    # The webcast track has one literal text field per caption. Quotation
    # marks can open in one caption and close in another.
    with (ROOT/CAPTIONS).open(encoding="utf-8",newline="") as f:
        lines = list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    turns = []
    for n,(clock,segment,words) in enumerate(lines,1):
        if not segment.endswith(".vtt") or any(c in words for c in "\t\r\n"):
            raise ValueError(f"Caption boundary at line {n}")
        match = LABEL.match(words.strip())
        if match:
            label = match[1].strip()
            turns.append(dict(turn=len(turns)+1,start=clock[:8],speaker=FIX.get(label,label),
                              label_as_captioned=label,parts=[],first=n))
            words = match[2]
        if not turns:
            raise ValueError("The opening caption needs a speaker label")
        row = turns[-1]
        row["end"],row["last"] = clock[:8],n
        if words.strip():
            row["parts"].append(words.strip())
    for row in turns:
        row["text"] = " ".join(row.pop("parts"))
    return lines,turns


def hearing():
    page = (ROOT/INDEX).read_text(encoding="utf-8")
    visible = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.S|re.I)
    visible = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", visible)).split())
    title = "Oversight of U.S. Export Controls"
    witness = "Howard Lutnick, Secretary, Department of Commerce"
    pattern = (r"(\d{1,2} [A-Za-z]{3} \d{4}) Hearing " + re.escape(title)
               + r".{0,450}?The Honorable " + re.escape(witness))
    day, = re.findall(pattern,visible)
    if LINK+"/" not in page:
        raise ValueError("Hearing link absent")
    return datetime.strptime(day,"%d %b %Y").date().isoformat(),title,witness


def words(text):
    return " ".join(re.findall(r"[a-z]+(?:'[a-z]+)*",text.lower().replace("’", "'")))


def readings(lines,turns):
    with (ROOT/SOUND).open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f,delimiter="\t",quoting=csv.QUOTE_NONE))
    for r in rows:
        t = turns[int(r["turn"])-1]
        a,*b = map(int,r["caption_lines"].split("–"))
        z = b[0] if b else a
        if t["speaker"]!=r["speaker"] or not t["first"]<=a<=z<=t["last"]:
            raise ValueError("Speaker or caption range for "+r["id"])
        span = " "+words(r["as_heard"])+" "
        for column in ("long_1","long_2","short_1","short_2"):
            if not span.strip() or span not in " "+words(r[column])+" ":
                raise ValueError("The passage differs in "+r["id"]+" "+column)
        captions = words(" ".join(line[2] for line in lines[a-1:z]))
        # All four readings include a word absent from the committee question.
        match = span.replace(" just majority ", " majority ") if r["id"]=="LH21-B1" else span
        if match not in " "+captions+" ":
            raise ValueError("Caption wording for "+r["id"])
    return rows


def main():
    day,title,witness = hearing()
    lines,turns = committee_turns()
    question,answer,context = readings(lines,turns)
    britt,lutnick = turns[int(question["turn"])-1],turns[int(answer["turn"])-1]
    if (britt["speaker"],lutnick["speaker"]) != ("SEN. BRITT","SEC. LUTNICK") or (
            britt["turn"]+1!=lutnick["turn"] or answer["turn"]!=context["turn"]):
        raise ValueError("The question and reply must be consecutive")
    inputs = [
        ("S11","Senate Banking Committee webcast captions, one physical line per caption with the webcast clock.",
         LINK,day,"",CAPTIONS),
        ("S12","Senate Banking Committee hearings index, first page. The listing gives the date, title and witness.",
         SITE,"2026-12-19","2026-12-19T22:00:50Z",INDEX),
        ("S13","Short excerpts of four readings of the same committee webcast by gemini-3.8-flash. "
         "The long columns cover the clip from 02:14:30 to 02:15:12 and the short columns the overlapping clip from 02:14:48 to 02:15:12. "
         "Each clip had two readings. The second long response returned text in an incomplete structure. "
         "Its words remain legible. Speaker labels come from S11. The clock marks clip bounds, not exact speech times.",
         LINK,"2026-12-19","",SOUND),
        ("S14","Senate Banking Committee membership page. Member names and party labels on the day of the saved page.",
         "https://www.banking.senate.gov/about/membership/","","2026-12-19T20:14:23Z","record/banking_membership.html")]
    digests = {key:hashlib.sha256((ROOT/file).read_bytes()).hexdigest() for key,*_,file in inputs}
    sources = [(*info,digests[info[0]],name) for *info,name in inputs]
    records = []

    def add(key,value,source,basis,quote=""):
        records.append((key,value,basis,digests[source],source,"",quote))

    add("H.date",day,"S12",f'S12, first page. The listing for "{title}" names {witness}.')
    for key,t,note in (
        ("H.britt",britt,"The chair called on Senator Britt in turn 396. Britt asked about adding a company to the Entity List in turn 397 and restated the process in turn 401."),
        ("H.lutnick",lutnick,"Britt asked about committee membership in turn 403. In turn 404 the Secretary described a role for career staff.")):
        add(key,t["label_as_captioned"],"S11",
            f'S11, lines {t["first"]}–{t["last"]}, turn {t["turn"]} in record/turns.tsv. {note}')
    for key,r,note in (
        ("H.question",question,"The question contrasts unanimity with majority rule. The excerpt begins after the disputed article. All four readings include a word the captions omit before majority rules."),
        ("H.answer",answer,"The opening substantive answer, after the hesitation or repeated word in some readings. The reply continues in the same turn."),
        ("H.context",context,"Later in that reply, after a reference to the outcome. The Secretary described a lack of personal involvement. The wording before and after the excerpt varies.")):
        q = r["as_heard"]
        add(key,q,"S13",f'S13, {r["id"]}. S11, caption lines {r["caption_lines"]}, turn {r["turn"]}. {note}',q)

    # The captions assign some speakers more than one turn in an exchange.
    naming = {}
    name_hits = 0
    for turn in turns:
        speaker = turn["speaker"]
        if not speaker.startswith(("SEN. ", "CHAIR ")):
            continue
        matches = [str(n) for n in range(turn["first"], turn["last"] + 1)
                   if re.search(r"\bMEGASPEED\b", lines[n-1][2], re.I)]
        if matches:
            name_hits += len(matches)
            naming.setdefault(speaker, []).append(f'{turn["turn"]} ({", ".join(matches)})')
    n_turns = sum(len(entries) for entries in naming.values())
    locations = " ".join(f'{speaker} {", ".join(entries)}.' for speaker, entries in naming.items())
    add("H.megaspeed",
        f"Megaspeed appears in {n_turns} caption turns attributed to senators, including Chair Scott.",
        "S11",
        f"S11, {name_hits} matching caption lines. The count includes possessives and counts each turn once. "
        "It includes opening remarks and excludes the Secretary. Several turns may belong to a single exchange. "
        "Line 2381 labels turn 195 SEN. VAN SHOTTEN. The speaker column in record/turns.tsv groups that turn "
        "with Van Hollen, as in the surrounding turns 193 and 197. "
        "Each speaker is followed by turn numbers with the matching S11 line numbers in parentheses. " + locations)

    def caption_span(first, last):
        return f'turns {first}–{last}, lines {turns[first-1]["first"]}–{turns[last-1]["last"]}'

    add("H.career",
        "Lutnick told Senator Britt that career staff serve on the interagency committee and decide together.",
        "S11",
        f"S11, {caption_span(397, 398)}. Britt asked about adding a company to the Entity List. "
        f"Lutnick described the committee. In {caption_span(401, 402)}, Britt restated the group’s role "
        "and Lutnick also mentioned forwarding the matter to a committee. The sequence is unclear. "
        f"In {caption_span(403, 404)}, Britt asked about membership. Lutnick described career staff "
        "serving on the committee and making a decision together. This caption summary does not establish "
        "the employment status of every representative.")
    add("H.kim",
        "Lutnick agreed with Senator Kim that Commerce could have initiated committee action before September 9.",
        "S11",
        f"S11, {caption_span(446, 449)}. Kim raised the ability of member departments to request additions. "
        "Lutnick confirmed that Commerce belonged to the committee. "
        f"After discussing Megaspeed in {caption_span(450, 451)}, Kim asked about earlier action by Commerce "
        f"and Lutnick agreed ({caption_span(452, 453)}). The question gives no year for September 9. "
        f"In {caption_span(454, 455)}, Kim alleged a choice to wait. The reply breaks off. "
        "The exchange supplies no date of a proposal, circulation or vote.")


    roster = (ROOT/"record/banking_membership.html").read_text(encoding="utf-8").splitlines()
    names = ["Mike Rounds Republican - South Dakota", "Jack Reed Democrat - Rhode Island",
             "Katie Britt Republican - Alabama"]
    at = []
    for name in names:
        hits = [i for i,text in enumerate(roster,1)
                if name in " ".join(html.unescape(re.sub("<[^>]*>", " ", text)).split())]
        if len(hits) != 1:
            raise ValueError(name)
        at.append(hits[0])
    add("H.parties", "Mike Rounds and Katie Britt are Republicans. Jack Reed is a Democrat.", "S14",
        f"S14, Mike Rounds on line {at[0]}, Jack Reed on line {at[1]} and Katie Britt on line {at[2]}. "
        "Compare the speaker labels in the captions at turns 83, 109 and 397. "
        "The first two speakers both addressed Megaspeed before Britt asked about the committee.")
    note = turns[365]
    if note["speaker"] != "SEC. LUTNICK" or "SEPTEMBER 9, 2026" not in note["text"]:
        raise ValueError("Committee turn 366")
    add("H.recommendation", "Lutnick dated the first agency recommendation to September 9, 2026.", "S11",
        "S11, turn 366, caption lines 3684–3690. The Secretary gave this account of a recommendation. "
        "The statement does not establish when a formal proposal reached the chair or went to all member agencies.")

    with (ROOT/"record/turns.tsv").open("w",encoding="utf-8",newline="") as f:
        w = csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(TURN_FIELDS)
        w.writerows([r[field] for field in TURN_FIELDS] for r in turns)
    write(ROOT/"hearing_sources.tsv",SOURCE_FIELDS,sources)
    write(ROOT/"hearing_record.tsv",FIELDS,records)
    print(f"{len(lines)} captions, {len(turns)} turns, {len(sources)} hearing sources, {len(records)} hearing rows")


if __name__=="__main__":
    main()
