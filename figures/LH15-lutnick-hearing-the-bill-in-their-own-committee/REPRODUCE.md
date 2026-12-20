# Rebuild the Chip Security Act card

Use a working copy of this entry. Keep the original manifests outside the working copy for comparison. The command replaces the generated tables, page excerpt, card, README and manifests.

From the entry folder, run

```sh
python3 -I -B build/rebuild.py
```

Use Python 3 with Pillow, Poppler’s `pdftotext` and `pdftoppm`, and Google Chrome available as `google-chrome`. The build uses the fonts in `build/fonts/`. Chrome needs a writable profile directory. To choose one, set `CARD_SCRATCH` to an existing writable directory outside the entry.

Image bytes can vary across releases. The reference environment has Python 3.14.4, Pillow 12.1.1, Poppler 26.01.0 and Google Chrome 159.0.8154.112.

## Inputs

The 20 saved inputs under `record/` correspond to S1 through S20 in `sources.tsv`. The build reads the saved copies without fetching updates. These include three bill status files, the Senate bill in XML and PDF, two membership lists, the hearing and markup indexes, and the saved Federal Register results.

The hearing excerpts use the supplied captions and readings. The Senate list is a transcription accompanied by its reading time. The House defense bill input is a subtitle excerpt. The two tables of earlier searches preserve results from the documents and notices named in the tables. The rebuild does not repeat those searches, transcribe the recording or extract the subtitle from a fresh copy of the bill.

## Reading the tables

Use literal tabs between fields. In `record/turns.tsv` use standard CSV quoting with a tab delimiter. In the other TSV files, quotation marks belong to the text. In Python, use `csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)` for those files. The raw `record/committee_captions_lines.tsv` has no header.

## Build order

1. `build/make_pages.py` reads page 1 of `record/BILLS-119s1705is.pdf`. Poppler supplies the text and word coordinates. Pillow highlights the referral on the 600 dpi excerpt. The outputs are `record/BILLS-119s1705is_p1.txt`, `crop1.png` and `record/crops.tsv`.
2. `build/make_sources.py` writes `sources.tsv` and `record/originals.tsv`. The second table includes the page text from step 1.
3. `build/make_record.py` reads the saved inputs, source dates and crop table. The raw captions use literal tabs with no CSV quoting. The generated `record/turns.tsv` uses ordinary CSV quoting with tabs as separators. The script also writes `record/roster_24.tsv`, `record/roster_100.tsv`, `quotes.tsv`, `record.tsv`, `elements.tsv` and `claims.tsv`. The wording and references come from `build/spec.json`, `build/quotes_spec.tsv`, `build/text_record.tsv` and `build/text_rows.tsv`.
4. `build/build_card.py build/spec.json figure` writes `figure.html`, `figure.png` and `record/marks_drawn.tsv`. To view the HTML, keep the font directory and the crop in place.
5. `build/make_readme.py` fills `build/README.template.md` using the record and the dimensions in the image header to produce `README.md`.
6. `build/make_manifest.py` writes `MANIFEST.sha256` and `MANIFEST.tsv` in the same file order. Each covers the entry except the two manifests and Python cache directories. The TSV also gives file sizes in bytes.

Compare both new manifests with the original copies to identify changed files.
