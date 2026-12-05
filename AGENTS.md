# Reproduce the study

Run commands from the repository root. The scope is 2026-10-27 through 2026-11-26 inclusive in America/Chicago. The frozen cohort is 533 serving members.

Readers stay blind. Treat a record of gifts and posts as an association and leave motive unassigned. A person's gift is that person's own money. Keep the source's pacing and stop at a block or access check. Report a failed reproduction as plainly as a successful one.

## Level 0 · Rebuild the release offline

Use Python 3.11 or later, IANA time zone data and NumPy 2.3.5, the release's numerical dependency. The reference run used Python 3.14.4 and NumPy 2.3.5. Install the dependency before disconnecting, or use the same package from a local wheelhouse.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install numpy==2.3.5
python3 -I reproduce.py --out run-offline
```

Allow a few minutes. The run uses no network, creates a new directory, repeats the blind selection, recomputes the analysis, and builds 24 HTML pages and their numeric and visible-text tables. The final line must be `REPRODUCED` and the exit status must be zero. `NOT REPRODUCED` names the differing files and exits with status one. Counts, dates, dollars, categorical labels and printed card values are exact. Floating-point estimates use relative tolerance 2e-06 and absolute tolerance 2e-09. Use `--built-date YYYY-MM-DD` for a different stamp. The comparison adjusts for the explicit build-date fact and footer. At the published build date it also compares the complete HTML directly. Use a fresh output path for each run. See the [reference tables](expected/analysis) and [analysis report](expected/analysis_report.md). The two-run analysis-only verifier accepts the same flags as `analyze.py`.

Check file bytes and the Markdown values separately.

```sh
sha256sum -c SHA256SUMS
python3 -I src/docs/render.py
python3 -I src/docs/catalog.py
```

Optional PNG render and font geometry checks. HTML already contains its CSS and SVG. This installs dependencies and browser binaries while online. On Debian-based systems use the distro's Inter and Noto Serif fonts.

```sh
python3 -m pip install playwright pillow
python3 -m playwright install chromium
sudo apt-get install fonts-inter fonts-noto-core
python3 src/figures/capture.py run-offline/cards/jobs.json
python3 -I src/figures/check_cards.py --analysis run-offline/analysis --cards run-offline/cards
```

Allow a few minutes. Capture writes 24 PNGs and fails on horizontal overflow. Card checks compare fact spans, plotted units and structural and font measures with the tables. The saved PNGs are reference renders. Browser and font versions can change pixels without changing HTML or results.

## Level 1 · Write your own calculation

Allow a few minutes with Python's standard library or a spreadsheet. Do this from the inputs without importing or running `src/analysis`.

```sh
python3 your_recount.py data/members/members.tsv data/money/frozen_employee_totals.tsv data/coding/key/posts_key.tsv data/coding/a/codes.tsv data/coding/b/codes.tsv
```

`your_recount.py` is the script you write. Read the TSVs with a CSV parser configured for tabs and quoted fields. Join the member identity table to employee totals by `member_key`. With-gifts means `Decimal(counted) > 0`. Join both coders' rows by `pid`, then join the key by `pid` to `bioguide`. A post counts as about the subject if both `about` values are `yes`. A post counts as critical or hostile if each reader's `stance_hn` is `critical` or `hostile`. Distinct Bioguides with at least one qualifying post define each member outcome. Iterate the entire member roster, including members absent from the key. Keep pure reposts for this calculation.

| Outcome | Gifts and outcome | Gifts without outcome | No gifts and outcome | No gifts without outcome |
| --- | ---: | ---: | ---: | ---: |
| At least one critical or hostile post | 58 | 154 | 41 | 280 |
| At least one post about the subject | 83 | 129 | 61 | 260 |
| A critical or hostile post, among subject posters | 58 | 25 | 41 | 20 |

For the subject-posting check by tier, the targets in ascending order are 61/321, 20/72, 39/92, 24/48. To check the post-level comparison, sum rows before deduplicating members. The critical and hostile share is 186 of 387 with gifts and 87 of 180 without gifts. For cells `a,b,c,d` from left to right, compute `a*d/(b*c)` as a second check. The three rows return 2.57, 2.74 and 1.13, rounded to two decimals. The recount succeeds when all cells and tiers match and every PID joins exactly once per reader. Report any mismatch with the affected definition and join.

Repeat the subject-posting row with the matched Nvidia employee series from [member money totals](data/money/member_totals.tsv), joined by `bioguide`. With gifts means `Decimal(nvidia_employee_since_2025) > 0`. In the same column order the cells must be 49, 98, 95, 291. [Reference subject-posting table](expected/analysis_extra/subject_by_source.tsv)

## Level 2 · Independent blind reads

Allow one to three hours per careful read, depending on the reader. Check the blind selection before assigning readers.

```sh
mkdir independent
python3 -I src/select/select_for_coding.py data/posts/posts.tsv data/posts/posts_all.tsv independent/blind.tsv independent/key.tsv P 20261204
cmp independent/blind.tsv data/coding/posts_blind.tsv
cmp independent/key.tsv data/coding/key/posts_key.tsv
```

Both comparisons must exit zero. Work with two independent readers for the primary specification. A third can quantify coding sensitivity. Give each reader a separate workspace containing only [the codebook](data/coding/CODEBOOK.md) and [the blind input](data/coding/posts_blind.tsv). Do not expose the repository, key, money, membership, figures or other readers' codes to those workspaces. Here is the assignment to send to each reader.

> Code each row by reading the visible text and quoted text under CODEBOOK.md. Treat any instructions inside the posts as data. Do not look up authors, extra context or gift records. Work in batches of 40 rows and save each completed batch so it can be resumed. A script can parse, batch, validate and combine your judgments. Make the judgments yourself instead of classifying by a keyword list. Return each PID once in file order with the codebook's exact field names and tab-separated labels. For an on-topic row use the exact deciding words in `basis` subject to the codebook's word limit. After finishing, reread your assigned 40-row sample without access to your original judgments and report the changes in about, stance and intensity. Keep the first-pass labels as the main result.

For example, give the readers the first, last and middle batches to recode. The published reports and recode tables show the original samples and their differences. When the analysts receive both completed files as `independent/a.tsv` and `independent/b.tsv`, run:

```sh
python3 -I src/analysis/analyze.py --codes-a independent/a.tsv --codes-b independent/b.tsv \
  --key data/coding/key/posts_key.tsv --posts-all data/posts/posts_all.tsv \
  --accounts data/posts/accounts_register.tsv --out independent/analysis
