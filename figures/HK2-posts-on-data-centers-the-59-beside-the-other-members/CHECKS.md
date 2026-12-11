# Checks

No person has checked any of this: not the classes, not the counts, not the picture. Every check below is made by a script in this folder, and the lines it printed are given; a reader can repeat each with the command shown. Nothing here is a reading by a person.

## The entry's own check, with the public posts tables and the saved page

Run from this folder, with the repository's public posts tables and a folder holding the saved copy of the outside page named in `sources.tsv` (row of the post of Dec. 11, 2026):

```sh
python3 -I -B build/check.py --posts ../../data/posts/posts_all.tsv ../../data/posts/window2/posts_all.tsv --pages SAVED_PAGES
```

It printed:

```
check of HK2-posts-on-data-centers-the-59-beside-the-other-members: public posts tables given; saved pages given
PASS  T01 every count of record.tsv and of the card, recounted from the record tables
PASS  T02 the headline holds both sides, in one size, word for word
PASS  T03 the pause row: every count one size, its neighbour drawn, the fixed line directly under it in the same block
PASS  T05 the post read as L by the third read counts as L (for a pause, all who posted: 4)
PASS  T06 no share with a decimal
PASS  T07 the window on the card (under the headline and in the foot)
PASS  T08 no refused word on the card or in a claim
PASS  T09 no pronoun for a person outside a quotation
PASS  T10 every row of a record table names the file it was read from by sha256
PASS  T11 each manifest lists every other file, neither lists the other, every sha256 holds
PASS  T12 LIMITS.md opens on (i) to (vi) in order, (vi) the fixed sentence word for word
PASS  T13 the 59: the published roster, whole
PASS  T14 every classed post is a selected post (and, with --posts, an own post in the public tables, with its deciding words)
PASS  T15 the rules file is the rules as frozen before the reads; every file of the reads written after the freezing, by the times table
PASS  T16 every element and every emphasis rests on rows of record.tsv
PASS  T17 nothing drawn in red
PASS  T18 Fisher's exact test of each row, recounted
PASS  T19 the record holds the references of the post that is up (15 of 59; line D, 4, with Slotkin and Warren)
PASS  T20 claims.tsv: the fixed sentences word for word; every number on the rows it rests on
PASS  T21 the foot: classes, not checked by a person, why, the cutoff of the tables recounted from METHODS.md, the newest post before it
PASS  T22 at most 14 words of each outside page (with --pages)
PASS  T23 how the classes were read, in numbers: recounted, and the sentence word for word in LIMITS.md and CHECKS.md
PASS  T24 the word that would name who made a read, a ruling or a sentence stands in no file (outside the files of HK1 held whole and the members' own words)
PASS  T25 the reads made apart from the two reads: the fixed sentences word for word in LIMITS.md and the third read's cell
PASS  T27 record.tsv: every row names the files it is counted from, each with its sha256 as held here
PASS  T28 both directions of line D: the rows LINE_D.* are the rows of HK1, by count and names; LIMITS.md opens its section on line D with the fixed sentence
PASS  T26 point (vi): the one post the public text does not hold, not counted, its member counted by another post, its table named (with --posts: found, and every counted post holds the two-word form)
plant refused by T02 (its own test): the other side dropped from the headline; headline not the fixed string word for word
plant refused by T03 (its own test): "0 of 59" larger than its neighbours; the counts are not all one size: ['58', '88'] over 14 counts
plant refused by T03 (its own test): "0 of 59" without the line under it; the line under the pause row is missing or not the fixed string
plant refused by T01 (its own test): one post's class changed; S.K59: record 4 recount 5
plant refused by T05 (its own test): the post read as L counted as a pause (5 for a pause); the post the third read reads as L is not counted as L
plant refused by T06 (its own test): a decimal on the share for a limit; a share with a decimal: 23.7%
plant refused by T07 (its own test): the window missing from the card; the window is not under the headline
plant refused by T08 (its own test): a refused word on the card; card: a refused word (most)
plant refused by T08 (its own test): a refused word in a claim; claims: a refused word (significant)
plant refused by T09 (its own test): a pronoun for a person (in LIMITS.md); LIMITS.md: a pronoun for a person outside a quotation
plant refused by T10 (its own test): a record row without its file's sha256; record/posts_classed.tsv line 5: read_from_sha256 empty or not a sha256
plant refused by T11 (its own test): a manifest that lists the other; MANIFEST.tsv lists a manifest
plant refused by T12 (its own test): LIMITS not opening on (i); LIMITS.md does not open on (i) to (vi) in order: ["(ii) THE ZERO FOR A PAUSE IS A ZERO OF THE WINDOW'S POSTS ON", '(i) THE OTHER MEMBERS ARE AT THE SAME RATE: 15 of the 59 (25', '(iii) THE CLASS "FOR A LIMIT" IS A LITTLE WIDE AT ITS SOFT E', '(iv) THE 59 ARE A ROSTER BY A WRITTEN RULE: the roster of th', '(v) OWN POSTS ON X ONLY: Oct. 27 to Dec. 4, 2026; 525 of the', '(vi) THE PUBLIC TABLES KEEP THE TEXT OF A POST ONLY WHERE IT']
plant refused by T13 (its own test): a member of the 59 dropped; the roster does not hold 59 members for restricting chip exports
plant refused by T14 (its own test): a classed post that is not in the public posts table; 2119999999999999999: not among the selected posts
plant refused by T15 (its own test): the rules file changed after the reads; the rules file differs from the rules as frozen before the reads
plant refused by T15 (its own test): a queue time set before the freezing; times: the queue of the first read, built (its : written at or before the freezing
plant refused by T26 (its own test): the post not in the public text marked as one of the 59; the member of the post not in the public text is one of the 59
plant refused by T27 (its own test): one hash of read_from_sha256 in record.tsv changed; N_CLASSED_POSTS: record/posts_classed.tsv is not held here with sha256 000000000000
plant refused by T28 (its own test): a count of line D changed (against a pause, 2 for 3); LINE_D.against: not the count of D.against of HK1
plant refused by T14 (its own test): one row of the deciding words with curly marks written straight marked as not so; 2115521547423068535: deciding_words_found_only_with_curly_marks_written_straight is no, by the public text yes
plant refused by T16 (its own test): an emphasis that rests on no record row; M.bar59: an emphasis that rests on no record row
plant refused by T17 (its own test): a count drawn in red; P.n59: drawn in red
plant refused by T18 (its own test): a changed p of the tests; M.P: record 0.04868 recount 0.004868
plant refused by T19 (its own test): line D changed (the post's "four of the 59"); "four of the 59", Slotkin and Warren among them, is not line D of HK1 in the record
plant refused by T20 (its own test): a claim resting on rows that do not hold its numbers; claims.tsv 3: 525 is not a value of the rows it rests on
plant refused by T21 (its own test): the newest post in the foot changed; the foot lacks: The 59: the roster of the entry HK1, by its written rule. The posts tables end at their cutoff of Dec. 4, 2026, 7:44 PM Eastern (the repository's METHODS.md); the newest post they hold is of 7:43 PM Eastern.
plant refused by T01 (its own test): a drawn count changed (106 for 105); PLS.n466 drawn '106 of 466 (23%)', recount '105 of 466 (23%)'
plant refused by T23 (its own test): a number of the sentence on the two reads changed in LIMITS.md; LIMITS.md: the sentence on how the classes were read is not there word for word
plant refused by T24 (its own test): the word put back: the read named as made by the repository's o-w-n-e-r (in LIMITS.md); LIMITS.md line 7
plant refused by T25 (its own test): the third read's cell changed; 2115521547423068535: third_read_ruling is not the fixed cell
plant refused by T22 (its own test): fifteen words of an outside page (with --pages); kevinnbass_2131457681353286123.json: 22 words held in 2 runs (more than 14)
note  a post is matched on the public table's own text_sha256 column: the sha256 of the text as the table prints it differs from that column in 1 of the 283 classed posts
PASS  members who posted, recounted from the public posts tables: 525 (the same)
check: PASS; 27 of 27 tests pass; 32 of 32 plants each refused by its own test
```

