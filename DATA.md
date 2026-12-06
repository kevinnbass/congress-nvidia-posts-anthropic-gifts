# Data dictionary

These files freeze the first window, the hearing-week window and the pooled analysis. Read TSV and CSV tables using a delimited-file reader with quoting and embedded line breaks enabled. Blank means absent, unavailable or unestimated as defined for the column. Booleans are generally `yes` and `no`. Dollar fields use US dollars unless the label specifies another quantity. Each entry gives the file's SHA-256 and columns in order. The root manifest covers the entire release. [Methods](METHODS.md) · [Agent instructions](AGENTS.md) · [Next-window plan](PLAN-NEXT-WINDOWS.md)

## Keys, text and filing fields

- **Membership.** `bioguide` identifies the member. `member_key` is the local-to-the-data race and card key used to bind money to members. Party uses D, R or I. `seat` and `district` are from the collection roster. `x_official` and `x_official_id` are public account identifiers. `source` in the committee file records the published roster reference. `in_serving_cohort` is the flag used when making committee indicators.
- **Accounts.** `handle` is as recorded, including a leading at-sign if present. `user_id` is the platform's account ID. `decision` gives the original collected, rejected or unreachable status. `source` and `second_source` identify account discovery or verification methods. `posts_in_window` is the number in the source account register and can differ from the final joined table.
- **Posts.** `date` is a Chicago calendar day, `time_utc` the source timestamp, and `status_id` the numeric part of the public `url`. A pure repost can use the original post's ID and timestamp. When the collected row has a distinct member status URL, `original_url` can preserve the original ID. `is_repost`, `self_repost` and `is_reply` are recorded flags. `repost_time_basis=position` flags a repost with inferred in-window placement and no reliable share day. `topics` is a semicolon-separated screen result. `topic_basis` describes the screen source, such as keywords or context. `parent_*`, `quoted_url` and `link_urls` give available public context. The author fields identify public accounts. The analysis uses the codebook labels as its stance measures.
- **Post text.** `text` is the collector's source text, including appended X Article text where present. `quoted_text` is the quoted content, `parent_text` is saved reply context, `article_text` is the article extract alone and `card_*` are link preview fields. SHA-256 of each of these six original UTF-8 field values is kept for every all-posts row. The first window has 2,109 retained text rows including all topic-file rows and the selector-pattern and blind-file union, and 40,533 rows with these text fields emptied. One contact email and two street addresses outside the blind selection are omitted. Their original field hashes remain. The second window has 954 retained text rows and 7,918 rows with text emptied under the same rule. Access credential query fields in expanded links were omitted. The full-text comparisons in the blind selections are byte-for-byte. Public links and status IDs are retained.
- **Coding.** `pid` is the blinded post identifier. The original sort and ID order is preserved. See the [codebook](data/coding/CODEBOOK.md) for the stance, intensity, judgment, basis and confidence columns. `consensus_*` and `either_*` are joint aggregations of readers A and B. `coder_a_*` and `coder_b_*` mean the individual reads. C has its own code and recode files.
- **Money.** `usd`, `amount`, `amount_usd`, `dollars` and `counted` are the respective signed analytical amounts. Names, employers and occupations are kept in the filed form where the original export carries it. `name_on_cards` records the source card display spelling. `*_since_YYYY` means dated at or after the start of that calendar year. `*_all` means all on file under that basis. `anthropic_any_channel` means at least one Anthropic channel has a positive amount. `gift` in the replay is the project's count contribution for that entry, which can be zero for an adjustment. `recipient`, `payee`, `honoree` and `committee` retain the original roles. `kind` and `basis` describe the receipt, allocation, refund or reversal.
- **FEC references.** `filing_file`, `donor_filing_file`, `file` and FEC values in `filing` are report identifiers. `filing_committee_id`, `donor_filing_committee_id` and `committee_id` identify committees. `tran`, `filing_tran`, `transaction` and similarly named fields identify the transaction within a filer. `line_no` and `filing_line_no` are line references in the held report. The older replay `line` values are FEC sub-IDs on bulk evidence, and `pack_sub_id` is a FEC sub-ID where held. `pack_row_id` and `pack_rows` are project record locators. `pack_public_url` contains a held public reference. `donor_pointer_source` labels which evidence supplied the donor details. The frozen gift extract contains 8 entries without an employer spelling and 23 without an FEC filing number, pack public URL or pack sub-ID. Blanks reflect limited pointers in these source exports.
- **Senate references.** `lobbyist_id` is a Senate disclosure identifier, `registrant` the filing firm, `item` or a corresponding replay `line` the LD-203 item. `url` or the replay `filing` opens the LD-203 report where recorded. `rule` or `basis` is the recorded quarter and allocation or adjustment basis.
- **Outputs.** The [statistical definitions](METHODS.md#statistical-definitions) explain the measures and sample fields. A result row's `definition`, `status`, `method` and `variant` describe the outcome and fit. In card ledgers, the ID matches an HTML fact marker and `source_file` and `selector_or_formula` (with spaces in one ledger) trace the value. `k` and `n` in the engagement table are the numerator and denominator. `value` is the underlying measure and `interval` the interval when drawn.

The code, derived results and cards are distributed under the included license. The source filings and posts retain their respective source rights. [CC BY 4.0 terms](LICENSE)

## Control replay inputs

The per-member control and fundraising totals are the inputs to the offline models. The counted employee line extracts, report-level fundraising inputs, archived filing selections and disposition tables support a source replay or a direct filing audit. The employer table shows the frozen regular expressions and the spellings recorded in the filings. The full daily ZIP archive, committee maps and saved filing metadata are supplied separately for a raw replay. Raw response caches, report-by-report collection logs, intermediate excluded candidate decisions and unmatched donor records are outside the release.

## Inputs

### [data/coding/CODEBOOK.md](data/coding/CODEBOOK.md)

Frozen instructions, field names and permitted labels. Codebook shared by all blind readers before coding.

SHA-256 `4d567c2c6bdb6231c0d159138d16519294aea57e2f6ef509c226f88cd39cdbb4`

Free text.

### [data/coding/a/checks.txt](data/coding/a/checks.txt)

Validation receipt for blind reader A. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `c8304cc0f79b9872ae06bc0d7007a36d901e93e60ed0f51149b82ab85c492cd9`

Free text.

### [data/coding/a/codes.tsv](data/coding/a/codes.tsv)

First-pass codes from blind reader A for every PID. The reader's submitted labels.

SHA-256 `3c6e64097b2bf47a185e296a69dce2c395e0ffd2a4a490e9e5e671b9a568ab13`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/a/recode.tsv](data/coding/a/recode.tsv)

Fresh judgments on blind reader A's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `05ddc18dcfe1b5e9cf1b2d65a0237d71f281b46126ca40233acd829cc16e2ddd`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/a/report.md](data/coding/a/report.md)

Counts and decision notes from blind reader A, including the recode. The reader's report. Private access attestations were omitted.

SHA-256 `db02efc079c9f30dc165513a09fa0363b9ad7e7c4cda1f55e295231376542a61`

Free text.

### [data/coding/b/checks.txt](data/coding/b/checks.txt)

Validation receipt for blind reader B. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `0e17316332ef1375e3762333adde60cec3288b2a91788cf2b7cbd90bb951fedb`

Free text.

### [data/coding/b/codes.tsv](data/coding/b/codes.tsv)

First-pass codes from blind reader B for every PID. The reader's submitted labels.

SHA-256 `dab5f16a15ef7b90cb975d580c136458daa70fdbe204dd7c6c28f2416fe39bba`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/b/recode.tsv](data/coding/b/recode.tsv)

Fresh judgments on blind reader B's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `0ea60f05df3b217c17baeaac41a398a9f5b9ca8bf47f2d2e944cc008019c42ba`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/b/report.md](data/coding/b/report.md)

Counts and decision notes from blind reader B, including the recode. The reader's report. Private access attestations were omitted.

SHA-256 `62277abd1d493458c36c737dec3ebd77f862f43dc046e26c87f787a801025ac3`

Free text.

### [data/coding/c/checks.txt](data/coding/c/checks.txt)

Validation receipt for blind reader C. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `b93a1952b4ea4e6a8a36acea6fba0428688af963f82987b665fc46e5f6d2c195`

Free text.

### [data/coding/c/codes.tsv](data/coding/c/codes.tsv)

First-pass codes from blind reader C for every PID. The reader's submitted labels.

SHA-256 `ddc3de7dc1607089efc97057aa30b42897fdc99523df328c4d40d62d827ceb90`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/c/recode.tsv](data/coding/c/recode.tsv)

Fresh judgments on blind reader C's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `2f010548abf592d723fa1ca78b0dc2a3c312a0a53c3273bf1f9a8b9130128ae4`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/c/report.md](data/coding/c/report.md)

Counts and decision notes from blind reader C, including the recode. The reader's report. Private access attestations were omitted. Two phrases were reworded to meet the release's wording rules.

SHA-256 `3d0b7b16fa47fab0e9252a4c41fc00ddf040d970b8132ce96bb584bc61f11358`

Free text.

### [data/coding/e/a/checks.txt](data/coding/e/a/checks.txt)

Validation receipt for blind reader A. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `22b9f6edc627a3e2c5ebd4225a43ed204c4f007b4c0bcf673a19f041d6ff0339`

Free text.

### [data/coding/e/a/codes.tsv](data/coding/e/a/codes.tsv)

First-pass codes from blind reader A for every PID. The reader's submitted labels.

SHA-256 `ba6dcd0543929bc692298be586b3aaa3753696ce31ac5e0b21e6c07e3a383afd`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/e/a/recode.tsv](data/coding/e/a/recode.tsv)

Fresh judgments on blind reader A's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `818216f559b47c45b4bbda416e7d46986cf02edea3fd248ae942051420c5bbc3`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/e/a/report.md](data/coding/e/a/report.md)

Counts and decision notes from blind reader A, including the recode. The reader's report. Private access attestations were omitted.

SHA-256 `b9dcedf9c2fb120066f34b40eb69a6f2a49c4145664226d074d475cdf3c7ad15`

Free text.

### [data/coding/e/b/checks.txt](data/coding/e/b/checks.txt)

Validation receipt for blind reader B. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `502bd439cc0fcb41ead12e94065f15cf9aa1c683793f566530a25aebd6595037`

Free text.

### [data/coding/e/b/codes.tsv](data/coding/e/b/codes.tsv)

First-pass codes from blind reader B for every PID. The reader's submitted labels.

SHA-256 `1d9bfddd06f47ee994d3e1b99ff03c3b0ee7bfd0b18f92b318e92c15f2214595`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/e/b/recode.tsv](data/coding/e/b/recode.tsv)

Fresh judgments on blind reader B's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `179c7f004c698c5f9ac45fed543b98c719dda471369c4cd74d67cfad50980990`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/e/b/report.md](data/coding/e/b/report.md)

Counts and decision notes from blind reader B, including the recode. The reader's report. Private access attestations were omitted.

SHA-256 `0f4d7a5068feeb4542bec2933ace96133687674254a43d4d9ab06a5190fbc596`

Free text.

### [data/coding/e/c/checks.txt](data/coding/e/c/checks.txt)

Validation receipt for blind reader C. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `a7bc0ef64dfac43d44b802f51e3d1f67cbe386b9ceb4b39388117e9c42ce235c`

Free text.

### [data/coding/e/c/codes.tsv](data/coding/e/c/codes.tsv)

First-pass codes from blind reader C for every PID. The reader's submitted labels.

SHA-256 `c4a1da048c4fdd76d72493311926d420d40e361d35375fdbb3273d5171fe90de`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/e/c/recode.tsv](data/coding/e/c/recode.tsv)

Fresh judgments on blind reader C's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `429174fa13736c084a5d55321560e32bf15c73adfd8cfbe67c61c65d00b9867d`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/e/c/report.md](data/coding/e/c/report.md)

Counts and decision notes from blind reader C, including the recode. The reader's report. Private access attestations were omitted. Two phrases were reworded to meet the release's wording rules.

SHA-256 `8c95c53aee808a84efee28699f897fc4ec6ac7dbabdf6fa8391b92f9b906384c`

Free text.

### [data/coding/f/a/checks.txt](data/coding/f/a/checks.txt)

Validation receipt for blind reader A. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `c4ad3e13b106b648f041ba3c7d16404768ecc40a622741b30298cc36546a812d`

Free text.

### [data/coding/f/a/codes.tsv](data/coding/f/a/codes.tsv)

First-pass codes from blind reader A for every PID. The reader's submitted labels.

SHA-256 `5762a21431d30140333fc550b532182a8fecdc32ff3630d5ba0ef9fa9f899a53`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/f/a/recode.tsv](data/coding/f/a/recode.tsv)

Fresh judgments on blind reader A's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `c7375af29ebad19cfc4d95b9af97027cb58d3bf230bc5c6fd5a18642804c7c7f`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/f/a/report.md](data/coding/f/a/report.md)

Counts and decision notes from blind reader A, including the recode. The reader's report. Private access attestations were omitted.

SHA-256 `b87f0fdf5e7adbada8c80c49cbe5c03a8ecf477f0d10ca2a0b03ce5739f9a3d7`

Free text.

### [data/coding/f/b/checks.txt](data/coding/f/b/checks.txt)

Validation receipt for blind reader B. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `6bdf6bc41bbf61c4ce60807cc85409ad33cad1164f91035e90244cd2daf0e4f2`

