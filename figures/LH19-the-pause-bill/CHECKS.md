# Checks

No person checked this entry. The results below are script output. Each untouched control must pass, and each changed copy must fail for the expected reason. The checks test source correspondence and reproducibility. They cannot settle the merits of the proposal or determine legislative support on a later date.

The build re-reads both posts, the two status XML files, the bill passages, marked PDF crops, date controls and source fingerprints. It compares the card with the populated specification and the text claims with the wording table. The public check requires every record row to carry a source hash. For `N.friday` it compares the hash with `quotes.tsv` and checks both posting times against the saved posts. See [REPRODUCE.md](REPRODUCE.md) for versions and inputs.

## Public entry

### check.py

```
inputs    ok
posts     ok
bill      ok
status    ok
crop      ok
marks     ok
figure    ok
words     ok
limits    ok
shape     ok
layout    ok
claims    ok
text      ok
cover     skipped (public run; --texts FOLDER compares the private files)
pronoun   ok
nobreak   ok
manifest  ok
public tables; TEXT rows: 33; rows W.*: 34
check: PASS (16 tests, 0 faults)
```

### planted_faults.py

```
public run, private file controls omitted
ok     untouched copy [check: PASS (16 tests, 0 faults)]
ok     a Senate field asserted where the XML omits it [check: FAIL (16 tests, 3 faults)] expected words, caught words, text, manifest
ok     the scope of the calls broadened to all AI [check: FAIL (16 tests, 3 faults)] expected words, caught words, text, manifest
ok     ambiguous cosponsorship question [check: FAIL (16 tests, 3 faults)] expected words, caught words, text, manifest
ok     a source digest changed [check: FAIL (16 tests, 2 faults)] expected inputs, caught inputs, manifest
ok     a visible string missing [check: FAIL (16 tests, 2 faults)] expected figure, caught figure, manifest
ok     one post styled differently [check: FAIL (16 tests, 3 faults)] expected layout, caught marks, layout, manifest
ok     a CARD claim refers to a missing row [check: FAIL (16 tests, 2 faults)] expected claims, caught claims, manifest
ok     a Senate cosponsor added [check: FAIL (16 tests, 4 faults)] expected status, caught inputs, status, marks, manifest
ok     a word changed in a written post [check: FAIL (16 tests, 4 faults)] expected posts, caught inputs, posts, marks, manifest
ok     a crop's sentence changed [check: FAIL (16 tests, 2 faults)] expected crop, caught crop, manifest
ok     may changed to shall [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     the House line in grey [check: FAIL (16 tests, 2 faults)] expected marks, caught marks, manifest
ok     a name replaced by a pronoun in a W row [check: FAIL (16 tests, 4 faults)] expected pronoun, caught words, text, pronoun, manifest
ok     a pronoun in the limits [check: FAIL (16 tests, 2 faults)] expected pronoun, caught pronoun, manifest
ok     only added to the title [check: FAIL (16 tests, 3 faults)] expected words, caught marks, words, manifest
ok     the picture too tall [check: FAIL (16 tests, 2 faults)] expected shape, caught shape, manifest
ok     a wrong picture size in README [check: FAIL (16 tests, 2 faults)] expected shape, caught shape, manifest
ok     item four omitted from the limits [check: FAIL (16 tests, 2 faults)] expected limits, caught limits, manifest
ok     another country introduced in the bill [check: FAIL (16 tests, 3 faults)] expected bill, caught inputs, bill, manifest
ok     a stale W row [check: FAIL (16 tests, 2 faults)] expected text, caught text, manifest
ok     wrong Senate update timestamp [check: FAIL (16 tests, 3 faults)] expected status, caught status, limits, manifest
ok     unsupported quotation in a TEXT row [check: FAIL (16 tests, 2 faults)] expected text, caught text, manifest
ok     the House count changed [check: FAIL (16 tests, 3 faults)] expected status, caught status, marks, manifest
ok     the House comparison omitted [check: FAIL (16 tests, 3 faults)] expected status, caught status, marks, manifest
ok     a breakable date [check: FAIL (16 tests, 3 faults)] expected nobreak, caught marks, nobreak, manifest
ok     no determination by the Secretary in section 8(b) [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     staffing condition weakened [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     rules merely proposed [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     unreleased deployment limit lost [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     exception removed [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     the second exception lost [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     wrong actor for section 15 [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     State omitted [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     wrong section 15 goal [check: FAIL (16 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     foreign stop asserted [check: FAIL (16 tests, 4 faults)] expected words, caught words, text, pronoun, manifest
ok     blanket laboratory stop asserted [check: FAIL (16 tests, 3 faults)] expected words, caught words, text, manifest
ok     Commerce assigned the controls [check: FAIL (16 tests, 3 faults)] expected words, caught words, text, manifest
ok     negligence applied to chip delivery [check: FAIL (16 tests, 3 faults)] expected words, caught words, text, manifest
ok     signing confused with cosponsorship [check: FAIL (16 tests, 3 faults)] expected words, caught words, text, manifest
ok     House update date lost from the card [check: FAIL (16 tests, 3 faults)] expected status, caught status, marks, manifest
ok     Senate update date lost from the card [check: FAIL (16 tests, 3 faults)] expected status, caught status, marks, manifest
ok     House source missing in the foot [check: FAIL (16 tests, 3 faults)] expected status, caught status, marks, manifest
ok     status file fetch day changed [check: FAIL (16 tests, 3 faults)] expected status, caught status, marks, manifest
ok     written scope missing from the title [check: FAIL (16 tests, 3 faults)] expected posts, caught posts, marks, manifest
ok     checklist joined to the first sentence [check: FAIL (16 tests, 2 faults)] expected posts, caught posts, manifest
ok     obsolete sentence count [check: FAIL (16 tests, 3 faults)] expected posts, caught posts, limits, manifest
ok     second posting time repeated [check: FAIL (16 tests, 2 faults)] expected limits, caught limits, manifest
ok     post retrieval time absent [check: FAIL (16 tests, 2 faults)] expected posts, caught posts, manifest
ok     false denial of the repository address [check: FAIL (16 tests, 2 faults)] expected limits, caught limits, manifest
ok     sponsorship treated as authorship [check: FAIL (16 tests, 3 faults)] expected words, caught words, text, manifest
ok     full text claimed for a statutory excerpt [check: FAIL (16 tests, 2 faults)] expected bill, caught bill, manifest
ok     wrong date for the House companion in the text [check: FAIL (16 tests, 2 faults)] expected text, caught text, manifest
ok     the underlying search control misstated [check: FAIL (16 tests, 2 faults)] expected posts, caught posts, manifest
ok     search terms counted as countries [check: FAIL (16 tests, 2 faults)] expected bill, caught bill, manifest
ok     claim omitted from the T row covering its first paragraph [check: FAIL (16 tests, 2 faults)] expected text, caught text, manifest
ok     no source recorded for the hearing weekday [check: FAIL (16 tests, 2 faults)] expected limits, caught limits, manifest
ok     weekday source hash omitted [check: FAIL (16 tests, 2 faults)] expected limits, caught limits, manifest
ok     weekday source hash changed [check: FAIL (16 tests, 2 faults)] expected limits, caught limits, manifest
ok     weekday calculation missing the second post [check: FAIL (16 tests, 2 faults)] expected limits, caught limits, manifest
ok     posting time changed in the quoted rows [check: FAIL (16 tests, 3 faults)] expected posts, caught posts, limits, manifest
ok     wrong number of bytes in the tabular manifest [check: FAIL (16 tests, 1 faults)] expected manifest, caught manifest
planted faults: ALL CAUGHT (61 faults and a control)
```


