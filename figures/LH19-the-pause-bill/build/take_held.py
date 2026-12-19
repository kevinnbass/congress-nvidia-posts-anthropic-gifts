#!/usr/bin/env python3
"""Copy the held sources into record/, each only if its sha256 is the one named here (any other copy is refused).

    python3 -I -B build/take_held.py DIG_PAGES FETCH_FOLDER STORE_PAGE LH12_ENTRY LH7_ENTRY

DIG_PAGES     the govinfo pages saved by the dig D12 (S. 5493 as introduced, HTML; its status file of that day)
FETCH_FOLDER  the two status files fetched again on Dec. 19, 2026 (S. 5493 and its House companion H.R. 10538), with the
              fetch log MANIFEST.tsv (utc, address, http, sha256, file)
STORE_PAGE    the saved page of the shared store that holds S. 5493 as introduced, PDF (body.pdf)
LH12_ENTRY    the published entry LH12-lutnick-hearing-one-day-apart of this repository: its record/ holds Senator Van Hollen's
              post as a one-row table, copied here unchanged; five rows of its record.tsv are copied letter for letter into
              record/lh12_rows_cited.tsv
LH7_ENTRY     the published entry LH7-lutnick-hearing-what-congress-gave of this repository: two rows of its record.tsv (the
              law's paragraph for the Bureau of Industry and Security) are copied letter for letter into record/lh7_rows_cited.tsv
"""
import hashlib, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
DIG = {"BILLS-119s5493is.htm": "b648b313f1874d503b1c9170909057ddc2ea2c36a1c9bc4fb7873e657efc8f01"}
DIG_STATUS = "527a1b8170fbfdc9a34a27efcd24f854695e93a588027f693d62d7b1c95800e2"     # the dig's status file of Dec. 19, 2026, 20:31:50Z
FETCH = {"BILLSTATUS-119s5493.xml": "527a1b8170fbfdc9a34a27efcd24f854695e93a588027f693d62d7b1c95800e2",
         "BILLSTATUS-119hr10538.xml": "e5d5e9402befdd0323aef582eaf73867edd4b3ea3531750d783d21f0377e6ddd"}
FETCH_LOG = "c2454de6ee18814a80d8908bbf2cf332bb624fae6bd4456759c2c911df793e6e"
PDF = ("BILLS-119s5493is.pdf", "358f72dfc3c2ede7378123f0468e8fe312e1cce2d6bffbb00b090b692079bbbe")
LH12_POST = ("x_post_2134065757109563484.tsv", "cb7e1bbb0e3dd0859c1712256a294b02185a5b584d55197e7f870528b91f867b")
LH12_RECORD = "ac24820c6c8fa449bc748bb1d9a6e401aec9212d0349fcb35f9bd75a36f2b186"
LH12_KEYS = ["H.date", "S.V6", "S.V7", "S.V9", "T.chart"]
LH7_RECORD = "46f97e1a4e2d4fabc53f3d3373c115e6013aefa82d26e948b482578bcb6185bb"
LH7_KEYS = ["L.heading", "L.amount"]
COMMIT = "6167c7d85839a6aaf6d5b7f6d8ac7d3d42432479"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def take(src, name, want):
    b = Path(src).read_bytes()
    if sha(b) != want:
        raise SystemExit(f"take_held: {name} is not the copy named (sha256 {sha(b)})")
    (REC / name).write_bytes(b)


def cite(record_tsv, want, keys, entry, out):
    b = Path(record_tsv).read_bytes()
    if sha(b) != want:
        raise SystemExit(f"take_held: {entry}/record.tsv is not the copy named (sha256 {sha(b)})")
    lines = b.decode("utf-8").splitlines()
    rows = {l.split("\t", 1)[0]: l for l in lines[1:]}
    body = [lines[0] + "\tcited_from"] + [rows[k] + f"\t{entry}/record.tsv at commit {COMMIT}" for k in keys]
    (REC / out).write_text("\n".join(body) + "\n", encoding="utf-8")


def main(argv):
    if len(argv) != 5:
        print(__doc__, file=sys.stderr); return 2
    dig, fetch, store, lh12, lh7 = (Path(a) for a in argv)
    for n, w in DIG.items():
        take(dig / n, n, w)
    if sha((dig / "BILLSTATUS-119s5493.xml").read_bytes()) != DIG_STATUS:
        raise SystemExit("take_held: the dig's status file is not the copy named")
    for n, w in FETCH.items():
        take(fetch / n, n, w)
    take(fetch / "MANIFEST.tsv", "fetch_log.tsv", FETCH_LOG)
    take(store / "body.pdf", *PDF)
    take(lh12 / "record" / LH12_POST[0], *LH12_POST)
    cite(lh12 / "record.tsv", LH12_RECORD, LH12_KEYS, "LH12-lutnick-hearing-one-day-apart", "lh12_rows_cited.tsv")
    cite(lh7 / "record.tsv", LH7_RECORD, LH7_KEYS, "LH7-lutnick-hearing-what-congress-gave", "lh7_rows_cited.tsv")
    print("take_held: 7 files and 2 tables of cited rows, each from the copy its sha256 names")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
