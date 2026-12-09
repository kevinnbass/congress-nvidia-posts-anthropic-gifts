# Checks: the four Energy and Commerce bills, each on its track

No person has checked any of this. Each block below is the lines printed by the script of this folder named over it, run in this folder. Nothing else is claimed here.

## build/check.py

What it does: recomputes from this folder's tables the measure (the multiple, the multiple without the three largest and their share, the members with any gift, the two shares), every sponsor's figure and whole dollars, each sponsor's place in the House against record/sponsors.tsv and against the place rows of record.tsv (the number and the word the tiles print), how many of the ten largest House figures sponsor one of the four, that each sponsor's gifts by kind of committee (record/sponsor_gifts_by_kind.tsv) add up to the sponsor's figure, the list of 34 (its rows, its House and Senate bills, and that its House bills are those of record/named_house_bills.tsv), the base rates (the title rule applied to every row of record/ai_titled_house_bills.tsv, its title or its official title; bills and resolutions counted apart), each bill's stations and furthest station from its actions, that no action of the four is a law action, build/build.py's list of which quarter's own report names which bill against record/namings.tsv, the clients' counts against record/clients_counts.tsv, that every string of elements.tsv carries the record cells it names as record.tsv prints them, and that no string prints the sum of the sponsors' figures. With --plant it runs again ten times, each time with one fault planted in memory, and each must give a fault. With --study <root of the gifts study's repository> it also tests every House member's figure and the sponsors' gifts by kind against the study's own tables; that needs a copy of the study at commit 716a06a and is not run here.

```
tests: 422; faults: 0
PASS
```

## build/check.py --plant

```
tests: 422; faults: 0
planted M.mult value = 2.42: refused (the multiple: recomputed 2.24, the entry gives 2.42)
planted S9925.usd printed = $102,258: refused (H.R. 9925 sponsor whole dollars: recomputed $102,257, the entry gives $102,258)
planted BR.aiec value = 57: refused (of them referred to the committee: recomputed 56, the entry gives 57)
planted H.top10 value = 3: refused (sponsors among the ten largest: recomputed 2, the entry gives 3)
planted C5360.n value = 13: refused (H.R. 5360 clients counted: recomputed 12, the entry gives 13)
planted BR.ai.res value = 8: refused (of them resolutions (H.Res.): recomputed 7, the entry gives 8)
planted in record/ai_titled_house_bills.tsv (a row whose two titles lack the words): refused (title rule: H.R. 10042 holds none of the words in its title or its official title)
planted in record/ai_titled_house_bills.tsv (a row whose only AI is the token AI/AN): refused (title rule: H.R. 10042 holds none of the words in its title or its official title)
planted in record/list_of_34.tsv (a row taken out of the list of 34): refused (the list of 34: rows: recomputed 33, the entry gives 34)
planted in record/sponsor_gifts_by_kind.tsv (a sponsor's gifts of one kind changed): refused (H.R. 5360 sponsor's gifts by kind of committee, summed: recomputed 18401.00, the entry giv)
planted in record/namings.tsv (a naming of the third quarter's own report taken out): refused (build.py's quarter cells against record/namings.tsv: recomputed {'1': ['7757'], '2': ['775)
planted faults refused: 11 of 11
PASS
```

## build/check_claims.py

What it does: tests every sentence of claims.tsv against the record rows it names: ids, amounts, counts, shares, dates, number words from none to ten, quotations, and the sponsors' surnames; the picture's sentences against elements.tsv word for word; the texts' sentences for the refused words, "from Anthropic", the words of order its code lists, and the sentence on the ten largest House figures beside first and second. It reads claims.tsv only. claims.tsv holds the sentences of the texts that print a number, a name, a title or a quotation: of the short text, 4 of its 4 sentences; of the long text, 36 of its 52 sentences; of the long text, cut, 34 of its 50 sentences. The other sentences of the texts (0 of the short text, 15 of the long text, 15 of the long text, cut, the repository line aside), among them the caution sentence, the closing question and "referred to a Senate committee, nothing since", are read by no script; the texts are not in this folder, and these counts were made by a script that is not in it. A date printed without its year ("June 29") is tested by its day number only. Then eighteen planted faults, each of which must be rejected.

```
claims tested: 90; faults: 0
planted fault an amount: rejected
planted fault a count: rejected
planted fault a multiple: rejected
planted fault a multiple without the three largest: rejected
planted fault a number word: rejected
planted fault a vote: rejected
planted fault a date: rejected
planted fault an id: rejected
planted fault a floor: rejected
planted fault a number moved in the long text: rejected
planted fault a refused word in the long text: rejected
planted fault "received nothing" in the long text: rejected
planted fault "$0" alone in the short text: rejected
planted fault "from Anthropic" in the long text: rejected
planted fault a word of order in the long text: rejected
planted fault a surname without its sponsor row: rejected
planted fault the sentence of the ten largest taken out: rejected
planted fault a count moved in the long text: rejected
planted fault a number word moved in the long text: rejected
planted fault a word of order in the cut text: rejected
planted faults rejected: 20 of 20
PASS
```

## build/reproduce.py --outdir <a new folder> --chrome <path to Chrome>

What it does: renders the picture again in a new folder with Chrome and compares figure.html and figure.png byte for byte with this folder's. With --plant one byte of the new picture is changed in memory, and the comparison must fail (its last line FAIL is the control passing).

```
reproduce: figure.html the same: True; figure.png the same: True
reproduce: PASS
```

## build/reproduce.py --outdir <a new folder> --chrome <path to Chrome> --plant

```
reproduce: figure.html the same: True; figure.png the same: False
reproduce: FAIL
```