## Additional checks with the separate texts

These runs supplied the four separate files using `--texts FOLDER`. They checked each text and required the candidate file to contain one opening line, a blank line and an exact copy of the entire long post. A reader with the public folder alone cannot repeat that comparison.

### check.py

```
inputs    ok
posts     ok
bill      ok
status    ok
crop      ok
marks     ok
figure    ok
words     ok
limits    ok
shape     ok
layout    ok
claims    ok
text      ok
cover     ok
pronoun   ok
nobreak   ok
manifest  ok
34 paragraphs including the opening candidate; TEXT rows: 33; rows W.*: 34
check: PASS (17 tests, 0 faults)
```

### planted_faults.py

```
ok     untouched copy [check: PASS (17 tests, 0 faults)]
ok     a Senate field asserted where the XML omits it [check: FAIL (17 tests, 3 faults)] expected words, caught words, text, manifest
ok     the scope of the calls broadened to all AI [check: FAIL (17 tests, 4 faults)] expected words, caught words, text, cover, manifest
ok     ambiguous cosponsorship question [check: FAIL (17 tests, 4 faults)] expected words, caught words, text, cover, manifest
ok     a source digest changed [check: FAIL (17 tests, 2 faults)] expected inputs, caught inputs, manifest
ok     a visible string missing [check: FAIL (17 tests, 2 faults)] expected figure, caught figure, manifest
ok     one post styled differently [check: FAIL (17 tests, 3 faults)] expected layout, caught marks, layout, manifest
ok     a CARD claim refers to a missing row [check: FAIL (17 tests, 2 faults)] expected claims, caught claims, manifest
ok     a Senate cosponsor added [check: FAIL (17 tests, 4 faults)] expected status, caught inputs, status, marks, manifest
ok     a word changed in a written post [check: FAIL (17 tests, 4 faults)] expected posts, caught inputs, posts, marks, manifest
ok     a crop's sentence changed [check: FAIL (17 tests, 2 faults)] expected crop, caught crop, manifest
ok     may changed to shall [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     the House line in grey [check: FAIL (17 tests, 2 faults)] expected marks, caught marks, manifest
ok     a name replaced by a pronoun in a W row [check: FAIL (17 tests, 5 faults)] expected pronoun, caught words, text, cover, pronoun, manifest
ok     a pronoun in the limits [check: FAIL (17 tests, 2 faults)] expected pronoun, caught pronoun, manifest
ok     only added to the title [check: FAIL (17 tests, 3 faults)] expected words, caught marks, words, manifest
ok     the picture too tall [check: FAIL (17 tests, 2 faults)] expected shape, caught shape, manifest
ok     a wrong picture size in README [check: FAIL (17 tests, 2 faults)] expected shape, caught shape, manifest
ok     item four omitted from the limits [check: FAIL (17 tests, 2 faults)] expected limits, caught limits, manifest
ok     another country introduced in the bill [check: FAIL (17 tests, 3 faults)] expected bill, caught inputs, bill, manifest
ok     a stale W row [check: FAIL (17 tests, 3 faults)] expected text, caught text, cover, manifest
ok     wrong Senate update timestamp [check: FAIL (17 tests, 3 faults)] expected status, caught status, limits, manifest
ok     unsupported quotation in a TEXT row [check: FAIL (17 tests, 2 faults)] expected text, caught text, manifest
ok     the House count changed [check: FAIL (17 tests, 3 faults)] expected status, caught status, marks, manifest
ok     the House comparison omitted [check: FAIL (17 tests, 3 faults)] expected status, caught status, marks, manifest
ok     a breakable date [check: FAIL (17 tests, 3 faults)] expected nobreak, caught marks, nobreak, manifest
ok     no determination by the Secretary in section 8(b) [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     staffing condition weakened [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     rules merely proposed [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     unreleased deployment limit lost [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     exception removed [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     the second exception lost [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     wrong actor for section 15 [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     State omitted [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     wrong section 15 goal [check: FAIL (17 tests, 3 faults)] expected bill, caught bill, marks, manifest
ok     foreign stop asserted [check: FAIL (17 tests, 5 faults)] expected words, caught words, text, cover, pronoun, manifest
ok     blanket laboratory stop asserted [check: FAIL (17 tests, 4 faults)] expected words, caught words, text, cover, manifest
ok     Commerce assigned the controls [check: FAIL (17 tests, 4 faults)] expected words, caught words, text, cover, manifest
ok     negligence applied to chip delivery [check: FAIL (17 tests, 4 faults)] expected words, caught words, text, cover, manifest
ok     signing confused with cosponsorship [check: FAIL (17 tests, 4 faults)] expected words, caught words, text, cover, manifest
ok     House update date lost from the card [check: FAIL (17 tests, 3 faults)] expected status, caught status, marks, manifest
ok     Senate update date lost from the card [check: FAIL (17 tests, 3 faults)] expected status, caught status, marks, manifest
ok     House source missing in the foot [check: FAIL (17 tests, 3 faults)] expected status, caught status, marks, manifest
ok     status file fetch day changed [check: FAIL (17 tests, 3 faults)] expected status, caught status, marks, manifest
ok     written scope missing from the title [check: FAIL (17 tests, 3 faults)] expected posts, caught posts, marks, manifest
ok     checklist joined to the first sentence [check: FAIL (17 tests, 2 faults)] expected posts, caught posts, manifest
ok     obsolete sentence count [check: FAIL (17 tests, 3 faults)] expected posts, caught posts, limits, manifest
ok     second posting time repeated [check: FAIL (17 tests, 2 faults)] expected limits, caught limits, manifest
ok     post retrieval time absent [check: FAIL (17 tests, 2 faults)] expected posts, caught posts, manifest
ok     false denial of the repository address [check: FAIL (17 tests, 2 faults)] expected limits, caught limits, manifest
ok     sponsorship treated as authorship [check: FAIL (17 tests, 4 faults)] expected words, caught words, text, cover, manifest
ok     full text claimed for a statutory excerpt [check: FAIL (17 tests, 2 faults)] expected bill, caught bill, manifest
ok     wrong date for the House companion in the text [check: FAIL (17 tests, 3 faults)] expected text, caught text, cover, manifest
ok     the underlying search control misstated [check: FAIL (17 tests, 2 faults)] expected posts, caught posts, manifest
ok     search terms counted as countries [check: FAIL (17 tests, 2 faults)] expected bill, caught bill, manifest
ok     claim omitted from the T row covering its first paragraph [check: FAIL (17 tests, 2 faults)] expected text, caught text, manifest
ok     no source recorded for the hearing weekday [check: FAIL (17 tests, 2 faults)] expected limits, caught limits, manifest
ok     weekday source hash omitted [check: FAIL (17 tests, 2 faults)] expected limits, caught limits, manifest
ok     weekday source hash changed [check: FAIL (17 tests, 2 faults)] expected limits, caught limits, manifest
ok     weekday calculation missing the second post [check: FAIL (17 tests, 2 faults)] expected limits, caught limits, manifest
ok     posting time changed in the quoted rows [check: FAIL (17 tests, 3 faults)] expected posts, caught posts, limits, manifest
ok     wrong number of bytes in the tabular manifest [check: FAIL (17 tests, 1 faults)] expected manifest, caught manifest
ok     an uncovered long paragraph [check: FAIL (17 tests, 1 faults)] expected cover, caught cover
ok     long paragraphs out of order [check: FAIL (17 tests, 1 faults)] expected cover, caught cover
ok     a stale W value in both tables [check: FAIL (17 tests, 3 faults)] expected cover, caught text, cover, manifest
ok     a different opening candidate [check: FAIL (17 tests, 1 faults)] expected cover, caught cover
ok     candidate body differs from the long post [check: FAIL (private text inputs)] expected cover, caught cover
ok     missing blank line after the candidate opening [check: FAIL (private text inputs)] expected cover, caught cover
ok     bracketed heading added before both long bodies [check: FAIL (private text inputs)] expected cover, caught cover
ok     first sentence of the candidate body changed [check: FAIL (private text inputs)] expected cover, caught cover
ok     a required private file missing [check: FAIL (private text inputs)] expected cover, caught cover
planted faults: ALL CAUGHT (70 faults and a control)
```

## Separate checks

These checks were made before this folder was written, by a script that is not in it. The script found no restricted wording or computer-specific paths in the authored files. A word in section 8(c)(3) was kept as printed in the original bill. The script caught every planted example in altered copies.