Free text.

### [data/coding/f/b/codes.tsv](data/coding/f/b/codes.tsv)

First-pass codes from blind reader B for every PID. The reader's submitted labels.

SHA-256 `b5c142d2e3b8f5814d5d5e4c535fc3d3eb425351e38864677c9073325936e15d`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/f/b/recode.tsv](data/coding/f/b/recode.tsv)

Fresh judgments on blind reader B's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `e202b527e0749e7c8e617607a32eb1884a24a90c48246109afb9ffc61b5523f8`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/f/b/report.md](data/coding/f/b/report.md)

Counts and decision notes from blind reader B, including the recode. The reader's report. Private access attestations were omitted.

SHA-256 `56ad9ff8e2c1b5fa4d298ff8360d208ed6d3a714eaa123a985164a0979a88d82`

Free text.

### [data/coding/f/c/checks.txt](data/coding/f/c/checks.txt)

Validation receipt for blind reader C. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `660eaeb9261a89642b7a773bcda108f028223f73296d152b93ca596c5ece9c1d`

Free text.

### [data/coding/f/c/codes.tsv](data/coding/f/c/codes.tsv)

First-pass codes from blind reader C for every PID. The reader's submitted labels.

SHA-256 `e348ea7e8a8be0829e0718236a5e81d3da3bd57b85f5aea431b26fb8a10e40df`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/f/c/recode.tsv](data/coding/f/c/recode.tsv)

Fresh judgments on blind reader C's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `53dc4cb988d20dc524ca66c505d91700fdd1ec4fe1ffeabc074e193f814cfea3`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/f/c/report.md](data/coding/f/c/report.md)

Counts and decision notes from blind reader C, including the recode. The reader's report. Private access attestations were omitted. Two phrases were reworded to meet the release's wording rules.

SHA-256 `5fbeb5cb180e6c2d15cbb1c5421469d44ca7017ef9ce3fc8e9fa9a6f1739ef10`

Free text.

### [data/coding/g/a/checks.txt](data/coding/g/a/checks.txt)

Validation receipt for blind reader A. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `848ec423de93470d69f3e84d008f70653f40ab65018e7e5908b51974a9a5a70f`

Free text.

### [data/coding/g/a/codes.tsv](data/coding/g/a/codes.tsv)

First-pass codes from blind reader A for every PID. The reader's submitted labels.

SHA-256 `db22ec963f01db3a7a83a878b1a00381be8226c874ce557eb11a4686bc34e08f`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/g/a/recode.tsv](data/coding/g/a/recode.tsv)

Fresh judgments on blind reader A's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `15cc45714a1ff1b4c90c80cfc3c18be5a5ea7e9817a467f6fffbab8771e18bea`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/g/a/report.md](data/coding/g/a/report.md)

Counts and decision notes from blind reader A, including the recode. The reader's own coding notes.

SHA-256 `2b4d5575fc1025efb255f5f4321d55292fbc556fee07faa99383726237cb0dd5`

Free text.

### [data/coding/g/b/checks.txt](data/coding/g/b/checks.txt)

Validation receipt for blind reader B. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `3992e9593814a72b5c29d89769c40edb9605b1a28465d964c8239642bf6e8ad7`

Free text.

### [data/coding/g/b/codes.tsv](data/coding/g/b/codes.tsv)

First-pass codes from blind reader B for every PID. The reader's submitted labels.

SHA-256 `211103547917e1d618904ac55a15c033e4cf2bcf9b841a90f23532a2a5ca9125`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/g/b/recode.tsv](data/coding/g/b/recode.tsv)

Fresh judgments on blind reader B's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `9e34b4921423dcce887c90503b71b8e9bfe630fdc8b9aca9fb724db27d62cb8a`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/g/b/report.md](data/coding/g/b/report.md)

Counts and decision notes from blind reader B, including the recode. The reader's own coding notes.

SHA-256 `c9e0c10dc02ab25103564c55264300549ea83e0e4a557a884e86194d62fcabda`

Free text.

### [data/coding/g/c/checks.txt](data/coding/g/c/checks.txt)

Validation receipt for blind reader C. The reader's schema, coverage, exact-basis and recode checks.

SHA-256 `8fe1a6f0c0a095e9ae255c41629252c722ff7340e0f7b6fbf8687c95c6a8ce63`

Free text.

### [data/coding/g/c/codes.tsv](data/coding/g/c/codes.tsv)

First-pass codes from blind reader C for every PID. The reader's submitted labels.

SHA-256 `146610463059884371445f57a3e26389cf2902edfb0285ca66f12316ab4eea09`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/g/c/recode.tsv](data/coding/g/c/recode.tsv)

Fresh judgments on blind reader C's assigned sample. The reader's blind recode; header standardized to the codebook if absent.

SHA-256 `e265a0e8ac37caa1272af93bc834445fe83005d396da33b968defd946c795d5e`

Columns `pid`, `about`, `names_huang`, `target`, `stance_hn`, `intensity`, `stance_admin`, `calls_for`, `own_words`, `basis`, `confidence`.

### [data/coding/g/c/report.md](data/coding/g/c/report.md)

Counts and decision notes from blind reader C, including the recode. The reader's own coding notes.

SHA-256 `251602091b977e904e6ab436a8100f530361c55b1ce7bf9ebce00e4169a52d6d`

Free text.

### [data/coding/key/README.md](data/coding/key/README.md)

Access note for blind readers and analysts. Repository packaging.

SHA-256 `fa42cf8cfc640778001200e73b843054f7cd9188343ac7ccea9fd8982fbf4aed`

Free text.

### [data/coding/key/posts_key.tsv](data/coding/key/posts_key.tsv)

Identity join from blinded PID to the post and author. Published selector key, reproduced byte for byte. Analysts only.

SHA-256 `4fcbfd19de306c378255f4e1b739ea15fd30ae61970fe90866267e56fd269694`

Columns `pid`, `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `topics`, `is_repost`, `self_repost`, `time_utc`.

### [data/coding/key/posts_key_e.tsv](data/coding/key/posts_key_e.tsv)

Analyst identity key for batch E. First second-window selection.

SHA-256 `7889de91e64cd38283dd5f0e235e03b4d16601d8549410a11cca840ce75a339a`

Columns `pid`, `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `topics`, `is_repost`, `self_repost`, `time_utc`.

### [data/coding/key/posts_key_f.tsv](data/coding/key/posts_key_f.tsv)

Analyst identity key for batch F. Second second-window selection.

SHA-256 `d95fb3ec8fda04211928411703a110eb35689cd5f3310baf560419511e03cb7f`

Columns `pid`, `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `topics`, `is_repost`, `self_repost`, `time_utc`.

### [data/coding/key/posts_key_g.tsv](data/coding/key/posts_key_g.tsv)

Analyst identity key for batch G. Third second-window selection.

SHA-256 `a152a910a2b5d7ccc50799ae1d71d06125456fed540320556f83280565b43186`

Columns `pid`, `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `topics`, `is_repost`, `self_repost`, `time_utc`.

### [data/coding/posts_blind.tsv](data/coding/posts_blind.tsv)

Shuffled, identity-free input sent to each reader. Published blind file, reproduced byte for byte by the selector.

SHA-256 `b6fbbeb611a265085ed96961fbdc74976d432e14f9edfa1e1a1dc61bb7f22ed9`

Columns `pid`, `date`, `is_repost`, `is_reply`, `text`, `quoted_text`.

### [data/coding/posts_blind_e.tsv](data/coding/posts_blind_e.tsv)

Second-window first blind batch. Unchanged selector against the earlier topic snapshot with the documented order and seed.

SHA-256 `2c32e2656b0474e41973b9efdcd1c0b495a93bf0eb4edbc3e9bc2e6053270f6e`

Columns `pid`, `date`, `is_repost`, `is_reply`, `text`, `quoted_text`.

### [data/coding/posts_blind_f.tsv](data/coding/posts_blind_f.tsv)

Second-window later blind batch. Unchanged selector applied to additions to the earlier selection.

SHA-256 `2e241a310d6d40e522e3d9d02cade09e840d6208c87d2f93b500dc3a4c822143`

Columns `pid`, `date`, `is_repost`, `is_reply`, `text`, `quoted_text`.

### [data/coding/posts_blind_g.tsv](data/coding/posts_blind_g.tsv)

Second-window retry blind batch. Unchanged selector applied to new URLs in the final selection.

SHA-256 `d6ac8de22f6b7e4e08d7fdf58c6a400d47f8674419877a0f9d17b9a8e187066b`

Columns `pid`, `date`, `is_repost`, `is_reply`, `text`, `quoted_text`.

### [data/controls/conduit_reports.tsv](data/controls/conduit_reports.tsv)

Reference ActBlue and WinRed filing IDs and daily archive offsets. Selected public bulk e-filing reports, used by the raw replay.

SHA-256 `44342c208904568a9e1e89ad768bdd25a232ba9cb72b8f400a4a2787a61e89da`

Columns `file_number`, `day`, `member`, `csize`, `usize`, `fmt_version`, `software`, `software_version`, `form_type`, `base_form`, `filer_id`, `name`, `cov_from`, `cov_through`, `report_code`, `amend_flag`, `amends`, `amend_number`, `date_signed`, `line_date_min`, `line_date_max`, `note`.

### [data/controls/control_shared_cap_dispositions.tsv](data/controls/control_shared_cap_dispositions.tsv)

Gross earmark and net shared-allocation evidence for reviewed cap alerts. Public FEC filing-number and line references for the documented shared routes.

SHA-256 `0f3e07b8a3375cfb149b6bf62e590c0dcc6b97b34d0d23f5fa5e4a7707a87b2b`

Columns `employer`, `committee_id`, `filed_name_key`, `allocation_dollars`, `allocation_date`, `allocation_filing`, `allocation_line`, `gross_conduit_dollars`, `gross_conduit_date`, `gross_conduit_filing`, `gross_conduit_line`, `day_gap`, `disposition`.

### [data/controls/controls_by_member.tsv](data/controls/controls_by_member.tsv)

One serving member per row, with matched net employee dollars and gift counts and itemized fundraising totals. Control replay using the same filed-report basis for both reference employers and the other employer groups.

SHA-256 `15e4e08b5a717ffd64abda28e2d09a5b6e95735d5f24d1b8cb30f8d16fd50ed5`

Columns `bioguide`, `member_key`, `fundraising_itemised_since_2025`, `fundraising_gifts_since_2025`, `fundraising_total_receipts_cycle_2026`, `fundraising_cycle_summary_reports`, `fundraising_cycle_eligible_reports`, `fundraising_cycle_crossing_reports`, `anthropic_dollars_since_2025`, `anthropic_gifts_since_2025`, `nvidia_dollars_since_2025`, `nvidia_gifts_since_2025`, `openai_dollars_since_2025`, `openai_gifts_since_2025`, `google_dollars_since_2025`, `google_gifts_since_2025`, `microsoft_dollars_since_2025`, `microsoft_gifts_since_2025`, `meta_dollars_since_2025`, `meta_gifts_since_2025`, `amazon_dollars_since_2025`, `amazon_gifts_since_2025`, `apple_dollars_since_2025`, `apple_gifts_since_2025`, `amd_dollars_since_2025`, `amd_gifts_since_2025`, `intel_dollars_since_2025`, `intel_gifts_since_2025`, `qualcomm_dollars_since_2025`, `qualcomm_gifts_since_2025`, `micron_dollars_since_2025`, `micron_gifts_since_2025`, `broadcom_dollars_since_2025`, `broadcom_gifts_since_2025`, `jpmorgan_chase_dollars_since_2025`, `jpmorgan_chase_gifts_since_2025`, `goldman_sachs_dollars_since_2025`, `goldman_sachs_gifts_since_2025`, `boeing_dollars_since_2025`, `boeing_gifts_since_2025`, `lockheed_martin_dollars_since_2025`, `lockheed_martin_gifts_since_2025`, `pfizer_dollars_since_2025`, `pfizer_gifts_since_2025`, `walmart_dollars_since_2025`, `walmart_gifts_since_2025`, `comcast_dollars_since_2025`, `comcast_gifts_since_2025`, `att_dollars_since_2025`, `att_gifts_since_2025`, `ai_platforms_dollars_since_2025`, `ai_platforms_gifts_since_2025`, `chip_companies_dollars_since_2025`, `chip_companies_gifts_since_2025`, `non_tech_dollars_since_2025`, `non_tech_gifts_since_2025`, `tech_other_dollars_since_2025`, `tech_other_gifts_since_2025`, `anthropic_dollars_since_2026`, `anthropic_gifts_since_2026`, `nvidia_dollars_since_2026`, `nvidia_gifts_since_2026`, `openai_dollars_since_2026`, `openai_gifts_since_2026`, `google_dollars_since_2026`, `google_gifts_since_2026`, `microsoft_dollars_since_2026`, `microsoft_gifts_since_2026`, `meta_dollars_since_2026`, `meta_gifts_since_2026`, `amazon_dollars_since_2026`, `amazon_gifts_since_2026`, `apple_dollars_since_2026`, `apple_gifts_since_2026`, `amd_dollars_since_2026`, `amd_gifts_since_2026`, `intel_dollars_since_2026`, `intel_gifts_since_2026`, `qualcomm_dollars_since_2026`, `qualcomm_gifts_since_2026`, `micron_dollars_since_2026`, `micron_gifts_since_2026`, `broadcom_dollars_since_2026`, `broadcom_gifts_since_2026`, `jpmorgan_chase_dollars_since_2026`, `jpmorgan_chase_gifts_since_2026`, `goldman_sachs_dollars_since_2026`, `goldman_sachs_gifts_since_2026`, `boeing_dollars_since_2026`, `boeing_gifts_since_2026`, `lockheed_martin_dollars_since_2026`, `lockheed_martin_gifts_since_2026`, `pfizer_dollars_since_2026`, `pfizer_gifts_since_2026`, `walmart_dollars_since_2026`, `walmart_gifts_since_2026`, `comcast_dollars_since_2026`, `comcast_gifts_since_2026`, `att_dollars_since_2026`, `att_gifts_since_2026`, `ai_platforms_dollars_since_2026`, `ai_platforms_gifts_since_2026`, `chip_companies_dollars_since_2026`, `chip_companies_gifts_since_2026`, `non_tech_dollars_since_2026`, `non_tech_gifts_since_2026`, `tech_other_dollars_since_2026`, `tech_other_gifts_since_2026`.

