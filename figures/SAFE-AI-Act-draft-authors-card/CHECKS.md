# Checks: the SAFE AI Act discussion draft, in its own words, with its three authors

No person has checked any of this. Each check below was made by a script; each says which script and the lines it printed. Each line under a script of this folder was printed by that script, run in this folder. A check that no script of this folder makes is not claimed here, except where it says "made before this folder was written, by a script that is not in it".

## build/check.py

What it does: counts every counted row of `record.tsv` from the tables of `record/` (the House members of Dec. 7, 2026 and those with any gift; the share of all sets of three House members of which two or more hold such a gift; the three authors' lines and their first and last dates; each author's amount, place and tie; each author's lines and dollars by kind of committee; Beyer's lines that give Anthropic as occupation and another employer; the gifts of Anthropic's PAC and of lobbyists registered for Anthropic; the study's any-channel flag; Jacobs's gifts from people who list Nvidia as employer; the 290 measures with AI in the title and the 34 bills named by number, H.R. 9965 among the first and not the second, and H.R. 9925 among the second as the control) and compares; makes the three author tiles and the House line again from `record.tsv` and compares them with `elements.tsv`, and tests that row 1 carries no day of January to November 2026 written with its year; tests that `LIMITS.md` opens with the quotation of Sec. 4(b)(5) and the title's six limits and holds the dollars by kind of committee of the two authors with a gift equal to `record.tsv`, the sentences on the rosters, the House line, the seated members and what a gift is, the other channels, Jacobs's gifts from people who list Nvidia as employer, the share of sets of three, Beyer's lines with Anthropic as occupation and the dates of the three authors' lines, each equal to `record.tsv`, H.R. 9965's sentence and what the card does not say; tests that the news article's words inside quotation marks in the N1 rows of quotes.tsv are 14 or fewer in all; tests that every quotation piece of three words or more in a drawn text, in `LIMITS.md` and in `claims.tsv` stands in a row of `quotes.tsv`; scans the drawn texts, `LIMITS.md` and `claims.tsv` for a gift said to be "from Anthropic" (LIMITS.md's one sentence that the study holds nothing for Jacobs from Anthropic excepted) and the words it refuses, and the drawn texts for a bill number and for Dario Amodei's name; tests that the texts of `figure.html` equal the drawn texts of `elements.tsv`, that it draws no raised or lowered numeral, and that `figure.png` is 3000 by 3000 pixels; then plants faults, each of which its own test must refuse.

```
recount: 61 items, 0 faults
strings: 16 items, 0 faults
quotes: 172 items, 0 faults
words: 5 items, 0 faults
figure: 23 items, 0 faults
planted faults: 24 of 24 refused, each by its own test
check: PASS
```

## build/check_claims.py

What it does: tests each row of `claims.tsv` against `record.tsv`, `sources.tsv` and `quotes.tsv`: the ids it rests on exist; every number outside its quotation marks is a value it rests on; every quotation piece of two words or more stands in a row of `quotes.tsv` from a source it rests on; a sentence that names a gift names its kind; the same word scan; then planted faults.

```
claims: 22 sentences, 0 faults
planted faults: 8 of 8 refused
check_claims: PASS
```

## build/reproduce.py --render

```
make_record.py: exit 0; make_record: PASS (431 House members; 21 lines of the three authors; compared with 0 of 2 tables differing)
build.py: exit 0; build: PASS
check.py: exit 0; check: PASS
check_claims.py: exit 0; check_claims: PASS
record/house_members_dec7.tsv: same bytes (6c471eecd4b5f2b6)
record/authors_lines_main_count.tsv: same bytes (0ae7dc00dbc94a77)
figure.html: same bytes (3c991aa5cf8d909a)
layout.tsv: same bytes (e29e25e913b40b26)
figure.png: same bytes (4ddda9f102c87d05)
reproduce: PASS (5 of 5 files made again byte for byte)
```

## build/build.py --measure (the picture's layout, in the browser; no picture written)

It tests boxes, not ink: sizes at 560 pixels, columns, overlaps, lines, the runs kept on one line, no line beginning or ending on a separator, the texts read back.

```
build: wrote figure.html (21 texts); browser 158.0.8127.88; 21 texts measured, title 3 lines, feet 4 lines, smallest read at 560 px 8.59 px, 21 runs kept on one line, rows 0.754 of the height, 0 faults
build: PASS
```

## Made before this folder was written, by a script that is not in it