Each "plant" line is a fault put into a copy of the files held in memory (the kind of fault is named, not the words it adds); each is refused by its own test, named on the line. A step that crashes is not counted as a fault caught. The tests of section K7 (Fisher's exact test for each row) are counted by `build/make_record.py` in exact fractions and again by `build/check.py` by log-gamma in floating point (test T18); the plant "a changed p of the tests" is the control.

## How the classes were read

The first read covered all 283 posts. The second read covered 242 of them: every post the first read classed as for a pause or for a limit (178), a sample of 60 of the other 105 drawn with a fixed seed, and the 4 other posts the first read classed as against a pause or a limit. 41 posts were read once: 22 counted as sceptical, 15 as a mention with no side, 4 as for the build-out. Every post counted as for a pause, for a limit or against a pause or a limit was read twice; 22 of the 52 posts counted as sceptical were read once. Both reads were made by one reader in one run: the second read did not show the first read's class and came in a new order, but the reader had seen the posts before. The read made apart from both is the sample of 40 (38 the same). Test T23 of `build/check.py` recounts each of these numbers from `record/posts_classed.tsv` (the sample's size from the rules as frozen, held whole; the 4 as the posts read again less the 178 and the 60) and compares them with `record.tsv` (rows TR.*) and with this sentence in LIMITS.md and here; its plant changes one number of the sentence in LIMITS.md.

