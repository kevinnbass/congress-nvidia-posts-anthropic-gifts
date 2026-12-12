# REPRODUCE

1. `python3 -I -B build/make_record.py` makes `record.tsv` from the tables of `record/` (every number and every drawn cell of the card and of `LIMITS.md`), counting the nine a second time.
2. `python3 -I -B build/build.py --outdir <a new folder> --render --chrome <path to Chrome>` draws `figure.html` and `figure.png` from `elements.tsv`. It needs Playwright for Python (`build/requirements.txt`) and the fonts in `build/fonts/`; the picture is 3000 by 3000 and its layout is tested before it is written.
3. `python3 -I -B build/reproduce.py --outdir <a new folder> --chrome <path to Chrome>` renders the card again and compares the page, the picture and `record.tsv` byte for byte with the ones here.
4. `python3 -I -B build/check.py --repo <the repository's root>` runs the entry's tests (`--plant`: controls that must be refused). `CHECKS.md` prints the lines of each.

Where the tables of `record/` come from (each row names its read-from):
- `left_side_124.tsv`: `figures/HK1-*/record/chip_bills_by_member.tsv` and `figures/HK1-*/record/by_member.tsv`, with ids from `data/members/members.tsv`.
- `right_side.tsv`: `figures/DB1-data-center-bills-by-party/record/counted_rows.tsv` (class pause), `figures/HK2-posts-on-data-centers-the-59-beside-the-other-members/record/posts_classed.tsv` (class P; class L with the words rein in or reining in), `figures/HK1-*/record/outside.tsv` (FOR A PAUSE, FOR PAUSES). `the_nine.tsv`: the members in both.
- `pairs.tsv`: one row a member of the nine: each side's words, the words left out inside a passage, day, source, address, whole text and its sha256, from `data/posts/posts_all.tsv`, `data/posts/window2/posts_all.tsv`, `figures/HK1-*/record/posts_quoted.tsv`, `figures/HK1-*/record/outside.tsv`, `figures/HK1-*/record/chip_bills_by_member.tsv` and `figures/HK1-*/record/bills_by_member.tsv`.
- `posts_read_not_drawn.tsv`: own posts read for a left side and not drawn, from the posts tables.
- `input_tables.tsv`: every published file read, with its path, sha256 and bytes at the repository's commit.
- `outside_statements.tsv`: `figures/HK1-*/record/outside.tsv`, every row. `other_side_124.tsv`: the same and `figures/HK2-posts-on-data-centers-the-59-beside-the-other-members/record/posts_classed.tsv` (classes A and B). `the_15.tsv`: `figures/HK2-posts-on-data-centers-the-59-beside-the-other-members/record/posts_classed.tsv`, with the reading of each member's posts. `hk2_rows.tsv`: `figures/HK2-posts-on-data-centers-the-59-beside-the-other-members/counts.tsv`. `bases.tsv`: `data/members/members.tsv`.
- Every string of the card is in `elements.tsv`, with the cells it rests on.
