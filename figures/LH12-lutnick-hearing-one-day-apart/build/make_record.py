#!/usr/bin/env python3
"""Make this entry's tables, its card spec and its two notes from the files in record/ and the specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026),
       record/sound_reading_of_record_6_lh12.tsv (the keeper's reading of record of this pair's lines against the sound,
       15 rows), record/sound_reading_of_record_3_lh6.tsv (the keeper's earlier reading, rows LH6-V2 and LH6-V3 used here),
       record/x_post_2134065757109563484.tsv (the senator's post on X, one row), record/member_van_hollen.tsv,
       record/member_money_van_hollen.tsv, build/quotes_spec.tsv (every quoted string of the hearing, in one file),
       build/post_spec.tsv (every quoted string of the post), build/keeper_points.tsv, build/card_template.json,
       build/README.template.md and build/LIMITS.template.md.
Writes record/turns.tsv, build/spec.json (every word and number the card prints), quotes.tsv, record.tsv, elements.tsv,
       claims.tsv, README.md and LIMITS.md.
The card's "1 day" is computed from two dates: the hearing's and the date in the post's own created_at.
"""
import csv, datetime as dt, hashlib, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
SOUND = "record/sound_reading_of_record_6_lh12.tsv"
SOUND6 = "record/sound_reading_of_record_3_lh6.tsv"
PUBLIC = "record/sound_readings_public_6.tsv"
POST = "record/x_post_2134065757109563484.tsv"
HEARING_DAY = "2026-12-17"          # the hearing's date, as the committee's page gives it (sources.tsv S1)
ROUND = (187, 205)                   # the senator's round in the committee's captions: from the senator's first turn after the chair's call to the last before the next call
SPEAKER = "SEN. VAN HOLLEN"
# the words of the committee's captions this entry cites (uncorrected, never inside quotation marks of speech): key, turn, words
CAPTION_WORDS = [("T.chart", 195, "I WANT TO SHOW YOU A CHART. HERE IS 2022, THE NUMBER OF COMPANIES ADDED TO THE ENTITIES LIST."),
                 ("T.not_added", 189, "YOU AT COMMERCE HAVE STILL NOT ADDED MOST OF THOSE COMPANIES TO THE LIST"),
                 ("T.trade_team", 196, "OUR TRADE TEAM HAS DONE AN INCREDIBLE JOB OF CREATING A STABLE RELATIONSHIP WITH CHINA"),
                 ("T.reply", 198, "WHICH THEY DID NOT GET. WE DID A GREAT JOB.")]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
STATES = {"MD": "Md."}
MONTHS = {1: "Jan.", 2: "Feb.", 8: "Aug.", 9: "Sept.", 10: "Oct.", 11: "Nov.", 12: "Dec."}      # AP: March to July in full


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
        assert not any(BROADCASTER.search(v) for v in vals), vals
        out.append("\t".join(vals))
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")


def clean(cell, rid, col):
    """A cell of the reading copied into a table of this entry: where it names the second caption track, it is not copied."""
    return f"(not copied: the cell names a second caption track; see {rid}, column {col}, of the held reading)" if BROADCASTER.search(cell) else cell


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


def secs(clock):
    h, m, s = map(int, clock.split(":"))
    return 3600 * h + 60 * m + s


def ap(d):
    return f"{MONTHS.get(d.month, d.strftime('%B'))} {d.day}, {d.year}"


def heard():
    """Every row of the two readings of record, by id."""
    out = {}
    for name in (SOUND, SOUND6):
        for r in tsv(HERE / name):
            assert r["id"] not in out
            out[r["id"]] = dict(r, file=name)
    return out


def post():
    """The post's row, its text as saved, its three sentences (one a line, the blank lines between them dropped), its date."""
    p = tsv(HERE / POST)[0]
    text = json.loads(p["text_as_returned_json"])
    sentences = [x.strip() for x in text.split("\n") if x.strip()]
    created = dt.datetime.strptime(p["created_at_as_given"], "%a %b %d %H:%M:%S %z %Y").astimezone(dt.timezone.utc)
    return p, text, sentences, created


def pieces(cell):
    return [x.strip() for x in cell.split(" | ") if x.strip()]


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def party(ps):
    p, s = ps.split("-")
    return f"{p}-{STATES.get(s, s[0] + '.' + s[1] + '.')}"


