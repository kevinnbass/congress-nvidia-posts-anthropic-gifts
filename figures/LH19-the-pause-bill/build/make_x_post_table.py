#!/usr/bin/env python3
"""Make record/x_post_2134033302059204714.tsv, a one-row table of the post's own fields, from the answer a reader of X gave
for Senator Bernie Sanders's post of Dec. 18, 2026 (the FxTwitter reader, https://api.fxtwitter.com/i/status/2134033302059204714),
in the form of the entry LH12-lutnick-hearing-one-day-apart's table of Senator Van Hollen's post. The answer itself is not
held in this entry; the table names its sha256, and this script refuses another.

    python3 -I -B build/make_x_post_table.py PATH/TO/2134033302059204714.json

Columns: address, id, created_at_as_given (the field created_at of the answer, letter for letter), posted_utc,
author_handle, author_name, text_as_returned_json (the post's text exactly as returned, written as one JSON string so that
the line breaks stay in one cell), reader_answer_sha256.
"""
import datetime as dt, hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
ID = "2134033302059204714"
SHA = "abe237663e47a284efff64ccc376eed1eb09bdee44398a6cf33b82b1f12f7ae5"
COLS = ["address", "id", "created_at_as_given", "posted_utc", "author_handle", "author_name", "text_as_returned_json", "reader_answer_sha256"]


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("this is not the reader's answer named in the table", file=sys.stderr); return 1
    t = json.loads(raw)["tweet"]
    assert str(t["id"]) == ID
    posted = dt.datetime.strptime(t["created_at"], "%a %b %d %H:%M:%S %z %Y").astimezone(dt.timezone.utc)
    assert int(posted.timestamp()) == t["created_timestamp"]
    row = [f"https://x.com/{t['author']['screen_name']}/status/{t['id']}", str(t["id"]), t["created_at"], posted.strftime("%Y-%m-%dT%H:%M:%SZ"),
           t["author"]["screen_name"], t["author"]["name"], json.dumps(t["text"], ensure_ascii=False), SHA]
    assert all("\t" not in x and "\n" not in x for x in row)
    (HERE / "record" / f"x_post_{ID}.tsv").write_text("\t".join(COLS) + "\n" + "\t".join(row) + "\n", encoding="utf-8")
    print("make_x_post_table: one row;", row[3], "@" + row[4], len(t["text"]), "characters of text")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
