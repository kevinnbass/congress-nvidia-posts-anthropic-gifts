# A note on the comparison post of Dec. 3, 2026

Dated Dec. 10, 2026. Counted and compared by script; not checked by a person.

The post (https://x.com/kevinnbass/status/2128633014523461987, Dec. 3, 2026, 23:30 UTC, 5:30 PM Central) sets money from Anthropic's side beside money from Nvidia's side to the Senate Banking Committee "since January 2026", in six lines. Four of the six are the figures of this repository's tables. Two are not, both of them Nvidia's: the post gives a smaller sum and fewer senators than the tables do. The post is not changed; this note is the record of the difference.

| Line of the post | The post | The tables here |
|---|---|---|
| Employees, Anthropic | $1,043,600 (14 senators) | $1,043,600.00 to 14 senators |
| Employees, Nvidia | $7,300 (6 senators) | $7,868.85 to 8 senators |
| Company PAC, Anthropic | $30,000 (12 senators) | $30,000.00 to 12 senators |
| Company PAC, Nvidia | $0 | $0.00 |
| Lobbyists named on the company's filings, Anthropic | $49,000 (12 senators) | $49,000.00 to 12 senators |
| Lobbyists named on the company's filings, Nvidia | $15,250 (7 senators) | $22,750.00 to 9 senators |

The senators counted are the 23 of the post of the same day: the committee's 24 members without Tina Smith. Gifts are those dated Jan. 1, 2026 or later. `lines.tsv` holds this table with the column each figure comes from; `build/reproduce.py` rebuilds the right-hand column from the repository's tables and tests it (`REPRODUCE.md`).

## Why the two Nvidia lines differ

The post's two Nvidia lines were a draft count made that afternoon. The full count, by the rules used for Anthropic's side, was finished nine minutes after the post went up, and it is the one in the tables.

- **Employees.** The draft: $7,256.45 in 37 gifts to 6 senators (the post rounds it to $7,300), from one reading of the Federal Election Commission's bulk file of contributions, with two senators' rows taken from a count of Nov. 30. The full count: $7,802.70 in 41 gifts to 8 senators, made with the code used for Anthropic's employees (gifts through conduits, 48-hour notices, the shares that joint fundraising committees report). Four more lines, $66.15, stand in two reports that came on file later (FEC reports 2057411 and 2058201): $7,868.85 in 45 lines, the tables' figure.
- **Lobbyists.** The draft: $15,250 in 15 gifts to 7 senators, from a match of lobbyists' names. The full count: $22,750 in 18 gifts to 9 senators, by the rule used for Anthropic's lobbyists (a lobbyist named on a registration or a report for the client that covers the quarter of the gift). Over all years on file the rule dropped five gifts ($4,500) dated before a registration's effective date or paid to a party committee, and added six ($11,500) that the match of names had missed. Lobbyists' own contribution reports were on file through June 30, 2026: for this line "since January 2026" is the first half of 2026.

`record/counts_made_on_dec_3.tsv` holds the draft, the full count and the tables' figures, with the time each was written.

## What else a reader of the post may look for

- The draft and the full count both put the Nvidia employees' line under $8,000. The Anthropic employees' line is $1,043,600.00.
- The tables hold a second count of Anthropic employees' gifts, made the same way for every employer: $1,049,200.00 to 16 of these senators since Jan. 1, 2026 (`data/money/member_totals.tsv`, column `anthropic_employee_replay_since_2026`). The post's $1,043,600 is the main count.
- Four of the 8 senators on the Nvidia employees' line have under $200 on it.
- Nvidia's PAC. The post's $0 stands. A committee named NVIDIA CORPORATION EMPLOYEES FEDERAL POLITICAL ACTION COMMITTEE (NVPAC) is registered with the Federal Election Commission (C00960070, first filing Aug. 27, 2026). Its two reports on file, through Nov. 23, 2026, show no contribution to a candidate (read at the Commission's API on Dec. 10, 2026).

See `LIMITS.md` for what this note does not show.