- The 85 rows of `quotes.tsv` were each found word for word in a saved copy of the page its row names (`sources.tsv`: the draft's text layer, the sponsors' release, Nextgov's article, H.R. 9965's bill status, the two members' posts, the study's METHODS.md, the entry MB6-committee-concentration's LIMITS.md, and S. 4855's bill status file for its official title), with curly quotation marks made straight and runs of white space made one; it printed: "entry: quotes.tsv 85 rows, every one found in a saved copy of its source". No script of this folder opens a saved page.
- The search behind "NOT AN INTRODUCED BILL" (`record.tsv` D.title_search), in the eight bill status files of the 119th Congress (`sources.tsv` B2), every title element of every measure, letter case ignored; it printed: "bill_search: PASS (20371 measures of the 119th Congress in 8 BILLSTATUS files, every title element; "Safe and Accountable Federal Evaluations" 0; "Federal Evaluations on Artificial Intelligence" 0; "Federal Evaluations of Artificial Intelligence" 0; "SAFE AI Act" 0; control "AI Threat Output and Monitoring Incident Containment Act" 1; newest action 2026-12-04, House floor 2026-12-04, Senate 2026-12-03; S. 4855's official title found 1)". With the control's title changed by one word it printed: "bill_search: FAIL (20371 measures of the 119th Congress in 8 BILLSTATUS files, every title element; "Safe and Accountable Federal Evaluations" 0; "Federal Evaluations on Artificial Intelligence" 0; "Federal Evaluations of Artificial Intelligence" 0; "SAFE AI Act" 0; control "AI Threat Output and Monitoring Incident Prevention Act" 0; newest action 2026-12-04, House floor 2026-12-04, Senate 2026-12-03; S. 4855's official title found 1) (planted)".
- The counts of LIMITS.md point 9 (the word Anthropic in the draft, the release on both sites and Nextgov's page, each with a control word; SAFE and Frontier on Anthropic's newsroom); it printed: "word_counts: PASS (the draft, text layer: Anthropic 0, CAISI 172; the release, Rep. Beyer's site, saved text: Anthropic 0, Beyer 15; the release, Rep. Jacobs's site, saved text: Anthropic 0, Beyer 9; Nextgov's page, saved text: Anthropic 5, Beyer 13; Nextgov's page: on the sidebar headline's lines: Anthropic 5, lines that are the headline 5; Nextgov's article, its own text (the page less the headline's lines): Anthropic 0, Beyer 13; Anthropic's newsroom, saved text: SAFE 0, Frontier 4; Anthropic's newsroom, saved text: lines holding Frontier, and how many differ: distinct lines 1, lines 2; Anthropic's newsroom, the saved page's html: SAFE 0, Frontier 28)". With one "Anthropic" added to the draft's text it printed a count of 1 and FAIL.
- The draft's text layer holds no "H.R." followed by a number; the bill status of H.R. 9965, read the same way, holds one (the control). It printed: "entry: "H.R." followed by a number: the draft 0, the bill record of H.R. 9965 1".
- The ink of `figure.png`, by a script that is not in this folder: for every pair of text lines that stand one above the other in a column, the clear pixel rows between the lowest ink of the upper line and the highest ink of the lower; and for every line within half its height of a drawn rule, the clear rows between its ink and the rule (at least 6 of the 3000-pixel picture in each place). It printed: "ink: 36 text lines, 30 pairs judged, 5 across a drawn rule, 4 lines near a rule; fewest clear rows 11; threshold 60, minimum 6; 0 refused". On the same page with one line pushed 22 page pixels up into the line above it, it printed: "ink: 36 text lines, 30 pairs judged, 5 across a drawn rule, 4 lines near a rule; fewest clear rows 0; threshold 60, minimum 6; 1 refused".
- The figures drawn in row 1, and in LIMITS.md the share of sets of three, Beyer's lines with Anthropic as occupation, Jacobs's gifts from people who list Nvidia as employer and the dates of the three authors' lines, made again from the repository's tables at commit 716a06a by `build/make_record.py` and `build/count.py` and compared with the drawn strings and with LIMITS.md, by a script that is not in this folder; it printed: "recounts: PASS (12 figures against the drawn strings and 9 against LIMITS.md, 0 differ; the repository tables at commit 716a06a)". With Beyer's amount changed in a copy of the tables it printed: "recounts: FAIL (12 figures against the drawn strings and 9 against LIMITS.md, 3 differ; a copy of the tables with one amount changed)".

- Every file of this folder and its note were scanned, by a script that is not in this folder, for a path of a computer, a name of the folders it was made in, an identifier of a run, the working words of its makers and a model's name (the names of House members excepted); it printed: "scan_entry: PASS (0 hits; 8 of 8 planted controls found)". Each kind, planted in a copy, was found.

## Not checked by a script

- Where the eye lands on the picture: no script tests it.