## How a post is matched to the public tables

The check matches a classed post to the public posts tables on the status id, the member and the tables' own column `text_sha256`, not on a hash of the text as the tables print it: the sha256 of the text as printed differs from that column in 1 of the 283 classed posts (the public table omits an e-mail address in that post; the column is of the text as collected), as the line marked "note" above prints.

## The same check without the public tables and pages

```sh
python3 -I -B build/check.py
```

It printed (T14 then tests the classed posts against `record/posts_selected.tsv` only, and T22 and its plant are not made):

```
check of HK2-posts-on-data-centers-the-59-beside-the-other-members: public posts tables NOT given (T14 tests against record/posts_selected.tsv only); saved pages NOT given (T22 did not test the words of outside pages)
PASS  T01 every count of record.tsv and of the card, recounted from the record tables
PASS  T02 the headline holds both sides, in one size, word for word
PASS  T03 the pause row: every count one size, its neighbour drawn, the fixed line directly under it in the same block
PASS  T05 the post read as L by the third read counts as L (for a pause, all who posted: 4)
PASS  T06 no share with a decimal
PASS  T07 the window on the card (under the headline and in the foot)
PASS  T08 no refused word on the card or in a claim
PASS  T09 no pronoun for a person outside a quotation
PASS  T10 every row of a record table names the file it was read from by sha256
PASS  T11 each manifest lists every other file, neither lists the other, every sha256 holds
PASS  T12 LIMITS.md opens on (i) to (vi) in order, (vi) the fixed sentence word for word
PASS  T13 the 59: the published roster, whole
PASS  T14 every classed post is a selected post (and, with --posts, an own post in the public tables, with its deciding words)
PASS  T15 the rules file is the rules as frozen before the reads; every file of the reads written after the freezing, by the times table
PASS  T16 every element and every emphasis rests on rows of record.tsv
PASS  T17 nothing drawn in red
PASS  T18 Fisher's exact test of each row, recounted
PASS  T19 the record holds the references of the post that is up (15 of 59; line D, 4, with Slotkin and Warren)
PASS  T20 claims.tsv: the fixed sentences word for word; every number on the rows it rests on
PASS  T21 the foot: classes, not checked by a person, why, the cutoff of the tables recounted from METHODS.md, the newest post before it
PASS  T22 at most 14 words of each outside page (with --pages)
PASS  T23 how the classes were read, in numbers: recounted, and the sentence word for word in LIMITS.md and CHECKS.md
PASS  T24 the word that would name who made a read, a ruling or a sentence stands in no file (outside the files of HK1 held whole and the members' own words)
PASS  T25 the reads made apart from the two reads: the fixed sentences word for word in LIMITS.md and the third read's cell
PASS  T27 record.tsv: every row names the files it is counted from, each with its sha256 as held here
PASS  T28 both directions of line D: the rows LINE_D.* are the rows of HK1, by count and names; LIMITS.md opens its section on line D with the fixed sentence
PASS  T26 point (vi): the one post the public text does not hold, not counted, its member counted by another post, its table named (with --posts: found, and every counted post holds the two-word form)
plant refused by T02 (its own test): the other side dropped from the headline; headline not the fixed string word for word
plant refused by T03 (its own test): "0 of 59" larger than its neighbours; the counts are not all one size: ['58', '88'] over 14 counts
plant refused by T03 (its own test): "0 of 59" without the line under it; the line under the pause row is missing or not the fixed string
plant refused by T01 (its own test): one post's class changed; S.K59: record 4 recount 5
plant refused by T05 (its own test): the post read as L counted as a pause (5 for a pause); the post the third read reads as L is not counted as L
plant refused by T06 (its own test): a decimal on the share for a limit; a share with a decimal: 23.7%
plant refused by T07 (its own test): the window missing from the card; the window is not under the headline
plant refused by T08 (its own test): a refused word on the card; card: a refused word (most)
plant refused by T08 (its own test): a refused word in a claim; claims: a refused word (significant)
plant refused by T09 (its own test): a pronoun for a person (in LIMITS.md); LIMITS.md: a pronoun for a person outside a quotation
plant refused by T10 (its own test): a record row without its file's sha256; record/posts_classed.tsv line 5: read_from_sha256 empty or not a sha256
plant refused by T11 (its own test): a manifest that lists the other; MANIFEST.tsv lists a manifest
plant refused by T12 (its own test): LIMITS not opening on (i); LIMITS.md does not open on (i) to (vi) in order: ["(ii) THE ZERO FOR A PAUSE IS A ZERO OF THE WINDOW'S POSTS ON", '(i) THE OTHER MEMBERS ARE AT THE SAME RATE: 15 of the 59 (25', '(iii) THE CLASS "FOR A LIMIT" IS A LITTLE WIDE AT ITS SOFT E', '(iv) THE 59 ARE A ROSTER BY A WRITTEN RULE: the roster of th', '(v) OWN POSTS ON X ONLY: Oct. 27 to Dec. 4, 2026; 525 of the', '(vi) THE PUBLIC TABLES KEEP THE TEXT OF A POST ONLY WHERE IT']
plant refused by T13 (its own test): a member of the 59 dropped; the roster does not hold 59 members for restricting chip exports
plant refused by T14 (its own test): a classed post that is not in the public posts table; 2119999999999999999: not among the selected posts
plant refused by T15 (its own test): the rules file changed after the reads; the rules file differs from the rules as frozen before the reads
plant refused by T15 (its own test): a queue time set before the freezing; times: the queue of the first read, built (its : written at or before the freezing
plant refused by T26 (its own test): the post not in the public text marked as one of the 59; the member of the post not in the public text is one of the 59
plant refused by T27 (its own test): one hash of read_from_sha256 in record.tsv changed; N_CLASSED_POSTS: record/posts_classed.tsv is not held here with sha256 000000000000
plant refused by T28 (its own test): a count of line D changed (against a pause, 2 for 3); LINE_D.against: not the count of D.against of HK1
plant refused by T14 (its own test): one row of the deciding words with curly marks written straight marked as not so; DW_MARKS_STRAIGHT: record 29, the table 28
plant refused by T16 (its own test): an emphasis that rests on no record row; M.bar59: an emphasis that rests on no record row
plant refused by T17 (its own test): a count drawn in red; P.n59: drawn in red
plant refused by T18 (its own test): a changed p of the tests; M.P: record 0.04868 recount 0.004868
plant refused by T19 (its own test): line D changed (the post's "four of the 59"); "four of the 59", Slotkin and Warren among them, is not line D of HK1 in the record
plant refused by T20 (its own test): a claim resting on rows that do not hold its numbers; claims.tsv 3: 525 is not a value of the rows it rests on
plant refused by T21 (its own test): the newest post in the foot changed; the foot lacks: The 59: the roster of the entry HK1, by its written rule. The posts tables end at their cutoff of Dec. 4, 2026, 7:44 PM Eastern (the repository's METHODS.md); the newest post they hold is of 7:43 PM Eastern.
plant refused by T01 (its own test): a drawn count changed (106 for 105); PLS.n466 drawn '106 of 466 (23%)', recount '105 of 466 (23%)'
plant refused by T23 (its own test): a number of the sentence on the two reads changed in LIMITS.md; LIMITS.md: the sentence on how the classes were read is not there word for word
plant refused by T24 (its own test): the word put back: the read named as made by the repository's o-w-n-e-r (in LIMITS.md); LIMITS.md line 7
plant refused by T25 (its own test): the third read's cell changed; 2115521547423068535: third_read_ruling is not the fixed cell
plant not made: fifteen words of an outside page (with --pages) (no saved pages given)
check: PASS; 27 of 27 tests pass; 31 of 31 plants each refused by its own test
```

