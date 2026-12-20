# The comparison

No person checked this entry. Scripts outside this folder made the following comparisons. The rebuild in [REPRODUCE.md](REPRODUCE.md) uses the included files.

The raw captions are read as text separated by tabs. Each physical line contributes to the speaker table. The comparison covers the four turns used for the excerpts and the complete file, including the four turns that would otherwise contain segment names and times. The ordinary tab-delimited CSV reader is used on the generated speaker table.

The membership comparison starts with the committee list and the separate Senate list. It checks both directions of the cosponsor comparison and distinguishes the sponsor. The bill actions, votes, qualifications, hearing passages, marks, source crop and accompanying text are checked separately.

The figure measures 3000 by 3720 pixels. The layout comparison included the rendered text, timeline, marks, crop and pictures at widths of 390 and 430 pixels. Deliberate changes included joined lines in the raw captions, different answers, an incorrect roll call, mistaken affiliations, a changed crop and a missing source.

The results including the browser were

```
check: PASS (27 tests, 0 faults, including browser)
planted: PASS (188 caught, 0 missed)
```

Additional comparisons covered the date the cosponsor count reached 22, the separation of the two replies, the lengths of the quotations, the intended audience, source references and the file inventories. The rebuild stopped when the source files were missing. With the source files restored the picture and tables matched.
