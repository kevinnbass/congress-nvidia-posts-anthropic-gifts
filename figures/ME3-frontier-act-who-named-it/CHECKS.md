# Checks: H.R. 9925, the FRONTIER Act: which companies' lobbying reports name it

No person has checked any of this. Each block below was printed by the script named; checks made by scripts that are not in this folder stand under their own heading, with what each printed.

## build/check.py

What it does: recounts each row of kind number in `record.tsv` by a second route (the clients that name the bill and their issue areas from the bill searches' own records in `record/bill_search_hits.tsv`, not from `record/clients_naming.tsv`; each company's filings, in-house and outside, and its issue areas from `record/company_filings.tsv` one filing at a time; the forms of the name from the counts that each filing's row carries, not from the filings' texts, except the two fourth-quarter filings, whose issue texts it searches; the positions from the clients' words; the associations by the association rule, recomputed in its order from `record/descriptions.tsv` and `record/kind_rule_words.tsv`); compares the counts of the forms with Anthropic's control (2 issue areas in its own filings) and with the 26 clients of the bill searches; tests the like names left out of the count and their reason, the outside firms against their filings, and the bills of Anthropic's two issue areas; tests the fixed row of the fourth quarter (its api_count is the search's own, and every filing the search holds is in `record/fourth_quarter_filings.tsv`); recomputes the tier of every item that names AI from the words of `record/passage_rule_words.tsv` and the choice among them, and tests that each drawn passage is a run of whole items ending in the chosen one, word for word in its issue area's text, and says whose report it is; tests every text of `elements.tsv` against its frame in `record/card.tsv` and `record.tsv`, and the card's word rules (no gift, no word of motive, no "support" without the sentence that a report need not state a position, a position only in quotation marks or in the one sentence that counts every kind, the refused sentences, and no sentence of the card, of `claims.tsv` or of `LIMITS.md` that matches one of the patterns of `NOT_LOBBIED` in `build/check.py`); runs a test of its own on each sentence of `LIMITS.md` in which that test's key stands, fails on a sentence that says every, only, none, most, largest or first and holds no key, and on a key that stands in no sentence; tests that every number of `LIMITS.md` outside quotations, dates, times, ids and bill numbers stands somewhere among the values of `record.tsv` (the number, not the row it comes from); and plants faults, each of which must be refused by its own test, whose words it prints beside the fault. The items it counts are the tests it ran. An exception stops it and fails it; it is never counted as a fault refused.