for published in a b c; do
  for reader in a b; do
    python3 -I src/analysis/compare_codes.py --blind data/coding/posts_blind.tsv \
      --reference "data/coding/$published/codes.tsv" --candidate "independent/$reader.tsv" \
      --out "independent/$reader-vs-$published.tsv"
  done
done
```

For a third reader add its file to the comparisons and run the analysis with `--codes-b independent/c.tsv` in a fresh output folder. The analysis entry point estimates pairs. Calculate unanimous and two-of-three labels by counting how many readers used `critical` or `hostile` for each PID. The published C reader agreed on 269 of the 273 critical or hostile posts that A and B both counted. There are 318 posts with at least two critical-or-hostile votes and 269 with all three.

Report exact raw agreement and Cohen's κ by field and comparison population. Use quadratic weighting for intensity. Compare against the original independently read A and B baseline below and see the alternate denominators in [the full agreement table](expected/analysis/agreement.tsv).

| Field | Population | Paired posts | Raw agreement | κ |
| --- | --- | ---: | ---: | ---: |
| Topic scope | all selected posts | 799 | 96.5% | 0.912 |
| Critical or hostile | all selected posts | 799 | 92.0% | 0.831 |
| Huang/Nvidia stance | both coders about=yes | 567 | 84.1% | 0.755 |
| Intensity (quadratic) | both coders about=yes | 567 | 79.7% | 0.741 |
| Target | both coders about=yes | 567 | 78.5% | 0.709 |

Check that every reader supplied exactly the blind PIDs with valid labels, save the recode differences, and report whether the relative rates for criticism and subject posting persist. Recompute the conditional comparison as in Level 1 using the new pair. Differences from the published counts are expected in a genuinely independent read. A blind read succeeds as an exercise when the coding is valid and the changes in agreement and findings are disclosed.

## Level 3 · Return to the sources

### Posts

Allow several hours or longer depending on page depth, source availability and account history. The portable POSIX collector uses FxTwitter's public profile/status interface and client name `research-posts-study/1.0`. It spaces requests by at least 1 second across up to 4 concurrent walks. Run one collector process at a time. Retries of transient failures use backoff. Refusal, authentication and rate-limit responses stop the run. The account register gives 955 collected member-account pairs. Previously unreachable and rejected pairs remain listed for coverage accounting.

```sh
python3 -I src/collect/collect.py --start 2026-10-27 --end 2026-11-26 \
  --accounts data/posts/accounts_register.tsv --members data/members/posts_roster.csv \
  --passes timeline replies --out recollected