### [data/controls/employee_conduit_refund_checks.tsv](data/controls/employee_conduit_refund_checks.tsv)

Candidate refunds and linkage decisions for employer-bearing gifts. Held filing IDs and original date and transaction pointers.

SHA-256 `bf2ee52d74e877da1d830ae199760fb57e83df67405c99d6634206da0de55e3f`

Columns `company`, `committee_id`, `date`, `dollars`, `filing`, `line`, `name`, `transaction`, `source`, `person`, `election`, `record_type`, `candidate_gift_lines`, `disposition`.

### [data/controls/employee_lines/part-01.tsv](data/controls/employee_lines/part-01.tsv)

Counted employee receipts and adjustments, with employer spelling as filed and exact filing and line references. Final control replay ledger in source order. Indexed by matched identity and transaction to recover the filed employer field. Local evidence paths are replaced by FEC filing pointers.

SHA-256 `5cb37dabf87fa87a4abc97e7650347c77ccb96681fb683c135084abb3c55dcde`

Columns `company`, `channel`, `member_key`, `date`, `dollars`, `gift`, `giver_id`, `giver`, `occupation`, `city`, `state`, `registrant`, `committee_id`, `recipient`, `filing`, `line`, `transaction`, `source`, `basis`, `employer_as_filed`.

### [data/controls/employee_lines/part-02.tsv](data/controls/employee_lines/part-02.tsv)

Counted employee receipts and adjustments, with employer spelling as filed and exact filing and line references. Final control replay ledger in source order. Indexed by matched identity and transaction to recover the filed employer field. Local evidence paths are replaced by FEC filing pointers.

SHA-256 `1bb71b61193417688a6192df4f9f494a2b78c0209d073b0d29c0daae3c89fc59`

Columns `company`, `channel`, `member_key`, `date`, `dollars`, `gift`, `giver_id`, `giver`, `occupation`, `city`, `state`, `registrant`, `committee_id`, `recipient`, `filing`, `line`, `transaction`, `source`, `basis`, `employer_as_filed`.

### [data/controls/employee_lines/part-03.tsv](data/controls/employee_lines/part-03.tsv)

Counted employee receipts and adjustments, with employer spelling as filed and exact filing and line references. Final control replay ledger in source order. Indexed by matched identity and transaction to recover the filed employer field. Local evidence paths are replaced by FEC filing pointers.

SHA-256 `08ec68d414fc74bfe10a00f1265366fd51ffda88be88d9354c7eed6702cb55ba`

Columns `company`, `channel`, `member_key`, `date`, `dollars`, `gift`, `giver_id`, `giver`, `occupation`, `city`, `state`, `registrant`, `committee_id`, `recipient`, `filing`, `line`, `transaction`, `source`, `basis`, `employer_as_filed`.

### [data/controls/employee_lines/part-04.tsv](data/controls/employee_lines/part-04.tsv)

Counted employee receipts and adjustments, with employer spelling as filed and exact filing and line references. Final control replay ledger in source order. Indexed by matched identity and transaction to recover the filed employer field. Local evidence paths are replaced by FEC filing pointers.

SHA-256 `9f6378aea2a6e2314db4a1fa970e79dc157ea4e27ae83880723d2969651aed37`

Columns `company`, `channel`, `member_key`, `date`, `dollars`, `gift`, `giver_id`, `giver`, `occupation`, `city`, `state`, `registrant`, `committee_id`, `recipient`, `filing`, `line`, `transaction`, `source`, `basis`, `employer_as_filed`.

### [data/controls/employer_patterns.tsv](data/controls/employer_patterns.tsv)

Employer/occupation regexes and filed spelling frequencies. Frozen control replay label census.

SHA-256 `54ffdcdccaefa0fe645f3f62f12b08d41603f9078830583cd7bb2242ab964969`

Columns `employer`, `pattern`, `field_rule`, `spelling_scope`, `distinct_filed_employer_spellings`, `employer_field_records`, `occupation_only_records`, `top_ten_filed_spellings`.

### [data/controls/fundraising_by_report.tsv](data/controls/fundraising_by_report.tsv)

Itemized and summary fundraising amounts by original filing and member. Recent selected FEC Schedule A receipts and Form 3 or 3X summary fields.

SHA-256 `bed42d9ed0d1bb30580ea8a0cdca1d8da1b1feeb5d0efb4fe78df15d25b2ec58`

Columns `member_key`, `committee_id`, `form`, `file`, `coverage_from`, `coverage_through`, `itemised_receipts`, `itemised_gifts`, `summary_itemised_individual_receipts`, `summary_total_receipts`, `source`, `cycle_period`.

### [data/controls/fundraising_report_dispositions.tsv](data/controls/fundraising_report_dispositions.tsv)

Same-period amendments and reports that cross the cycle start. Fundraising aggregation dispositions with original and replacement filing IDs.

SHA-256 `f5eaf778e306aabccf9a9bd1a59578e0a91e6fab1ce3c93b4923fa29b1dc670c`

Columns `member_key`, `committee_id`, `form`, `file`, `coverage_from`, `coverage_through`, `itemised_receipts`, `itemised_gifts`, `summary_itemised_individual_receipts`, `summary_total_receipts`, `source`, `cycle_period`, `replacement_filing`, `treatment`.

### [data/controls/fundraising_summary_period_overlaps.tsv](data/controls/fundraising_summary_period_overlaps.tsv)

Remaining overlaps in the fundraising summary periods. Fundraising aggregation check after applying cross-form dispositions.

SHA-256 `d578865f145f08807f3f8831d12ed303306a49e7967b4f2c5b5c75d7bc01b521`

Columns `committee_id`, `filing_1`, `filing_2`, `previous_coverage_through`, `coverage_from`, `coverage_through`.

### [data/controls/reference_committee_coverage.tsv](data/controls/reference_committee_coverage.tsv)

Committee report-number lists used to check the reference replay selection. Matched Nvidia-side replay coverage, checked by member and committee.

SHA-256 `67b1fbc6bfc1cdd5ced448334e7666f3245dc3c9927b2c9819a86b6b645333d9`

Columns `member_key`, `committee_id`, `kind`, `name`, `report_count`, `coverage_from`, `coverage_through`, `latest_file`, `selected_files`.

### [data/controls/replay_differences.tsv](data/controls/replay_differences.tsv)

Differences from the matched Anthropic and Nvidia reference replay. Checks of member-level dollars and gift counts on both time bases. A header-only table records an exact match.

SHA-256 `52d5a1c860968c6d2fd7b077532beae365517235aeafdd554b1b136b1d86f828`

Columns `bioguide`, `member_key`, `company`, `window`, `replayed_dollars`, `reference_dollars`, `replayed_gifts`, `reference_gifts`, `difference_dollars`, `difference_gifts`, `difference_cause`, `ours_only_lines`, `reference_only_lines`.

### [data/figures/events.tsv](data/figures/events.tsv)

Dated public event annotations for the day-by-day card. Card builder annotations with canonical URLs taken from the saved public releases.

SHA-256 `ef401be927d641782e025c257b5657409e9add6f7f38851e66bebe244ac1d17a`

Columns `date`, `label`, `source_url`.

### [data/fit_validation.json](data/fit_validation.json)

Counts from the row-order tests and the comparison with the preceding reference tables. Offline release verification of all fitted count and logistic models.

SHA-256 `cc35ffa85290b201266bf0675e4fd3d020d13f49dae591f10b2fbe7e94916f06`

Columns `count_fits`, `logistic_fits`, `permutations`, `unstable_fits`, `relative_tolerance`, `expected_cells_changed`, `expected_cells_checked`.

### [data/members/committee_rosters.tsv](data/members/committee_rosters.tsv)

Committee assignments used by the models and exclusions. Frozen membership output from the House China roster, the Senate Banking official list cross-checked against the hearing roster, and Congress Legislators committee data.

SHA-256 `a021e665005ff62f04e91f5dfb79e4231beb4f535ff14760b50b3cef959122df`

Columns `committee`, `bioguide`, `member`, `title`, `in_serving_cohort`, `source`.

### [data/members/members.tsv](data/members/members.tsv)

One identity per serving member. Serving-member join of the cards-record member and rankings tables.

SHA-256 `0d5968a0f4c92d5fcf0c8488ec67c3f04d985fb862991c5129c43716a2717b2b`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`.

### [data/members/posts_roster.csv](data/members/posts_roster.csv)

Independent roster input to the historical collector. Original posts-study roster, signed off against the serving-member list for identity, party, chamber and state in the analysis.

SHA-256 `664b8af4325c247d191cbb364ddb09ddf67de8d9feef8b9864891261e491b11c`

Columns `seat`, `chamber`, `state`, `district`, `party`, `name`, `bioguide`, `x_official`, `x_official_id`, `website`.

### [data/money/anthropac_gifts.tsv](data/money/anthropac_gifts.tsv)

AnthroPAC disbursements and booked adjustments tied to serving members. Frozen PAC gift ledger from the company PAC's own FEC filings and documented recipient refunds.

SHA-256 `09ec25ca32b28dd71f272e5f94dc1483260969a9c7bc41bf92b8d274108ca37c`

Columns `date`, `amount`, `kind`, `line`, `recipient_id`, `recipient`, `recipient_as_filed`, `recipient_type`, `member_bioguide`, `member_name`, `member_key`, `candidate_id_as_filed`, `candidate_as_filed`, `purpose`, `memo_code`, `file`, `line_no`, `tran`, `source`, `note`.

### [data/money/anthropic_lobbyist_gifts.tsv](data/money/anthropic_lobbyist_gifts.tsv)

Dated named-lobbyist gifts used in the frozen cards. Cards-record named-lobbyist gifts compiled from Senate LD-203 reports and recorded allocation or refund adjustments.

SHA-256 `094483200eb018163985e066a89c0ae394ac9e594c1bd9a57388115710c28c77`

Columns `member_key`, `bioguide`, `member`, `date`, `amount_usd`, `lobbyist`, `lobbyist_id`, `registrant`, `payee`, `honoree`, `item`, `url`, `pack_rows`, `rule`.

### [data/money/by_member_all.tsv](data/money/by_member_all.tsv)

Serving members and matched-window dollars and gift counts by company and channel. Matched filing replay serving-member export. The analysis uses the matched employee and Nvidia named-lobbyist dollar columns and validates against dated rows.

SHA-256 `df746b4eee00a7f25a4a4b09844c9efcad051c3872973e51d6f8d2faca5da8b9`

Columns `member_key`, `bioguide`, `name`, `chamber`, `state`, `party`, `anthropic_employee_since_2026_dollars`, `anthropic_employee_since_2026_gifts`, `anthropic_employee_since_2025_dollars`, `anthropic_employee_since_2025_gifts`, `anthropic_pac_since_2026_dollars`, `anthropic_pac_since_2026_gifts`, `anthropic_pac_since_2025_dollars`, `anthropic_pac_since_2025_gifts`, `anthropic_lobbyist_since_2026_dollars`, `anthropic_lobbyist_since_2026_gifts`, `anthropic_lobbyist_since_2025_dollars`, `anthropic_lobbyist_since_2025_gifts`, `nvidia_employee_since_2026_dollars`, `nvidia_employee_since_2026_gifts`, `nvidia_employee_since_2025_dollars`, `nvidia_employee_since_2025_gifts`, `nvidia_pac_since_2026_dollars`, `nvidia_pac_since_2026_gifts`, `nvidia_pac_since_2025_dollars`, `nvidia_pac_since_2025_gifts`, `nvidia_lobbyist_since_2026_dollars`, `nvidia_lobbyist_since_2026_gifts`, `nvidia_lobbyist_since_2025_dollars`, `nvidia_lobbyist_since_2025_gifts`.

### [data/money/employee_lines.tsv](data/money/employee_lines.tsv)

Dated employee receipts and adjustments for both companies on the same replay basis. Matched replay's employee lines, joined back to same-company filing, line and transaction for recent employer spelling, or to the FEC bulk sub-ID for earlier employer spelling. An earlier refund inherits its linked gift's spelling.

SHA-256 `51ca103960697145e93a98c5e96d2a4da270dde533f439beaeaf34671817cefc`

Columns `company`, `channel`, `member_key`, `date`, `dollars`, `gift`, `giver_id`, `giver`, `occupation`, `city`, `state`, `registrant`, `committee_id`, `recipient`, `filing`, `line`, `transaction`, `source`, `basis`, `employer_as_filed`.

### [data/money/frozen_employee_gifts.tsv](data/money/frozen_employee_gifts.tsv)

Dated employee contributions at amounts counted by the cards. Serving-member cards gift rows joined to the donor ledger by member key and position, checked on date and amount. Additional bulk identifiers from a unique member/pack-row match.

SHA-256 `4b8c42a28924a692ee10769dc1851f2083369a5ac38f8b4dc737f970d160a6d7`

Columns `member_key`, `bioguide`, `seq`, `date`, `usd`, `kind`, `committee`, `source`, `filing_committee_id`, `filing_file`, `filing_line_no`, `filing_tran`, `pack_row_id`, `name_as_filed`, `name_on_cards`, `employer_as_filed`, `occupation_as_filed`, `city_as_filed`, `state_as_filed`, `committee_as_filed_id`, `donor_pointer_source`, `allocation_type`, `donor_filing_file`, `donor_filing_line`, `donor_filing_line_no`, `donor_filing_tran`, `donor_filing_committee_id`, `pack_transaction_id`, `pack_sub_id`, `pack_public_url`.

### [data/money/frozen_employee_totals.tsv](data/money/frozen_employee_totals.tsv)

Serving-member ranked totals on the frozen cards basis. Cards-record rankings, counted column.

SHA-256 `88e2ac69bb3520a4769d5072f81d66258836cae206d5eb72944d97122f7eed60`

Columns `member_key`, `counted`.

### [data/money/member_totals.tsv](data/money/member_totals.tsv)

Every member's exact dollars by input channel and window. Money-only projection of the primary analysis member table. The analysis compares each column against the rebuilt value.

SHA-256 `44c6a4770c0eaaf0cebf20e4fa7d7d0665c7f527652ca1ba3a83e1acfe1e82d7`

Columns `bioguide`, `member_key`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [data/money/nvidia_lobbyist_gifts.tsv](data/money/nvidia_lobbyist_gifts.tsv)

Dated gifts by lobbyists named for Nvidia as used in the matched replay. Nvidia rows of the matched replay's lobbyist lines, compiled from Senate LD-203 and dated LD-1/LD-2 plus FEC adjustment evidence.

SHA-256 `c32f689d4fc980fe69d10f16aa7a075dce65b66560f58aa0285801ca8668df40`

Columns `company`, `channel`, `member_key`, `date`, `dollars`, `gift`, `giver_id`, `giver`, `occupation`, `city`, `state`, `registrant`, `committee_id`, `recipient`, `filing`, `line`, `transaction`, `source`, `basis`.

### [data/money/windows_all.tsv](data/money/windows_all.tsv)

Channel totals, covered dates and comparison basis for replay windows. Matched filing replay aggregate export used for rollup controls. PAC coverage is the frozen-card source here.

SHA-256 `27d57feae40186f32d2c86acc621e8fda88725f83fd893c0601c3b28e0116124`

Columns `company`, `channel`, `window`, `dollars`, `gifts`, `members`, `givers_or_lobbyists`, `first_date`, `last_date`, `on_file_through`, `basis`, `control`.

### [data/posts/accounts_register.tsv](data/posts/accounts_register.tsv)

Member-account decision and classification at the collection freeze. Historical account register. Free-text profile snippets and internal evidence notes are excluded. The source field names the discovery method.

SHA-256 `bc5125c60b1af5bc2d08bb447526f0785ad91cc6fce8fff2d59b42a9c735abe2`

Columns `bioguide`, `name`, `handle`, `user_id`, `account_type`, `decision`, `source`, `second_source`, `posts_in_window`.

### [data/posts/posts.tsv](data/posts/posts.tsv)

Historical topic-screen rows for the blind selector. Saved topic export, retaining order and the fields the selector uses. A public contact address in one row outside the blind file was omitted.

SHA-256 `3c87cc743cc02a76d91644bfee3aeb7a89394c8d76460c0f39714a7d6365f14c`

Columns `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `text`, `topics`, `topic_basis`, `is_repost`, `self_repost`.

