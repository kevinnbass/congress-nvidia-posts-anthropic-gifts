# Reproduce

1. **The bill record.** Download https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119-hr.zip (sources.tsv B1 gives the
   sha256 of the copy read on Dec. 8, 2026). For H.R. 5360, 7757, 9340 and 9925 read each XML file's titles, sponsor, committees and
   actions; record/bills.tsv, record/committees.tsv and record/actions.tsv hold them, every action text as printed. Each action is given a
   station by its kind (record/actions.tsv, columns station and role): introduced; referred; subcommittee mark-up (held, forwarded);
   committee mark-up (held, ordered reported); reported (and placed on the calendar); passed the House (the passage vote; the floor steps
   before it); received in the Senate (and its calendar); Senate floor. A station's date is its first action, the House's passage the
   date of the vote that passed it.
2. **The reports.** Anthropic's own quarterly reports of 2026 at their lda.gov print pages (sources.tsv L-Q1 to L-Q3): record/namings.tsv
   gives each naming with its words as filed and the page's sha256. Outside firms' reports filed for Anthropic, 2025 Q1 to 2026 Q3 (source
   L-REC; 41 reports, 9 firms): record/outside_firms_search.tsv lists each with what was found for the four; the one near match is source
   L-OUT. record/list_of_34.tsv is the list of the 34 bills named by number in those reports (22 Senate bills, 12 House bills).
3. **Clients' counts.** record/clients_counts.tsv: for each bill, the client ids with a counted report that names it, the client names as
   printed and folded two ways, the reports and the quarters (source C-COUNT, Dec. 9, 2026). Source C-FRONTIER is a second count of H.R.
   9925 by its own search; it gives 26 too.
4. **The gifts.** From the gifts study at commit 716a06a (sources G1 to G6): record/house_members_dec7.tsv (431 members, figure and place),
   record/committee_members.tsv (54 members), record/sponsors.tsv, record/committee_measure.tsv; from data/money/frozen_employee_gifts.tsv
   (source G7), record/sponsor_gifts_by_kind.tsv: each sponsor's gifts summed by the column kind (the kind of committee).
5. **The base rates.** record/named_house_bills.tsv (the 12 House bills of the list of 34) and record/ai_titled_house_bills.tsv (175 House
   measures, 168 bills and 7 resolutions, whose title as the bill record displays it, column title, or official title, column
   official_title, holds "artificial intelligence", "AI" or "A.I." in any letter case, the token AI/AN not counted; the bills from
   source B1, the resolutions from source B2), each with whether it was referred to the committee.
6. **The tables of this folder.** record.tsv: one row for each cell the picture or claims.tsv prints, with its value, the form printed and
   its source. elements.tsv: each string the picture draws, in reading order, with the record rows it rests on. claims.tsv: the sentences
   the picture states (text "picture"), the eight sentences of the text that goes with the ME1 entry that rest on this folder's record (text "ME1 text"), and the
   sentences of the two texts that go with this picture (text "short text": the post of at most 280 characters; text "long text": the long
   post; text "long text, cut": the same post cut to fewer numbers) that print a number, a name, a title or a quotation, each with the
   record rows it rests on. Sentences of the texts that print none of these are not in claims.tsv. quotes.tsv: each quotation of three
   words or more printed in this folder, whole, with its source, its place in the source and the files that print it; a sentence of
   claims.tsv that quotes part of one marks the cut with its quotation marks only.
7. **Test** with build/check.py and build/check_claims.py (CHECKS.md). `python3 -I -B build/check.py --study <root of the gifts study's
   repository>` also tests every figure of record/house_members_dec7.tsv against the study's data/money/member_totals.tsv (column
   anthropic_employee_all) and record/sponsor_gifts_by_kind.tsv against its data/money/frozen_employee_gifts.tsv; it needs a copy
   of that repository at commit 716a06a, and CHECKS.md does not run it.
8. **The picture.** `python3 -I -B build/build.py --outdir <a new folder> --render --chrome <path to Chrome>` (Playwright for Python and
   Chrome; the fonts are in build/fonts) writes figure.html and a 3000 by 3000 PNG from elements.tsv and record/. With `--measure` it prints
   each string's place, lines and size, and any bill number, dollar amount, date, vote, quarter span or count of the form X of Y that a line break splits.
   `python3 -I -B build/reproduce.py --outdir <a new folder> --chrome <path to Chrome>` renders the picture again and compares figure.html
   and figure.png with this folder's, byte for byte. It writes in the new folder and in a browser folder beside it (the new folder's
   name with _browser_home added). The picture's bytes were made with Google Chrome 158.0.8127.88 through Playwright for Python
   1.62.0 under Python 3.14.4. Another build of Chrome may draw other bytes. The scripts run with -I, which leaves out the user's own
   site-packages: a Playwright installed for one user only (pip install --user) is not found; install it in the Python that runs
   build.py, for example in a virtual environment.
9. **The tables.** The tables are tab-separated, one header line, no quoting. A quotation mark in a cell is part of its text (seven
   names, such as Eric A. "Rick" Crawford, and some official titles).
