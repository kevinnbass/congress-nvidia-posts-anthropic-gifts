# Reproduce the count and the figure

Start in this folder. Run the first command with Python 3.11 or later. It uses the standard library and reads only the included tables. It checks the window, post text, gift records, member totals, joint fundraising alternatives and the inputs to the figure.

```sh
python3 -I -B build/check_records.py
```

Read [the scope and filing notes](LIMITS.md) before comparing counts. A literal name search uses the full caption text, including web addresses. The subject table answers a different question. A link alone cannot qualify a post.

## Redraw the picture

The reference build used Python 3.14.4, Pillow 12.1.1, FreeType 2.14.2 and support for RAQM and WOFF2. Use the included Inter and Newsreader fonts. Run the installation and rebuild in the same virtual environment. Isolated Python ignores packages installed only in the user site directory. Their licenses are in [the fonts folder](build/fonts/).

```sh
python3 -m pip install -r build/requirements.txt
python3 -I -B build/build.py
```

With no arguments the second command recreates the PNG, HTML, element list and record table in memory and checks all four byte for byte. A different font library can change rasterization. To write a separate rendering, use a new output directory.

```sh
python3 -I -B build/build.py --out ../my-render
```

## Follow the evidence

- [Member totals](record/by_member.tsv) and [gift keys](record/gift_keys.tsv) use Bioguide IDs. The [post table](record/posts.tsv) includes addresses, exact post IDs, UTC times, authors and text. The [topic table](record/post_topics.tsv) joins a post ID to its Bioguide ID.
- [Source links](sources.tsv) and [supporting data](record/source_record.tsv) lead to the filings and source rows. [Quotation locations](quotes.tsv) identify the words transcribed from form fields.
- [Card claims](claims.tsv) and [drawn elements](elements.tsv) refer to [the rendering record](record.tsv). [Source digests](record/input_digests.tsv) describe the inputs to the roster and labels. The public extracts suffice to rebuild the count and art.
- For tab-separated evidence, use UTF-8 and a reader that accepts quoted fields and embedded newlines. Treat identifiers as text. Open the four rendering tables with literal tabs, as in the drawing script.
- Compare file hashes with `sha256sum -c MANIFEST.sha256`. The two top-level manifests describe the same files and omit themselves. The smaller checksum list under `record/joint/` describes the original allocation tables only.
