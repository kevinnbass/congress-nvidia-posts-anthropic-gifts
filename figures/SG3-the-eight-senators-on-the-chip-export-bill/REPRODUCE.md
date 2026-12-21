# Reproduce the picture and tables

Open `figure.html` in a browser from a local copy of this folder. Keep the folder structure. The tables, image and fonts load without a network connection. The web addresses in the source tables are for following a record back to its publisher.

Run from the folder that contains `figure.png` on a computer with Python and Pillow installed. The image was built with CPython 3.14.4, Pillow 12.1.1, FreeType 2.14.2, libraqm 0.10.4 and zlib 1.3.1. Different font or compression libraries can change the PNG bytes. The two font files and their licenses are under `build/fonts/`. Python’s isolated mode ignores user-only installations. Use an environment where the interpreter can import Pillow under `-I`.

```sh
python3 -IB build/check_entry.py
```

The command reads the supplied files without changing them. It runs the following parts, which can also be run separately. The first three use only the Python standard library. To compare the supplied files with the checksum list on systems with GNU coreutils, run `sha256sum -c MANIFEST.sha256`.

```sh
python3 -IB build/check_money.py
python3 -IB build/check_bill.py
python3 -IB build/guide.py
python3 -IB build/draw.py --self-test
python3 -IB build/draw.py --check
```

To save new copies of the guide tables or the artwork, choose two paths that do not yet exist outside the entry. The first command below writes the source, element, quotation, Senate and comparison tables. The second writes the PNG, the page, the text description and two coordinate tables.

```sh
python3 -IB build/guide.py --outdir ../new-tables
python3 -IB build/draw.py --outdir ../new-picture
```

## Follow a claim

1. In `claims.tsv` the space-separated paths, line ranges and SHA-256 values correspond in order. Count the header as line one. For example, C10 leads to the gift, three transfers on each side and the three shares in `record/money/SPLIT_AND_EXCLUSIONS.tsv`. C19 follows the Rogers dates. Table files use UTF-8 and tabs. Read the money and bill records with literal quotation marks. NA marks unavailable or inapplicable fields.
2. For an FEC reference such as `1995004#41`, look up the file number and physical line in `record/money/source_rows.tsv`. The fields column displays the FEC separator as a pipe. To recover the bytes for the line digest, replace each pipe with byte 0x1C, use UTF-8 and omit the line ending. The last digest is for the complete filing. This extract has 10,561 lines from 644 filings, including records outside the period needed for context. It does not contain all lines of the 644 reports.
3. The report index gives the coverage and edition choices. The individual and PAC transaction tables give the inputs for the 12 lawmakers crossed with 14 firms. The member and firm tables combine them. The chart table supplies the numerical marks. `elements.tsv` links the drawn labels and shapes to the data and coordinates. The picture and its text description round to whole dollars. The HTML tables keep cents where needed.
4. For the bill use `record/bill/originals.tsv`, `actions.tsv` and `CARD_ROSTER.tsv` in the same directory. For the requests, use `quotes.tsv` and the addresses in `sources.tsv`. For the Senate comparison see `record/senators.tsv` and `record/comparison.tsv`. The limits explain why the two groups are related.

Each manifest lists every file here except the two manifests themselves, sorted by relative path. `MANIFEST.tsv` includes byte lengths. The hashes refer to the files as supplied, without line-ending conversion.