def mark(x, h, what):
    if h:
        assert x.count(h) == 1, what + ": the highlighted words are not one run of the piece"
        x = x.replace(h, "[[" + h + "]]")
    return x


def senator_row(qs):
    """Row 1: the hearing's pieces printed on the card (ids V), in order, each in its own marks, the three dots outside them."""
    return " ... ".join('"' + mark(q["printed_on_the_card"], q["highlighted"], q["id"]) + '"' for q in qs if q["printed_on_the_card"] and q["id"].startswith("V"))


def post_row(ps, sentences):
    """Row 2: the post's sentences printed on the card (post_spec.tsv), whole, letter for letter, the three dots outside the marks."""
    return " ... ".join('"' + mark(sentences[int(p["sentence"]) - 1], p["highlighted"], p["id"]) + '"' for p in ps if p["printed_on_the_card"] == "yes")


def fill(obj, values):
    if isinstance(obj, str):
        for k, v in values.items():
            obj = obj.replace("{" + k + "}", str(v))
        assert not re.search(r"\{[A-Z_0-9]+\}", obj), obj
        return obj
    if isinstance(obj, list):
        return [fill(x, values) for x in obj]
    if isinstance(obj, dict):
        return {k: fill(v, values) for k, v in obj.items()}
    return obj


def note_words(S, rid, pat):
    m = re.search(pat, S[rid]["note"])
    assert m, f"the reading's note to {rid} does not give the words looked for"
    return m.group(1)