### [data/posts/posts_all.tsv](data/posts/posts_all.tsv)

One row per saved post, with exact-text hashes and selectively retained text. Saved all-posts export. The status ID is parsed from the preserved public URL. Content-access credential query fields in expanded links were omitted. Text hashes use the original field values.

SHA-256 `4a23d0265da13d8e1f140bd82592d5fcd503be1dacc8e91c5f191b6f03477672`

Columns `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `text`, `topics`, `topic_basis`, `is_repost`, `self_repost`, `quoted_text`, `article_text`, `parent_text`, `card_title`, `card_description`, `time_utc`, `status_id`, `original_url`, `quoted_url`, `is_reply`, `repost_time_basis`, `link_urls`, `parent_url`, `parent_author`, `parent_fetch`, `text_retained`, `text_sha256`, `quoted_text_sha256`, `article_text_sha256`, `parent_text_sha256`, `card_title_sha256`, `card_description_sha256`.

### [data/posts/window1_coverage_snapshot.tsv](data/posts/window1_coverage_snapshot.tsv)

Historical coverage metadata columns retained in the first-window member table. The frozen coverage snapshot used to preserve the earlier first-window statistical output. It does not filter the first-window cohort.

SHA-256 `837985bfbc4651c631288e69fb847c74b43fbc03bc65de07786a73d47070eb4e`

Columns `bioguide`, `name`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`.

### [data/posts/window2/author_quote_text.tsv](data/posts/window2/author_quote_text.tsv)

Collected text of the author-related quote whose text was omitted from the all-posts export. Final hearing-week harvest. The exact UTF-8 text is checked against the original-text hash in the all-posts export.

SHA-256 `bc13ec839c893453ed6295772bdb05c318d9f79d6dd78deda8ae085c2ed808b7`

Columns `bioguide`, `handle`, `url`, `date`, `is_repost`, `text`.

### [data/posts/window2/author_quoted_rows.tsv](data/posts/window2/author_quoted_rows.tsv)

Collected posts that refer to the study author's X account. Harvest-side check against the released all-posts files and the blind selection.

SHA-256 `41fe4b750a9c32b6e0cb155c20640d1eb31cd6254881aeb2465b38dcbeca211b`

Columns `status_id`, `bioguide`, `member`, `handle`, `date`, `kind`, `selected`, `pid`, `url`, `matching_fields`.

### [data/posts/window2/batch_e_topic_order.tsv](data/posts/window2/batch_e_topic_order.tsv)

Identity and ordering of topic rows in the earlier second-window snapshot. First collection round. The selection tool takes the full post fields for these identities from the final export.

SHA-256 `6edbc5371d7a577f4812f5da61c7d519ef77744713e8c46ddd48c60f0770d54d`

Columns `bioguide`, `handle`, `url`, `date`, `is_repost`.

### [data/posts/window2/batch_f_topic_order.tsv](data/posts/window2/batch_f_topic_order.tsv)

Identity and ordering of topic rows before the retry. Second collection round. The selection tool uses this order to rebuild batch F.

SHA-256 `f49b2317188356983a02eca2e9273c634a01a3e829833de233fed643c433bf1c`

Columns `bioguide`, `handle`, `url`, `date`, `is_repost`.

### [data/posts/window2/coding_batch_differences.tsv](data/posts/window2/coding_batch_differences.tsv)

Any differences between the final selection and the union of the blind batches. Whole-window selection by public status URL. A header-only table records an exact partition.

SHA-256 `b8a98042cd80149a714101e1057bae671220e0ec8ae016c78aa5d14f6e9cb7d3`

Columns `url`, `whole_selector`, `E`, `F`, `G`, `pids`, `reason`.

### [data/posts/window2/coverage_alias_ruling.tsv](data/posts/window2/coverage_alias_ruling.tsv)

Earlier registered names with evidence of a same-ID companion whose two passes finished. The published ruling uses saved first-window account identities and later public profile responses. SHA-256 replaces local receipt filenames.

SHA-256 `f65856a69b255d3a25f46881ddd6c75e0994238563e290323e786d786b88ed4a`

Columns `bioguide`, `member`, `alias_handle`, `register_decision`, `register_account_id`, `companion_handle`, `companion_both_passes_finished`, `companion_exported_posts`, `first_window_posts_under_alias`, `ruling`, `ruled_utc`, `reading`, `evidence_tables`, `first_window_raw_account_ids`, `first_window_raw_folder_actors`, `first_window_exact_actor_evidence`, `profile_http`, `profile_account_id`, `profile_screen_name`, `profile_name`, `profile_detail`, `profile_responses`, `screen_timeline_responses`, `numeric_timeline_responses`, `same_account_companions`, `timeline_latest_stop`, `replies_latest_stop`, `round3_attempts`.

### [data/posts/window2/coverage_members.tsv](data/posts/window2/coverage_members.tsv)

Harvest member coverage using every register row, plus official-handle status. Final three-round harvest aggregation by member.

SHA-256 `669232f09266b3f212afefb0baab6a1fbad3ca9ae7c14b7ab2ddb25f2b997c38`

Columns `bioguide`, `name`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`.

### [data/posts/window2/coverage_target.tsv](data/posts/window2/coverage_target.tsv)

Frozen analysis coverage by member under the accepted-account rule and the sensitivity rules. Statistical analysis from the final walk ledger. The offline command recalculates this table.

SHA-256 `a1cb1e71a7653fe61eac09514e8ba0a9c63db527dfc242beffc278c69adfd719`

Columns `bioguide`, `name`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `target_handles`, `target_handles_finished`, `every_target_handle_finished`, `uncovered_reason`, `every_target_account_finished`, `ruled_aliases`, `previous_release_member`.

### [data/posts/window2/identity_cases.tsv](data/posts/window2/identity_cases.tsv)

Identity and route evidence for ambiguous timeline actors. Public account IDs, recorded response status, screen names and SHA-256 of saved receipts.

SHA-256 `46c8d849f6a0870c53aae1db1aa172b6abdb0d52c7f0a847b69ae408e6e6c43d`

Columns `bioguide`, `member`, `register_handle`, `register_decision`, `register_account_id`, `first_window_posts`, `first_window_raw_account_ids`, `first_window_raw_folder_actors`, `first_window_exact_actor_evidence`, `profile_http`, `profile_account_id`, `profile_screen_name`, `profile_name`, `profile_detail`, `profile_response`, `profile_responses`, `screen_timeline_responses`, `numeric_timeline_responses`, `same_account_companions`, `companion_same_id_both_passes_finished`, `timeline_latest_stop`, `replies_latest_stop`, `reading`.

### [data/posts/window2/new_in_retry.tsv](data/posts/window2/new_in_retry.tsv)

Source IDs first exported on the retry, with member, date and topic flag. Final hearing-week harvest compared with the prior release.

SHA-256 `2032243c1fee54d951d26d5290600c04deadf2c646eb063242ecb00096e641ca`

Columns `status_id`, `url`, `bioguide`, `member`, `handle`, `date`, `on_topic`.

### [data/posts/window2/overlap_differences.tsv](data/posts/window2/overlap_differences.tsv)

Status ID matches and one-sided IDs in the overlap sample. Final three-round harvest comparison with the first-window snapshot.

SHA-256 `39190bb7de16c3e45615b1d0201ea70a88f75bbe1b15ecd9000a2b35f2b78fd7`

Columns `handle`, `status_id`, `comparison`, `note`, `direct_status_http`, `study_date`, `study_url`, `extension_date`, `extension_url`, `both_passes_done`.

### [data/posts/window2/overlap_one_sided.tsv](data/posts/window2/overlap_one_sided.tsv)

One-sided overlap status IDs where both rewalk passes finished. Subset of the final overlap comparison.

SHA-256 `51efb5dd445afc1e4dc7ca554c73a7b260b4507ee3f2cafd7a52e65153ff926d`

Columns `handle`, `status_id`, `comparison`, `note`, `direct_status_http`, `study_date`, `study_url`, `extension_date`, `extension_url`, `both_passes_done`.

### [data/posts/window2/overlap_sample.tsv](data/posts/window2/overlap_sample.tsv)

Per-account counts and completion for the seeded overlap rewalk. November overlap comparison of source status IDs against the first-window export.

SHA-256 `8a750879ec6795af0e9f9071d88a0a9c36c27bf94df57b024d87b3c225c5ebe5`

Columns `handle`, `both_passes_done`, `both`, `study_only`, `new_only`.

### [data/posts/window2/partial_window_headline.tsv](data/posts/window2/partial_window_headline.tsv)

Headline odds and cells from the partial hearing-week analysis. Historical strict-coverage comparison used in the analysis report.

SHA-256 `8c383004b222e059d4650f695b40e50a6ccf7890ff40e5b990c2521d07e54747`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`.

### [data/posts/window2/posts.tsv](data/posts/window2/posts.tsv)

Second-window topic-screened post rows, in selector input order. Final three-round harvest topic export with the fields used by selection and analysis.

SHA-256 `9a32919560fb1fe07fc5016eac36c16eed9703bfb0c642b9cc54a37cb559b543`

