# How to reproduce these drawings

The rebuild ran with Python 3.14.4, Pillow 12.1.1, FreeType 2.14.2, libraqm 0.10.4 and zlib 1.3.1. Use an environment where Python can import Pillow with the isolated option `-I`. The renderer uses FreeType with WOFF2 support and libraqm. Newsreader and Inter and their licenses are in `build/fonts/`. Matching the image bytes also depends on the versions of the type and PNG libraries. The programs read local files and write only to new output folders.

## All eight drawings

From this entry run the following command. Use a fresh destination each time.

```sh
python3 -IB build/reproduce.py --out ../APG3-rebuilt --repo ../..
```

The optional `--repo` names the root of the same repository at the revision containing these inputs. The program compares the upstream files against the hashes in [sources.tsv](sources.tsv). Omit the option when working with just this folder.

It checks both manifests, recomputes both orders for the 16 companies using the integer counts, checks the dates and member sets, then renders the eight drawings. The output includes the PNGs and HTML, the regenerated record tables and three combined tables. The separate outputs of the three programs remain under `parts/`. Each regenerated file is compared byte for byte with its copy in this entry. Each HTML page is checked against its corresponding PNG.

## Individual steps

```sh
python3 -IB build/gap/render.py --out ../APG3-companies
python3 -IB build/timing.py --out ../APG3-dates
python3 -IB build/bridge.py --out ../APG3-recipients
```

The renderer joins tables in this order, keeping a single header. The company source list is an input in [record/g_sources.tsv](record/g_sources.tsv). The other two renderers make their source lists from the stored input catalogues. The files beginning `g_`, `timing_` and `bridge_` in [record](record/) belong to those three steps. The two manifests exclude themselves and each other.

## From the filings to the inputs

- [Company rules](record/g_rules.md) and [recount instructions](../OP1-each-companys-employees-beside-its-own-pac/REPRODUCE.md) give the employer lines, PAC lines and corrections used in [the company table](record/g_per_company_corrected.tsv). The cells in the drawings cover all tied committees, full period A, measure M1. [The earlier comparison](../OP2-the-own-pac-comparison-two-clearer-drawings/REPRODUCE.md) derives Amazon's place.
- [Original personal gifts and PAC payments](../APG1-anthropac-and-personal-gifts/REPRODUCE.md) produce [the member table](record/bridge_members.tsv). Compare the date of the first personal gift in the period with the first PAC payment that stood. Keep members without a personal gift in the 87 for the fourth timing drawing.
- [First dates and registration](../APG2-anthropac-head-start-size-and-who-is-on-its-form/REPRODUCE.md) give the groups for the 73. The date of registration comes from Form 1, filing 1957481, item 2. Check the [later correction](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) separately as explained in [LIMITS.md](LIMITS.md).

## Reading the tables

The TSV files use UTF-8, a header and tab separators. Read quoted name fields with a CSV reader using a tab as delimiter. In [g_per_company_corrected.tsv](record/g_per_company_corrected.tsv), read columns by position. Columns 5 through 7 give the number of PAC recipients, the count meeting the employee test and the share. Columns 8 through 10 give the corresponding three numbers for the remaining members. The column labels `with` and `share` occur twice. A dictionary keyed by those labels alone would lose the first pair.


The paths inside [the original totals](record/bridge_totals.tsv) are relative to [APG1](../APG1-anthropac-and-personal-gifts/record.tsv). That file retains APG1's labels. See [the employee definition](LIMITS.md) for the scope of the two legacy rows E1 and GV. The two versions mentioned in [the company rules](record/g_rules.md) appear in OP1 as [the original](../OP1-each-companys-employees-beside-its-own-pac/record/per_company.tsv) and [the corrected comparison](../OP1-each-companys-employees-beside-its-own-pac/record/per_company_corrected.tsv). The G drawings use the corrected file.

For G0 divide column 6 by column 5 and sort the eligible companies by that exact fraction, highest first. For the tick divide column 9 by column 8. The [share order](record/g_share_order.tsv) preserves both sets of counts and the separate rank by difference. Comcast and Goldman Sachs both display 23% but 60/257 is greater than 38/163. G2 uses the first fraction less the second. The original gap ranks remain in [the company rows](record/g_card_rows.tsv).

APG1's row EG.next names Microsoft as second in an older comparison. It kept the same two groups defined by AnthroPAC for all employers. G2 places each company's employees beside that company's PAC. Qualcomm comes second on that measure.

## Tracing a mark

In [elements.tsv](elements.tsv), use `figure` with `element_id` to find a mark. The `rests_on` column identifies the records and calculation. Split `read_from` at each comma and trim spaces. Expand “G-REPO-EMPLOYEE-LINES-01 through G-REPO-EMPLOYEE-LINES-04” to the four consecutive keys ending in 01, 02, 03 and 04. Match each key to `source_id` in [sources.tsv](sources.tsv). The `where` column gives the path from the repository root. Check its bytes against `sha256_of_the_copy_read`.

Leave empty fields empty. In [the company rows](record/g_card_rows.tsv) Nvidia's PAC group has no members, so the share for that group and the difference are undefined. The [PAC lines](record/bridge_pac_lines.tsv) retain two blank purposes. The [committee comparisons](record/timing_four_committee_comparisons.tsv) retain four blank election fields. The [corrections](record/bridge_pn3_corrections.tsv) and the two rows in [the timing update](record/timing_update.tsv) retain empty fields for the original records, amounts and filing references where the source has no entry. A blank conveys no amount.