```
recount: 344 items, 0 faults
strings: 48 items, 0 faults
words: 829 items, 0 faults
limits: 164 items, 0 faults
  planted: the count of clients changed: refused by recount: N.clients: record '27', recount 26
  planted: a bill-search hit of Anthropic dropped: refused by recount: control: the forms find 1 of Anthropic's issue areas, not 2
  planted: a company's filing given a form of the name: refused by recount: Meta: a form of the name found in its filings
  planted: an in-house filing called outside: refused by recount: goo.inhouse: record '1', recount 0
  planted: a name-form count changed: refused by recount: name form 'HR 9925' of Apple: table 1, filings 0
  planted: the control row of Anthropic emptied: refused by recount: control: the forms do not find Anthropic's two issue areas in its own filings
  planted: a passage changed by one letter: refused by recount: Meta: the passage is not a run of whole items ending in the chosen one, word for word
  planted: a passage cut inside its item: refused by recount: Amazon: the passage is not a run of whole items ending in the chosen one, word for word
  planted: the chosen item moved to an outside firm: refused by recount: Google (and Alphabet): the chosen item is not the one the rule gives
  planted: the added line dropped (Google's second passage gone): refused by recount: Google (and Alphabet): the added line of the rule is not applied as written
  planted: the added line applied where the first passage speaks of preemption (Meta): refused by recount: Meta: the added line of the rule is not applied as written
  planted: the second passage changed by one letter: refused by recount: Google (and Alphabet): the passage is not a run of whole items ending in the chosen one, word for wo
  planted: the second passage drawn not as the table holds it: refused by recount: Google (and Alphabet): the drawn passage 2 is not the passage of the table
  planted: the like-named bill said to hold the word frontier: refused by recount: like_named_bill.tsv: holds_the_word_frontier is not what its title and official title say
  planted: a tier changed: refused by recount: Meta: item 2 of issue area 2: tier 2, the rule gives another
  planted: an outside passage said to be its own: refused by recount: Microsoft: whose report the passage is in is not said right
  planted: Microsoft's firms said equal to its filings: refused by recount: msf.firms: record '20', recount 19
  planted: a like name counted: refused by recount: like name of OPENAI OPCO, LLC: its reason, or it is counted, or it prints the number
  planted: a sentence that says the others did not lobby (card): refused by words: u.general: says or implies that a company did not lobby on it /\b(?:did|does|do)(?: not|n't) lobby/
  planted: a sentence that implies it (LIMITS): refused by words: LIMITS.md: says or implies that a company did not lobby on it /\bonly [^.]{0,60}\blobbied\b/
  planted: a sentence that implies it (claims): refused by words: claims.tsv: says or implies that a company did not lobby on it /\bnone of [^.]{0,60}\blobbied\b/
  planted: a position outside quotation marks without the other kinds: refused by words: u.pos: a position neither word for word nor in the sentence that counts every kind
  planted: a position not word for word: refused by recount: position of GUARDRAILS ACTION, INC. not among the clients' words
  planted: a support count planted: refused by recount: N.support: record '1', recount 0
  planted: a sought-changes count planted: refused by recount: N.changes: record '3', recount 2
  planted: an association read as a member list: refused by recount: N.member_read: record '0', recount 1
  planted: a drawn text changed: refused by strings: u.all: text differs from its frame and the record
  planted: the refused sentence planted: refused by words: u.general: refused words /describe[sd]? (it|itself|them) as building/
  planted: a gift on the card: refused by words: u.assoc: refused words /\bgifts?\b/
  planted: "no report says support" without its sentence: refused by words: u.pos: "support" without the sentence that a report need not state a position
  planted: a LIMITS number changed: refused by limits: LIMITS number 977 is no value of record.tsv
  planted: a LIMITS printed line changed: refused by limits: LIMITS printed line 23 of 29 is no printed line of record/ai_passages.tsv
  planted: a LIMITS only-sentence with no test: refused by limits: LIMITS sentence with no test: '- Only Anthropic named the bill twice.'
  planted: a LIMITS test whose sentence is gone: refused by limits: LIMITS test with no sentence: 'neither names the bill'
  planted: a Forum member dropped from the rule: refused by recount: rule A: the Forum's members differ from the companies marked for rule A
  planted: a filing of the Forum planted: refused by recount: FF.filings: record '0', recount 1
  planted: a left-out company among the clients: refused by recount: Nvidia is among the clients that named the bill
  planted: a motive word planted: refused by words: u.general: refused words /\bbecause\b/
  planted: "api_count 0" planted in the fixed row of the fourth quarter: refused by recount: P.later: api_count '0' in its row, the search '2', filings in the table 2
  planted: the fourth-quarter search's own api_count changed: refused by recount: P.later: api_count '2' in its row, the search '3', filings in the table 2
  planted: a fourth-quarter filing given the bill: refused by recount: fourth quarter: SPACE FRONTIER FOUNDATION names the bill, or is not of the fourth quarter
  planted: the time the fourth-quarter search was read changed: refused by recount: P.q4_read: record '2026-12-09T00:23:35Z', recount '2026-12-09T00:23:34Z'
  planted: an association by the description called not one: refused by recount: UNIFORM LAW COMMISSION (NAT'L CONFERENCE OF COMMISSIONERS ON UNIFORM STATE LAWS): the association ru
  planted: a kind changed in the descriptions: refused by recount: FEDEX CORPORATION: the kind rule gives 'other', the table 'cloud or chips'
  planted: the kind rule reordered (association before nonprofit): refused by recount: INCLUSIVE ABUNDANCE ACTION: the kind rule gives 'trade or professional association', the table 'advo
  planted: an affiliated organization of the six planted: refused by recount: SOFTWARE & INFORMATION INDUSTRY ASSOCIATION: an affiliated organization is one of the six, or the ta
  planted: a count of associations by name changed: refused by recount: N.assoc_name: record '5', recount 6
planted faults: 47 of 47 refused, each by its own test
control: a column taken out of record/descriptions.tsv: an exception, not a refusal: KeyError: 'kind_by_the_kind_rule'
check: PASS
```

