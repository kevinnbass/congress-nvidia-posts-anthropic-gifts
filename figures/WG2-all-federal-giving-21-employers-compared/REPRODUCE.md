# REPRODUCE: 21 employers, all federal giving: picture A2

What it shows: for 21 employers, the federal political gifts dated Jan. 1, 2025 or later, in filings received to Dec. 9,
2026, by people whose filing names the employer; each gift once; refunds out. Two independent counts agree, line for
line. A row is what an employer's people gave, not what the company gave. Limits: LIMITS.md.

## The one command (Python 3, Pillow with FreeType; run from this folder)

    python3 -I build/rebuild.py --table-dir tables --frozen tables/FROZEN.sha256 \
        --limits tables/limits_by_employer.tsv --facts tables/limits_facts.tsv --only A2 --entry-layout --out <a folder>

It checks each table against tables/FROZEN.sha256 and the limits table against the sha256 written in rebuild.py; reads the
tables; recounts every drawn number (each employer's categories must add to its ALL row to the cent); counts the rank numbers
(two neighbours share one when their gap is smaller than the upper row's possible doubles plus its gifts that stand in another
employer's bar; on this picture none do); stops (exit 2, nothing drawn) when the claim text passes 280 characters; then
draws the picture and its .html twin into figures/, its views at 1200, 430 and 390 into views/, and elements.tsv and
claim_A2.txt beside this file, in the lay-out of this folder and nothing else: into a copy of this folder it writes the same
files with the same bytes, and into an empty folder exactly those seven files. With --only A2
the command lays out the other pictures of the study's comparison too, because A2 takes the row height they share, but
writes none of them. Fonts come only from build/fonts. Given the study's freeze note of Dec. 18, 2026 (sha256 f4a817233ca1bd9d69b93c3d987bab4935abff334530af9ea45c2cc62ef0013f) with
--freeze-file <that file>, it also checks every column of the note's ranking table against the tables and the two sentences
of the picture against the note's words; any difference stops it.

LIMITS.md is written from the tables by `python3 -I build/write_limits.py --tables tables --out LIMITS.md`; every figure in it
is read from tables/limits_by_employer.tsv, tables/limits_facts.tsv (each fact with its source and how it was read),
tables/study_facts_for_the_card.tsv or tables/by_employer_category.tsv, or is said in words where it stands. Its section on
committees that were a candidate's committee at the gift is the study's paragraph, letter for letter (write_limits.py checks
its sha256); its figures are in tables/committees_that_were_candidates_committees_at_the_gift.tsv and
tables/kind_at_gift_by_employer.tsv.

## Files
- figures/ranked_all__five_tech_companies.png (3000 by 3000) and .html; views/: the picture at 1200, 430 and 390.
- elements.tsv: every text and number on the picture (ids "ranked_all__five_tech_companies.<element>"), with the table, row
  (employer and file line) and column it is read from; the 21 rank numbers are rows of it.
- claim_A2.txt: the picture's two sentences, whole (rebuild.py stops on a claim over 280 characters).
- tables/: by_employer_category.tsv, concentration.tsv, largest_lines.tsv with FROZEN.sha256; limits_by_employer.tsv,
  limits_facts.tsv, study_facts_for_the_card.tsv (the study's file of facts, each with the published file or the count's lines
  it is read from), committees_that_were_candidates_committees_at_the_gift.tsv, kind_at_gift_by_employer.tsv and
  kind_at_gift_totals.tsv (the count of lines and the sums of the section on candidates' committees), with INPUTS.sha256.
- build/: rebuild.py (the command), write_limits.py, ladder.py (the test ladder: every path is an argument; it also needs
  the study's freeze note and other files that are not in this entry), fonts/.
- LADDER_RUNS.txt: three runs of the ladder on the final bytes.

## How the picture is drawn
- One bar a row, one scale (the largest whole bar). Two tones: everything else (darker, first) and super PACs and hybrid PACs
  (lighter, at the bar's far end); Anthropic's row in the accent.
- Ordered by ALL; the rows the second sentence adds up carry a round ink dot (36 px across). Ties are ordered by the employer key.