Columns `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `text`, `topics`, `topic_basis`, `is_repost`, `self_repost`.

### [data/posts/window2/posts_all.tsv](data/posts/window2/posts_all.tsv)

All second-window post identities, selectively retained text and original field hashes. Final three-round harvest all-post export. The same text selection and hashing rule as the first window is applied.

SHA-256 `9d0002ff1c163ef2bfb06f1732bffe0ceb0c7c6fc78071a145f3cb4249eed80d`

Columns `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `text`, `topics`, `topic_basis`, `is_repost`, `self_repost`, `time_utc`, `original_url`, `quoted_text`, `quoted_url`, `link_urls`, `is_reply`, `repost_time_basis`, `card_title`, `card_description`, `article_text`, `parent_url`, `parent_author`, `parent_text`, `parent_fetch`, `status_id`, `text_retained`, `text_sha256`, `quoted_text_sha256`, `parent_text_sha256`, `article_text_sha256`, `card_title_sha256`, `card_description_sha256`.

### [data/posts/window2/previous_headline.tsv](data/posts/window2/previous_headline.tsv)

Previous release's hearing-week and pooled headline cells and estimates. Frozen-employee primary comparisons used to check the sensitivity that holds the earlier cohort fixed.

SHA-256 `4562964e7161ce12aa1c2f552130386609d234a2393aee328675fd7452a29041`

Columns `window`, `outcome`, `n`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`.

### [data/posts/window2/previous_members.tsv](data/posts/window2/previous_members.tsv)

Bioguides in the previous release's hearing-week cohort. Previous released member table projected to its identity column.

SHA-256 `5a912ec77a5f1f38860c4d29d06167c1a9382e24bdc8fb5016847a96a204595c`

Columns `bioguide`.

### [data/posts/window2/remaining_handles.tsv](data/posts/window2/remaining_handles.tsv)

Target accounts with incomplete walks and their latest stop reasons. Unfinished target subset of the final walk export.

SHA-256 `b2821e1824ca1684239202816dd831bfbb7cf3507cf821e312bb2a0a1f0cf19b`

Columns `bioguide`, `handle`, `account_type`, `status`, `stop_reason`, `pages`, `oldest_seen_utc`, `newest_seen_utc`, `posts_in_window`, `utc`.

### [data/posts/window2/repeated_status_occurrences.tsv](data/posts/window2/repeated_status_occurrences.tsv)

Other observed occurrences of an exported source status ID. Final second-window harvest comparison of attribution and text, preserving the public status URL and ID.

SHA-256 `910d944e81ef672de725cd19e44e726b05494aa2dfc9575fc196347231bce407`

Columns `sid`, `bioguide`, `handle`, `account_type`, `date`, `url`, `is_repost`, `kept_handle`, `kept_url`, `text_matches_kept`.

### [data/posts/window2/repost_date_bounds.tsv](data/posts/window2/repost_date_bounds.tsv)

Repost placement bounds from surrounding independently timed own posts. Second-window collector's timeline order evidence. Some bounds straddle a calendar day.

SHA-256 `6a1dd876813867a1ad70cda54de7b96e2fc9edeb7d90239a68f8d0de37159ab8`

Columns `handle`, `sid`, `older_utc`, `newer_utc`, `assigned_date`, `crosses_chicago_day`.

### [data/posts/window2/retry_scope.tsv](data/posts/window2/retry_scope.tsv)

Handles eligible for the third round and their earlier and latest stops. Join of the prior release's unfinished handles and the final walk ledger.

SHA-256 `744baee0ba1854dd9d5a028954829bc83dd4926cf09e2f13b13c8d7b7c67eff9`

Columns `bioguide`, `handle`, `previous_stop`, `latest_status`, `latest_stop`.

### [data/posts/window2/still_failed.tsv](data/posts/window2/still_failed.tsv)

Remaining target handles, attempt times and outcomes. Public account evidence and failure receipts. The alias ruling identifies earlier names with covered companions.

SHA-256 `30e136d720048bb33a86321c2996121bbf9258c9833873da2d2577b64c8fc47e`

Columns `bioguide`, `member`, `register_handle`, `register_decision`, `register_account_id`, `first_window_posts`, `first_window_raw_account_ids`, `first_window_raw_folder_actors`, `first_window_exact_actor_evidence`, `profile_http`, `profile_account_id`, `profile_screen_name`, `profile_name`, `profile_detail`, `profile_response`, `profile_responses`, `screen_timeline_responses`, `numeric_timeline_responses`, `same_account_companions`, `companion_same_id_both_passes_finished`, `timeline_latest_stop`, `replies_latest_stop`, `reading`, `companion_passes_finished`, `companion_register_handles`, `routes_tried`, `round3_attempts`, `round2_failed_passes`, `retry_disposition`.

### [data/posts/window2/walks.tsv](data/posts/window2/walks.tsv)

One paired-pass outcome and latest stops per account-register row. Final three-round harvest walk export. Each row records the timeline and reply stops and scan bounds.

SHA-256 `d935253f35834abcaeea2c1a1c808efb58a15c29a5e62acbd8555d5e43213c25`

Columns `bioguide`, `handle`, `account_type`, `status`, `stop_reason`, `pages`, `oldest_seen_utc`, `newest_seen_utc`, `posts_in_window`, `utc`.

### [data/study.json](data/study.json)

Recorded window, build date, selection parameters and filing cutoff. Study manifest, blind selector, final card stamps and matched replay report.

SHA-256 `a301461d7631ef9a76fb361c3bdef75a4599a7aaf03ebaec4d9f6598667d64f4`

Columns `timezone`, `window_start`, `window_end`, `published_build_date`, `pid_prefix`, `selection_seed`, `next_window_end`, `population_date`, `conduit_on_file_through`, `next_window_start`, `next_window_cutoff`, `batch_e_seed`, `batch_f_seed`, `cards_mode`, `harvest_done`, `batch_sent`, `coverage_decision`, `coverage_analysis`, `omitted_off_blind_emails`, `omitted_off_blind_street_addresses`, `card_build_dates`, `card_window_labels`, `batch_g_seed`.

## Expected outputs

### [expected/analysis_both/agreement.tsv](expected/analysis_both/agreement.tsv)

Per-field paired sample, raw agreement, Cohen's κ, weights and status. Frozen statistical output for the named period.

SHA-256 `794dddff51588a670cc29c8cdb5c8e225e27578b56669169405ceee170d77e03`

Columns `field`, `population`, `n`, `definition`, `raw_agreement`, `kappa`, `weighting`, `status`, `comparison`, `scope`, `kappa_type`, `all_raters_agreed`, `agreement_cohort`.

### [expected/analysis_both/agreement_confusion.tsv](expected/analysis_both/agreement_confusion.tsv)

Per-field paired label counts for every label pair and reported population. Frozen statistical output for the named period.

SHA-256 `f28136c028436789f7317b594b4d6dc1de4ae1e63a0d39fbc7b44212653e486a`

Columns `field`, `population`, `n`, `definition`, `coder_a`, `coder_b`, `count`, `comparison`, `scope`, `coder_c`, `agreement_cohort`.

### [expected/analysis_both/coded_posts.tsv](expected/analysis_both/coded_posts.tsv)

One row per selected post, joined to member and post IDs, with each code and consensus/either fields. Frozen statistical output for the named period.

SHA-256 `4f44f1e50b6d46dcac3e5cdf80a3e140caacb9246e4d62ffbde487e3ef9141d9`

Columns `pid`, `bioguide`, `name`, `handle`, `date`, `url`, `is_repost`, `repost_time_basis`, `time_utc`, `member_key`, `coder_a_about`, `coder_a_names_huang`, `coder_a_target`, `coder_a_stance_hn`, `coder_a_intensity`, `coder_a_stance_admin`, `coder_a_calls_for`, `coder_a_own_words`, `coder_a_confidence`, `coder_b_about`, `coder_b_names_huang`, `coder_b_target`, `coder_b_stance_hn`, `coder_b_intensity`, `coder_b_stance_admin`, `coder_b_calls_for`, `coder_b_own_words`, `coder_b_confidence`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `coder_c_about`, `coder_c_names_huang`, `coder_c_target`, `coder_c_stance_hn`, `coder_c_intensity`, `coder_c_stance_admin`, `coder_c_calls_for`, `coder_c_own_words`, `coder_c_confidence`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`.

### [expected/analysis_both/committee_rosters.tsv](expected/analysis_both/committee_rosters.tsv)

The assignments used by the models, including the two subcommittees' leaders. Frozen statistical output for the named period. Committee citations replace local filenames.

SHA-256 `a021e665005ff62f04e91f5dfb79e4231beb4f535ff14760b50b3cef959122df`

Columns `committee`, `bioguide`, `member`, `title`, `in_serving_cohort`, `source`.

### [expected/analysis_both/member_table.tsv](expected/analysis_both/member_table.tsv)

One row per serving member, with cohort, committee, account, posting, coding and money fields. Frozen statistical output for the named period.

SHA-256 `cf4b7fce59daafe2d0e0c26abd190d800820949af8a3246d815d39c3de6808c8`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/analysis_both/posted_by_group.tsv](expected/analysis_both/posted_by_group.tsv)

Critical-poster counts, group denominators and definition by coding mode. Frozen statistical output for the named period.

SHA-256 `9af1272e7bd05638f6a80732a096102e2f3a1efac08047de6edbfe9e8d0cfe13`

Columns `coding`, `group`, `n`, `members_with_post`, `share`, `definition`.

### [expected/analysis_both/results_corr.tsv](expected/analysis_both/results_corr.tsv)

Spearman ranks, permutation probabilities and definitions by coding mode, sample, exposure and outcome. Frozen statistical output for the named period.

SHA-256 `91f56f9e9930021dd214a2cce222884a172699e450878488aae61f52b61b71bd`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `rho`, `permutation_p`, `permutations`, `seed`, `status`, `definition`, `method`.

### [expected/analysis_both/results_crosstab.tsv](expected/analysis_both/results_crosstab.tsv)

Four employee-gift groups and outcomes, with member counts, shares, Wilson intervals and equal-proportion tests. Frozen statistical output for the named period.

SHA-256 `d9bd07dfa32e484ec7cc1840588afe9860c9d3766902dc95320606759b228032`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `group`, `members`, `cases`, `share`, `ci_low`, `ci_high`, `cohort_members`, `eligible_members`, `homogeneity_stat`, `homogeneity_df`, `homogeneity_p`, `homogeneity_method`, `homogeneity_status`.

### [expected/analysis_both/results_decomposition.tsv](expected/analysis_both/results_decomposition.tsv)

Subject and criticism posting rates with member-level and post-level denominators. Frozen statistical output for the named period.

SHA-256 `36fc3741abca27a66e24f13f52f11bc5a6a89cdf34fd80ecbd68a4ce12e69d17`

Columns `coding`, `variant`, `stratum`, `group`, `members`, `members_with_subject_post`, `share_with_subject_post`, `members_with_critical_post_given_subject`, `share_critical_given_subject`, `subject_posts`, `subject_posts_per_100_members`, `all_posts`, `all_posts_per_member`, `share_of_all_posts_on_subject`, `critical_subject_posts`, `critical_share_of_subject_posts`, `definition`.

### [expected/analysis_both/results_dose.tsv](expected/analysis_both/results_dose.tsv)

Gift tier sample, cases, shares, Wilson interval, means and trend test. Frozen statistical output for the named period.

SHA-256 `9ac230c603ea3bae7e86523d57cd300afb35a4e8a094cbadca4d889bb2aa10b3`

Columns `coding`, `variant`, `tier`, `n`, `cases`, `share`, `ci_low`, `ci_high`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `definition`, `method`, `outcome`, `coverage_variant`.

### [expected/analysis_both/results_groups_profile.tsv](expected/analysis_both/results_groups_profile.tsv)

Composition of the four groups by party, chamber, committee, geography, contribution amounts and posting volume. Frozen statistical output for the named period.

SHA-256 `a38a1b77c06ddc3eacd03aa701630ddc3063ca1db33ab75db87cdcced637802c`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `group`, `members`, `dimension`, `category`, `value`, `count`, `share`, `known_members`, `rank`.

### [expected/analysis_both/results_joint.tsv](expected/analysis_both/results_joint.tsv)

Crude and adjusted joint-company logistic models, including fitted interactions, contrasts and diagnostics. Frozen statistical output for the named period.

SHA-256 `d527a90b74d148f6b29f62fd51274941c49d7dee660748d97433d51b38949cb3`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `n`, `members_with_outcome`, `model`, `term`, `term_type`, `term_definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `omitted_covariates`, `log_coefficient`, `wald_p`, `log_likelihood`.

### [expected/analysis_both/results_mirror.tsv](expected/analysis_both/results_mirror.tsv)

Odds and correlation counterparts for the matched exposure and associated outcomes. Frozen statistical output for the named period.

SHA-256 `4a931c9d86bb2c0cecbce0d7763523f9ed1107fb8f87e272405a1793ef86618b`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `rho`, `permutation_p`, `permutations`, `seed`.

### [expected/analysis_both/results_models.tsv](expected/analysis_both/results_models.tsv)

Adjusted logistic and count-model coefficients, ratios, intervals, p values, diagnostics and statuses. Frozen statistical output for the named period.

SHA-256 `58bfbd648a94ea0d6d00411c98e1d16a0d64648305e3aa26837a19553f717b03`

Columns `coding`, `variant`, `specification`, `family`, `n`, `term`, `definition`, `ratio`, `ci_low`, `ci_high`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `method`, `dispersion_alpha`, `status`, `log_coefficient`, `wald_p`, `log_likelihood`, `outcome`, `total_outcome_posts`, `coverage_variant`.

### [expected/analysis_both/results_or.tsv](expected/analysis_both/results_or.tsv)

Odds ratios, contingency cells, Woolf intervals, Fisher tests and party stratification. Frozen statistical output for the named period.

SHA-256 `8cdd67e0cea16634259af45f82aa39d6914f8f810f966c16125be60274a956b3`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`.