def values():
    """Everything the templates take, read from the held files."""
    qs = tsv(HERE / "build" / "quotes_spec.tsv"); ps = tsv(HERE / "build" / "post_spec.tsv")
    S = heard(); M = tsv(REC / "member_van_hollen.tsv")[0]
    p, text, sentences, created = post()
    hearing = dt.date.fromisoformat(HEARING_DAY); posted = created.date()
    days = (posted - hearing).days
    assert days == 1, "the kicker says the day after"
    t1 = next(q["title_piece"] for q in qs if q["title_piece"])
    t2 = next(x["title_piece"] for x in ps if x["title_piece"])
    v = {"TITLE_1": t1, "TITLE_2": t2, "HEARING": ap(hearing), "POSTED": ap(posted), "WD1": hearing.strftime("%A"), "WD2": posted.strftime("%A"),
         "DAYS": days, "UNIT": "day" if days == 1 else "days", "PARTY": party(M["party_state"]),
         "SENATOR_ROW": senator_row(qs).replace('"', '\\"'), "POST_ROW": post_row(ps, sentences).replace('"', '\\"')}
    return qs, ps, S, M, p, text, sentences, created, hearing, posted, days, v


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    qs, ps, S, M, p, text, sentences, created, hearing, posted, days, v = values()
    MONEY = tsv(REC / "member_money_van_hollen.tsv")[0]
    spec = json.loads(fill((HERE / "build" / "card_template.json").read_text(encoding="utf-8"), v))
    (HERE / "build" / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    T = {t["turn"]: t for t in turns}
    a, b = ROUND
    rnd = [T[i] for i in range(a, b + 1)]
    assert rnd[0]["speaker"] == SPEAKER and rnd[-1]["speaker"] == SPEAKER and T[a - 1]["speaker"] == "CHAIR SCOTT" and T[b + 1]["speaker"] == "CHAIR SCOTT"
    round_s = secs(rnd[-1]["end"]) - secs(rnd[0]["start"])
    round_min = round_s // 60

    # the quotations of the hearing: the committee's captions, the reading against the sound, what is printed
    quotes = []
    for q in qs:
        turn = next(t for t in turns if norm(q["caption_words"]) in norm(t["text"]))
        s = S[q["sound_id"]]
        quotes.append({"id": q["id"], "speaker": q["speaker"], "turn": turn["turn"], "turn_start": turn["start"], "turn_end": turn["end"],
                       "turn_speaker": turn["speaker"], "committee_captions": turn["text"], "sound_file": s["file"], "sound_id": q["sound_id"], "sound_reading": s["as_heard"],
                       "sound_differs_from_the_committee_track": clean(s["differs_from_the_committee_track"], q["sound_id"], "differs_from_the_committee_track"),
                       "not_settled_by_the_sound": clean(s["not_settled_by_the_sound"], q["sound_id"], "not_settled_by_the_sound"),
                       "sound_readings": clean(s["readings"], q["sound_id"], "readings"), "sound_note": clean(s["note"], q["sound_id"], "note"),
                       "printed_on_the_card": " | ".join(x for x in (q["printed_on_the_card"], q["title_piece"]) if x),
                       "printed_in_the_text": q["printed_in_the_text"], "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    for x in ps:
        s = sentences[int(x["sentence"]) - 1]
        quotes.append({"id": x["id"], "speaker": "Sen. Chris Van Hollen", "turn": "", "turn_start": "", "turn_end": "", "turn_speaker": "",
                       "committee_captions": "", "sound_file": POST, "sound_id": f"sentence {x['sentence']} of the post", "sound_reading": s,
                       "printed_on_the_card": " | ".join(y for y in ((s if x["printed_on_the_card"] == "yes" else ""), x["title_piece"]) if y),
                       "printed_in_the_text": x["printed_in_the_text"], "kept_out_of_the_quotation": ""})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)
    Q = {q["id"]: q for q in quotes}
    TX = {q["id"]: pieces(q["printed_in_the_text"]) for q in qs}
    PX = {x["id"]: pieces(x["printed_in_the_text"]) for x in ps}

    capsha, postsha = sha(REC / "committee_captions_lines.tsv"), sha(HERE / POST)
    def srow(qid, value):
        q = Q[qid]
        return (f"S.{qid}", value, f"{q['sound_file']}, row {q['sound_id']}, as_heard: \"{q['sound_reading']}\"; readings: {q['sound_readings']} (committee captions, turn {q['turn']}, {q['turn_speaker']}, webcast {q['turn_start']})", sha(HERE / q["sound_file"]))
    rec = [("H.date", HEARING_DAY, f"the hearing's date, as the committee's page gives it (sources.tsv S1); a {hearing.strftime('%A')}", "")]
    what = {"V6": "row 1's first piece, its highlight and the title's first quotation; claims.tsv C1", "V7": "row 1's second piece; claims.tsv C2; LIMITS.md, item 4",
            "V9": "LIMITS.md, item 5; claims.tsv T9", "V5b": "LIMITS.md, item 3", "LV2": "claims.tsv T11", "LV3": "claims.tsv T11"}
    assert set(what) == {q["id"] for q in qs}
    rec += [srow(q["id"], what[q["id"]]) for q in qs]
    rec += [
        ("T.round", f"turns {a} to {b}", f"the committee's captions: the chair calls the senator in turn {a - 1} and the next senator in turn {b + 1}; turn {a} ({rnd[0]['speaker']}) starts {rnd[0]['start']}, turn {b} ({rnd[-1]['speaker']}) ends {rnd[-1]['end']} on the captions' clock; the turns between: "
         + "; ".join(f"{t['turn']} {t['speaker']}" for t in rnd), capsha),
        ("N.round_seconds", str(round_s), f"seconds from the start of turn {a} ({rnd[0]['start']}) to the end of turn {b} ({rnd[-1]['end']}) on the captions' clock (row T.round)", ""),
        ("N.round_minutes", str(round_min), f"whole minutes in {round_s} seconds (row N.round_seconds)", ""),
        ("T.lines", f"turns {Q['V6']['turn']} and {Q['V7']['turn']}", f"the card's two lines of the hearing stand in turns {Q['V6']['turn']} ({Q['V6']['turn_speaker']}) and {Q['V7']['turn']} ({Q['V7']['turn_speaker']}) of the committee's captions; LH12-V6 before LH12-V7", capsha),
    ]
    for key, turn, words in CAPTION_WORDS:
        assert words in T[turn]["text"], key
        rec.append((key, f"turn {turn}", f"the committee's captions, turn {turn} ({T[turn]['speaker']}, webcast {T[turn]['start']}), uncorrected and not read against the sound: {words}", capsha))
    v7_reply = note_words(S, "LH12-V7", r'a second voice then says "([^"]+)"')
    v7_on = note_words(S, "LH12-V7", r'the senator goes on "([^"]+)"')
    v6_on = note_words(S, "LH12-V6", r'the senator goes on "([^"]+)"')
    rec += [
        ("R.v7_reply", v7_reply, f"{SOUND}, the note to row LH12-V7 (a note of the reading, not its column as_heard): \"{S['LH12-V7']['note']}\"", sha(HERE / SOUND)),
        ("R.v7_on", v7_on, "the same note", sha(HERE / SOUND)),
        ("X.post", f"{p['id']}; {p['address']}; @{p['author_handle']}; {p['author_name']}", f"{POST}: the post's id, address, author handle and name", postsha),
        ("X.created", created.date().isoformat(), f"{POST}, column created_at_as_given: {p['created_at_as_given']} (posted_utc {p['posted_utc']}); a {created.strftime('%A')}", postsha),
    ]
    for i, s in enumerate(sentences, 1):
        rec.append((f"X.s{i}", f"sentence {i}", f"{POST}, column text_as_returned_json, line {i} of the text: \"{s}\"", postsha))
    rec += [
        ("N.days", str(days), f"days from the hearing's date ({HEARING_DAY}, row H.date) to the date in the post's own created_at ({created.date().isoformat()}, row X.created): {created.date().isoformat()} minus {HEARING_DAY}; no clock time of the hearing is used", ""),
        ("N.weekdays", f"{hearing.strftime('%A')}; {posted.strftime('%A')}", f"the weekdays of {HEARING_DAY} and {posted.isoformat()}, computed from the two dates", ""),
        ("M.van_hollen", M["party_state"], f"record/member_van_hollen.tsv: {M['senator']}, {M['party_state']}, a member of the committee who spoke at the hearing ({M['spoke']})", sha(REC / "member_van_hollen.tsv")),
        ("M.money", MONEY["corrected_usd"], f"record/member_money_van_hollen.tsv: member key {MONEY['member_key']}, column corrected_usd ({MONEY['corrected_lines']} lines), read from {MONEY['source_file']} (sha256 {MONEY['source_sha256']}): gifts from people who name Anthropic as their employer to the senator's committees, reports received through Dec. 9, 2026", sha(REC / "member_money_van_hollen.tsv")),
    ]
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    rests = {"V": "quotes.tsv V6, V7; S.V6; S.V7; T.lines", "P": "quotes.tsv P1, P3; X.s1; X.s3"}
    el = [("kicker", "kicker", spec["kicker"], "H.date; N.days"),
          ("title.ink", "title", spec["headline"][0][0].strip(), "quotes.tsv V6; S.V6; N.weekdays"),
          ("title.accent", "title", spec["headline"][1][0].strip(), "quotes.tsv P1; X.s1; N.weekdays")]
    for i, r in enumerate(spec["rows"], 1):
        el.append((f"row{i}.who", "row", r["who"], {1: "M.van_hollen", 2: "X.post"}[i]))
        el.append((f"row{i}.when", "row", r["when"], {1: "H.date; T.lines", 2: "X.created"}[i]))
        el.append((f"row{i}.text", "row", r["text"].replace("[[", "").replace("]]", ""), rests[r["quote_id"]]))
        for j, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", h, rests[r["quote_id"]] + ": the words the title quotes"))
    for i, pt in enumerate(spec["strip"], 1):
        el.append((f"strip{i}.date", "strip", pt["date"], pt["key"]))
        el.append((f"strip{i}.event", "strip", pt["event"], pt["key"]))
    el += [("big.rule", "big", "(the accent rule beside the number)", "N.days"),
           ("big.num", "big", spec["number"], "N.days; H.date; X.created"),
           ("big.label", "big", spec["number_label"], "N.days; H.date; X.created")]
    for i, x in enumerate(spec.get("foot_small", []), 1):
        el.append((f"foot.small{i}", "foot", x, "sources.tsv"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    usd = MONEY["corrected_usd"]
    money_words = f"{int(float(usd)):,} dollars"
    s1, s2, s3 = sentences
    published = "https://x.com/kevinnbass/status/2134415245279887757"
    gifts = "https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts/blob/main/figures/PN3-note-on-the-members-table-corrected-on-dec-18/employee_gifts.tsv#L1234-L1240"
    claims = [
        ("C1", "CARD", "card", f"At the hearing of {ap(hearing)}, a {hearing.strftime('%A')}, Senator Van Hollen said to the Secretary of Commerce: \"{Q['V6']['sound_reading']}\"", "S.V6; T.lines; H.date; N.weekdays"),
        ("C2", "CARD", "card", f"At the same hearing the senator said: \"{Q['V7']['sound_reading']}\"; it comes after the first line.", "S.V7; T.lines"),
        ("C3", "CARD", "card", f"On X on {ap(posted)}, a {posted.strftime('%A')}, the senator posted: \"{s1}\" and \"{s3}\"", "X.post; X.created; X.s1; X.s3; N.weekdays"),
        ("C4", "CARD", "card", f"The two statements are {days} {v['UNIT']} apart by their dates.", "N.days; H.date; X.created"),
        ("C5", "CARD", "card", f"The senator's party and state: {party(M['party_state'])}", "M.van_hollen"),
        ("T1", "TEXT", "claim; medium; long", f"The hearing was on a {hearing.strftime('%A')} and the post on a {posted.strftime('%A')}.", "N.weekdays; H.date; X.created"),
        ("T2", "TEXT", "claim; medium; long", f"The senator to the Secretary at the hearing: \"{TX['V6'][0]}\"", "S.V6"),
        ("T3", "TEXT", "claim; medium; long", f"The senator's post: \"{PX['P1'][1]}\" (the texts set the apostrophe straight; the post as saved has a typographic one)", "X.s1"),
        ("T4", "TEXT", "long", f"The senator posted {days} {v['UNIT']} after the hearing by calendar date.", "H.date; X.created; N.days"),
        ("T5", "TEXT", "claim; medium", f"The senator's post also says what the senator wants: \"{PX['P3'][1]}\"", "X.s3"),
        ("T6", "TEXT", "medium; long", f"The senator's round at the hearing is {round_min} minutes long by the captions' clock ({round_s} seconds, turns {a} to {b}). The round includes the Secretary’s replies.", "T.round; N.round_seconds; N.round_minutes; T.trade_team; T.reply"),
        ("T7", "TEXT", "claim; medium; long", f"The senator had the floor on {hearing.strftime('%A')}, {ap(hearing)}.", "T.round; H.date; N.weekdays"),
        ("T8", "TEXT", "claim; medium; long", f"The poster describes the danger of American chips reaching China as the theme of Van Hollen’s round. That is a summary of a discussion that included Megaspeed, the Entity List and the diffusion rule. See {published} paragraphs 2, 7 and 20.", "T.round; S.V9; T.not_added; T.chart; S.LV2; S.LV3; S.V7"),
        ("T9", "TEXT", "long (hearing context)", f"The senator at the hearing: \"{TX['V9'][0]}\"", "S.V9"),
        ("T10", "TEXT", "long", "Van Hollen presented a chart of how many companies Commerce added to the Entity List each year, according to the committee’s uncorrected captions for turn 195.", "T.chart"),
        ("T11", "TEXT", "long (hearing context)", f"Of the diffusion rule the senator asked whether \"{TX['LV3'][0]}\" and told the Secretary \"{TX['LV2'][0]}\"", "S.LV3; S.LV2"),
        ("T12", "TEXT", "claim; medium; long (context for all three)", f'Van Hollen told Lutnick "{TX["V5b"][0]}" before the negligence remark. The immediate subject was the addition of companies to the Entity List. See LIMITS.md item 3.', "S.V5b; T.chart; S.V6"),
        ("T13", "TEXT", "long", "The Secretary said the trade team had done an incredible job of creating a stable relationship with China (the committee's captions, turn 196, uncorrected, not read against the sound; the turn ends cut off), and the senator's line LH12-V7 follows in turn 197.", "T.trade_team; T.lines; S.V7"),
        ("T14", "TEXT", "long", f"The senator at the hearing: \"{TX['V7'][0]}\"", "S.V7"),
        ("T15", "TEXT", "long", f"The senator’s first sentence, with the original apostrophes, reads \"{PX['P1'][0]}\"", "X.s1"),
        ("T16", "TEXT", "long", f"The senator's post: \"{PX['P3'][0]}\"", "X.s3"),
        ("T17", "TEXT", "published long (filing context)", f"The Van Hollen Victory Fund, a joint fundraising committee, received {MONEY['corrected_lines']} individual contributions totaling {money_words}. The contributors listed Anthropic or Anthropic PBC as employer. The total covers reports received through Dec. 9, 2026. See {gifts} (committee C00487207, filing 2022916).", "M.money; sources.tsv S7"),
        ("T18", "TEXT", "long", "This entry holds both statements and the committee's captions of the whole hearing.", "X.post; sources.tsv S1"),
        ("T19", "TEXT", "long", f'The senator qualified support for American leadership by writing "{s2}"', "X.s2"),
        ("T20", "TEXT", "claim; medium; long", f"The poster assumes a pause enacted in Washington would bind American companies and stop work at American labs. Van Hollen’s post calls for safeguards without specifying who would be bound. See {published} paragraphs 11 and 15.", "X.s1; X.s2; X.s3"),
        ("T21", "TEXT", "medium; long", f"The senator’s post does not specify whether a pause would cover labs in China or how it would reach them. See {published} paragraphs 12, 19 and 22.", "X.s1; X.s2; X.s3"),
        ("T22", "TEXT", "long", f"The poster argues that the Senate cannot halt work in China and considers two cases depending on whether the pause covers China. The senator’s post gives no such analysis of the Senate’s powers. See {published} paragraphs 13–15 and 19.", "X.s1; X.s2; X.s3"),
        ("T23", "TEXT", "medium; long", f"The poster predicts a head start for China if American labs pause and Chinese labs continue. The long text also argues that this advantage would be worth more than chips. These are the poster’s judgments. See {published} paragraphs 15, 16 and 18.", "X.s3"),
        ("T24", "TEXT", "claim; medium; long", f"The poster asks whether the pause would reach China. The long text asks why American labs should pause without that assurance. See {published} paragraph 23.", "X.s1; X.s2; X.s3"),
        ("T25", "TEXT", "long", f"The poster extends the negligence remark to Commerce allowing American chips to reach China. That goes beyond the words quoted. The senator was discussing Entity List additions. See {published} paragraph 17.", "T.chart; S.V5b; S.V6; S.V7"),
        ("T26", "TEXT", "long (hearing context)", "The reading’s note records a second voice disputing that China got the chips. The committee’s uncorrected captions identify the speaker in turn 198 as Lutnick. See LIMITS.md item 4.", "R.v7_reply; T.reply; S.V7"),
        ("T27", "TEXT", "published long only", f"The first addition before the repository link presents Van Hollen as promoting Anthropic’s position. This is the poster’s interpretation. The records here establish no link between contributions and the senator’s words. See {published} paragraph 24 and LIMITS.md item 7.", "X.s1; X.s2; X.s3; M.money"),
        ("T28", "TEXT", "published long only", f"The poster’s allegation of a payment of nearly six figures by Anthropic to Van Hollen is unsupported. The filings show individual gifts to the Van Hollen Victory Fund. They do not show a company payment to the senator. See {published} paragraph 25 and {gifts} (individual contributions to a joint fundraising committee).", "M.money"),
        ("T29", "TEXT", "published long only", f"The poster’s third addition is a skeptical aside. It supplies no evidence for the preceding allegation. See {published} paragraph 26.", "M.money"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "texts", "sentence", "rests_on"], claims)

    tv = dict(v, ROUND_A=a, ROUND_B=b, ROUND_S=round_s, ROUND_MIN=round_min, T_V6=Q["V6"]["turn"], T_V7=Q["V7"]["turn"],
              Q_V6=Q["V6"]["sound_reading"], Q_V7=Q["V7"]["sound_reading"], Q_V9=TX["V9"][0], Q_V5B=TX["V5b"][0],
              S1=s1, S2=s2, S3=s3, V7_REPLY=v7_reply, V7_ON=v7_on, V6_ON=v6_on, CREATED_DAY=created.date().isoformat(), CREATED_TIME=created.strftime("%H:%M:%S"),
              HEARING_DAY=HEARING_DAY, MONEY=f"{int(float(usd)):,}.{usd.split('.')[1]} dollars", ADDRESS=p["address"])
    for name in ("README", "LIMITS"):
        (HERE / (name + ".md")).write_text(fill((HERE / "build" / (name + ".template.md")).read_text(encoding="utf-8"), tv), encoding="utf-8")
    print(f"make_record: {len(turns)} turns; round turns {a} to {b}, {round_s} s ({round_min} min); lines in turns {Q['V6']['turn']} and {Q['V7']['turn']}; "
          f"hearing {HEARING_DAY} ({hearing.strftime('%A')}), post {created.date()} ({posted.strftime('%A')}): {days} {v['UNIT']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
