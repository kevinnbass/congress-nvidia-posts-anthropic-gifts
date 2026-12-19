#!/usr/bin/env python3
"""Make this entry's tables from the files in record/ and the two specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026, one caption
       line a row), record/who_spoke.tsv (the committee's 24 members), record/sound_reading_of_record_1.tsv and
       record/sound_readings_public.tsv (the lines as read against the sound of the committee's webcast, and the clip each
       was read from), three Nvidia filings as text, record/x_post_2133042053911130466.tsv (the Secretary's post of
       Dec. 15, 2026, as a one-row table of the post's own fields), the three tables build/make_cspan_tables.py made from C-SPAN's caption transcript, which is not held
       here (record/cspan_checks.tsv, record/cspan_h20_named.tsv, record/clock_anchors.tsv: counts, speakers and times, no
       caption words), build/spec.json (what the card prints) and build/quotes_spec.tsv (where each quotation stands, and
       what is printed of it).
Writes record/turns.tsv, record/h20_named.tsv, quotes.tsv, record.tsv, elements.tsv, claims.tsv.
Every count is made here by script; nothing is typed.
"""
import csv, hashlib, json, re, statistics, sys
from collections import Counter, OrderedDict
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}   # two misheard labels beside the real ones
# every spelling a live caption gives the two chips; the control is the H200, which ten speakers name
H20 = re.compile(r"\bH[ \-]?20\b|\bH[ \-]?2O\b|\bH TWENTY\b")
H800 = re.compile(r"\bH[ \-]?800\b|\bA[ \-]?800\b|\bH EIGHT HUNDRED\b")
CONTROL = re.compile(r"\bH[ \-]?200\b")
COMPANY = re.compile(r"ANTHROP|AN THROPIC|ANTROPIC|ENTROPIC")   # the company's name and the ways a live caption might garble it
COMPANY_CONTROL = re.compile(r"NVIDIA|INVIDIA|N VIDIA")
WITNESS = "SEC. LUTNICK"
ANSWER = "L1"            # "minutes later" on the card is counted from the start of this quotation, the Secretary's answer
NEAR = 15                # an anchor counts toward the clock's spread when it lies within this many seconds of the median


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def secs(t):
    h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t"))


