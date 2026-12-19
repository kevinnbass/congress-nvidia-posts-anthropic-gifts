# Limits

This card sets two lines Senator Chris Van Hollen ({PARTY}) said to the Secretary of Commerce, Howard Lutnick, at the Senate Banking Committee's hearing of {HEARING} beside two sentences of the senator's post on X of {POSTED}. Every quotation below from the hearing stands word for word in column as_heard of `record/sound_reading_of_record_6_lh12.tsv` (rows S.* of `record.tsv`); every quotation of the post stands letter for letter in `record/x_post_2134065757109563484.tsv` (rows X.s1 to X.s3).

## What cuts against the card

1. The two statements do not contradict each other in logic. A senator can hold that American chips should not reach China and that another danger is larger. The post says "{TITLE_2}" (row X.s1): that China is not the biggest AI threat, not that it is none. The card sets the two side by side and says no more (rows S.V6, S.V7, X.s1).
2. The post's second sentence is not on the card. It reads, whole: "{S2}" (row X.s2). The card's second row marks its place with three dots.
3. What the first line was said of. Before it, as heard, the senator says "{Q_V5B}" (row S.V5b). In the committee's captions (turn 195, uncorrected, not read against the sound, given here without quotation marks of speech) the senator is showing a chart of the number of companies added to the Entity List by year: I WANT TO SHOW YOU A CHART ... THE NUMBER OF COMPANIES ADDED TO THE ENTITIES LIST (row T.chart). The sentence "{Q_V6}" (row S.V6) is about the Department's listing of companies.
4. After the second line the reading's note to row LH12-V7 has a second voice say: {V7_REPLY} (the note's words, a note of the reading, not its column as_heard; row R.v7_reply). The committee's captions give that turn, 198, to the Secretary (row T.reply). The card does not print the reply.
5. The senator went on, by the reading's note to LH12-V7: {V7_ON} (the note's words; row R.v7_on). And at the same hearing, as heard: "{Q_V9}" (row S.V9). The senator's round is turns {ROUND_A} to {ROUND_B} of the committee's captions, {ROUND_S} seconds by their clock (rows T.round, N.round_seconds).
6. "{DAYS} {UNIT}" is counted by the two dates alone: the hearing's date, {HEARING_DAY} (row H.date), and the date in the post's own created_at ({CREATED_DAY}, {CREATED_TIME} UTC; row X.created). No clock time of the hearing is used (row N.days).
7. The card prints no money. A TEXT row of `claims.tsv` (T17) gives the sum on file for the senator's committees from people who name Anthropic as their employer, {MONEY} (row M.money; reports received through Dec. 9, 2026); no line here ties a gift to anything a senator said or did, and no line says why the senator wrote the post or that the post answers the hearing.
8. A model read the sound: the words of the hearing were read against clips of the committee's webcast by a model, several readings a line (gemini-3.8-flash for every call, as the reading's keeper states; `sources.tsv` rows S2 and S3). No person has listened.
9. Nothing here says why a senator said something.

## The texts posted with the card

`claims.tsv` rows marked TEXT list what the texts posted with the card state, each with the rows of `record.tsv` it rests on and, in column texts, which of the three texts (the short claim, the medium text, the long text) carries it. Row T17 is read from the one row held as `record/member_money_van_hollen.tsv`, from the members' totals of the entry PN3-note-on-the-members-table-corrected-on-dec-18 of this repository (column corrected_usd for member key vanhollen; reports received through Dec. 9, 2026).
