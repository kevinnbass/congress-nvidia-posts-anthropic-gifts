# Checks

No person checked anything in this folder.

Made by the script in this folder (`build/reproduce.py`; the lines it prints are in `expected/reproduce.out`):

- The roster table lists 24 members of the Senate Banking Committee.
- The post's three Anthropic lines fit the 24 without one member, and only one: Tina Smith.
- For each of the six lines of `lines.tsv`, the tables' sum and number of senators equal the file's, and the file's "post_equals_tables" is right: four lines "yes", the two Nvidia lines of employees and lobbyists "no".
- Nvidia employees' lines since Jan. 1, 2026: 45 lines, $7,868.85; without the 4 lines of FEC reports 2057411 and 2058201 ($66.15): $7,802.70.
- Four of the 8 senators on the Nvidia employees' line have under $200 on it.
- The second count of Anthropic employees' gifts since Jan. 1, 2026: $1,049,200.00 to 16 senators.
- Self-test (`--plant`): with one dollar added to one senator's Nvidia sum in memory, one test fails and the script says the planted dollar is caught (`expected/reproduce.plant.out`).

Made before this folder was written, by scripts that are not in it:

- The draft's and the full count's sums, numbers of gifts and senators and times (`record/counts_made_on_dec_3.tsv`) are copied from the author's working record of Dec. 3, 2026.
- The lines on Nvidia's PAC were read at the Federal Election Commission's API on Dec. 10, 2026: the committee's record (C00960070, first filing Aug. 27, 2026), its two reports (Aug. 17 to Sept. 30 and Oct. 1 to Nov. 23, 2026) and the 15 itemised disbursements of those reports, none of them to a committee.
