# Reproduce: posts on data centers, the 59 beside the other members who posted

The picture is `figure.png` in this folder. These are directions. Every path below is relative to this folder, which stands at `figures/HK2-posts-on-data-centers-the-59-beside-the-other-members/` in the repository. No step needs the network. The scripts read only files of this folder (and the files a command names); they write only into the folder a command names. Each script refuses an option it does not take, and none writes over a file or folder that exists or removes anything.

## What the figure counts

One row per class of post: for each, the members of the 59 with one or more own posts of that class, beside the other 466 members who posted, each as a count of its own base and as a share on one scale (0 to 30 per cent). The classes are those of `record/rules/classes_as_frozen.md`; the count of a member is rule C2 of `build/make_record.py` (a member counts in each class the member has a post of). The base and the 59 are rules C3 and C4. The tests of each row are in `record.tsv` and `counts.tsv`, not on the picture.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | the checks of the scripts in this folder, with the lines they printed |
| `LIMITS.md` | what cuts against the count, first; then how the classes were made and the rule and base of every count |
| `MANIFEST.sha256` | the same in the form sha256sum -c reads |
| `MANIFEST.tsv` | path, sha256 and bytes of every other file but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | step 2: draws figure.png with Pillow from record.tsv and build/strings.tsv; writes elements.tsv and render_log.tsv |
| `build/check.py` | the second route and the conditions of the card, each with a planted fault (CHECKS.md) |
| `build/common.py` | paths and helpers read by the other scripts |
| `build/fonts/FONTS.md` | where the three font files come from, and their licence |
| `build/fonts/Inter-Bold.otf` | font file read by build/build.py |
| `build/fonts/Inter-OFL.txt` | the fonts' licence |
| `build/fonts/Inter-Regular.otf` | font file read by build/build.py |
| `build/fonts/Inter-SemiBold.otf` | font file read by build/build.py |
| `build/make_record.py` | step 1: counts every figure from the tables in record/; writes record.tsv and counts.tsv (rules C1 to C7 at its head) |
| `build/reproduce.py` | runs every step into a new folder and compares the result with the files here |
| `build/requirements.txt` | the Python and Pillow the bytes were made with |
| `build/strings.tsv` | the sentences fixed before the card was drawn, for the card, claims.tsv and LIMITS.md |
| `claims.tsv` | every factual sentence of the card and of the sentences handed with it, with the record.tsv ids it rests on |
| `counts.tsv` | one row per class: the 59, the other members, all who posted, the shares and the test |
| `elements.tsv` | every string and mark drawn, with the record.tsv ids it rests on and any emphasis |
| `figure.png` | the picture, 3000 by 3000 |
| `quotes.tsv` | every quotation in the files of this folder outside record/, with its source |
| `record.tsv` | every number of the card and of the documents, with what it is, how it was counted, and the files it is counted from with their sha256 (columns read_from, read_from_sha256) |
| `record/held_whole.tsv` | the files held whole here, each with its sha256 and git blob id |
| `record/hk1/LIMITS.md` | held whole from the published entry HK1 |
| `record/hk1/by_member.tsv` | held whole from the published entry HK1 |
| `record/hk1/line_d/SUMMARY.txt` | held whole from the published entry HK1 |
| `record/hk1/line_d/leads_not_counted.tsv` | held whole from the published entry HK1 |
| `record/hk1/line_d/line_d_by_member.tsv` | held whole from the published entry HK1 |
| `record/hk1/line_d/statements_outside_the_two_sources.tsv` | held whole from the published entry HK1 |
| `record/hk1/outside.tsv` | held whole from the published entry HK1 |
| `record/hk1/record.tsv` | held whole from the published entry HK1 |
| `record/members/members.tsv` | the 533 serving members with party and chamber, held whole |
| `record/mentions_by_the_59.tsv` | the posts of the 59 with a mention with no side, marked when on chips reaching China through data centers abroad |
| `record/own_posts_by_member.tsv` | every serving member with the own posts in each window, counted from the public posts tables (the base) |
| `record/post_not_in_the_public_text.tsv` | the one post the public tables hold without text that names data centers in the study's full text (point (vi) of LIMITS.md) |
| `record/posts_classed.tsv` | every classed post: both reads, the class kept, the rule that settled a difference, the third read's ruling, the class counted, the deciding words |
| `record/posts_for_or_against_a_pause_read_again.tsv` | every post classed for or against a pause, read again in full |
| `record/posts_selected.tsv` | the selected posts: window, member, account, day, address, status id, the sha256 of the text in the public table |
| `record/public_posts_tables.tsv` | the two public posts tables, named: path, sha256, git blob id, rows, own posts, first and last day, the newest own post |
| `record/rules/classes_as_frozen.md` | the rules of the classes as frozen, held whole |
| `record/rules/frozen_at_utc.txt` | the time they were frozen, held whole |
| `record/sample_40_read_without_the_classes.tsv` | the sample of 40 read without the classes, beside the class kept |
| `record/times_of_the_reads.tsv` | the times of the files of the count, counted from the freezing, held word for word (point of LIMITS.md on how the classes were read) |
| `record/two_reads_differences.tsv` | the posts on which the two reads differ, with both reads' words and the settling rule |
| `render_log.tsv` | what the draw calls put on the canvas: each text with its box and font size, each bar with its length and fill |
| `sources.tsv` | every source, with its address, day, sha256 and bytes, and whether it is held here |

