#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the two specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026),
       record/sound_reading_of_record_1.tsv (the lines as read against the sound of the committee's webcast; row LH5-L1),
       record/Lutnick-Testimony-12-17-26.txt (the text build/make_pages.py made from the written testimony),
       record/crops.tsv (what the two crops show), record/x_post_2133762518409470302.tsv (Senator Kim's post),
       record/member_kim.tsv (the senator's party and state), build/spec.json and build/quotes_spec.tsv.
Writes record/turns.tsv, quotes.tsv, record.tsv, elements.tsv, claims.tsv.
Every number is read here from a held text by its sentence; nothing is typed.
"""
import csv, datetime as dt, hashlib, json, re, sys
from pathlib import Path
from zoneinfo import ZoneInfo
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
TEST = "Lutnick-Testimony-12-17-26"
SOUND_ID = "LH5-L1"
POST = "record/x_post_2133762518409470302.tsv"
# the written testimony: key, the sentence as the file prints it (white space aside), and where its numbers stand
PASSAGES = [
    ("P.personal", r"National security is personal to me\."),
    ("P.658", r"On September (?P<p_day>11), (?P<p_year>2001), terrorists murdered (?P<p658>658) of my friends and colleagues at my old firm Cantor Fitzgerald\."),
    ("P.brother", r"My brother Gary was killed; he was (?P<p36>36)\."),
    ("P.floors", r"My old firm was located on the (?P<p101>101)st-(?P<p105>105)th floors of One World Trade Center, above where the first plane hit\."),
    ("P.alive", r"I am alive because I was taking my oldest son to his first day of kindergarten\."),
    ("P.ran", r"And, I was standing at the doorway of One World Trade Center, grabbing people and asking what floor they were on, and when Tower 2 collapsed, I ran for my life\."),
    ("P.funerals", r"There were (?P<f658>658) funerals over the next (?P<f45>45) days\."),
    ("P.quietly", r"So, I will not sit quietly while I am called soft on national security\. Not now\. Not ever\."),
]
# the reading against the sound (row LH5-L1): key and the sentence as it stands in the column as_heard
HEARD = [
    ("S.personal", r"National security is personal to me\."),
    ("S.658", r"On September 11, 2001, terrorists murdered (?P<s658>658) of my friends and colleagues at my old firm, Cantor Fitzgerald\."),
    ("S.brother", r"My brother, Gary, was killed\. He was (?P<s36>36)\."),
    ("S.floors", r"My old firm was located on the (?P<s101>101)st to the (?P<s105>105)th floors of the World Trade Center, above where the first planes hit\."),
    ("S.ran", r"And I ran\.$"),
]
# the committee's captions of the Secretary's opening turn: what they carry after the reading of the sound ends
CAPTIONED = [
    ("C.funerals", r"THERE WERE SIX HUNDRED 58 FUNERALS OVER THE NEXT (?P<c40>40) DAYS"),
    ("C.quietly", r"I WILL NOT SIT QUIETLY WHILE I AM CALLED SOFT ON NATIONAL SECURITY\. I WON'T DO IT NOW, AND I WILL NOT DO IT EVER\."),
]
SWORN = "RAISE YOUR RIGHT HAND TO SWEAR YOU IN"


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


def passages():
    """Each passage found in the held text of the testimony: key -> (file, page of the file, sentence, numbers)."""
    pages = (REC / (TEST + ".txt")).read_text(encoding="utf-8").split("\f")
    flat, starts = "", []
    for p in pages:
        f = " ".join(p.split()).replace("’", "'"); starts.append(len(flat)); flat += f + " "
    out = {}
    for key, pat in PASSAGES:
        m = re.search(pat, flat)
        assert m, f"{key}: the sentence is not in record/{TEST}.txt"
        page = max(i for i, s in enumerate(starts) if s <= m.start()) + 1
        out[key] = {"file": "record/" + TEST + ".txt", "page": page, "sentence": m.group(0), "numbers": m.groupdict()}
    return out


def heard_row():
    return next(r for r in tsv(REC / "sound_reading_of_record_1.tsv") if r["id"] == SOUND_ID)


def heard():
    """Each sentence found in the reading against the sound, row LH5-L1."""
    text = heard_row()["as_heard"]
    out = {}
    for key, pat in HEARD:
        m = re.search(pat, text)
        assert m, f"{key}: the sentence is not in the sound reading {SOUND_ID}"
        out[key] = {"sentence": m.group(0), "numbers": m.groupdict()}
    return out


def unsettled():
    """The words the reading of the sound leaves unsettled, as its column names them."""
    return re.findall(r'"([^"]+)"', heard_row()["not_settled_by_the_sound"])


def opening(turns):
    sworn = next(t for t in turns if SWORN in t["text"])
    nxt = next(t for t in turns if t["turn"] == sworn["turn"] + 1)
    return sworn, nxt


def captioned(turn):
    out = {}
    for key, pat in CAPTIONED:
        m = re.search(pat, turn["text"])
        assert m, f"{key}: not in the captions of turn {turn['turn']}"
        out[key] = {"sentence": m.group(0), "numbers": m.groupdict()}
    return out


def post():
    r = tsv(HERE / POST)[0]
    text = json.loads(r["text_as_returned_json"]).replace("’", "'")
    sents = re.findall(r"[^.!?]+[.!?]", text)
    utc = dt.datetime.strptime(r["posted_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    east = utc.astimezone(ZoneInfo("America/New_York"))
    return {"row": r, "text": text, "sentences": [s.strip() for s in sents], "eastern": east}


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def party(ps):
    p, s = ps.split("-")
    return f"{p}-{s[0]}.{s[1]}."


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:      # as the committee's lines are read: csv's own quoting
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    P = passages(); S = heard()
    N = {k: v for d in (P, S) for p in d.values() for k, v in p["numbers"].items()}
    sworn, op = opening(turns)
    C = captioned(op)
    N.update({k: v for p in C.values() for k, v in p["numbers"].items()})
    X = post()
    M = tsv(REC / "member_kim.tsv")[0]
    crops = tsv(REC / "crops.tsv")
    hr = heard_row()
    spec = json.loads((HERE / "build" / "spec.json").read_text())

    quotes = []
    for q in tsv(HERE / "build" / "quotes_spec.tsv"):
        cap = norm(q["caption_words"])
        turn = next(t for t in turns if cap in norm(t["text"]))
        quotes.append({"id": q["id"], "speaker": q["speaker"], "turn": turn["turn"], "turn_start": turn["start"], "turn_end": turn["end"],
                       "turn_after_the_witness_is_sworn": "yes" if turn["turn"] == sworn["turn"] + 1 else "no", "committee_captions": cap,
                       "sound_reading": hr["as_heard"], "sound_differs_from_the_committee_track": hr["differs_from_the_committee_track"],
                       "not_settled_by_the_sound": hr["not_settled_by_the_sound"], "sound_readings": hr["readings"],
                       "printed_on_the_card": q["printed_on_the_card"], "printed_in_the_text": q["printed_in_the_text"],
                       "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    k2 = X["sentences"][1]
    quotes.append({"id": "K1", "speaker": "Sen. Andy Kim", "turn": "", "turn_start": "", "turn_end": "", "turn_after_the_witness_is_sworn": "",
                   "committee_captions": "", "sound_reading": "", "sound_differs_from_the_committee_track": "", "not_settled_by_the_sound": "",
                   "sound_readings": "", "printed_on_the_card": k2 + " | don't care about our national security", "printed_in_the_text": "",
                   "kept_out_of_the_quotation": "the post's first sentence: " + X["sentences"][0]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)

    capsha = sha(REC / "committee_captions_lines.tsv"); soundsha = sha(REC / "sound_reading_of_record_1.tsv")
    def prow(key, value, note=""):
        p = P[key]
        return (key, value, f"{p['file']}, page {p['page']} of the file: \"{p['sentence']}\"" + (" " + note if note else ""), sha(HERE / p["file"]))
    def srow(key, value, note=""):
        return (key, value, f"record/sound_reading_of_record_1.tsv, row {SOUND_ID}, as_heard: \"{S[key]['sentence']}\"" + (" " + note if note else ""), soundsha)
    def crow(key, value, note=""):
        return (key, value, f"the committee's captions, turn {op['turn']} ({op['speaker']}), uncorrected, not read against the sound: \"{C[key]['sentence']}\"" + (" " + note if note else ""), capsha)
    idx = sworn["text"].find("SECRETARY LUTNICK")
    rec = [
        ("H.date", "2026-12-17", "the hearing's date", ""),
        ("H.sworn", "yes", f"turn {sworn['turn']} ({sworn['speaker']}, webcast {sworn['start']}), as captioned: \"{sworn['text'][max(0, idx):]}\"", capsha),
        ("T.opening", f"turn {op['turn']}", f"the turn right after the swearing-in, turn {op['turn']} ({op['speaker']}, webcast {op['start']} to {op['end']}), opens: \"{op['text'][:160]}\"", capsha),
        srow("S.personal", "the title's quotation"),
        srow("S.658", N["s658"], "(the sound leaves the date's form unsettled; the card does not print it)"),
        srow("S.brother", N["s36"]),
        srow("S.floors", f"{N['s101']}; {N['s105']}"),
        srow("S.ran", "the last sentence of the reading"),
        ("S.unsettled", "; ".join(unsettled()), f"record/sound_reading_of_record_1.tsv, row {SOUND_ID}, not_settled_by_the_sound: the words the card does not print", soundsha),
        ("S.quietly", "no" if "QUIETLY" not in norm(hr["as_heard"]) else "yes", f"whether the reading of the sound, row {SOUND_ID}, carries the words \"sit quietly\" (control: the written testimony carries them, row P.quietly)", soundsha),
        prow("P.personal", "the crop's first sentence"),
        prow("P.658", f"{N['p658']}; September {N['p_day']}, {N['p_year']}"),
        prow("P.brother", N["p36"]),
        prow("P.floors", f"{N['p101']}; {N['p105']}"),
        prow("P.alive", "the written form"),
        prow("P.ran", "the written form"),
        prow("P.funerals", f"{N['f658']}; {N['f45']}"),
        prow("P.quietly", "crop 2's highlighted sentence"),
        crow("C.funerals", N["c40"], "(the written testimony: 45 days, row P.funerals)"),
        crow("C.quietly", "the captions' words"),
        ("X.posted", f"{X['row']['posted_utc']}; {X['eastern'].strftime('%Y-%m-%d %H:%M')} Eastern ({X['eastern'].tzname()})", f"{POST}, posted_utc, and the same time in America/New_York: the evening of the hearing's day", sha(HERE / POST)),
        ("X.first", "the post's first sentence", f"{POST}: \"{X['sentences'][0]}\"", sha(HERE / POST)),
        ("X.second", "the post's second sentence", f"{POST}: \"{X['sentences'][1]}\"", sha(HERE / POST)),
        ("M.kim", M["party_state"], f"record/member_kim.tsv: {M['senator']}, {M['party_state']}, a member of the committee who spoke at the hearing ({M['spoke']})", sha(REC / "member_kim.tsv")),
    ]
    for c in crops:
        rec.append((f"C.{c['crop'].split('.')[0]}", f"page {c['page_of_the_file']} of {c['file']}, {c['lines_kept']} lines",
                    f"the crop shows whole lines from \"{c['first_line_kept']}\" to \"{c['last_line_kept']}\"; under the highlight: \"{c['words_under_the_highlight']}\"", sha(REC / "crops.tsv")))
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title.ink", "title", spec["headline"][0][0].strip(), "quote K1; X.second"),
          ("title.accent", "title", spec["headline"][1][0].strip(), "quote L1; H.sworn; S.personal"),
          ("big.rule", "big", "(the accent rule beside the number)", "the Secretary's statement"),
          ("big.num", "big", spec["number"], "S.658; P.658"), ("big.label", "big", spec["number_label"], "P.658; P.funerals")]
    for i, r in enumerate(spec["rows"], 1):
        q = r["quote_id"]
        el.append((f"row{i}.who", "row", r["who"], "quotes.tsv " + q + ("; M.kim" if q == "K1" else "")))
        if r.get("when"):
            el.append((f"row{i}.when", "row", r["when"], "H.sworn; T.opening" if q == "L1" else "X.posted"))
        el.append((f"row{i}.text", "row", r["text"].replace("[[", "").replace("]]", ""), "quotes.tsv " + q))
        for j, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", h, "quotes.tsv " + q + (": the words the number rests on" if q == "L1" else ": the words the title quotes")))
    for c in crops:
        n = c["crop"].split(".")[0]
        el.append((f"{n}.picture", "crop", c["crop"], "C." + n))
        for j, h in enumerate(c["words_under_the_highlight"].split(" | "), 1):
            el.append((f"{n}.highlight{j}", "highlight", h, "C." + n))
    el.append(("crop.caption", "crop", spec["crops"]["caption"], "sources.tsv S3"))
    for i, x in enumerate(spec.get("foot_small", []), 1):
        el.append((f"foot.small{i}", "foot", x, "sources.tsv"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    claims = [
        (1, "CARD", "On the evening of the hearing's day Senator Kim posted on X that the Secretary and the President do not care about national security.", "quote K1; X.second; X.posted"),
        (2, "CARD", "Under oath, in the opening statement, the Secretary said: \"National security is personal to me.\"", "quote L1; H.sworn; T.opening; S.personal"),
        (3, "CARD", f"The Secretary testified that terrorists murdered {N['s658']} friends and colleagues at Cantor Fitzgerald, and that the Secretary's brother Gary was killed, aged {N['s36']}.", "S.658; S.brother"),
        (4, "CARD", f"The written testimony, page {P['P.funerals']['page']}, says there were {N['f658']} funerals over the next {N['f45']} days.", "P.funerals"),
        (5, "CARD", "The written testimony, page 1, says the Secretary will not sit quietly while called soft on national security.", "P.quietly; C.crop2"),
        (6, "TEXT", "The post's first sentence charges corrupt dealings; the card does not address it.", "X.first"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "sentence", "rests_on"], claims)
    print(f"make_record: {len(turns)} turns; sworn in turn {sworn['turn']}, opening turn {op['turn']}; 658 in the sound {N['s658']}, "
          f"in the testimony {N['p658']} and {N['f658']} ({N['f45']} days; captions {N['c40']}); post {X['row']['posted_utc']} = {X['eastern']:%Y-%m-%d %H:%M} {X['eastern'].tzname()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
