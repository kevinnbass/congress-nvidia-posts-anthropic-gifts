# LH19 · The pause bill and two senators’ posts

Sanders and Van Hollen called for a pause on advanced AI. Neither written post names S. 5493.

[The card](figure.png) (3000 by 3695 pixels) presents the final sentence of each written post from Dec. 18, 2026, with the relevant passages from the bill Senator Bernie Sanders introduced on Sept. 23. Open [the rendered page](figure.html) with both crop files beside it. [Limits](LIMITS.md) describes the attached video exclusion, the exception to the pause, the separate deployment restriction and the difference between a duty to pursue agreements and an agreement in force.

## What the counts mean

The Senate file for S. 5493, updated Oct. 14, 2026, lists Senator Sanders as sponsor and 0 cosponsors. The House file for the companion bill, H.R. 10538, updated Dec. 1, 2026, lists 13 cosponsors. Both files were fetched Dec. 19, 2026. Each update predates both written posts. These two snapshots cannot tell a reader the current count or the views of other senators.

## Reading the card

- The two rows use the same type and scale. Ink marks the quoted words and explanatory text. Grey marks names, dates and sources. The accent picks out the second headline, the count and the rule beside it. The number is a count of listed Senate cosponsors, with sponsorship shown separately.
- The arrow joins two sections of the same bill. It conveys no sequence of events. Section 8 would pause covered systems on enactment. Section 15 addresses a distinct goal, preventing development of artificial superintelligence globally.
- The tint marks “shall” on page 9, line 6 and “may include” on page 18, line 22. The insets enlarge the marked lines of [crop 1](crop1.png) and [crop 2](crop2.png). The surrounding text remains in the complete crops and [the original PDF](record/BILLS-119s5493is.pdf). The adjacent passages distinguish the US Secretary’s duty under section 15(a) from the policy option in section 15(b).
- The automatic comparison covers section 8(a)(1) and the two operative section 15 sentences in the [HTML](record/BILLS-119s5493is.htm) and the PDF text on pages 9 and 18. The HTML and PDF present the exponent in the training threshold differently. The card omits the numerical threshold. The advanced-system definition and section 9(a) in record.tsv are excerpts.

## Files and row keys

| File | Contents |
| --- | --- |
| [sources.tsv](sources.tsv) | Source, address, dates, saved path and fingerprint. S1 and S2 are transcriptions of the written posts in one-row tables. |
| [quotes.tsv](quotes.tsv) | Post times, complete text as a JSON string and the two final sentences. |
| [record.tsv](record.tsv) | Post rows X, bill passages B, search counts N, Senate status ST, House status HR, crops C, earlier extracts LH12 and LH7 and the poster’s words W. |
| [claims.tsv](claims.tsv) | CARD rows for what the image says and TEXT rows linking the accompanying prose to the evidence and exact wording. |
| [elements.tsv](elements.tsv) | Visible words and marks, with the rows supporting each. |
| [record/crops.tsv](record/crops.tsv) | Page numbers, coordinates, lines and tinted words. |
| [record/originals.tsv](record/originals.tsv) | Government files and their source addresses. The status file retrievals are in [fetch_log.tsv](record/fetch_log.tsv). |
| [REPRODUCE.md](REPRODUCE.md) | Inputs, versions, commands and tab-separated file format. |
| [CHECKS.md](CHECKS.md) | The public and private checks and deliberate failures. |

The two post tables preserve the written words returned by the reader. The reader replies and video are outside the entry. The W fingerprints identify the wording table. The weekday calculation cites both timestamp rows. A fingerprint of a held extract identifies the extract where an earlier derived row supplied no file hash.
