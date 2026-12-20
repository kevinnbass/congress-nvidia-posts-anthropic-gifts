# Comparisons

No person checked this entry. Scripts outside this folder made the following comparisons. The rebuild steps are in [REPRODUCE.md](REPRODUCE.md).

The source comparison used the three pages of the notice, the committee procedure in supplement 5 and the two regulatory sections. It distinguished publication from effect, principal names from aliases and general voting thresholds from a particular tally. It covered the chair, participants, first circulation, postponement and escalation.

The hearing comparison matched the Senate index, the speaker labels, the raw captions and excerpts from two overlapping windows. It separated the shared words from the variations, and left the surrounding turns with the captions. The picture comparison covered the marked PDF paragraph, the two vote thresholds, the list of entries, the labels and the mobile views.

The text comparison covered each paragraph, all quoted passages, the party labels for the senators cited as examples, the question about the voting rule and the rest of the answer. The comparison of the stated risk with page 2 of the notice included both unauthorized end uses and end users. It checked the effective date against the date of the hearing. The comparison kept the recommendation described in testimony separate from circulation by the chair.

The following output comes from the combined comparison. Each changed value had to fail the corresponding comparison. The two incomplete builds used a missing caption file and a different answer in the excerpt table. Neither produced a figure or manifests. Restoring the saved files and rebuilding reproduced the figure, tables and manifests.

```
Source rows 40 federal, 11 hearing, 43 passages
Hearing 6445 lines, 696 turns and 12 saved excerpts
CARD 8 statements, 35 elements and 12 crop lines
T26 24 quoted words on page 2, unchanged figure, prior line and narrower alternatives rejected
TEXT 32 paragraphs, 43 pieces, 6 quoted passages, 24 days from effect to hearing
CAPTIONS 64 speaker turns containing Megaspeed from senators, roster and speaker roles matched
Negative controls 293 changed values and two interrupted builds
```

The source excerpts in the hearing file can be compared to one another and to the captions. The full machine responses and recording are outside this folder. The rebuild does not transcribe the hearing.
