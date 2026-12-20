# Rebuild the comparison

Begin with a working copy of this directory. Keep the original manifests separately to compare results. Use Python 3, Pillow and Poppler with `pdftotext` and `pdftoppm` on the command line. The fonts and licenses are in the build directory.

Run from the directory containing this page.

```sh
python3 -I -B build/rebuild.py
sha256sum -c MANIFEST.sha256
```

The rebuild reads the saved SEC documents. The two newspaper excerpts, their source addresses and the digests of the saved pages accompany the source definitions. The original newspaper pages stay with the publishers. Rebuilding requires no network connection.

For S5, keep `record/nvda-20260125.pdf.part01` through `.part05` beside [parts.tsv](record/parts.tsv). The first four parts each hold 5,000,000 bytes. The last holds 4,481,462 bytes. The tables refer to the original PDF as `record/nvda-20260125.pdf`.

Both scripts that read S5 use [read_filing.py](build/read_filing.py). It reads the parts in order and requires each name, length and SHA-256 digest to match the parts table. The complete report must contain 24,481,462 bytes and have SHA-256 `510a0b90a6ae3751842c5cdcfcf2ca3683e663e718e118c171da190817cfdde1`. The scripts pass the assembled bytes from memory to Poppler through standard input. Leave the five parts separate on disk.

1. `build/make_record.py` reads the HTML filing and the five PDF files. It writes the source table, the list of originals and the evidence rows. Page references in the HTML filing use printed page numbers. PDF references start with the first sheet of the saved file. The script expands typographic ligatures and joins white space.
2. `build/make_card.py` uses the text and coordinates in `build/card.json`, the filings and the supplied fonts to make the page, image, source details and element table.
3. `build/link_claims.py` links each element to the source rows, joins the card descriptions and the long text’s passages to the record, and collects the excerpts. The editable wording and references are in `build/card_rows.tsv`, `build/text_record.tsv` and `build/text_rows.tsv`.
4. `build/make_manifest.py` lists the files in path order. The two manifests omit themselves and Python cache directories. Compare both with the saved originals. A change of renderer or fonts may change image bytes.

Each tab-separated table uses one line per row. Literal tab characters divide the fields. Retain quotation marks. Use `csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)` in Python. The source page hashes refer to the saved editions. A publisher can change the page at the same address.

The reference image used Python 3.14.4, Pillow 12.1.1 with WOFF2 support and Poppler 26.01.0. To make the phone previews separately, run `python3 -I -B build/make_card.py --previews` in a separate working copy. That command also writes the element table before the evidence links are added.
