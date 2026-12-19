# Rebuilding LH19

Run these commands in the entry directory. The build used Python 3.14.4, Pillow 12.1.1, Poppler 26.01.0 (pdftotext and pdftoppm) and Google Chrome 159.0.8154.112 on Linux, with the fonts in build/fonts. A different browser, font renderer or PDF renderer can change the image bytes.

Read tab-separated files one physical line per row. Split on the tabs and preserve quotation marks. In Python use `csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)`. Decode the post text columns that hold JSON strings with `json.loads` after splitting. The names of the columns distinguish the JSON text from the displayed excerpts.

## Inputs

Keep the build folder, LIMITS.md, CHECKS.md, this page and the saved inputs in record/. Those inputs are the introduced bill in HTML and PDF, both status XML files, fetch_log.tsv, the two x_post tables and the two earlier hearing extracts. The original reader replies are outside the entry. The Sanders conversion script documents how a saved reply produced the table. The ordinary rebuild reads the saved table.

Run `python3 -I -B build/rebuild.py`. The steps extract the PDF text layers and draw the source crops, write `quotes.tsv` before `record.tsv` so the weekday row can identify the file with both posting times, create the claim rows, render figure.html and figure.png, write README.md from its template and produce both manifests. Chrome needs a writable home and a scratch folder. CARD_SCRATCH can name an existing scratch directory. Use an isolated copy to compare a fresh build with the original.

## Checks available from this folder

```
python3 -I -B build/check.py
python3 -I -B build/planted_faults.py --scratch /path/to/writable-folder
sha256sum -c MANIFEST.sha256
```

Replace the scratch argument with an existing writable directory. The public run checks the wording rows and links. It reports the line-by-line comparison with the private texts as skipped.

## Additional checks with the private files

Set `TEXTS` to the folder containing all four text files. Use a separate writable directory outside this entry for scratch copies.

```
TEXTS=/path/to/texts
python3 -I -B build/check.py --texts "$TEXTS"
python3 -I -B build/planted_faults.py --scratch /path/to/writable-folder --texts "$TEXTS"
```

The private folder supplies claim.txt, medium_post.txt, long_post.txt and long_post__with_candidate_1_as_first_line__for_the_checks.txt. Begin the long post with its first sentence. The candidate file must contain one proposed opening line, a blank line and the entire long post unchanged. Use UTF-8 with LF line endings. A public copy without those inputs cannot reproduce this additional comparison. The scripts perform no human check.
