"""Read daily archive reports through the project's original numbered-file parser and ledger."""
import collections
import functools
import zipfile
from pathlib import Path

from common import ARCHIVE as B, WORK as HERE


def configure(fd, committee_ids, index_rows, latest):
    project_filings = fd.FIL
    saved_reports = fd.reports_of
    rows = [r for r in index_rows() if r["filer_id"] in committee_ids and r["base_form"] in ("F3", "F3X")]
    indexed = {int(r["file_number"]): r for r in rows}
    active = collections.defaultdict(list)
    for r in latest(rows):
        active[r["filer_id"]].append(r)
    virtual_filings = HERE / "work" / "own_filing_paths"
    selected = {}

    def iso(s):
        return fd.iso(s)

    def end_order(r):
        return r["to"], r["file"]

    for cid in sorted(committee_ids):
        folder = virtual_filings / cid
        folder.mkdir(parents=True, exist_ok=True)
        reports = {}
        covered = {(iso(r["cov_from"]), iso(r["cov_through"])) for r in active[cid]}
        for fn, r in saved_reports(cid).items():
            old = project_filings / cid / f"{fn}.fec"
            if old.is_file() and fn not in indexed and (r["frm"], r["to"]) not in covered:
                reports[fn] = dict(r, archive_day="", report_code=r["kind"], basis="saved project filing")
        for r in active[cid]:
            fn = int(r["file_number"])
            reports[fn] = dict(cid=cid, file=fn, form=r["form_type"], kind=r["report_code"], frm=iso(r["cov_from"]),
                               to=iso(r["cov_through"]), filed=iso(r["day"]), receipts=0.0, archive_day=r["day"],
                               report_code=r["report_code"], basis="daily archive")
        for fn in reports:
            (folder / f"{fn}.fec").touch(exist_ok=True)
        selected[cid] = dict(sorted(reports.items(), key=lambda item: end_order(item[1])))

    def numbered(path):
        cid, fn = path.parent.name, int(path.stem)
        if fn not in selected[cid]:
            return "", []
        if fn not in indexed:
            return old_numbered(project_filings / cid / path.name)
        r = indexed[fn]

        def form_lines():
            with zipfile.ZipFile(B / f"{r['day']}.zip") as z, z.open(r["member"]) as f:
                for n, raw in enumerate(f, 1):
                    if n <= 2 or raw.lstrip(b'"').startswith((b"SA", b"SB")):
                        fields = raw.rstrip(b"\r\n").decode("latin-1").split("\x1c")
                        fields[0] = fields[0].strip('"')
                        if fields[0]:
                            yield n, fields

        return r["form_type"], form_lines()

    old_numbered = fd.numbered
    old_name = fd.committee_name

    @functools.cache
    def committee_name(cid):
        rows = active.get(cid)
        if rows:
            return max(rows, key=lambda r: (r["cov_through"], int(r["file_number"])))["name"]
        return old_name(cid)

    fd.FIL = virtual_filings
    fd.reports_of = lambda cid: selected.get(cid, {})
    fd.numbered = numbered
    fd.committee_name = committee_name
    return selected