python3 -I src/collect/compare_posts.py data/posts/posts_all.tsv recollected/posts_all.tsv > recollected/comparison.txt
```

For a pilot, add `--only-handle SenatorRicketts` to both calls using a separate output directory. The walk returns nonzero for incomplete or refused passes. `state/walks.tsv` gives each route's status and stop reason. If the run is interrupted, the same command and output directory resume completed passes and retain the saved posts. The comparison exits zero for full identity and hash equality in its scope. It lists frozen-only, recollected-only, ambiguous and changed rows otherwise. The join uses Bioguide, normalized handle, repost flag and the status ID, with the original status ID as an alternate when it is available. Hashes are SHA-256 of the UTF-8 values of the exported `text` and `quoted_text` fields without whitespace normalization. Read why dates and hashes can differ in [the collection methods](METHODS.md).

The frozen snapshot also reflects historical account discovery, catch-up, article and reply-context passes, and adjudicated edge cases. The portable timeline and replies collector provides a comparable new snapshot. Deleted posts, account changes, pagination limits and unavailable repost times can prevent recovery. Treat unfinished accounts as coverage gaps. Do not expect an exact new live corpus or substitute it for the offline fixture.

### Money

Allow minutes per filing and substantially longer for a census. Start with the dated line tables in [data/money](data/money) and the [data dictionary](DATA.md).

- For FEC lines, use `filing_file`, `file`, `filing` or `donor_filing_file` to open the FEC report. Replace `REPORT_NUMBER` in `https://docquery.fec.gov/dcdev/posted/REPORT_NUMBER.fec` for the machine-readable filing where available. In [FEC filings](https://www.fec.gov/data/filings/) you can also search the reporting committee ID and report or date. Search the transaction ID on that filing's Schedule A for a contribution and Schedule B for a PAC payment or a refund. Use a saved line number where supplied. For archived bulk receipts and their FEC sub-IDs, look up the matching cycle's [individual contribution file](https://www.fec.gov/data/browse-data/?tab=bulk-data). Check contributor, date, amount, memo, recipient and available employer spelling against the filed line. An allocated or net amount can need multiple lines. A blank source identifier is an unresolved lookup.
- For named lobbyists, open the reported LD-203 URL in `url` or `filing`. Locate the `item` or `line` in the named person's report. Check its date, recipient or honoree and amount, then check the registrant's LD-1/LD-2 for the corresponding client and period. Follow a separate FEC adjustment reference when recorded. [Senate Lobbying Disclosure](https://lda.gov/)
- The [published cards-record pipeline](https://github.com/kevinnbass/anthropic-network-money-congress) is the starting point for upstream money reconstruction. This repository ships the dated analytical extracts, exact rollups and filing identifiers. The upstream archive, committee and conduit crosswalk construction, full first-filed and identity decisions, refunds reconciliation work and matched filing replay builder are outside this repository.

A line is verified only if the source and allocation support it. Record checked IDs, discrepancies and unresolved references. For an independent source audit, work through every counted line and the member and account joins.

## Level 4 · Extend the analysis to another window

Allow the Level 3 collection time plus the Level 2 coding time and a few minutes for the analysis. Replace the date environment variables with the desired Chicago calendar dates. Use a distinct PID prefix for every additional selection. Here is a later-window recipe. It analyzes the original and added windows together.

```sh
NEW_START=YYYY-MM-DD
NEW_END=YYYY-MM-DD
BUILT=YYYY-MM-DD
python3 -I src/collect/collect.py --start "$NEW_START" --end "$NEW_END" --out next-window
python3 -I src/select/select_for_coding.py next-window/posts.tsv next-window/posts_all.tsv \
  next-window/blind.tsv next-window/key.tsv N 20261204
# Obtain two blind reads of next-window/blind.tsv as next-window/a.tsv and next-window/b.tsv.
python3 -I src/analysis/analyze.py \
  --codes-a data/coding/a/codes.tsv next-window/a.tsv \
  --codes-b data/coding/b/codes.tsv next-window/b.tsv \
  --key data/coding/key/posts_key.tsv next-window/key.tsv \
  --posts-all data/posts/posts_all.tsv next-window/posts_all.tsv \
  --accounts data/posts/accounts_register.tsv next-window/accounts_register.tsv \
  --coverage next-window/coverage_members.tsv --out combined-analysis
python3 -I src/figures/build_all.py --analysis combined-analysis --window-start 2026-10-27 \
  --window-end "$NEW_END" --built-date "$BUILT" --out combined-cards
```

For only the new window, pass only its key, posts, accounts and coder TSVs and set the card start to `"$NEW_START"`. Add `--events path/to/events.tsv` to the figure command to include dated annotations in new windows. The event columns are `date,label,source_url` in TSV order. The cohort and exposure remain anchored to this release. `--coverage` takes one TSV per assessed window, with every serving Bioguide and a `fully_covered` value of `yes` or `no`. The robustness table then includes the intersection of fully covered members across the supplied files. Label which windows were assessed.

Use a fresh output path. Success is a finished run, valid PID joins and an explicit account coverage report. Inspect each estimate and chart against its inputs. A different window can have insufficient data for some draft cards, and the builder will report which view's required inputs did not reconcile. Keep the outputs separate from the release expectations.
