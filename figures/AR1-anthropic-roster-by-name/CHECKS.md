# Checks: Anthropic's lobbyists and advisory council, by the past government posts the filings and its release list

No person has checked any of this. Each check below was made by a script of this folder; each says which, and the lines it printed.

## build/check.py

Makes every table, `record.tsv`, `quotes.tsv` and `elements.tsv` again from `record/lda/*.json`, `record/council.tsv` and `build/rule_words.tsv` and compares them byte for byte; counts filings, lobbyists, lobbyists with a covered position and lobbyists the word list picks a second time, straight from the pages; tests every drawn row against the filings' and the release's words, and that no row `record/rows.tsv` marks not drawn is on the picture; tests the card and the sentences in `claims.tsv` for words they must not hold (a dollar sign, "hired", "revolving", "feeding", a personal pronoun, and earlier wordings of the claim); tests that no covered position names an intelligence or armed services committee, with its control in the same test (the scan finds "HASC" on Nvidia's side, and a wider scan of shortened committee forms finds on Anthropic's side exactly the three wordings `LIMITS.md` point 10 names); tests that the headline, the foot's second line, the title of `LIMITS.md` and the committee sentence of `LIMITS.md` and `record.tsv` are the strings `build/make_record.py` holds; tests that the release's words in `quotes.tsv` and `record/council.tsv` are the drawn pieces only; tests the picture's size; then plants faults.

```
recount: 0 faults
second count: 0 faults
drawn: 0 faults
words: 0 faults
committees: 0 faults
strings: 0 faults
release: 0 faults
figure: 0 faults
  refused: a picked person dropped from the picture
  refused: a member's personal office picked
  refused: a dollar figure on the card
  refused: the word "hired" in a claim
  refused: a pronoun on the card
  refused: a council member under the lobbyists' heading
  refused: a changed word in a covered position
  refused: a number the picture prints changed (49 to 48)
  refused: a count in record.tsv changed
  refused: a table cell changed
  refused: a covered position naming an armed services committee
  refused: a covered position naming the intelligence committee
  refused: the LIMITS sentence on covered positions taken out
  refused: JAMES WILLIAMS drawn
  refused: the old headline
  refused: the old foot
  refused: a whole sentence of the release in the entry
  refused: the claim's old words
  refused: the committee zero without its control
  refused: the committee scan with its control taken away (no "HASC" on Nvidia's side)
planted faults: 20 of 20 refused
check: PASS
```

## build/check_claims.py

Tests every sentence of `claims.tsv`: quotations against `quotes.tsv`, dates against the posted days of the filings and the release's day, every other number against `record.tsv`; plants faults.

```
claims: 44 sentences, 0 faults
  refused: a count changed (49 to 48)
  refused: a quotation changed by one word
  refused: a date changed (Dec. 1 to Dec. 2)
  refused: a number added
planted faults: 4 of 4 refused
check_claims: PASS
```

## build/build.py --measure

The picture's layout, in the browser.

```
build: browser 158.0.8127.88; 71 texts measured; content height 1500 of 1500; smallest text 8.59 px at 560; 0 faults
build: PASS
```

## build/reproduce.py --chrome

```
make_record: 10 files written
build: browser 158.0.8127.88; 71 texts measured; content height 1500 of 1500; smallest text 8.59 px at 560; 0 faults; figure.png 3000 by 3000
build: PASS
reproduce: 12 of 12 files made again byte for byte
reproduce: PASS
```

## Not made by a script of this folder

The pages of `record/lda/` were read from lda.gov's API on the days `sources.tsv` gives; their SHA-256 values there were taken when they were saved. The council's drawn words in `record/council.tsv` and `quotes.tsv` were found in the saved copy of Anthropic's release, with curly quotation marks and apostrophes made straight, by a script that is not in this folder; no script here opens that page, and this folder does not hold the release's sentences. A further test of words is made when this folder is added to the repository, by a check that is not a script of this folder.