### [expected/analysis_both/results_robust.tsv](expected/analysis_both/results_robust.tsv)

Odds, dose, rank and model results under each robustness restriction. Frozen statistical output for the named period.

SHA-256 `8e53832a61e9e2fd52fbd9260613251cb7a1c78b93231851c0e12e954eff4971`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `tier`, `cases`, `share`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `rho`, `permutation_p`, `permutations`, `seed`, `specification`, `family`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `term`, `dispersion_alpha`, `log_coefficient`, `ratio`, `wald_p`, `log_likelihood`, `coverage_variant`, `total_outcome_posts`.

### [expected/analysis_both/results_stratified.tsv](expected/analysis_both/results_stratified.tsv)

Within- and across-stratum odds ratios by each company's gifts, cells, intervals and heterogeneity tests. Frozen statistical output for the named period.

SHA-256 `ce66eb27bc27d8d8fa2d3edb818c9005aa767a3182826a18bd029184ad8507a4`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `exposure`, `other_company`, `other_company_gifts`, `estimate_type`, `n`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `informative_n`, `informative_other_gift_levels`, `heterogeneity_stat`, `heterogeneity_df`, `heterogeneity_p`, `heterogeneity_status`, `heterogeneity_method`.

### [expected/analysis_both/top_posters.tsv](expected/analysis_both/top_posters.tsv)

Highest post counts or summed intensity, with per-member metrics and gifts by channel. Frozen statistical output for the named period.

SHA-256 `1d4f455ab1203fef60c531a16a88a8531aa4230666bb4203f42e7a49a10e4db7`

Columns `coding`, `ranked_by`, `rank`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_both/who_posted.tsv](expected/analysis_both/who_posted.tsv)

Every qualifying member in each coding mode with post counts and cohort labels. Frozen statistical output for the named period.

SHA-256 `03af4956a80e16990b4f891ec214710ad1cf6ec7858b18b1e0d6d7acf02096c2`

Columns `coding`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_extra/subject_by_source.tsv](expected/analysis_extra/subject_by_source.tsv)

Consensus subject-posting comparison for every source in the mirror card, with four member counts, the odds ratio, its Woolf interval and two-sided Fisher p. [The subject-posting script](src/analysis/subject_by_source.py) uses the rebuilt member table and is run by [the reproducer](reproduce.py).

SHA-256 `3949fe58b6c868c0d83df098844b79355275142eb99b63933f3b68d0d97f792c`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`.

### [expected/analysis_report.md](expected/analysis_report.md)

Frozen analysis report including the exploratory results and limits. The statistical analysis report, with portable rerun commands.

SHA-256 `3d71a513a4568274fb992066d9296ad095a016d6b6249cdbc527493d69a73e56`

Free text.

### [expected/analysis_w1/agreement.tsv](expected/analysis_w1/agreement.tsv)

Per-field paired sample, raw agreement, Cohen's κ, weights and status. Frozen statistical output for the named period.

SHA-256 `338d0fb47211e24d967c880bf1c89b68e5c442cac4ea31cb917664f315fcbfb3`

Columns `field`, `population`, `n`, `definition`, `raw_agreement`, `kappa`, `weighting`, `status`, `comparison`, `scope`, `kappa_type`, `all_raters_agreed`, `agreement_cohort`.

### [expected/analysis_w1/agreement_confusion.tsv](expected/analysis_w1/agreement_confusion.tsv)

Per-field paired label counts for every label pair and reported population. Frozen statistical output for the named period.

SHA-256 `7a8317d10212cad4bbfdca918bb330253d966183aca31192b636b64a86949d18`

Columns `field`, `population`, `n`, `definition`, `coder_a`, `coder_b`, `count`, `comparison`, `scope`, `coder_c`, `agreement_cohort`.

### [expected/analysis_w1/coded_posts.tsv](expected/analysis_w1/coded_posts.tsv)

One row per selected post, joined to member and post IDs, with each code and consensus/either fields. Frozen statistical output for the named period.

SHA-256 `948a69361c9faabe3f0aa83b901515d1ffeb715e62f3bff498f95592862717f4`

Columns `pid`, `bioguide`, `name`, `handle`, `date`, `url`, `is_repost`, `repost_time_basis`, `time_utc`, `member_key`, `coder_a_about`, `coder_a_names_huang`, `coder_a_target`, `coder_a_stance_hn`, `coder_a_intensity`, `coder_a_stance_admin`, `coder_a_calls_for`, `coder_a_own_words`, `coder_a_confidence`, `coder_b_about`, `coder_b_names_huang`, `coder_b_target`, `coder_b_stance_hn`, `coder_b_intensity`, `coder_b_stance_admin`, `coder_b_calls_for`, `coder_b_own_words`, `coder_b_confidence`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `coder_c_about`, `coder_c_names_huang`, `coder_c_target`, `coder_c_stance_hn`, `coder_c_intensity`, `coder_c_stance_admin`, `coder_c_calls_for`, `coder_c_own_words`, `coder_c_confidence`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`.

### [expected/analysis_w1/committee_rosters.tsv](expected/analysis_w1/committee_rosters.tsv)

The assignments used by the models, including the two subcommittees' leaders. Frozen statistical output for the named period. Committee citations replace local filenames.

SHA-256 `a021e665005ff62f04e91f5dfb79e4231beb4f535ff14760b50b3cef959122df`

Columns `committee`, `bioguide`, `member`, `title`, `in_serving_cohort`, `source`.

### [expected/analysis_w1/member_table.tsv](expected/analysis_w1/member_table.tsv)

One row per serving member, with cohort, committee, account, posting, coding and money fields. Frozen statistical output for the named period.

SHA-256 `8f65af63265d94959fffcbda854ae400dac70204af110811c6ab83b3aee53db6`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/analysis_w1/posted_by_group.tsv](expected/analysis_w1/posted_by_group.tsv)

Critical-poster counts, group denominators and definition by coding mode. Frozen statistical output for the named period.

SHA-256 `453bc63a5be0e7be132bd9f28631744cc677a9044ed8334d3cb42a39c82af30e`

Columns `coding`, `group`, `n`, `members_with_post`, `share`, `definition`.

### [expected/analysis_w1/results_corr.tsv](expected/analysis_w1/results_corr.tsv)

Spearman ranks, permutation probabilities and definitions by coding mode, sample, exposure and outcome. Frozen statistical output for the named period.

SHA-256 `3d6feb3e4b36fedaba33d0cf8113032d100ed39891cbfa0d74bcc5b67dbbf1c0`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `rho`, `permutation_p`, `permutations`, `seed`, `status`, `definition`, `method`.

### [expected/analysis_w1/results_crosstab.tsv](expected/analysis_w1/results_crosstab.tsv)

Four employee-gift groups and outcomes, with member counts, shares, Wilson intervals and equal-proportion tests. Frozen statistical output for the named period.

SHA-256 `766398d39d91fd04d1adb55c3cc62088a1dbd1d4345557a418c54212afec459c`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `group`, `members`, `cases`, `share`, `ci_low`, `ci_high`, `cohort_members`, `eligible_members`, `homogeneity_stat`, `homogeneity_df`, `homogeneity_p`, `homogeneity_method`, `homogeneity_status`.

### [expected/analysis_w1/results_decomposition.tsv](expected/analysis_w1/results_decomposition.tsv)

Subject and criticism posting rates with member-level and post-level denominators. Frozen statistical output for the named period.

SHA-256 `66edc4c987d0e5f230a6c53146cd0798a7f0fd871dc4f1d6dac72cc2fbfedd24`

Columns `coding`, `variant`, `stratum`, `group`, `members`, `members_with_subject_post`, `share_with_subject_post`, `members_with_critical_post_given_subject`, `share_critical_given_subject`, `subject_posts`, `subject_posts_per_100_members`, `all_posts`, `all_posts_per_member`, `share_of_all_posts_on_subject`, `critical_subject_posts`, `critical_share_of_subject_posts`, `definition`.

### [expected/analysis_w1/results_dose.tsv](expected/analysis_w1/results_dose.tsv)

Gift tier sample, cases, shares, Wilson interval, means and trend test. Frozen statistical output for the named period.

SHA-256 `2c6e22a7b306ff966d61e8a97e400da0d350cae25df5fa66fc904cbafb2cb895`

Columns `coding`, `variant`, `tier`, `n`, `cases`, `share`, `ci_low`, `ci_high`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `definition`, `method`, `outcome`, `coverage_variant`.

### [expected/analysis_w1/results_groups_profile.tsv](expected/analysis_w1/results_groups_profile.tsv)

Composition of the four groups by party, chamber, committee, geography, contribution amounts and posting volume. Frozen statistical output for the named period.

SHA-256 `5583d723a8958d7883c3adfcfd97a340bbd49ea0f5e90b723e8a5f526b32b6b3`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `group`, `members`, `dimension`, `category`, `value`, `count`, `share`, `known_members`, `rank`.

### [expected/analysis_w1/results_joint.tsv](expected/analysis_w1/results_joint.tsv)

Crude and adjusted joint-company logistic models, including fitted interactions, contrasts and diagnostics. Frozen statistical output for the named period.

SHA-256 `95eb6ad2be4f5a1a498ec4448984ac850dbfaa355169d19eed4e8a8c5f270f03`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `n`, `members_with_outcome`, `model`, `term`, `term_type`, `term_definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `omitted_covariates`, `log_coefficient`, `wald_p`, `log_likelihood`.

### [expected/analysis_w1/results_mirror.tsv](expected/analysis_w1/results_mirror.tsv)

Odds and correlation counterparts for the matched exposure and associated outcomes. Frozen statistical output for the named period.

SHA-256 `a85b4b71ec13525009e27f9e3afea90c4b5e0b0f01268521cb8d2e59b8d28941`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `rho`, `permutation_p`, `permutations`, `seed`.

### [expected/analysis_w1/results_models.tsv](expected/analysis_w1/results_models.tsv)

Adjusted logistic and count-model coefficients, ratios, intervals, p values, diagnostics and statuses. Frozen statistical output for the named period.

SHA-256 `52d5a2c6fedb6d04c0186969b52e6a4bbb46157c9ff360e6c770593b0fe1388f`

Columns `coding`, `variant`, `specification`, `family`, `n`, `term`, `definition`, `ratio`, `ci_low`, `ci_high`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `method`, `dispersion_alpha`, `status`, `log_coefficient`, `wald_p`, `log_likelihood`, `outcome`, `total_outcome_posts`, `coverage_variant`.

### [expected/analysis_w1/results_or.tsv](expected/analysis_w1/results_or.tsv)

Odds ratios, contingency cells, Woolf intervals, Fisher tests and party stratification. Frozen statistical output for the named period.

SHA-256 `2b33ea7a36ce1fd575aa06446142cc19ba03295870ed60343553e8f0c042beb0`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`.

### [expected/analysis_w1/results_robust.tsv](expected/analysis_w1/results_robust.tsv)

Odds, dose, rank and model results under each robustness restriction. Frozen statistical output for the named period.

SHA-256 `cd3572635c762923fe252c07fe66d7b1ff2ebca8a0acf784e74300dd59ffb18e`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `tier`, `cases`, `share`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `rho`, `permutation_p`, `permutations`, `seed`, `specification`, `family`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `term`, `dispersion_alpha`, `log_coefficient`, `ratio`, `wald_p`, `log_likelihood`, `coverage_variant`, `total_outcome_posts`.

### [expected/analysis_w1/results_stratified.tsv](expected/analysis_w1/results_stratified.tsv)

Within- and across-stratum odds ratios by each company's gifts, cells, intervals and heterogeneity tests. Frozen statistical output for the named period.

SHA-256 `ec3750852de37b2a966981c1f43e06f7f74a6516dd7d4936e51e49ce7756146a`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `exposure`, `other_company`, `other_company_gifts`, `estimate_type`, `n`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `informative_n`, `informative_other_gift_levels`, `heterogeneity_stat`, `heterogeneity_df`, `heterogeneity_p`, `heterogeneity_status`, `heterogeneity_method`.

### [expected/analysis_w1/top_posters.tsv](expected/analysis_w1/top_posters.tsv)

Highest post counts or summed intensity, with per-member metrics and gifts by channel. Frozen statistical output for the named period.

SHA-256 `62491287903ff8c614a6ac2cec0d67b34d2b54e0a8931a9bef1176e0da447b82`

Columns `coding`, `ranked_by`, `rank`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_w1/who_posted.tsv](expected/analysis_w1/who_posted.tsv)

Every qualifying member in each coding mode with post counts and cohort labels. Frozen statistical output for the named period.

SHA-256 `4a3757b7a5b1cd94a6abe2e023bf2e0b151d7acce40a59eea492eb9acae1b027`

Columns `coding`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_w2/agreement.tsv](expected/analysis_w2/agreement.tsv)

Per-field paired sample, raw agreement, Cohen's κ, weights and status. Frozen statistical output for the named period.

SHA-256 `e6870450768ce9b6e471452d9b7383db42cb97de0c75b7e5b71c1b7736fd1b7e`