The tables under `record/` are plain tab-separated text: no cell is quoted, and a quotation mark in a cell is an ordinary character (read them with csv's QUOTE_NONE, as the scripts do). The tables the build writes (`record.tsv`, `counts.tsv`, `elements.tsv`, `render_log.tsv`) and `claims.tsv`, `quotes.tsv`, `sources.tsv` and `MANIFEST.tsv` are plain tab-separated text too.

## Environment

The bytes here were made with Python 3.14.4 and Pillow 12.1.1 as Ubuntu's package `python3-pil` builds it, on Linux x86_64 (`build/requirements.txt`). No browser is used: the figure is drawn with Pillow from the font files in `build/fonts/`. The time of the newest post is turned into US Eastern time with the system's time zone database (Python's zoneinfo). The commands run Python with `-I`, which ignores the folder of packages installed for one user (`pip install --user`): Pillow must be installed into the interpreter itself (the system's packages, or a virtual environment's). With another Pillow or FreeType, text can be placed a pixel apart and the picture's bytes can differ (not tried here).

## Commands

```sh
sha256sum -c MANIFEST.sha256
python3 -I -B build/reproduce.py --out ../reproduced-HK2-posts-on-data-centers-the-59-beside-the-other-members
python3 -I -B build/check.py
python3 -I -B build/check.py --posts ../../data/posts/posts_all.tsv ../../data/posts/window2/posts_all.tsv
```

The first compares every file with `MANIFEST.sha256`. The second runs `build/make_record.py --out DIR/record.tsv --counts DIR/counts.tsv`, `build/build.py --record DIR/record.tsv --outdir DIR` and `build/check.py`, then compares record.tsv, counts.tsv, elements.tsv, render_log.tsv and figure.png with the files here byte for byte; its last line is `REPRODUCED`. The third and fourth are the entry's own check (CHECKS.md); the fourth also finds every classed post in the public posts tables and recounts the members who posted. `build/check.py --pages DIR` adds the words test for a folder of saved outside pages.

The record tables that are not held whole (`record/posts_*.tsv`, `record/two_reads_differences.tsv`, `record/sample_40_read_without_the_classes.tsv`, `record/mentions_by_the_59.tsv`, `record/own_posts_by_member.tsv`, `record/public_posts_tables.tsv`, `record/post_not_in_the_public_text.tsv`, `record/held_whole.tsv`) were made from the input tables of the count, and from the public posts tables, by a script that is not in this folder; each row names the file it was read from by its sha256, and `sources.tsv` lists every such file. Where a read_from_sha256 cell names a file that this folder does not hold (an input table of the count as frozen), `sources.tsv` says beside that sha256 what the file is, that it is kept apart and is not in the repository, and which table of this folder is its publication. A selected post can be followed through the public posts table its row names (`record/public_posts_tables.tsv` gives each table's path and sha256).
