# Reproduce: employees' gifts to members of Congress, Anthropic beside other employers

Everything is rebuilt from tables of this repository (listed in `sources.tsv` with their checksums at commit `8a3be52b1059`). The
tables of this folder (`elements.tsv`, `claims.tsv`, `sources.tsv`, `MANIFEST.tsv`, `record/top_five_by_recipient.tsv`,
`record/limits_facts.tsv`) are plain tab-separated text. The repository's tables under `data/` use standard csv quoting (a name
with quotation marks is quoted there); the scripts read the gift lines with quoting off, which changes no number. Run the
commands from this folder (`figures/EM1-employers-compared`).

## The numbers, the pages and the second count (Python 3, standard library only)

```
python3 -I -B build/reproduce.py --out ~/em1-rebuild
```

It runs `build/figdata.py` (the numbers; it stops if one of its four controls fails), `build/limits_facts.py` (the figures
`LIMITS.md` states beyond the pictures), `build/build_figs.py` (the nine pages and `elements.tsv`) and `build/check.py` (a second
count of what the pages print), then compares `record/data.json`, `record/top_five_by_recipient.tsv`, `record/limits_facts.tsv`,
`elements.tsv` and the nine `.html` pages with the rebuilt files byte for byte. It prints one
line per step and per file and, last, `REPRODUCED` or `NOT REPRODUCED`. `--out` must name a folder that does not exist; nothing in
this folder is changed. `--root DIR` names the repository's root if this folder has been moved out of it.

The lines the steps print when all is well:

```
control 1: lines equal controls_by_member.tsv for 21 employers x 533 members: yes
control 2: Anthropic and Nvidia equal member_totals.tsv replay columns: yes
control 3: each of the 42 committees has the members and the main-count dollars of the all-committees table: yes
control 4: each employer's givers' amounts add to the employer's dollars: yes
elements compared 243 of 456 | differences 0
CHECK PASSED
```

(`build/reproduce.py` shows only the last line of each step; run a step by itself to see all of its lines, for example
`python3 -I -B build/figdata.py ../.. ~/em1-data` and `python3 -I -B build/check.py ../.. elements.tsv`.)

## The self-test

```
python3 -I -B build/reproduce.py --out ~/em1-selftest --self-test
```

After the rebuild it changes three printed numbers in copies of `elements.tsv`, one at a time (a month's dollars, a count of
givers, a committee's dollars), and `build/check.py` must end each with `CHECK FAILED`.

## The pictures

```
python3 -I -B build/reproduce.py --out ~/em1-render --render --chrome /usr/bin/google-chrome
```

This needs Playwright for Python (`build/requirements.txt` names the version used, 1.62.0) in the Python that runs it, and a
Chromium browser named by `--chrome`.
The scripts run with `-I`, so a Playwright installed for the user alone is not found: use a Python whose own site-packages hold it.
`build/render.py` renders each page offline at 1500 by 1500 css px, scale 2 (3000 by 3000 px), stops if the embedded fonts did not
load, and reports any text that leaves its place. The nine pictures here were rendered on 2026-12-08 (UTC) with this browser:
`Google Chrome 158.0.8127.88`, Playwright for Python 1.62.0, Python 3.14.4. With that build the pictures come out byte for byte; another build can
give other bytes for the same picture, and the comparison then prints `DIFF` for that picture and `NOT REPRODUCED`.

## What each script reads and writes

- `build/figdata.py <repository root> <outdir>` writes `data.json` and `top_five_by_recipient.tsv`.
- `build/limits_facts.py <repository root> <outdir>` writes `limits_facts.tsv`.
- `build/build_figs.py <data.json> <fonts folder> <outdir>` writes the nine pages and `elements.tsv`.
- `build/check.py <repository root> <elements.tsv>` writes nothing.
- `build/render.py <folder of pages> <browser program>` writes one `.png` beside each page.

## The other files

- `MANIFEST.tsv` lists every file of this folder but itself, with its sha256.
- `claims.tsv`: the two headline sentences of each picture; the column `rests_on` names the elements of `elements.tsv` or the keys
  of `record/data.json` that the sentence rests on.
- `record/data.json` holds the numbers the pictures draw and more that no picture draws. Its keys `max_gifts_3300` and
  `max_dollars_3300` hold the class of $3,500 or more.
