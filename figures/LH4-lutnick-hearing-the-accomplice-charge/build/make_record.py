#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the two specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026, one caption
       line a row), record/who_spoke.tsv (the committee's members), record/sound_reading_of_record_1.tsv and
       record/sound_readings_public.tsv (this card's two lines as read against the sound of the committee's webcast, and
       the clip each was read from), three Nvidia filings as text, record/x_post_2133616967063888160.tsv (Senator
       Gallego's post of Dec. 17, 2026, as a one-row table of the post's own fields), build/spec.json (what the card
       prints) and build/quotes_spec.tsv (where each quotation stands, and what is printed of it).
Writes record/turns.tsv, quotes.tsv, record.tsv, elements.tsv, claims.tsv.
Every number is read here by script from the sentence that carries it; nothing is typed.
"""
import csv, datetime as dt, hashlib, json, re, sys
from collections import OrderedDict
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}   # two misheard labels beside the real ones
ANSWER = "L3"     # "N minutes after that answer" on the card is counted from this quotation, the Secretary's answer
LATER = "G1"
POST = "x_post_2133616967063888160.tsv"
F8K, Q25, Q26 = "nvda-8k-20250415.txt", "nvda-10q-20250727.txt", "nvda-10q-20260726.txt"
# each passage: its key, the held file, and the sentence as a pattern; the named groups are the numbers the card prints
PASSAGES = [
    ("P.notice", F8K, r"On (?P<notice_date>April 9, 2025), the U\.S\. government, or USG, informed NVIDIA Corporation, or the Company, that the USG requires a license for export to China \(including Hong Kong and Macau\) and D:5 countries"),
    ("P.signed", F8K, r"NVIDIA Corporation Date: (?P<filed_8k>April 15, 2025)"),
    ("P.period", Q25, r"For the quarterly period ended (?P<quarter_end>July 27, 2025)"),
    ("P.informed", Q25, r"In April 2025, the U\.S\. government, or USG, informed us that a license is required for exports of our H20 product into the China market\."),
    ("P.charge", Q25, r"As a result of these new requirements, we incurred a \$(?P<charge>4\.5) billion charge in the first quarter of fiscal year 2026 associated with H20 for excess inventory and purchase obligations, as the demand for H20 diminished\."),
    ("P.reduction", Q25, r"Sequentially, compute revenue declined (?P<compute_decline>1)%, driven by a \$(?P<reduction>4\.0) billion reduction in H20 sales\."),
    ("P.none", Q25, r"There were no H20 sales to China-based customers in the second quarter\."),
    ("P.outside", Q25, r"In the second quarter, we recognized approximately \$(?P<outside>650) million of H20 revenue from sales to an unrestricted customer outside of China, resulting in a \$(?P<release>180) million release of previously reserved H20 inventory\."),
    ("P.licenses", Q25, r"In August 2025, the USG granted licenses that would allow us to ship certain H20 products to certain China-based customers, but to date, we have not generated any revenue or shipped any H20 products under those licenses\."),
    ("P.unsold", Q26, r"Beginning in August 2025, the USG granted licenses that would have allowed us to ship certain H20 products to certain China-based customers, but such sales were restricted by the PRC government, and we were unable to sell our H20 inventory\."),
]
STATES = {"AZ": "Ariz."}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def secs(t):
    h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)


def hms(x):
    return f"{x // 3600:02d}:{x % 3600 // 60:02d}:{x % 60:02d}"


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t"))


def flat(name):
    return " ".join((REC / name).read_text(encoding="utf-8").split())


def passages():
    """Each passage of PASSAGES found again in its held file (white space aside), with the numbers it carries."""
    out = OrderedDict()
    for key, name, pat in PASSAGES:
        m = re.search(pat, flat(name))
        assert m, f"{key}: the sentence is not in record/{name}"
        out[key] = {"file": "record/" + name, "sentence": m.group(0), "numbers": m.groupdict(), "times_in_file": len(re.findall(pat, flat(name)))}
    return out


def committee_turns():
    lines = [r for r in csv.reader((REC / "committee_captions_lines.tsv").open(encoding="utf-8"), delimiter="\t") if len(r) >= 3]
    turns = []
    for i, (t, seg, text) in enumerate(lines):
        m = LABEL.match(text.strip())
        if m:
            raw = m.group(1).strip()
            turns.append({"start": t[:8], "end": t[:8], "label": raw, "speaker": FIX.get(raw, raw), "parts": [m.group(2).strip()], "first_line": i, "last_line": i})
        elif turns:
            turns[-1]["parts"].append(text.strip()); turns[-1]["end"] = t[:8]; turns[-1]["last_line"] = i
    return lines, [dict(t, turn=i, text=" ".join(x for x in t["parts"] if x)) for i, t in enumerate(turns, 1)]


def caption_spans(lines):
    """Each quotation of build/quotes_spec.tsv in the committee's captions: its words there, the caption's start and end,
    and the caption line it starts on."""
    flatw = []
    for i, (t, seg, text) in enumerate(lines):
        for w in norm(text).split():
            flatw.append((w, i))
    words = [w for w, _ in flatw]
    out = OrderedDict()
    for q in tsv(HERE / "build" / "quotes_spec.tsv"):
        a, b = norm(q["first_words"]).split(), norm(q["last_words"]).split()
        ia = next(i for i in range(len(words)) if words[i:i + len(a)] == a)
        ib = next(i for i in range(ia, len(words)) if words[i:i + len(b)] == b) + len(b)
        first, last = flatw[ia][1], flatw[ib - 1][1]
        out[q["id"]] = dict(q, committee=" ".join(words[ia:ib]), first_line=first, caption_start=lines[first][0][:8],
                            caption_end=lines[last + 1][0][:8] if last + 1 < len(lines) else lines[last][0][:8])
    return out


def turn_of(turns, line):
    return next(t for t in turns if t["first_line"] <= line <= t["last_line"])


def x_post():
    """The senator's post: the one row of record/x_post_2133616967063888160.tsv, its text read back from the JSON string."""
    head, row = (REC / POST).read_text(encoding="utf-8").splitlines()[:2]
    d = dict(zip(head.split("\t"), row.split("\t")))
    d["text"] = json.loads(d["text_as_returned_json"])
    return d


def straight(s):
    return s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')


def eastern_day(utc):
    """The Eastern calendar day of a UTC time in December (Eastern Standard Time, five hours behind UTC)."""
    t = dt.datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ") - dt.timedelta(hours=5)
    return t.strftime("%Y-%m-%d"), t.strftime("%b. ") + str(t.day) + t.strftime(", %Y")


def distance(spans, clips):
    """The distance from the start of the answer to the senator's line: earliest (the later line's clip start less the
    answer's caption start) and latest (the later line's caption start less the answer's clip start), in seconds."""
    a, b = spans[ANSWER], spans[LATER]
    lo = int(secs(clips[b["clip_id"]]["clip_start"])) - int(secs(a["caption_start"]))
    hi = int(secs(b["caption_start"])) - int(secs(clips[a["clip_id"]]["clip_start"]))
    return lo, hi


def write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") if isinstance(r, dict) else r[i] for i, c in enumerate(cols)])


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def main():
    lines, turns = committee_turns()
    write(REC / "turns.tsv", ["turn", "start", "end", "speaker", "label_as_captioned", "text"],
          [dict(t, label_as_captioned=t["label"]) for t in turns])
    heard = {r["id"]: r for r in tsv(REC / "sound_reading_of_record_1.tsv")}
    clips = {r["id"]: r for r in tsv(REC / "sound_readings_public.tsv")}
    spans = caption_spans(lines)
    lo, hi = distance(spans, clips)
    minutes = str(lo // 60) if lo > 0 and lo // 60 == hi // 60 else ""
    quotes = []
    for qid, q in spans.items():
        s, c = heard[q["sound_id"]], clips[q["clip_id"]]
        t = turn_of(turns, q["first_line"])
        quotes.append({"id": qid, "speaker": q["speaker"], "turn": t["turn"],
                       "printed_where": " and ".join(x for x, y in (("card", q["printed_on_the_card"]), ("title", q["printed_in_the_title"]), ("text", q["printed_in_the_text"])) if y),
                       "sound_clip": q["clip_id"], "sound_clip_start": c["clip_start"], "sound_clip_end": c["clip_end"],
                       "caption_start": q["caption_start"], "caption_end": q["caption_end"],
                       "after_the_answer_earliest": hms(lo) if qid == LATER else "", "after_the_answer_latest": hms(hi) if qid == LATER else "",
                       "whole_minutes_after_the_answer_if_they_hold": minutes if qid == LATER else "",
                       "committee_captions": q["committee"], "sound_reading": s["as_heard"],
                       "sound_differs_from_the_committee_track": s["differs_from_the_committee_track"],
                       "not_settled_by_the_sound": s["not_settled_by_the_sound"], "sound_readings": s["readings"],
                       "printed_on_the_card": q["printed_on_the_card"], "printed_in_the_title": q["printed_in_the_title"],
                       "printed_in_the_text": q["printed_in_the_text"], "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", ["id", "speaker", "turn", "printed_where", "sound_clip", "sound_clip_start", "sound_clip_end", "caption_start", "caption_end",
                                "after_the_answer_earliest", "after_the_answer_latest", "whole_minutes_after_the_answer_if_they_hold",
                                "committee_captions", "sound_reading", "sound_differs_from_the_committee_track", "not_settled_by_the_sound",
                                "sound_readings", "printed_on_the_card", "printed_in_the_title", "printed_in_the_text", "kept_out_of_the_quotation"], quotes)

    P = passages()
    N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    post = x_post()
    day, day_text = eastern_day(post["posted_utc"])
    sentence = "After today's hearing, it's clear he had an accomplice."
    assert sentence in straight(post["text"]), "the sentence is not in the saved post"
    tl3, tg1 = turn_of(turns, spans[ANSWER]["first_line"]), turn_of(turns, spans[LATER]["first_line"])
    question = turns[tl3["turn"] - 2]
    reply = turns[tg1["turn"]]
    g = next(m for m in tsv(REC / "who_spoke.tsv") if m["senator"] == "Ruben Gallego")
    party, state = g["party_state"].split("-")
    h20 = re.compile(r"\bH[ \-]?20\b|\bH[ \-]?2O\b|\bH TWENTY\b")
    mega = len(re.findall(r"MEGASPEED", tg1["text"])); entity = len(re.findall(r"ENTIT(?:Y|IES) LIST", tg1["text"]))
    g_h20 = len(h20.findall(tg1["text"])); l_h20 = len(h20.findall(tl3["text"]))
    i = tg1["text"].find("YOU DID IT ALL"); j = tg1["text"].find("I GO BACK")
    rec = [
        ("H.date", day, f"the Eastern day of Senator Gallego's post ({post['posted_utc']}, five hours behind UTC), whose sentence names \"today's hearing\"", sha(REC / POST)),
        ("H.party", f"{party}-{STATES[state]}", f"Ruben Gallego, {g['party_state']}, in record/who_spoke.tsv", sha(REC / "who_spoke.tsv")),
        ("T.answer", f"turn {tl3['turn']}", f"the Secretary's turn that holds quotation {ANSWER} ({tl3['speaker']}), as captioned: " + tl3["text"], sha(REC / "committee_captions_lines.tsv")),
        ("T.question", f"turn {question['turn']}", f"the turn before it ({question['speaker']}), as captioned, its last words: " + question["text"][-110:], sha(REC / "committee_captions_lines.tsv")),
        ("T.charge_turn", f"turn {tg1['turn']}", f"the senator's turn that holds quotation {LATER} ({tg1['speaker']}), as captioned, from YOU DID IT ALL: " + tg1["text"][i:j].strip(), sha(REC / "committee_captions_lines.tsv")),
        ("T.charge_turn_subject", f"MEGASPEED {mega}; ENTITIES LIST {entity}; H20 {g_h20}", f"times turn {tg1['turn']} holds each (H20 in the spellings H20, H 20, H-20, H2O, H TWENTY); the control: the same H20 search finds {l_h20} in turn {tl3['turn']}", sha(REC / "committee_captions_lines.tsv")),
        ("T.reply", f"turn {reply['turn']}", f"the turn after it ({reply['speaker']}), as captioned: " + reply["text"][:60], sha(REC / "committee_captions_lines.tsv")),
        ("N.minutes_after", minutes or "does not hold", f"whole minutes from the start of the answer ({ANSWER}) to the senator's line ({LATER}): earliest {lo} s (the clip of {LATER} starts {clips[spans[LATER]['clip_id']]['clip_start']}, the caption of {ANSWER} {spans[ANSWER]['caption_start']}), latest {hi} s (the caption of {LATER} starts {spans[LATER]['caption_start']}, the clip of {ANSWER} {clips[spans[ANSWER]['clip_id']]['clip_start']}), webcast clock", sha(REC / "sound_readings_public.tsv")),
    ]
    for key, p in P.items():
        rec.append((key, "; ".join(f"{k}={v}" for k, v in p["numbers"].items()) or "(sentence)", p["sentence"], sha(HERE / p["file"])))
    rec.append(("X.post", post["posted_utc"], f"posted by @{post['author_handle']} ({day_text}): \"" + sentence + "\"", sha(REC / POST)))
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    spec = json.loads((HERE / "build" / "spec.json").read_text())
    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title.ink", "title", spec["headline"][0][0].strip(), f"quote {LATER} (printed_in_the_title)"),
          ("title.accent", "title", spec["headline"][1][0].strip(), "P.informed; P.charge (the accent colour: Nvidia's filed figure)"),
          ]
    for i_, r in enumerate(spec["rows"], 1):
        base = ("quotes.tsv " + r["quote_id"]) if r.get("quote_id") else ("record/" + POST + "; X.post")
        el.append((f"row{i_}.who", "row", r["who"], base + ("; H.party" if "(D-" in r["who"] else "") + " (grey, as every speaker's name)"))
        if r.get("when"):
            el.append((f"row{i_}.when", "row", r["when"], ("N.minutes_after; " if "minutes" in r["when"] else "") + ("H.date; X.post" if "same day" in r["when"] else base)))
        el.append((f"row{i_}.text", "row", r["text"].replace("[[", "").replace("]]", ""), base + (" (the witness's words, set heavier)" if r.get("witness") else "")))
        for j_, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i_}.highlight{j_}", "highlight", h, base + ": the words the title and the card rest on"))
    el.append(("big.num", "big", spec["number"], "P.charge"))
    el.append(("big.rule", "big", "", "the accent rule beside the number: Nvidia's filed figure"))
    el.append(("big.label", "big", spec["number_label"], "P.informed; P.charge"))
    pn = spec["panel"]
    el.append(("panel.head", "panel", pn["heading"], "P.period; P.reduction; P.none"))
    for i_, (r, key) in enumerate(zip(pn["rows"], ("P.reduction", "P.none")), 1):
        el.append((f"panel.row{i_}.figure", "panel", r["figure"], key + " (the accent colour: Nvidia's filed figure)"))
        el.append((f"panel.row{i_}.text", "panel", r["text"], key))
    el.append(("foot.bold", "foot", spec["foot_bold"], "P.notice"))
    for i_, x in enumerate(spec.get("foot_small", []), 1):
        el.append((f"foot.small{i_}", "foot", x, "sources.tsv; H.date; P.signed; P.period"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], [e for e in el if e[2] or e[0] == "big.rule"])

    claims = [
        (1, "CARD", f"Asked by Senator Gallego, Secretary Lutnick said \"I, I restricted the H20 chip, and it cost him four and a half billion dollar write-off.\"", f"quote {ANSWER}; T.question; T.answer"),
        (2, "CARD", f"About {minutes} minutes after that answer Senator Gallego said \"you sold us out, just like Jensen sold us out, to keep Nvidia stock high.\"", f"quote {LATER}; N.minutes_after"),
        (3, "CARD", f"On {day_text} Senator Gallego posted \"{sentence}\"", "X.post; H.date"),
        (4, "CARD", f"Nvidia's quarterly report ties a ${N['charge']} billion charge to the H20 license requirement of April 2025.", "P.informed; P.charge"),
        (5, "CARD", f"In the next quarter Nvidia reported a ${N['reduction']} billion reduction in H20 sales and no H20 sales to China-based customers.", "P.reduction; P.none; P.outside"),
        (6, "CARD", f"On {N['notice_date']} the government told Nvidia that the H20 needs a license for export to China.", "P.notice"),
        (7, "TEXT", "Licenses for the H20 were granted in August 2025; Nvidia reports that the sales were restricted by the PRC government and that it was unable to sell its H20 inventory.", "P.licenses; P.unsold"),
        (8, "TEXT", f"The senator's sentence closes a turn about Megaspeed and the Entity List, not about the H20.", "T.charge_turn; T.charge_turn_subject"),
        (9, "TEXT", f"In the second quarter Nvidia recognized about ${N['outside']} million of H20 revenue from a customer outside China.", "P.outside"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "sentence", "rests_on"], claims)
    print(f"make_record: {len(turns)} turns; answer turn {tl3['turn']}, senator's turn {tg1['turn']}; distance {lo} to {hi} s, "
          f"whole minutes {minutes or 'do not hold'}; passages {len(P)}; post day {day}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
