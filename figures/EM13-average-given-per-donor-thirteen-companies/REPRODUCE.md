# Reproduce: the average given per donor, 13 technology companies

This folder stands at `figures/EM13-average-given-per-donor-thirteen-companies/` of the repository. The script needs Python 3 and its standard library only; it was run with Python 3.14.4. Run it from the repository's root.

The table is plain tab-separated text, UTF-8, one header line, ending in a newline, with no quoting.

## The steps

1. Remake the table and print the averages and ratios:
   `python3 -I -B figures/EM13-average-given-per-donor-thirteen-companies/build/average_given.py`
   It writes `record/averages.tsv` of this folder (the same bytes as the table here) and prints, for each basis, Anthropic's average, the pooled average of the 12, the ratio, and the other forms in `LIMITS.md`.
2. Compare without writing:
   `python3 -I -B figures/EM13-average-given-per-donor-thirteen-companies/build/average_given.py --check`
   Its last line is `check: PASS`, or `check: FAIL` with exit code 1 and the first line that differs.
3. Show that the check can fail:
   `python3 -I -B figures/EM13-average-given-per-donor-thirteen-companies/build/average_given.py --check --plant-error`
   It adds $1.00 to one Anthropic line in the tally by donor only. The run must stop with `CHECK FAILED` and exit code 1.

## What the script does

1. Reads the nine files of `sources.tsv` and stops unless each has the sha256 listed there.
2. Makes the corrected lines: the published lines (`data/controls/employee_lines/part-01.tsv` to `part-04.tsv`) less the rows of `figures/SD6-same-day-employer-bars/record/lines_went.tsv`, plus those of `lines_came.tsv`, matched by company, filing and line. It stops if a row taken out is not found or a row put in is already there. It checks that, among the 13 companies, the correction changes rows of exactly ten: all but OpenAI, Qualcomm and Micron.
3. Finds the line of `figures/EM11-gifts-by-month-anthropic-beside-four-employers/record/open_row.tsv` once among the published and once among the corrected lines. It checks that `figures/BR1-blunt-rochester-campaign-refunds/record/conduit_lines.tsv` holds that line's receipt and a refund of the same amount on the same day. It leaves the line out on both bases.
4. For each basis and company, it keeps the lines of channel `employees` dated 2025-01-01 or later. It sums each member's net in whole cents and leaves out a member at or below zero. It then sums each donor's net over the kept lines and stops unless the dollars by donor equal the dollars by member. Donors are those with a net above zero.
5. Writes per company the net dollars, donors, average (net dollars over donors) and median of the donors' nets, then a pooled row of the 12 companies other than Anthropic: their net dollars and donors added, their average, and the median over all their donors' nets. It checks that the pooled row is the sum of its 12 rows.

Bases: `main` takes the corrected lines for Anthropic, Google, Microsoft and Amazon and the first count for the other nine. `second` takes the corrected lines for the ten companies the correction changes. Column `lines_used` says which lines each row took.

## What is here

| Path | What it is |
|---|---|
| `README.md` | what the numbers are, and the one command |
| `LIMITS.md` | what the numbers do not show |
| `REPRODUCE.md` | these directions |
| `CHECKS.md` | the runs and what they printed |
| `build/average_given.py` | makes `record/averages.tsv` from the repository's files, with its checks |
| `record/averages.tsv` | per basis: 13 companies and the pooled row of the 12 |
| `sources.tsv` | the repository files read, with sha256 and bytes |
| `MANIFEST.tsv` | sha256 and bytes of every file here but itself |
