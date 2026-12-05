"""Filed summary offsets and amendment chains."""

SUMMARY = {"F3": dict(total_receipts_period=45, total_disbursements_period=56, cash_on_hand_end_period=29, debts_owed_by_committee=31,
                      individual_itemized_contributions_period=32, individual_unitemized_contributions_period=33, cash_on_hand_beginning_period=57,
                      debts_owed_to_committee=30, total_contributions_period=23),
           "F3X": dict(total_receipts_period=23, total_disbursements_period=25, cash_on_hand_end_period=26, debts_owed_by_committee=28,
                       independent_expenditures_period=52, individual_itemized_contributions_period=29, individual_unitemized_contributions_period=30,
                       cash_on_hand_beginning_period=22, debts_owed_to_committee=27, total_contributions_period=34)}

def _chains(rows: list[dict], by_coverage: bool) -> list[list[dict]]:
    """Versions of one filing, oldest first. An amendment joins the file its header names; with by_coverage, an amendment naming none
    (or one not among the rows) joins the rows of the same coverage period."""
    par: dict = {}

    def find(a):
        par.setdefault(a, a)
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    fns = {r["file_number"] for r in rows}
    orphan = set()
    for r in rows:
        a = r["amends"] if isinstance(r["amends"], int) else None
        if a is not None and a != r["file_number"]:
            par[find(("f", r["file_number"]))] = find(("f", a))      # also when the amended file is before the archives: its amendments still meet there
        if by_coverage and r["amend_flag"] == "A" and (a is None or a not in fns):
            orphan.add((r["cov_from"], r["cov_through"]))
    if by_coverage:
        for r in rows:
            if (r["cov_from"], r["cov_through"]) in orphan:
                par[find(("f", r["file_number"]))] = find(("c", r["cov_from"], r["cov_through"]))
    out: dict = {}
    for r in rows:
        out.setdefault(find(("f", r["file_number"])), []).append(r)
    return [sorted(v, key=lambda r: r["file_number"]) for v in out.values()]
