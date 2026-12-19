#!/usr/bin/env python3
"""Make record/x_post_2133616967063888160.tsv, a one-row table of the post's own fields, from the answer a reader of X
gave for the post (the FxTwitter reader, https://api.fxtwitter.com/i/status/2133616967063888160). The answer itself is
not held in this entry; the table names its sha256, and this script refuses another.

    python3 -I -B build/make_x_post_table.py PATH/TO/2133616967063888160.json

Columns: address, id, posted_utc, author_handle, author_name, text_as_returned_json (the post's text exactly as returned,
written as one JSON string so that its line breaks stay in one cell), reader_answer_sha256.
"""
import datetime as dt, hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "d11722b88b9ffd2423f9712e576dd348b16330f3efe98ce7329254d0ba78bc7f"
COLS = ["address", "id", "posted_utc", "author_handle", "author_name", "text_as_returned_json", "reader_answer_sha256"]


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("this is not the reader's answer named in the table", file=sys.stderr); return 1
    t = json.loads(raw)["tweet"]
    row = [f"https://x.com/{t['author']['screen_name']}/status/{t['id']}", str(t["id"]),
           dt.datetime.fromtimestamp(t["created_timestamp"], dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           t["author"]["screen_name"], t["author"]["name"], json.dumps(t["text"], ensure_ascii=False), SHA]
    assert all("\t" not in x and "\n" not in x for x in row)
    (HERE / "record" / "x_post_2133616967063888160.tsv").write_text("\t".join(COLS) + "\n" + "\t".join(row) + "\n", encoding="utf-8")
    print("make_x_post_table: one row;", row[2], "@" + row[3], len(t["text"]), "characters of text")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