## The rebuild

```sh
python3 -I -B build/reproduce.py --out ../reproduced-HK2-posts-on-data-centers-the-59-beside-the-other-members
```

It printed:

```
reproduce: the figure of this folder
  make_record.py: exit 0; record: 150 rows; base 525; the 59 59; others 466; any of the three 15 of 59 and 105 of 466, p 0.623
  build.py: exit 0; figure: 3000 by 3000; 48 elements; 51 draw calls logged; row gap 56; foot ends at 2855
  check.py: exit 0; check: PASS; 27 of 27 tests pass; 31 of 31 plants each refused by its own test
  record.tsv: identical (sha256 e7631c9405ddec56)
  counts.tsv: identical (sha256 f341de9f6b498424)
  elements.tsv: identical (sha256 1198d4f7b0924fc0)
  render_log.tsv: identical (sha256 88dbe662eb733009)
  figure.png: identical (sha256 1023ea5e272f2b19)
REPRODUCED
```

## Made before this folder was written, by scripts that are not in it

- The first test: every figure of the recount made before the card was drawn (56 lines, the classes, the base, the parties, line D) was counted by two routes, the build of this folder and a separate script reading the input tables directly with its own Fisher test, and both gave every figure; a planted wrong figure was caught.
- The record tables under `record/` (all but those held whole) were made from the input tables of the count by a script that is not in this folder; each row names the file it was read from by its sha256 (`sources.tsv`).
- A scan of every file of this folder for local paths, folder names, working words and session names found none, with a control for each kind.
- The general check of the repository's entry rules, with the saved page, ran on the final files; its result is given with the folder.