def clock():
    """The Eastern clock: the median difference between C-SPAN's Eastern stamp and the committee's webcast time for the
    same words, over the anchors of record/clock_anchors.tsv, and the lowest and highest difference near that median."""
    d = [float(r["difference_seconds"]) for r in tsv(REC / "clock_anchors.tsv")]
    med = statistics.median(d)
    near = [x for x in d if abs(x - med) <= NEAR]
    return {"median": int(round(med)), "low": int(min(near) // 1), "high": int(-(-max(near) // 1)), "anchors": len(d), "near": len(near)}


def eastern(webcast_seconds, offset, seconds=False):
    x = int(webcast_seconds) + offset
    h, m, s = x // 3600, x % 3600 // 60, x % 60
    return f"{(h - 1) % 12 + 1}:{m:02d}{':%02d' % s if seconds else ''} {'AM' if h < 12 else 'PM'}"


def hms(x):
    return f"{x // 3600:02d}:{x % 3600 // 60:02d}:{x % 60:02d}"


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
    for t in turns:   # the captions put Senator Alsobrooks's label on Senator Blunt Rochester's stretch (LIMITS.md)
        if t["speaker"] == "SEN. ALSOBROOKS" and "02:47:00" <= t["start"] < "02:54:06":
            t["speaker"] = "SEN. BLUNT ROCHESTER"
    return lines, [dict(t, turn=i, text=" ".join(x for x in t["parts"] if x)) for i, t in enumerate(turns, 1)]


def caption_spans(lines):
    """Each quotation of build/quotes_spec.tsv in the committee's captions: its words there and the caption's start and end."""
    flat = []
    for i, (t, seg, text) in enumerate(lines):
        for w in norm(text).split():
            flat.append((w, i))
    words = [w for w, _ in flat]
    out = OrderedDict()
    for q in tsv(HERE / "build" / "quotes_spec.tsv"):
        a, b = norm(q["first_words"]).split(), norm(q["last_words"]).split()
        ia = next(i for i in range(len(words)) if words[i:i + len(a)] == a)
        ib = next(i for i in range(ia, len(words)) if words[i:i + len(b)] == b) + len(b)
        first, last = flat[ia][1], flat[ib - 1][1]
        out[q["id"]] = dict(q, committee=" ".join(words[ia:ib]), caption_start=lines[first][0][:8],
                            caption_end=lines[last + 1][0][:8] if last + 1 < len(lines) else lines[last][0][:8])
    return out


def x_post():
    """The Secretary's post: the one row of record/x_post_2133042053911130466.tsv, its text read back from the JSON string."""
    head, row = (REC / "x_post_2133042053911130466.tsv").read_text(encoding="utf-8").splitlines()[:2]
    d = dict(zip(head.split("\t"), row.split("\t")))
    d["text"] = json.loads(d["text_as_returned_json"])
    return d


def write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") if isinstance(r, dict) else r[i] for i, c in enumerate(cols)])


def named(turns, pattern):
    """Senators (the witness aside) with a turn of the committee's captions that the pattern finds, with those turns."""
    out = OrderedDict()
    for t in turns:
        if t["speaker"] != WITNESS and pattern.search(t["text"]):
            out.setdefault(t["speaker"], []).append(t["turn"])
    return out


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def main():
    lines, turns = committee_turns()
    write(REC / "turns.tsv", ["turn", "start", "end", "speaker", "label_as_captioned", "text"],
          [dict(t, label_as_captioned=t["label"]) for t in turns])
    members = tsv(REC / "who_spoke.tsv")
    spoke = [m for m in members if m["spoke"] == "yes"]
    cs = {r["key"]: r["value"] for r in tsv(REC / "cspan_checks.tsv")}

    # the count: who named the H20 (and the H800) in the committee's captions, with the control
    n20, n800 = named(turns, H20), named(turns, H800)
    rows, ctl = [], Counter()
    for t in turns:
        ctl[t["speaker"]] += len(CONTROL.findall(t["text"]))
        for chip, pat in (("H20", H20), ("H800", H800)):
            for m in pat.finditer(t["text"]):
                s = max(0, m.start() - 110)
                rows.append({"turn": t["turn"], "clock": t["start"], "speaker": t["speaker"], "chip": chip, "spelling_found": m.group(0),
                             "words_around": t["text"][s:m.end() + 90], "counted": "the witness" if t["speaker"] == WITNESS else "yes"})
    write(REC / "h20_named.tsv", ["turn", "clock", "speaker", "chip", "spelling_found", "words_around", "counted"], rows)

    comp = [t for t in turns if COMPANY.search(t["text"])]
    comp_ctl = sum(len(COMPANY_CONTROL.findall(t["text"])) for t in turns)

    # the quotations: the committee's captions, the reading against the sound, the clip, and the clock
    ck = clock()
    heard = {r["id"]: r for r in tsv(REC / "sound_reading_of_record_1.tsv")}
    clips = {r["id"]: r for r in tsv(REC / "sound_readings_public.tsv")}
    spans = caption_spans(lines)
    ans = spans[ANSWER]; ans_clip = clips[ans["clip_id"]]
    quotes = []
    for qid, q in spans.items():
        s, c = heard[q["sound_id"]], clips[q["clip_id"]]
        lo, hi = int(secs(c["clip_start"])), int(secs(q["caption_start"]))      # the words begin after the clip's start and before their caption
        e_lo, e_hi = eastern(lo, ck["low"]), eastern(hi, ck["high"])
        after_lo = lo - int(secs(ans["caption_start"])); after_hi = hi - int(secs(ans_clip["clip_start"]))
        quotes.append({"id": qid, "speaker": q["speaker"],
                       "printed_where": " and ".join(x for x, y in (("card", q["printed_on_the_card"]), ("text", q["printed_in_the_text"])) if y),
                       "sound_clip": q["clip_id"], "sound_clip_start": c["clip_start"], "sound_clip_end": c["clip_end"],
                       "caption_start": q["caption_start"], "caption_end": q["caption_end"],
                       "eastern_earliest": eastern(lo, ck["low"], True), "eastern_latest": eastern(hi, ck["high"], True),
                       "eastern_minute_if_it_holds": e_lo if e_lo == e_hi else "",
                       "after_the_answer_earliest": hms(after_lo) if after_lo > 0 else "", "after_the_answer_latest": hms(after_hi) if after_lo > 0 else "",
                       "whole_minutes_after_the_answer_if_they_hold": str(after_lo // 60) if after_lo > 0 and after_lo // 60 == after_hi // 60 else "",
                       "committee_captions": q["committee"], "same_words_in_cspan_captions": cs["quote." + qid + ".same_words"],
                       "sound_reading": s["as_heard"], "sound_differs_from_the_committee_track": s["differs_from_the_committee_track"],
                       "not_settled_by_the_sound": s["not_settled_by_the_sound"], "sound_readings": s["readings"],
                       "printed_on_the_card": q["printed_on_the_card"], "printed_in_the_text": q["printed_in_the_text"],
                       "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", ["id", "speaker", "printed_where", "sound_clip", "sound_clip_start", "sound_clip_end", "caption_start", "caption_end",
                                "eastern_earliest", "eastern_latest", "eastern_minute_if_it_holds", "after_the_answer_earliest", "after_the_answer_latest",
                                "whole_minutes_after_the_answer_if_they_hold", "committee_captions", "same_words_in_cspan_captions",
                                "sound_reading", "sound_differs_from_the_committee_track", "not_settled_by_the_sound", "sound_readings",
                                "printed_on_the_card", "printed_in_the_text", "kept_out_of_the_quotation"], quotes)

    # passages found again in the saved files
    f8k, q25, q26 = ((REC / n).read_text() for n in ("nvda-8k-20250415.txt", "nvda-10q-20250727.txt", "nvda-10q-20260726.txt"))
    notice = "On April 9, 2025, the U.S. government, or USG, informed NVIDIA Corporation, or the Company, that the USG requires a license for export to China"
    charge = "we incurred a $4.5 billion charge in the first quarter of fiscal year 2026 associated with H20"
    licenses = "In August 2025, the USG granted licenses that would allow us to ship certain H20 products to certain China-based customers"
    unsold = "such sales were restricted by the PRC government, and we were unable to sell our H20 inventory"
    assert notice in " ".join(f8k.split()), "the notice passage is not in the saved 8-K"
    assert charge in " ".join(q25.split()), "the charge passage is not in the saved 10-Q"
    assert licenses in " ".join(q25.split()), "the licenses passage is not in the saved 10-Q of 2025"
    assert unsold in " ".join(q26.split()), "the unsold passage is not in the saved 10-Q of 2026"
    sworn = next(t for t in turns if "RAISE YOUR RIGHT HAND TO SWEAR YOU IN" in t["text"])
    post = x_post()
    horse = "why don't we get a few things straight from the horse's mouth. Not Dario's horse, of course."
    assert horse in post["text"].replace("’", "'"), "the sentence is not in the saved post"
    smith = heard["LH1-SM1"]["as_heard"]
    assert "Nvidia revealed that Commerce and President Trump would allow them to resume sales of the H20 chips" in smith
    k3 = next(t for t in turns if "ATE YOUR HOMEWORK" in t["text"])
    nxt = [t for t in turns if t["speaker"] == k3["speaker"] and t["turn"] > k3["turn"]][:2]
    length = int(secs(lines[-1][0][:8]) - secs(turns[0]["start"]))
    off = ck["median"]

    rec = [
        ("H.date", "2026-12-17", "the hearing's date", ""),
        ("H.clock", f"webcast clock + {hms(off)} = Eastern time", f"the median of {ck['anchors']} anchors in record/clock_anchors.tsv (C-SPAN's Eastern stamp less the committee's webcast time for the same opening words); {ck['near']} of them lie within {NEAR} seconds of it, from {ck['low'] - off} to +{ck['high'] - off} seconds", sha(REC / "clock_anchors.tsv")),
        ("H.clock_low", hms(ck["low"]), "the lowest difference among those anchors, rounded down: the earliest Eastern time a webcast moment can have", sha(REC / "clock_anchors.tsv")),
        ("H.clock_high", hms(ck["high"]), "the highest difference among those anchors, rounded up: the latest", sha(REC / "clock_anchors.tsv")),
        ("H.length", f"{length // 3600} h {length % 3600 // 60} min", f"from the first captioned turn (webcast {turns[0]['start']}) to the last caption line (webcast {lines[-1][0][:8]})", sha(REC / "committee_captions_lines.tsv")),
        ("H.sworn", "yes", f"turn {sworn['turn']} ({sworn['speaker']}, webcast {sworn['start']}), as captioned: " + sworn["text"][max(0, sworn["text"].find("SECRETARY LUTNICK")):][:330], sha(REC / "committee_captions_lines.tsv")),
        ("N.members", len(members), "the committee's members in record/who_spoke.tsv", sha(REC / "who_spoke.tsv")),
        ("N.spoke", len(spoke), "members counted as having spoken in record/who_spoke.tsv", sha(REC / "who_spoke.tsv")),
        ("N.named_h20", len(n20), "senators with a turn that names the H20 in the committee's captions (spellings searched: H20, H 20, H-20, H2O, H TWENTY): " + "; ".join(f"{k} (turn {', '.join(map(str, sorted(set(v))))})" for k, v in n20.items()), sha(REC / "committee_captions_lines.tsv")),
        ("N.named_h800", len(n800), "senators with a turn that names the H800 in the committee's captions (spellings searched: H800, H 800, A800, H EIGHT HUNDRED); the witness names both chips", sha(REC / "committee_captions_lines.tsv")),
        ("N.named_h20_cspan", cs["named_h20.count"], "the same count on C-SPAN's captions (record/cspan_h20_named.tsv): " + cs["named_h20.speakers"], sha(REC / "cspan_h20_named.tsv")),
        ("N.control_h200", sum(1 for k, v in ctl.items() if v), "speakers the same search finds naming the H200 (the control): " + "; ".join(f"{k} {v}" for k, v in ctl.items() if v), sha(REC / "committee_captions_lines.tsv")),
        ("N.company_named", len(comp), f"turns of the committee's captions with the word Anthropic (also searched: AN THROPIC, ANTROPIC, ENTROPIC); the control, Nvidia, is found {comp_ctl} times", sha(REC / "committee_captions_lines.tsv")),
        ("N.company_named_cspan", cs["company_named.turns"], f"the same on C-SPAN's captions; the control, Nvidia, is found {cs['company_control.times']} times", sha(REC / "cspan_checks.tsv")),
        ("T.next_subject", f"turns {', '.join(str(t['turn']) for t in nxt)}", "Senator Kennedy's next words after \"ATE YOUR HOMEWORK\", as captioned: " + " / ".join(t["text"][:200] for t in nxt), sha(REC / "committee_captions_lines.tsv")),
        ("T.smith", "LH1-SM1", "as read against the sound: " + smith, sha(REC / "sound_reading_of_record_1.tsv")),
        ("F.notice", "2025-04-09", notice, sha(REC / "nvda-8k-20250415.txt")),
        ("F.charge", "$4.5 billion", charge, sha(REC / "nvda-10q-20250727.txt")),
        ("F.licenses", "2025-08", licenses, sha(REC / "nvda-10q-20250727.txt")),
        ("F.unsold", "unable to sell", unsold, sha(REC / "nvda-10q-20260726.txt")),
        ("X.post", post["posted_utc"], "posted by @" + post["author_handle"] + " (Dec. 15, 2026, 10:30 p.m. Eastern, two nights before the hearing): " + horse, sha(REC / "x_post_2133042053911130466.tsv")),
    ]
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    spec = json.loads((HERE / "build" / "spec.json").read_text())
    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title", "title", "".join(t for t, _ in spec["headline"]), "H.sworn; N.named_h20; N.members; quotes K1, L1"),
          ("big.num", "big", spec["number"], "quote L1 (the Secretary's figure)"),
          ("big.label", "big", re.sub(r"</?b>", "", spec["number_label"]), "quote L1; N.named_h20; N.members")]
    for i, r in enumerate(spec["rows"], 1):
        el.append((f"row{i}.who", "row", r["who"], "quotes.tsv " + r["quote_id"] + (" (the witness: the one name in the accent colour)" if r.get("witness") else "")))
        if r.get("when"):
            el.append((f"row{i}.when", "row", r["when"], "H.clock; quotes.tsv " + r["quote_id"]))
        el.append((f"row{i}.text", "row", r["text"].replace("[[", "").replace("]]", ""), "quotes.tsv " + r["quote_id"]))
        for j, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", h, "quotes.tsv " + r["quote_id"] + ": the words the title and the number rest on"))
    el.append(("foot.bold", "foot", spec["foot_bold"], "F.notice; F.charge"))
    for i, x in enumerate(spec.get("foot_small", []), 1):
        el.append((f"foot.small{i}", "foot", x, "sources.tsv"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)
    n, m = len(n20), len(members)
    claims = [
        (1, "CARD", "Senator Kennedy asked how the Communist Party of China got its Nvidia advanced chips; Secretary Lutnick, sworn, answered that an H800 chip and an H20 chip were approved under the Biden administration and gave a figure of a million and a half H20s sold to China without a license.", "quotes K1, L1; H.sworn"),
        (2, "CARD", f"Of the committee's {m} members, all of whom spoke, {n} named the H20 in the hearing.", "N.members; N.spoke; N.named_h20; N.named_h20_cspan; N.control_h200; record/h20_named.tsv"),
        (3, "CARD", "Chairman Scott said the Secretary deserves credit for banning the H20 sales to China.", "quote S1"),
        (4, "CARD", "On April 9, 2025 the government told Nvidia the H20 needs a license for export to China; Nvidia recorded a $4.5 billion charge.", "F.notice; F.charge"),
        (5, "TEXT", "The hearing ran about three hours.", "H.length"),
        (6, "TEXT", "Senator Kennedy said \"President Biden ate your homework\"; the Secretary answered \"These are facts. Okay? These are facts.\"; Senator Kennedy's next words open another subject.", "quotes K3, L3; T.next_subject"),
        (7, "TEXT", "Senator Smith said that in July 2025 Nvidia revealed that Commerce and President Trump would allow it to resume sales of the H20 chips; the Secretary answered that the H20 \"was blocked by me in April\" and that no one bought the chips (heard: \"no one bought them\").", "T.smith; quote L4"),
        (8, "TEXT", "Licenses for the H20 were granted in August 2025; Nvidia reports that the sales were restricted by the PRC government and that it was unable to sell its H20 inventory.", "F.licenses; F.unsold"),
        (9, "TEXT", "Anthropic is not named in the hearing's captions on either track.", "N.company_named; N.company_named_cspan"),
        (10, "TEXT", "Two nights before the hearing the Secretary posted: \"" + horse + "\"", "X.post"),
        (11, "TEXT", "20 of the 24 senators who questioned the Secretary of Commerce have money from Anthropic's side.", "not counted here: card 1 of the entry BH2-senate-banking-lutnick-hearing-six-cards of this repository, whose sentence this is"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "sentence", "rests_on"], claims)
    print(f"make_record: {len(turns)} turns; members {m}, spoke {len(spoke)}; named the H20: {n} ({'; '.join(n20)}), on C-SPAN {cs['named_h20.count']}; "
          f"named the H800: {len(n800)}; control H200 speakers {sum(1 for v in ctl.values() if v)}; Anthropic named in {len(comp)} turns and "
          f"{cs['company_named.turns']} C-SPAN turns (control Nvidia {comp_ctl} and {cs['company_control.times']}); quotations {len(quotes)}; "
          f"length {length // 3600} h {length % 3600 // 60} min; clock +{hms(off)} from {ck['anchors']} anchors ({ck['low'] - off} to +{ck['high'] - off} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