Columns `field`, `population`, `n`, `definition`, `raw_agreement`, `kappa`, `weighting`, `status`, `comparison`, `scope`, `kappa_type`, `all_raters_agreed`, `agreement_cohort`.

### [expected/analysis_w2/agreement_confusion.tsv](expected/analysis_w2/agreement_confusion.tsv)

Per-field paired label counts for every label pair and reported population. Frozen statistical output for the named period.

SHA-256 `a5d2e7d57c8c41c1fac8402ef9f3d52b155c04f5e0c8216616013c518216f8df`

Columns `field`, `population`, `n`, `definition`, `coder_a`, `coder_b`, `count`, `comparison`, `scope`, `coder_c`, `agreement_cohort`.

### [expected/analysis_w2/coded_posts.tsv](expected/analysis_w2/coded_posts.tsv)

One row per selected post, joined to member and post IDs, with each code and consensus/either fields. Frozen statistical output for the named period.

SHA-256 `a69b7a2331009f3881ee1d3c88444075333098b5999b33e2f49f344a2743821b`

Columns `pid`, `bioguide`, `name`, `handle`, `date`, `url`, `is_repost`, `repost_time_basis`, `time_utc`, `member_key`, `coder_a_about`, `coder_a_names_huang`, `coder_a_target`, `coder_a_stance_hn`, `coder_a_intensity`, `coder_a_stance_admin`, `coder_a_calls_for`, `coder_a_own_words`, `coder_a_confidence`, `coder_b_about`, `coder_b_names_huang`, `coder_b_target`, `coder_b_stance_hn`, `coder_b_intensity`, `coder_b_stance_admin`, `coder_b_calls_for`, `coder_b_own_words`, `coder_b_confidence`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `coder_c_about`, `coder_c_names_huang`, `coder_c_target`, `coder_c_stance_hn`, `coder_c_intensity`, `coder_c_stance_admin`, `coder_c_calls_for`, `coder_c_own_words`, `coder_c_confidence`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`.

### [expected/analysis_w2/committee_rosters.tsv](expected/analysis_w2/committee_rosters.tsv)

The assignments used by the models, including the two subcommittees' leaders. Frozen statistical output for the named period. Committee citations replace local filenames.

SHA-256 `a021e665005ff62f04e91f5dfb79e4231beb4f535ff14760b50b3cef959122df`

Columns `committee`, `bioguide`, `member`, `title`, `in_serving_cohort`, `source`.

### [expected/analysis_w2/member_table.tsv](expected/analysis_w2/member_table.tsv)

One row per serving member, with cohort, committee, account, posting, coding and money fields. Frozen statistical output for the named period.

SHA-256 `a3ab907092a3b7991a62b4e11c0a8917af6bf5e5b77531129285a63b62de2bba`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/analysis_w2/posted_by_group.tsv](expected/analysis_w2/posted_by_group.tsv)

Critical-poster counts, group denominators and definition by coding mode. Frozen statistical output for the named period.

SHA-256 `9bd6485f99c11083b7a93a62ef32721a6759bc459bac19c1e1b9b282e6a5e2ab`

Columns `coding`, `group`, `n`, `members_with_post`, `share`, `definition`.

### [expected/analysis_w2/results_corr.tsv](expected/analysis_w2/results_corr.tsv)

Spearman ranks, permutation probabilities and definitions by coding mode, sample, exposure and outcome. Frozen statistical output for the named period.

SHA-256 `4d6aabd7bfac69521badd4cfc2f327bf540f4e98a09bd5f66c18541740544b98`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `rho`, `permutation_p`, `permutations`, `seed`, `status`, `definition`, `method`.

### [expected/analysis_w2/results_crosstab.tsv](expected/analysis_w2/results_crosstab.tsv)

Four employee-gift groups and outcomes, with member counts, shares, Wilson intervals and equal-proportion tests. Frozen statistical output for the named period.

SHA-256 `dd7cb077608cfd18d96bc7d873afb5d337682352f8d23175a61c495fbcdfd70e`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `group`, `members`, `cases`, `share`, `ci_low`, `ci_high`, `cohort_members`, `eligible_members`, `homogeneity_stat`, `homogeneity_df`, `homogeneity_p`, `homogeneity_method`, `homogeneity_status`.

### [expected/analysis_w2/results_decomposition.tsv](expected/analysis_w2/results_decomposition.tsv)

Subject and criticism posting rates with member-level and post-level denominators. Frozen statistical output for the named period.

SHA-256 `f2d98b2f19c4d166177b058fae0113c5f39e969b865c32c2c0770d2a47324da6`

Columns `coding`, `variant`, `stratum`, `group`, `members`, `members_with_subject_post`, `share_with_subject_post`, `members_with_critical_post_given_subject`, `share_critical_given_subject`, `subject_posts`, `subject_posts_per_100_members`, `all_posts`, `all_posts_per_member`, `share_of_all_posts_on_subject`, `critical_subject_posts`, `critical_share_of_subject_posts`, `definition`.

### [expected/analysis_w2/results_dose.tsv](expected/analysis_w2/results_dose.tsv)

Gift tier sample, cases, shares, Wilson interval, means and trend test. Frozen statistical output for the named period.

SHA-256 `1f9340c7e4f9eb9203b8db22cfe05b8dd887d3b53e50e4c9853cce629143a6b6`

Columns `coding`, `variant`, `tier`, `n`, `cases`, `share`, `ci_low`, `ci_high`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `definition`, `method`, `outcome`, `coverage_variant`.

### [expected/analysis_w2/results_groups_profile.tsv](expected/analysis_w2/results_groups_profile.tsv)

Composition of the four groups by party, chamber, committee, geography, contribution amounts and posting volume. Frozen statistical output for the named period.

SHA-256 `4151d5cd275581feb012084744fcf3758fcef89e5dd8bba1a5581158426487cf`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `group`, `members`, `dimension`, `category`, `value`, `count`, `share`, `known_members`, `rank`.

### [expected/analysis_w2/results_joint.tsv](expected/analysis_w2/results_joint.tsv)

Crude and adjusted joint-company logistic models, including fitted interactions, contrasts and diagnostics. Frozen statistical output for the named period.

SHA-256 `414d4cf53ead2bfa8db4596e9982196e5be696566ccc641c845ca22034fdee4d`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `n`, `members_with_outcome`, `model`, `term`, `term_type`, `term_definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `omitted_covariates`, `log_coefficient`, `wald_p`, `log_likelihood`.

### [expected/analysis_w2/results_mirror.tsv](expected/analysis_w2/results_mirror.tsv)

Odds and correlation counterparts for the matched exposure and associated outcomes. Frozen statistical output for the named period.

SHA-256 `e486c2d7e8f8aebeb84236ece9b8114f9478087a34b7616a95b9ff7c1b0560ea`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `rho`, `permutation_p`, `permutations`, `seed`.

### [expected/analysis_w2/results_models.tsv](expected/analysis_w2/results_models.tsv)

Adjusted logistic and count-model coefficients, ratios, intervals, p values, diagnostics and statuses. Frozen statistical output for the named period.

SHA-256 `50b58d74405a9f6da32c434a09ec701b05513d73bfe2b9bec06e71201824cf71`

Columns `coding`, `variant`, `specification`, `family`, `n`, `term`, `definition`, `ratio`, `ci_low`, `ci_high`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `method`, `dispersion_alpha`, `status`, `log_coefficient`, `wald_p`, `log_likelihood`, `outcome`, `total_outcome_posts`, `coverage_variant`.

### [expected/analysis_w2/results_or.tsv](expected/analysis_w2/results_or.tsv)

Odds ratios, contingency cells, Woolf intervals, Fisher tests and party stratification. Frozen statistical output for the named period.

