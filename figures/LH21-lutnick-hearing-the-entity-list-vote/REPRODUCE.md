# Rebuild the tables and picture

Use a separate copy of this directory. The commands below write the tables, the picture, its HTML version, the marked crop and both manifests in that copy.

```sh
sha256sum -c --quiet MANIFEST.sha256
python3 -I -B build/rebuild.py
sha256sum -c --quiet MANIFEST.sha256
```

Run the commands from the directory containing this file. Compare the new manifests with those in the untouched copy. The byte lengths and digests in MANIFEST.tsv cover every file other than the two manifests. A quiet check reports a difference by filename and exits with a failure status. Rendering can differ across versions of the fonts, rasterizer and image libraries.

The rendering used Python 3.14.4 with Pillow 12.1.1 and Poppler 26.01.0 (pdftotext and pdftoppm). The font files and licenses are in build/fonts.

The first step reads the Federal Register PDF with Poppler and the three eCFR pages with Python. The second reads the Senate index, the membership page, the caption lines and the sound excerpts. The third uses the typefaces in build/fonts, the drawing instructions in build/card.json and the first page of the PDF. The last two steps join the source tables and make the manifests.

The files are UTF-8. Use tabs without CSV quoting in the evidence tables and in record/committee_captions_lines.tsv. For record/turns.tsv use a tab delimiter with standard CSV quoting. In the original track, a caption has its own physical line even if a quotation continues into the following caption. The start and end values in the generated table come from those captions.

The join also reads [the text fragments](build/text_record.tsv) and [their links](build/text_rows.tsv). It appends the writer’s phrases as W rows and the descriptions of the paragraphs as T rows. The pieces divide at quotation marks and personal pronouns. The corresponding description names the person. Each W row identifies the wording table by its digest. Source quotations stay in their own table.

For the hearing interval, subtract the effective date in FR.effective from the date in H.date. The publication date is a separate field. H.megaspeed gives the turn numbers and original caption lines containing the name. The calculation counts a turn once regardless of repetitions within it.