## build/check_claims.py

```
picture: 0 faults (every quotation and number of the short text is drawn)
texts: 0 refused forms; the long text's order and fixed sentences: 0 faults
  quotation, short text (claim 23): "Advocate for Artificial Intelligence preemption": drawn string: goo.ai2
  quotation, long text (claim 32): "H.R.9925 - FRONTIER Act": drawn string: ant.bill
  quotation, long text (claim 34): "Secure Frontier AI Act": drawn string: oai.bill
  quotation, long text (claim 39): "H.R. XX - Great American AI Act": drawn string: goo.ai
  quotation, long text (claim 41): "Advocate for Artificial Intelligence preemption": drawn string: goo.ai2
  quotation, long text (claim 42): "No specific legislation; discussions related to Artificial Intelligence (AI) and uniform AI federal policy and state AI law preemption issues": drawn string: met.ai
  quotation, long text (claim 48): "to the maximum extent practicable": record only: LAW.clause, LAW.words
quotations of the two texts: 7; drawn strings 6; record only 1; nowhere 0
claims: 48 sentences (21 of the card, 27 of the two texts), 0 faults
  planted: a count in a sentence changed: refused: claim 6: not the text the card draws
  planted: a record row a sentence rests on dropped: refused: claim 6: rests on N.assoc, not in the record
  planted: a quotation changed by one letter: refused: claim 9: not the text the card draws
  planted: a company row says yes: refused: claim 18: not the text the card draws
  planted: a nearest-words cell changed: refused: claim 21: not the text the card draws
  planted: Microsoft's firms changed: refused: claim 16: not the text the card draws
  planted: a record count changed under a sentence: refused: claim 1: the number 6 is not printed by a row it rests on
  planted: a number of the long text moved (18 bills to 19): refused: claim 32: the number 19 is not printed by a row it rests on
  planted: a quotation of the short text changed by one letter: refused: claim 23: the quotation is in no record value it rests on
  planted: the refused sentence planted: "The others did not lobby on it.": refused: claim 49: says or implies that a company did not lobby on the bill or its subject, or that one alone
  planted: the refused form planted: "Anthropic alone lobbied on the bill.": refused: claim 49: says or implies that a company did not lobby on the bill or its subject, or that one alone
  planted: a number word of the long text moved (six to seven): refused: claim 30: the number word 'seven' is not printed by a row it rests on
  planted: a quotation of a text resting on no quotation row: refused: claim 34: the quotation is in no record value it rests on
  planted: the picture without the short text's Google words (its outside firm's passage not drawn): refused: claim 23: the short text quotes words the picture does not draw
  planted: an earlier closing question planted: it presupposes no rule asks for the number: refused: claim 49: says or presupposes that no rule asks a report for bill numbers
  planted: planted: "No rule asks a lobbying report to print a bill's number.": refused: claim 49: says or presupposes that no rule asks a report for bill numbers
  planted: planted: "The others lobbied on this bill and left the number off.": refused: claim 49: says that a company lobbied on this bill and left its number off
  planted: planted: "Five of them lobbied on the FRONTIER Act without printing its number.": refused: claim 49: the number word 'Five' is not printed by a row it rests on
  planted: planted: Meta's clause cut, "No specific legislation" dropped: refused: claim 42: quotes met.ai_passage without "No specific legislation", words its meaning rests on
  planted: planted: an earlier short sentence on Meta, "state AI law preemption issues": refused: claim 0: "Meta's prints" reads as the one outside firm of a company with 22
  planted: planted: an earlier "Google's outside firm prints ...": refused: claim 23: "Google's outside firm" reads as the one outside firm of a company with 19
  planted: planted: "Meta's outside firm, McGinley LLC, wrote: ...": refused: claim 42: "Meta's outside firm" reads as the one outside firm of a company with 22
  planted: planted: the 26 a second time: refused: the 26: it stands 2 times in the long text, not once
  planted: planted: the 26 taken out: refused: the 26: it stands 0 times in the long text, not once
  planted: planted: the 26 not in the card's words: refused: the 26: it is not in the card's words
  planted: planted: an earlier summing line "One company prints this bill's number.": refused: the summing line: it does not say "Of the six"
  planted: planted: "Which bill it means, the report does not say." taken out: refused: the like name: it is not followed by "Which bill it means, the report does not say."
  planted: planted: "Whether any of those words means this bill, ..." taken out: refused: whether the words mean this bill: "Whether any of those words means this bill, the filings do not sa
  planted: planted: that sentence moved after the closing paragraph: refused: whether the words mean this bill: "Whether any of those words means this bill, the filings do not sa
  planted: planted: the statute's words changed by a letter: refused: claim 48: the quotation is in no record value it rests on
  planted: the others' words, planted: the earlier "The others print words ...": refused: the others' words: "The others print words" gives the outside firms' words to the companies; the sen
  planted: planted: the statute's row dropped from the record: refused: claim 48: rests on LAW.words, not in the record
  planted: "Every one of those words is on the card", planted: a quotation before it that the card does not draw: refused: "Every one of those words is on the card": "Secure A.I. Development Act of 2026" is not a drawn stri
  planted: a sentence resting on an unknown row: refused: claim 1: rests on X.none, not in the record
planted faults: 34 of 34 refused
check_claims: PASS
```