SHA-256 `5e6275d5607c9df35260fb83bf7b4d9f0fe521e26b93e67e1859ef1bbf232ec3`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`.

### [expected/analysis_w2/results_robust.tsv](expected/analysis_w2/results_robust.tsv)

Odds, dose, rank and model results under each robustness restriction. Frozen statistical output for the named period.

SHA-256 `fcf2a8fcb000a58fb6d24b72edf42a494cd378efc3dc03bcce8621835fbe938a`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `tier`, `cases`, `share`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `rho`, `permutation_p`, `permutations`, `seed`, `specification`, `family`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `term`, `dispersion_alpha`, `log_coefficient`, `ratio`, `wald_p`, `log_likelihood`, `coverage_variant`, `total_outcome_posts`.

### [expected/analysis_w2/results_stratified.tsv](expected/analysis_w2/results_stratified.tsv)

Within- and across-stratum odds ratios by each company's gifts, cells, intervals and heterogeneity tests. Frozen statistical output for the named period.

SHA-256 `5778866d9d51614c38abb3ffa9a05f947872afcc587f0e2261aeb7214735eb70`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `exposure`, `other_company`, `other_company_gifts`, `estimate_type`, `n`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `informative_n`, `informative_other_gift_levels`, `heterogeneity_stat`, `heterogeneity_df`, `heterogeneity_p`, `heterogeneity_status`, `heterogeneity_method`.

### [expected/analysis_w2/top_posters.tsv](expected/analysis_w2/top_posters.tsv)

Highest post counts or summed intensity, with per-member metrics and gifts by channel. Frozen statistical output for the named period.

SHA-256 `d289c7efbd97b96b80dbaf26cbe63db57f75b2db50cf1e4ca23fa05b8496649b`

Columns `coding`, `ranked_by`, `rank`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_w2/who_posted.tsv](expected/analysis_w2/who_posted.tsv)

Every qualifying member in each coding mode with post counts and cohort labels. Frozen statistical output for the named period.

SHA-256 `531b6cb12c53cd45a902fd2485422765f7bd97a501d6322c6ed2ecb2bce56a89`

Columns `coding`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/author_posts_in_collection.tsv](expected/author_posts_in_collection.tsv)

Collected posts that quote or repost the study author's posts, with the recorded post text and each reader's codes where available. The all-posts exports, supplemental quote text and four blind selections. The outcome flag tests removing each post on its own in all primary analyses.

SHA-256 `5f139fb13f80c8fcf94aee3792466c9d90efb493ad2164d681109267b435ebe0`

Columns `window`, `member`, `bioguide`, `handle`, `account_type`, `date`, `status_url`, `kind`, `author_handle`, `author_status_url`, `own_text`, `pid`, `coder_a_about`, `coder_a_stance_hn`, `coder_a_intensity`, `coder_b_about`, `coder_b_stance_hn`, `coder_b_intensity`, `coder_c_about`, `coder_c_stance_hn`, `coder_c_intensity`, `consensus_about`, `consensus_critical_hostile`, `member_outcome_changes_if_set_aside`.

### [expected/author_posts_sensitivity.tsv](expected/author_posts_sensitivity.tsv)

Number of changed contingency cells in the headline table and post tallies before and after setting aside all listed posts. One row per primary analysis. Collected posts count the full exports. Other tallies use the analysis cohort. Changes subtract the original count from the count after setting aside the posts.

SHA-256 `800a1ae072e974ffc9ca0ec4fcf7692a19f8e1f4cc580718dec48d2fbe34da78`

Columns `analysis`, `headline_cells_changed`, `collected_posts_before`, `collected_posts_after`, `collected_posts_change`, `selected_posts_before`, `selected_posts_after`, `selected_posts_change`, `posts_all_before`, `posts_all_after`, `posts_all_change`, `posts_original_before`, `posts_original_after`, `posts_original_change`, `posts_reposts_before`, `posts_reposts_after`, `posts_reposts_change`, `subject_posts_before`, `subject_posts_after`, `subject_posts_change`, `neutral_subject_posts_before`, `neutral_subject_posts_after`, `neutral_subject_posts_change`, `critical_subject_posts_before`, `critical_subject_posts_after`, `critical_subject_posts_change`.

### [expected/cards/both/a/cards_text.tsv](expected/cards/both/a/cards_text.tsv)

Visible strings per card and page element. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `b154a902ae35737d1b7bd7ed981ec70bd3e3483c3be389568d36530b76c1f7d6`

Columns `view`, `element`, `text`.

### [expected/cards/both/a/numbers.tsv](expected/cards/both/a/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `7876bc65d606e008a302cf6bf56a6f1f2ff697d1ca5245f1613649fbeba6d67e`

Columns `id`, `view`, `value as printed`, `raw value`, `source file`, `selector or formula`.

### [expected/cards/both/c/cards_text.tsv](expected/cards/both/c/cards_text.tsv)

Visible strings per card and page element. Final draft names, ranks and dates card builder. Static design facts use public design labels.

SHA-256 `46d89d048f2bac6b2fb07fe8785abfab9763a41fb05121362256c79fbe4492ad`

Columns `view`, `element`, `text`.

### [expected/cards/both/c/numbers.tsv](expected/cards/both/c/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft names, ranks and dates card builder. Static design facts use public design labels. Canonical public event URLs replace local filenames.

SHA-256 `f08d99c14d10a9507ee94a4f7de660a722a545fb6e462e1488297d6d5a4e7bcf`

Columns `id`, `view`, `value`, `raw_value`, `source_file`, `selector_or_formula`.

### [expected/cards/both/d/cards_text.tsv](expected/cards/both/d/cards_text.tsv)

Visible strings per card and page element. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `e5a01b87c3a26166a77448cfd171ae8746f10db6280481452ececfc388ab1241`

Columns `view`, `element`, `text`.

### [expected/cards/both/d/derived.tsv](expected/cards/both/d/derived.tsv)

Member and post denominator decompositions and additional comparison calculations for the cards. Released card builder calculation table.

SHA-256 `b0a2fd92510e2cf56aade5d602053dc18cc678d61596dcfec26b3b244d8fd46b`

Columns `view`, `measure`, `group`, `k`, `n`, `value`, `interval`, `formula`.

### [expected/cards/both/d/numbers.tsv](expected/cards/both/d/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `3fe3750936b7fe0ea68afee41ef93a4212f821bd2458d4de3eed07858877e1fd`

Columns `id`, `view`, `printed`, `raw`, `source_file`, `selector_or_formula`, `format`.

### [expected/cards/window1/a/cards_text.tsv](expected/cards/window1/a/cards_text.tsv)

Visible strings per card and page element. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `09639e4c175ba88a44df0ace08c94a7b3e65063a13d7c0800a376773fd6afe07`

Columns `view`, `element`, `text`.

### [expected/cards/window1/a/numbers.tsv](expected/cards/window1/a/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `f1602839752c89cd8506d79160714dc45ccf376a5031151ccf7846e90ab2b818`

Columns `id`, `view`, `value as printed`, `raw value`, `source file`, `selector or formula`.

### [expected/cards/window1/c/cards_text.tsv](expected/cards/window1/c/cards_text.tsv)

Visible strings per card and page element. Final draft names, ranks and dates card builder. Static design facts use public design labels.

SHA-256 `58d5ed77ad32f72197b40816d8b49feeac9edf581358bbb1377b4855a55e960d`

Columns `view`, `element`, `text`.

### [expected/cards/window1/c/numbers.tsv](expected/cards/window1/c/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft names, ranks and dates card builder. Static design facts use public design labels. Canonical public event URLs replace local filenames.

SHA-256 `745c041ec4c626e0621151cb770a332d983ce9639d1ab008269473f1882808d6`

Columns `id`, `view`, `value`, `raw_value`, `source_file`, `selector_or_formula`.

### [expected/cards/window1/d/cards_text.tsv](expected/cards/window1/d/cards_text.tsv)

Visible strings per card and page element. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `78ba223fd453ab23dfc3340cf6a5628f4e01a2b018f89f0f972d6e9657050e1d`

Columns `view`, `element`, `text`.

### [expected/cards/window1/d/derived.tsv](expected/cards/window1/d/derived.tsv)

Member and post denominator decompositions and additional comparison calculations for the cards. Released card builder calculation table.

SHA-256 `3657e606318baffe4c90f06e051fd3207c7f83f47532addc4526943639cfc6fe`

Columns `view`, `measure`, `group`, `k`, `n`, `value`, `interval`, `formula`.

### [expected/cards/window1/d/numbers.tsv](expected/cards/window1/d/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `dc9bca86ccd29c4cd9459e0c44efe9b07ded4fff02bfb21e188cb4d7ab3f24df`

Columns `id`, `view`, `printed`, `raw`, `source_file`, `selector_or_formula`, `format`.

### [expected/cards/window2/a/cards_text.tsv](expected/cards/window2/a/cards_text.tsv)

Visible strings per card and page element. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `8bd82def27cd6c54da4b58fccbe1f4e93e0a718327e2153a46e29cfb17233d2f`

Columns `view`, `element`, `text`.

### [expected/cards/window2/a/numbers.tsv](expected/cards/window2/a/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `0314e93d26f54ca6e80e68a481436be9d443ffd08b5f87908d18b1a8a7376165`

Columns `id`, `view`, `value as printed`, `raw value`, `source file`, `selector or formula`.

### [expected/cards/window2/c/cards_text.tsv](expected/cards/window2/c/cards_text.tsv)

Visible strings per card and page element. Final draft names, ranks and dates card builder. Static design facts use public design labels.

SHA-256 `584a9880036c6b66d250063910aa19c26e9306c54abdc27b9ecf2c572674edcc`

Columns `view`, `element`, `text`.

### [expected/cards/window2/c/numbers.tsv](expected/cards/window2/c/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft names, ranks and dates card builder. Static design facts use public design labels. Canonical public event URLs replace local filenames.

SHA-256 `2316b876df254e3b0ea6ac81e431857f6a5f31744f2c0c60e0ff5985434cb3da`

Columns `id`, `view`, `value`, `raw_value`, `source_file`, `selector_or_formula`.

### [expected/cards/window2/d/cards_text.tsv](expected/cards/window2/d/cards_text.tsv)

Visible strings per card and page element. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `4903ecf230b780f6d5360f1ed5a89d98de37432d87194f1d8a40d3625461d581`

Columns `view`, `element`, `text`.

### [expected/cards/window2/d/derived.tsv](expected/cards/window2/d/derived.tsv)

Member and post denominator decompositions and additional comparison calculations for the cards. Released card builder calculation table.

SHA-256 `a37921edc8c7b59cb507292a239618409964a4fffaea7e37e3d1418a476cec30`

Columns `view`, `measure`, `group`, `k`, `n`, `value`, `interval`, `formula`.

### [expected/cards/window2/d/numbers.tsv](expected/cards/window2/d/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `489495cd63cbd8a0c960d5a794b32fbc7d60501c85b5d43f5388a5cec3feb7cb`

Columns `id`, `view`, `printed`, `raw`, `source_file`, `selector_or_formula`, `format`.

### [expected/controls/results_controls_dose.tsv](expected/controls/results_controls_dose.tsv)

Dollars by tier, outcome counts, Wilson intervals and trend tests for the selected dose comparison. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `5c89625cf37ce4e5fe142d1a04734499772d43dcef679990544fcb2ee6fc2470`

Columns `window`, `coding`, `exposure`, `outcome`, `scheme`, `tier`, `bound_usd`, `n`, `cases`, `share`, `ci_low`, `ci_high`, `trend_z`, `trend_p`.

### [expected/controls/results_controls_groups.tsv](expected/controls/results_controls_groups.tsv)

Exposure overlap groups and within-group subject and criticism comparisons. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `cd723af1a694ae675de0b7210aaf3c602dd1da831989ef26f24b0b0d6e304678`

Columns `window`, `section`, `comparison`, `anthropic`, `nvidia`, `tech_other`, `members`, `subject_cases`, `subject_share`, `criticism_cases`, `criticism_share`, `subject_exposed_share`, `subject_unexposed_share`, `subject_exposed_case`, `subject_exposed_noncase`, `subject_unexposed_case`, `subject_unexposed_noncase`, `subject_odds_ratio`, `subject_ci_low`, `subject_ci_high`, `subject_fisher_p`, `subject_status`, `criticism_exposed_share`, `criticism_unexposed_share`, `criticism_exposed_case`, `criticism_exposed_noncase`, `criticism_unexposed_case`, `criticism_unexposed_noncase`, `criticism_odds_ratio`, `criticism_ci_low`, `criticism_ci_high`, `criticism_fisher_p`, `criticism_status`.

### [expected/controls/results_controls_models.tsv](expected/controls/results_controls_models.tsv)

Crude and adjusted logistic estimates by outcome and term, with model size, sparsity notes and omitted covariates. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `ed1acc1dee477d40701c9fe37f376b258b6e3d522b591717851b1f54ae9ca0a6`

Columns `window`, `coding`, `outcome`, `model`, `term`, `odds_ratio`, `ci_low`, `ci_high`, `wald_p`, `log_coefficient`, `n`, `events`, `parameters`, `events_or_nonevents_per_parameter`, `method`, `status`, `sparsity_note`, `omitted_terms`, `fundraising_tercile_upper_limits`.

### [expected/controls/results_controls_or.tsv](expected/controls/results_controls_or.tsv)

Unadjusted odds, contingency cells, intervals and p values for the named exposures. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `2ed5968da2e8469856c4f28d5c0f810502bd41724f8ffd9d9a6b8aa663a49670`

Columns `window`, `coding`, `exposure`, `outcome`, `direction`, `population`, `exposed_in_population`, `n`, `exposed_share`, `unexposed_share`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`.

### [expected/controls/results_fundraising_terciles.tsv](expected/controls/results_fundraising_terciles.tsv)

Member counts and outcome shares at the fundraising tercile cutoffs. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `8b034f91012b9ce01b25d33c3d409cdf2ead630f089d50cb0a69b8041a7947b1`

Columns `window`, `tier`, `members`, `subject_cases`, `subject_share`, `criticism_cases`, `criticism_share`, `lower_cutoff`, `upper_cutoff`.

### [expected/controls_report.md](expected/controls_report.md)

Report on the employee-gift and fundraising controls, with study limits. The completed statistical report, with portable source links and rerun instructions.

SHA-256 `72e8a0c31920395dcac8aee796e73e6016d50d9d2bc6e816d444b2d12d36214b`

Free text.

### [expected/coverage_balance.tsv](expected/coverage_balance.tsv)

Composition of covered and uncovered members under each coverage rule. Rebuilt from coverage by member, chamber, party and frozen employee gift exposure.

SHA-256 `c9957bc7c7d061eeae8be0e0a62b78e68d8ef0d2bdb30328910a18c636d4d982`

Columns `definition`, `coverage`, `dimension`, `category`, `members`, `cohort_members`, `share`.

### [expected/coverage_counts.tsv](expected/coverage_counts.tsv)

Coverage counts and excluded members for the primary rule and the four named sensitivity variants. Member coverage independently recounted from the register, paired walks, alias ruling and previous cohort.

SHA-256 `f076718ee48f6a4bbbab741bd861dc8ff047022b7d7fbb37b53740c49755ed80`

Columns `rule`, `variant`, `coverage_table`, `raw_register_and_walks`, `excluded`.

### [expected/coverage_members.tsv](expected/coverage_members.tsv)

Analysis coverage by member, including accepted accounts, finished passes and incomplete-handle reasons. Rebuilt from the register, final walk receipts and post identities using the analysis rule.

SHA-256 `a1cb1e71a7653fe61eac09514e8ba0a9c63db527dfc242beffc278c69adfd719`

Columns `bioguide`, `name`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `target_handles`, `target_handles_finished`, `every_target_handle_finished`, `uncovered_reason`, `every_target_account_finished`, `ruled_aliases`, `previous_release_member`.

### [expected/sensitivity_members/analysis-both/accepted register handles without alias clause.tsv](expected/sensitivity_members/analysis-both/accepted%20register%20handles%20without%20alias%20clause.tsv)

Member-level figures for one coverage sensitivity in the hearing week or in both windows. Rebuilt with the same coding and study definitions using the cohort identified in the filename.

SHA-256 `dafcb643d3c8651141c2f283259bf1b0f5eae9da6eee3ad102439bdc4d83e380`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/sensitivity_members/analysis-both/every register handle finished.tsv](expected/sensitivity_members/analysis-both/every%20register%20handle%20finished.tsv)

Member-level figures for one coverage sensitivity in the hearing week or in both windows. Rebuilt with the same coding and study definitions using the cohort identified in the filename.

SHA-256 `05abd407a25fb4d96b57c451a2f9fb0512b73913b881bb11fd79b94f765d8681`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/sensitivity_members/analysis-both/previous release members with updated posts.tsv](expected/sensitivity_members/analysis-both/previous%20release%20members%20with%20updated%20posts.tsv)

Member-level figures for one coverage sensitivity in the hearing week or in both windows. Rebuilt with the same coding and study definitions using the cohort identified in the filename.

SHA-256 `387feaab6c65c82d31f4e6f8ccfad2ee98def6fac8daac0ffbc9477b05b08db5`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/sensitivity_members/analysis-w2/accepted register handles without alias clause.tsv](expected/sensitivity_members/analysis-w2/accepted%20register%20handles%20without%20alias%20clause.tsv)

Member-level figures for one coverage sensitivity in the hearing week or in both windows. Rebuilt with the same coding and study definitions using the cohort identified in the filename.

SHA-256 `9927ac209375138c7be449ac0b28232bc9c525dbc9f60aaed84b7a554591ac1b`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/sensitivity_members/analysis-w2/every register handle finished.tsv](expected/sensitivity_members/analysis-w2/every%20register%20handle%20finished.tsv)

Member-level figures for one coverage sensitivity in the hearing week or in both windows. Rebuilt with the same coding and study definitions using the cohort identified in the filename.

SHA-256 `5be778ecbed85890898c3aec1b29dc0c992753ed9975ef316b9454ccc13d1a83`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/sensitivity_members/analysis-w2/previous release members with updated posts.tsv](expected/sensitivity_members/analysis-w2/previous%20release%20members%20with%20updated%20posts.tsv)

Member-level figures for one coverage sensitivity in the hearing week or in both windows. Rebuilt with the same coding and study definitions using the cohort identified in the filename.

SHA-256 `38552fd31d7529f6e75677069fb79a74b6a4a093c0f9175bfad2d1aff776d5b5`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/third_reader.tsv](expected/third_reader.tsv)

Binary criticism vote counts for the third-read sensitivity. Derived from all three code files in the release. The primary analysis remains A/B.

SHA-256 `4bc5a148e1dd8f0d9c67a26642f4368e38544bcfd728480b2514c70c06e4626e`

Columns `measure`, `count`.

## Disclosure script

### [src/analysis/author_posts_in_collection.py](src/analysis/author_posts_in_collection.py)

Rebuilds the two disclosure tables. SHA-256 `55c2861a0c8e45632f5c2be05a6abe082bae141db6a101356ec1b5ad60e86ca6`
