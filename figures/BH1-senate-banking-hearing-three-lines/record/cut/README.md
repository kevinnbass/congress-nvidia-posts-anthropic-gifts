# Senate Banking: three lines of gifts, after two corrections

A cut of the public tables of `github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts` at commit `213a9712508fa6bfa7d3a1d5ed26094a33262aae`, made by one script (`make_cut.py`, in this folder).
Counted by script; not checked by a person. `SUMMARY.txt` gives the figures in words; `figures.tsv` gives each as a cell.

## The three lines

1. **Employees' line.** Gifts from people who list Anthropic as their employer, line by line, from the receiving committees' and the
   conduits' reports to the FEC (`employees_lines.tsv`, 172 lines for the 24 members). The employer cells on these lines, as filed:
   "ANTHROPIC" (90); "Anthropic" (28); "Anthropic PBC" (21); "ANTHROPIC PBC" (18); "Anthropic, PBC" (10); "ANTHROPIC, PBC" (4); an empty cell (1). The table's own columns say where each line was read.
2. **The PAC's line.** Lines of Anthropic PBC Political Action Committee (C00946111) to the committees of the 24, from the PAC's own
   reports (`pac_lines.tsv`). A senator's sum is the gifts less the lines that take them back.
3. **Lobbyists' line.** Gifts that lobbyists report on form LD-203, counted in the quarters when a lobbying filing for Anthropic
   names the lobbyist (`lobbyists_lines.tsv`; the `rule` cell of each line names the quarter). For the 24 every line is of one of
   6 outside firms: AQUIA GROUP INC.; AVENUE SOLUTIONS; FIERCE GOVERNMENT RELATIONS; KOUNTOUPES DENHAM CARR & REID, LLC; NAVIGATORS GLOBAL LLC (FORMERLY DC NAVIGATORS, LLC); TOWER 19.

The three lines are three kinds of giver. They are never added into one sum under the company's name; `three_lines_together_usd`
is the three sums side by side, added.

## The two corrections

The published tables and the post of Dec. 3 hold two gifts that this cut leaves out (`lines_left_out.tsv`, with the filing, the
line number and the transaction id of each line):

- **Employees' line: $7,000.00, dated Sept. 20, 2026.** Earmarked through the conduit ActBlue for Lisa Blunt Rochester for Senate.
  The conduit's report FEC-2033365 lists the receipt and, the same day, a refund of the same amount to the same name. The published
  entry `figures/BR1-blunt-rochester-campaign-refunds` records both lines. This cut takes the one line out of the employees' table
  (`corrections/employees_line_left_out.tsv`).
- **The PAC's line: $3,500.00, dated Aug. 6, 2026.** The PAC's report FEC-2013792 lists the gift; its later report FEC-2055736 lists
  the same amount as a negative line dated Oct. 21, 2026 with the purpose "Void - Lisa Blunt Rochester For Senate". The published PAC
  table ends before that report. This cut adds the report's nine lines to the PAC table (`corrections/pac_report_FEC-2055736_lines.tsv`);
  one of the nine is for a member of this committee.

With both: employees' line $1,093,940.00 to 17 senators (the published table: $1,100,940.00 to 17); the PAC's line $26,500.00 to 11 senators
(the published table: $30,000.00 to 12). No published file is changed by this cut.

## The files

| file | what it holds |
|---|---|
| `senators.tsv` | the 24 members in roster order, each with the three sums, the employees' and the PAC's sums by kind of committee, and two marks |
| `employees_lines.tsv`, `pac_lines.tsv`, `lobbyists_lines.tsv` | every line of the 24, each as its table prints it, with the source id before it |
| `lines_left_out.tsv` | the two gifts left out and the lines that take them back |
| `by_kind_of_committee.tsv` | each line by the kind of committee the gift was made to: sum, lines, senators |
| `rates.tsv` | the same counts for the committee, the Senate, the Senate without the committee, the House and Congress |
| `all_members_flags.tsv` | for each of the 533 members: a gift on each line, yes or no (no sums; see the limits) |
| `take_backs_for_other_members.tsv` | three take-backs for members outside the committee that the employees' table does not yet take off |
| `figures.tsv`, `SUMMARY.txt` | the figures |
| `sources.tsv` | every table read, with its place in the repository and its sha256 |
| `corrections/` | the three small tables the script reads beside the repository |
| `make_cut.py` | the script; run again with `python3 -I -B make_cut.py <clone at the commit> corrections <a new folder>` |
| `MANIFEST.sha256` | the sha256 of every other file here |

## Limits

- **Who spoke at the hearing is not in this cut.** The second group, "the 24 without Tina Smith", is counted here because an earlier
  count of these tables used it; that it is the set of senators who spoke at the hearing of Dec. 3, 2026 has to be shown from the
  hearing's own record. With Tina Smith in, the counts are 20 of 24; without, 19 of 23.
- **A senator counts with any sum above zero.** Of the 19: 1 on the lobbyists' line alone (Cynthia M. Lummis); 2 with none on the
  employees' line (Cynthia M. Lummis; Bernie Moreno); 2 whose gifts on the employees' line are all dated before 2025 (Ruben Gallego; Angela D. Alsobrooks). The three smallest sums of
  the three lines together: Cynthia M. Lummis $2,000.00; Ruben Gallego $2,320.00; Angela D. Alsobrooks $3,520.00.
- **The lobbyists' line counts a lobbyist's own gift,** in a quarter when a lobbying filing names the lobbyist for Anthropic. The
  lobbyist's firm may file for other clients in the same quarter; this cut does not count them.
- **Dates.** The tables hold the filings on file on Nov. 26, 2026. Refunds and voids were read in reports filed through Dec. 9, 2026.
  A share by date ("dated 2025-12-03 or later") is a share by date and nothing more.
- **Kind of committee** is the committee a gift was made to. A joint fundraising committee shares what it receives out to other
  committees; this cut does not follow the shares. The LD-203 form gives no kind of committee: the payee and the honoree are
  printed as filed.
- **The Senate's and Congress's rows are counts, not sums.** A pass over later reports found three take-backs of employees' gifts for
  members outside the committee that the table does not yet take off ($6,000.00 in all; `take_backs_for_other_members.tsv`). Each
  of the three members keeps employees' gifts above zero with the take-back off, so no count in `rates.tsv` moves; sums for all
  members are left out of this cut for that reason.
- **The lobbyists' line for all members** holds 7 lines on which the registrant is Anthropic itself (none for the 24). 0
  of the 533 members would have no gift on any line without those lines.
- **The committee beside the Senate.** Of the Senate's 78 senators with a gift on any of the three lines, 20 sit on this
  committee: the row "the Senate without the 24" sets the committee beside the other 76 senators.
- A record of gifts shows who received them, not why anyone asked what they asked.