## build/reproduce.py

```
make_record: record.tsv 209 rows; elements.tsv 48 texts
build: wrote figure.html (48 texts)
reproduce: 3 of 3 files made again byte for byte
reproduce: PASS
```

## The picture

`figure.png` (SHA-256 `8a2b95950d57d36ee866c643407673c51fb5071bfd05db0153da1cf812cc39e1`) was rendered by `build/build.py --render`, which first tested the layout in the browser. `build/reproduce.py` makes `figure.html` again without a browser and compares it with this folder's, byte for byte (its line above).

## Made before this folder was written, by a script that is not in it

- No script of this folder opens a saved page or reads `quotes.tsv` or `sources.tsv`. A script that is not in this folder found every quotation of three words or more of `LIMITS.md`, `CHECKS.md`, `REPRODUCE.md`, `claims.tsv`, `elements.tsv`, `record.tsv`, `record/` and `sources.tsv` among the rows of `quotes.tsv`, and every source of `sources.tsv` cited by another file; run again once `CHECKS.md` and `REPRODUCE.md` were written, it printed the same. It printed: `quotations of three words or more printed in the folder: 102; held in quotes.tsv: 102; not held: 0 / sources: 139; cited by another file of the folder: 139; cited by none: 0`
- The recounts of the counted rows from the saved pages themselves, the drawn passages in their filings' saved records and print pages, and the quotations of `quotes.tsv` in the saved page of their source were made before this folder was written, by a script that is not in it. It printed: `recounts: 88 of 88 equal to the record`
- The ink of `figure.png` was measured by a script that is not in this folder: for every pair of text lines that stand one above the other in a column, the clear pixel rows between the lowest ink of the upper line and the highest ink of the lower one; and for every line that stands within half its height of a drawn rule, the clear pixel rows between its ink and the rule (at least 6 of the 3000-pixel picture in each place). It printed: `ink: 83 text lines, 74 pairs judged, 8 across a drawn rule; fewest clear rows 6; 9 places where a line stands within half its height of a drawn rule, fewest clear rows there 10; threshold 60, minimum 6; 0 refused`
- The scripts and files of this folder were scanned by a script that is not in it for local paths, folder names, process words and model names, as pattern or as planted fault. It printed: `scripts scanned: 5; places where a local path, a folder name, a process word or a model name stands: 0`

## Not checked by a script

- Where the eye lands on the picture: that was looked at, not tested.
- The sentence of `LIMITS.md` `The rule was written after the filings had been read; its last line was added after the first passages were seen.` is not tested by any script: no table of this folder records when the rule was written.
