# How to make this card again

1. The input tables. `record/cut/` holds them as made by `record/cut/make_cut.py` from the public repository github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts at
   commit 213a9712508fa6bfa7d3a1d5ed26094a33262aae, with its folder `record/cut/corrections/`: `python3 -I -B make_cut.py <clone at the commit> corrections
   <new folder>` (see `record/cut/README.md`). `record/input_tables.tsv` gives each file's sha256; `record/cut/cut_manifest.sha256`
   is the input tables' own manifest (its file name changed, its bytes not).
2. The captions. Fetch the 1,037 segments text_1_00001.vtt to text_1_01037.vtt of the caption track `https://www-senate-gov-media-srs.akamaized.net/hls/live/2036799/banking/banking120326/master/text_1.m3u8` into one
   folder, or cut the held file `record/hearing/webcast_captions_text_1.vtt` back into them with the offsets of
   `record/hearing/webcast_caption_segments.tsv`, which gives each segment's sha256.
3. The pages. The committee's membership page (https://www.banking.senate.gov/about/membership) and its page for the hearing (https://www.banking.senate.gov/hearings/protecting-americas-ai-advantage-oversight-of-us-export-controls), as served Dec. 3, 2026,
   are held whole in `record/hearing/`.
4. The record. `python3 -I -B build/make_record.py --segments <the folder of step 2> --membership <the membership page> --hearing-page
   <the hearing page> --cut <the folder of step 1> --out <new folder>` writes `record/` and `record.tsv`. With the held files instead
   of a folder of segments: `--joined record/hearing/webcast_captions_text_1.vtt --segments-table
   record/hearing/webcast_caption_segments.tsv`.
5. The picture. `python3 -I -B build/build.py --outdir <new folder> --render` draws `figure.html` and `figure.png` from `elements.tsv`
   and `record.tsv` in Google Chrome through Playwright for Python (`build/requirements.txt`; the fonts are in `build/fonts/`).
6. All at once. `python3 -I -B build/reproduce.py --out <new folder> --chrome <path to Google Chrome>` makes `record/`, `record.tsv`,
   `figure.html` and `figure.png` again in a new folder from this folder's held files and compares each with this folder's, byte for
   byte.
7. The exact test. `build/money.py` (rule M7, `fisher_two_sided`) counts the two p-values of `record.tsv` (T.p_any, T.p_emp) from
   `record/cut/all_members_flags.tsv`: the rows of the members who spoke (`record/who_spoke.tsv`) beside the rows with chamber
   Senate and on_senate_banking 0. The two-sided rule: every table with the same margins is weighed by its hypergeometric
   probability, and the p-value is the sum over the tables as probable as the observed one or less, counted in exact fractions with
   the Python standard library (no outside package), printed to six decimals and rounded half up; the card rounds that to two
   decimals, half up. `build/check.py` counts both again by its own code (log-gamma in floating point, a relative tolerance of 1e-7
   for "as probable") and counts the control 23 of 23 beside 10 of 76.
8. Where each row was read. Every row of `record.tsv` and of `record/card_rows.tsv` names, in its column read_from_sha256, the
   sha256 of each file it was read from, joined by " | " (each the sha256 of a file held under `record/cut/` or `record/hearing/`).
9. The checks. `python3 -I -B build/check.py` (see `CHECKS.md`).
