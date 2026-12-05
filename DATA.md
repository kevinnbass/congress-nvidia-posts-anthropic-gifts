# Data dictionary

These files freeze the first window, the hearing-week window and the pooled analysis. Read TSV and CSV tables using a delimited-file reader with quoting and embedded line breaks enabled. Blank means absent, unavailable or unestimated as defined for the column. Booleans are generally `yes` and `no`. Dollar fields use US dollars unless the label specifies another quantity. Each entry gives the file's SHA-256 and columns in order. The root manifest covers the entire release. [Methods](METHODS.md) · [Agent instructions](AGENTS.md)

## Keys, text and filing fields

- **Membership.** `bioguide` identifies the member. `member_key` is the local-to-the-data race and card key used to bind money to members. Party uses D, R or I. `seat` and `district` are from the collection roster. `x_official` and `x_official_id` are public account identifiers. `source` in the committee file records the published roster reference. `in_serving_cohort` is the flag used when making committee indicators.
- **Accounts.** `handle` is as recorded, including a leading at-sign if present. `user_id` is the platform's account ID. `decision` gives the original collected, rejected or unreachable status. `source` and `second_source` identify account discovery or verification methods. `posts_in_window` is the number in the source account register and can differ from the final joined table.
- **Posts.** `date` is a Chicago calendar day, `time_utc` the source timestamp, and `status_id` the numeric part of the public `url`. A pure repost can use the original post's ID and timestamp. When the collected row has a distinct member status URL, `original_url` can preserve the original ID. `is_repost`, `self_repost` and `is_reply` are recorded flags. `repost_time_basis=position` flags a repost with inferred in-window placement and no reliable share day. `topics` is a semicolon-separated screen result. `topic_basis` describes the screen source, such as keywords or context. `parent_*`, `quoted_url` and `link_urls` give available public context. The author fields identify public accounts. The analysis uses the codebook labels as its stance measures.
- **Post text.** `text` is the collector's source text, including appended X Article text where present. `quoted_text` is the quoted content, `parent_text` is saved reply context, `article_text` is the article extract alone and `card_*` are link preview fields. SHA-256 of each of these six original UTF-8 field values is kept for every all-posts row. The first window has 2,109 retained text rows including all topic-file rows and the selector-pattern and blind-file union, and 40,533 rows with these text fields emptied. One contact email and two street addresses outside the blind selection are omitted. Their original field hashes remain. The second window has 948 retained text rows and 7,900 rows with text emptied under the same rule. Access credential query fields in expanded links were omitted. The full-text comparisons in the blind selections are byte-for-byte. Public links and status IDs are retained.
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

### [data/posts/window2/batch_e_topic_order.tsv](data/posts/window2/batch_e_topic_order.tsv)

Identity and ordering of topic rows in the earlier second-window snapshot. First collection round. The selection tool takes the full post fields for these identities from the final export.

SHA-256 `6edbc5371d7a577f4812f5da61c7d519ef77744713e8c46ddd48c60f0770d54d`

Columns `bioguide`, `handle`, `url`, `date`, `is_repost`.

### [data/posts/window2/coverage_members.tsv](data/posts/window2/coverage_members.tsv)

Harvest member coverage using every register row, plus official-handle status. Final two-round harvest aggregation by member.

SHA-256 `d8c6c6b06c561b97bba8696cbd41e5bbb6a04fe97277dd7908de1fb4a22c72c1`

Columns `bioguide`, `name`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`.

### [data/posts/window2/coverage_target.tsv](data/posts/window2/coverage_target.tsv)

Frozen analysis coverage by member under the accepted-account rule and the sensitivity rules. Statistical analysis from the final walk ledger. The offline command recalculates this table.

SHA-256 `65d0688b2da49bd98b40009edfaf3e1f6c5afc6471a86adc19c2042dff55e902`

Columns `bioguide`, `name`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `target_handles`, `target_handles_finished`, `every_target_handle_finished`, `uncovered_reason`.

### [data/posts/window2/overlap_differences.tsv](data/posts/window2/overlap_differences.tsv)

Status ID matches and one-sided IDs in the overlap sample. Final two-round harvest comparison with the first-window snapshot.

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

### [data/posts/window2/posts.tsv](data/posts/window2/posts.tsv)

Second-window topic-screened post rows, in selector input order. Final two-round harvest topic export with the fields used by selection and analysis.

SHA-256 `af08e86e0b6157b0985b79fc0fc1f084bb930213fe41cbb6adaedf3ea21bda6a`

Columns `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `text`, `topics`, `topic_basis`, `is_repost`, `self_repost`.

### [data/posts/window2/posts_all.tsv](data/posts/window2/posts_all.tsv)

All second-window post identities, selectively retained text and original field hashes. Final two-round harvest all-post export. The same text selection and hashing rule as the first window is applied.

SHA-256 `c321753e178277ad39f3e16ccdc688d3e36d6e53d2e065fc6eda8ee4bdd67849`

Columns `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `text`, `topics`, `topic_basis`, `is_repost`, `self_repost`, `time_utc`, `original_url`, `quoted_text`, `quoted_url`, `link_urls`, `is_reply`, `repost_time_basis`, `card_title`, `card_description`, `article_text`, `parent_url`, `parent_author`, `parent_text`, `parent_fetch`, `status_id`, `text_retained`, `text_sha256`, `quoted_text_sha256`, `parent_text_sha256`, `article_text_sha256`, `card_title_sha256`, `card_description_sha256`.

### [data/posts/window2/remaining_handles.tsv](data/posts/window2/remaining_handles.tsv)

Target accounts with incomplete walks and their latest stop reasons. Unfinished target subset of the final walk export.

SHA-256 `4ff7913010dea20fad2364aaea18525fc610f6380de1ca5df437291deac1d143`

Columns `bioguide`, `handle`, `account_type`, `status`, `stop_reason`, `pages`, `oldest_seen_utc`, `newest_seen_utc`, `posts_in_window`, `utc`.

### [data/posts/window2/repeated_status_occurrences.tsv](data/posts/window2/repeated_status_occurrences.tsv)

Other observed occurrences of an exported source status ID. Final second-window harvest comparison of attribution and text, preserving the public status URL and ID.

SHA-256 `113a41c0e10bb3ab0e5746ef10f143e6d35b2abf41817d81dafdde010404071b`

Columns `sid`, `bioguide`, `handle`, `account_type`, `date`, `url`, `is_repost`, `kept_handle`, `kept_url`, `text_matches_kept`.

### [data/posts/window2/repost_date_bounds.tsv](data/posts/window2/repost_date_bounds.tsv)

Repost placement bounds from surrounding independently timed own posts. Second-window collector's timeline order evidence. Some bounds straddle a calendar day.

SHA-256 `6a1dd876813867a1ad70cda54de7b96e2fc9edeb7d90239a68f8d0de37159ab8`

Columns `handle`, `sid`, `older_utc`, `newer_utc`, `assigned_date`, `crosses_chicago_day`.

### [data/posts/window2/walks.tsv](data/posts/window2/walks.tsv)

One paired-pass outcome and latest stops per account-register row. Final two-round harvest walk export. Each row records the timeline and reply stops and scan bounds.

SHA-256 `f02ead6456d5e4128fb3028068928a19800ac8323b1e713f78690448f823e702`

Columns `bioguide`, `handle`, `account_type`, `status`, `stop_reason`, `pages`, `oldest_seen_utc`, `newest_seen_utc`, `posts_in_window`, `utc`.

### [data/study.json](data/study.json)

Recorded window, build date, selection parameters and filing cutoff. Study manifest, blind selector, final card stamps and matched replay report.

SHA-256 `fd6d2de747e333fdb6960f34c40be4d2f16b18ca528e80bdd2bc992794af1256`

Columns `timezone`, `window_start`, `window_end`, `published_build_date`, `pid_prefix`, `selection_seed`, `next_window_end`, `population_date`, `conduit_on_file_through`, `next_window_start`, `next_window_cutoff`, `batch_e_seed`, `batch_f_seed`, `cards_mode`, `harvest_done`, `batch_sent`, `coverage_decision`, `coverage_analysis`, `omitted_off_blind_emails`, `omitted_off_blind_street_addresses`, `card_build_dates`, `card_window_labels`.

## Expected outputs

### [expected/analysis_both/agreement.tsv](expected/analysis_both/agreement.tsv)

Per-field paired sample, raw agreement, Cohen's κ, weights and status. Frozen statistical output for the named period.

SHA-256 `f18974a1b522e773de348d9d4200b0a33cadb97bbb64a011e0fabee55820057b`

Columns `field`, `population`, `n`, `definition`, `raw_agreement`, `kappa`, `weighting`, `status`, `comparison`, `scope`, `kappa_type`, `all_raters_agreed`, `agreement_cohort`.

### [expected/analysis_both/agreement_confusion.tsv](expected/analysis_both/agreement_confusion.tsv)

Per-field paired label counts for every label pair and reported population. Frozen statistical output for the named period.

SHA-256 `688e8cd6492f700bcb96d00463cd3c062fca333fd92e85f9f99d3c4d85f0ef76`

Columns `field`, `population`, `n`, `definition`, `coder_a`, `coder_b`, `count`, `comparison`, `scope`, `coder_c`, `agreement_cohort`.

### [expected/analysis_both/coded_posts.tsv](expected/analysis_both/coded_posts.tsv)

One row per selected post, joined to member and post IDs, with each code and consensus/either fields. Frozen statistical output for the named period.

SHA-256 `f378ea16809959e1d87694dcbbe31b7184e91bb621b39725e2bc80f4f8388d2d`

Columns `pid`, `bioguide`, `name`, `handle`, `date`, `url`, `is_repost`, `repost_time_basis`, `time_utc`, `member_key`, `coder_a_about`, `coder_a_names_huang`, `coder_a_target`, `coder_a_stance_hn`, `coder_a_intensity`, `coder_a_stance_admin`, `coder_a_calls_for`, `coder_a_own_words`, `coder_a_confidence`, `coder_b_about`, `coder_b_names_huang`, `coder_b_target`, `coder_b_stance_hn`, `coder_b_intensity`, `coder_b_stance_admin`, `coder_b_calls_for`, `coder_b_own_words`, `coder_b_confidence`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `coder_c_about`, `coder_c_names_huang`, `coder_c_target`, `coder_c_stance_hn`, `coder_c_intensity`, `coder_c_stance_admin`, `coder_c_calls_for`, `coder_c_own_words`, `coder_c_confidence`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`.

### [expected/analysis_both/committee_rosters.tsv](expected/analysis_both/committee_rosters.tsv)

The assignments used by the models, including the two subcommittees' leaders. Frozen statistical output for the named period. Committee citations replace local filenames.

SHA-256 `a021e665005ff62f04e91f5dfb79e4231beb4f535ff14760b50b3cef959122df`

Columns `committee`, `bioguide`, `member`, `title`, `in_serving_cohort`, `source`.

### [expected/analysis_both/member_table.tsv](expected/analysis_both/member_table.tsv)

One row per serving member, with cohort, committee, account, posting, coding and money fields. Frozen statistical output for the named period.

SHA-256 `387feaab6c65c82d31f4e6f8ccfad2ee98def6fac8daac0ffbc9477b05b08db5`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/analysis_both/posted_by_group.tsv](expected/analysis_both/posted_by_group.tsv)

Critical-poster counts, group denominators and definition by coding mode. Frozen statistical output for the named period.

SHA-256 `3b0be85f6490af3891f66de036653f37c330524b1f202ff6a6a1d4f0cce5e77f`

Columns `coding`, `group`, `n`, `members_with_post`, `share`, `definition`.

### [expected/analysis_both/results_corr.tsv](expected/analysis_both/results_corr.tsv)

Spearman ranks, permutation probabilities and definitions by coding mode, sample, exposure and outcome. Frozen statistical output for the named period.

SHA-256 `dd96adbd9ef6c0df464fd4fd9a7250655404da6a097aaec0045cbdf46de188fc`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `rho`, `permutation_p`, `permutations`, `seed`, `status`, `definition`, `method`.

### [expected/analysis_both/results_crosstab.tsv](expected/analysis_both/results_crosstab.tsv)

Four employee-gift groups and outcomes, with member counts, shares, Wilson intervals and equal-proportion tests. Frozen statistical output for the named period.

SHA-256 `0d635d99dd7cfddda77ca11b6d6ba7c1c03feed34c34b56d0bee2f43f825cc4c`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `group`, `members`, `cases`, `share`, `ci_low`, `ci_high`, `cohort_members`, `eligible_members`, `homogeneity_stat`, `homogeneity_df`, `homogeneity_p`, `homogeneity_method`, `homogeneity_status`.

### [expected/analysis_both/results_decomposition.tsv](expected/analysis_both/results_decomposition.tsv)

Subject and criticism posting rates with member-level and post-level denominators. Frozen statistical output for the named period.

SHA-256 `c754b133966ba30b092d99dc89df2595afe6d681f855ad740a05f214f2981a9f`

Columns `coding`, `variant`, `stratum`, `group`, `members`, `members_with_subject_post`, `share_with_subject_post`, `members_with_critical_post_given_subject`, `share_critical_given_subject`, `subject_posts`, `subject_posts_per_100_members`, `all_posts`, `all_posts_per_member`, `share_of_all_posts_on_subject`, `critical_subject_posts`, `critical_share_of_subject_posts`, `definition`.

### [expected/analysis_both/results_dose.tsv](expected/analysis_both/results_dose.tsv)

Gift tier sample, cases, shares, Wilson interval, means and trend test. Frozen statistical output for the named period.

SHA-256 `946d5a6927d32b57c9a82e00ee774491675fe654249a0ac4eba618e1d078598c`

Columns `coding`, `variant`, `tier`, `n`, `cases`, `share`, `ci_low`, `ci_high`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `definition`, `method`, `outcome`, `coverage_variant`.

### [expected/analysis_both/results_groups_profile.tsv](expected/analysis_both/results_groups_profile.tsv)

Composition of the four groups by party, chamber, committee, geography, contribution amounts and posting volume. Frozen statistical output for the named period.

SHA-256 `08376763b4239e87a968c198102e56530d415d1f75bc8345b719c5086dd97fb2`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `group`, `members`, `dimension`, `category`, `value`, `count`, `share`, `known_members`, `rank`.

### [expected/analysis_both/results_joint.tsv](expected/analysis_both/results_joint.tsv)

Crude and adjusted joint-company logistic models, including fitted interactions, contrasts and diagnostics. Frozen statistical output for the named period.

SHA-256 `89635a9e88248fcc2ba2a08924fabd21b8af925bef5a0ff6b831c2723ceef291`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `n`, `members_with_outcome`, `model`, `term`, `term_type`, `term_definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `omitted_covariates`, `log_coefficient`, `wald_p`, `log_likelihood`.

### [expected/analysis_both/results_mirror.tsv](expected/analysis_both/results_mirror.tsv)

Odds and correlation counterparts for the matched exposure and associated outcomes. Frozen statistical output for the named period.

SHA-256 `2278755e982e0ca3e2f01c9d39e9b8aacca5e6961413c1f707eb56b7c2be97e2`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `rho`, `permutation_p`, `permutations`, `seed`.

### [expected/analysis_both/results_models.tsv](expected/analysis_both/results_models.tsv)

Adjusted logistic and count-model coefficients, ratios, intervals, p values, diagnostics and statuses. Frozen statistical output for the named period.

SHA-256 `4987d7a060ebfe3eae43245d81634cb95cd4ad6369a99762d2b219875d24cf2d`

Columns `coding`, `variant`, `specification`, `family`, `n`, `term`, `definition`, `ratio`, `ci_low`, `ci_high`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `method`, `dispersion_alpha`, `status`, `log_coefficient`, `wald_p`, `log_likelihood`, `outcome`, `total_outcome_posts`, `coverage_variant`.

### [expected/analysis_both/results_or.tsv](expected/analysis_both/results_or.tsv)

Odds ratios, contingency cells, Woolf intervals, Fisher tests and party stratification. Frozen statistical output for the named period.

SHA-256 `e61e2f6db833bd86de4b82ac61ee6c10e623dcdf3451d355453ed7a0129d30b4`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`.

### [expected/analysis_both/results_robust.tsv](expected/analysis_both/results_robust.tsv)

Odds, dose, rank and model results under each robustness restriction. Frozen statistical output for the named period.

SHA-256 `a3e21cb6ffcab14e12f12ea8d74bc923150027038e62300f782f126bf3368a92`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `tier`, `cases`, `share`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `rho`, `permutation_p`, `permutations`, `seed`, `specification`, `family`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `term`, `dispersion_alpha`, `log_coefficient`, `ratio`, `wald_p`, `log_likelihood`, `coverage_variant`, `total_outcome_posts`.

### [expected/analysis_both/results_stratified.tsv](expected/analysis_both/results_stratified.tsv)

Within- and across-stratum odds ratios by each company's gifts, cells, intervals and heterogeneity tests. Frozen statistical output for the named period.

SHA-256 `119d27a166098b2c704be2a18d7227248a452fea2a88db9c3e4afd2b45817a56`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `exposure`, `other_company`, `other_company_gifts`, `estimate_type`, `n`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `informative_n`, `informative_other_gift_levels`, `heterogeneity_stat`, `heterogeneity_df`, `heterogeneity_p`, `heterogeneity_status`, `heterogeneity_method`.

### [expected/analysis_both/top_posters.tsv](expected/analysis_both/top_posters.tsv)

Highest post counts or summed intensity, with per-member metrics and gifts by channel. Frozen statistical output for the named period.

SHA-256 `a8228c62711eecf29129a79ab16421bd7019190a54b1ad6ac47e85c9f9606f71`

Columns `coding`, `ranked_by`, `rank`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_both/who_posted.tsv](expected/analysis_both/who_posted.tsv)

Every qualifying member in each coding mode with post counts and cohort labels. Frozen statistical output for the named period.

SHA-256 `021eb0b898beba219c5b01dfa8b97f4c416e0c1f91a7d50a86e18b853c4f5ea0`

Columns `coding`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_extra/subject_by_source.tsv](expected/analysis_extra/subject_by_source.tsv)

Consensus subject-posting comparison for every source in the mirror card, with four member counts, the odds ratio, its Woolf interval and two-sided Fisher p. [The subject-posting script](src/analysis/subject_by_source.py) uses the rebuilt member table and is run by [the reproducer](reproduce.py).

SHA-256 `3949fe58b6c868c0d83df098844b79355275142eb99b63933f3b68d0d97f792c`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`.

### [expected/analysis_report.md](expected/analysis_report.md)

Frozen analysis report including the exploratory results and limits. The statistical analysis report, with portable rerun commands.

SHA-256 `b794fef33486336c7d6b740e85a7f72b01ead862017cd728778ecf9042d8af98`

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

SHA-256 `10713a01f1c02c6f2fdfa85b287657c5b3ea7ce9582661426c2d0b717ed6fce4`

Columns `field`, `population`, `n`, `definition`, `raw_agreement`, `kappa`, `weighting`, `status`, `comparison`, `scope`, `kappa_type`, `all_raters_agreed`, `agreement_cohort`.

### [expected/analysis_w2/agreement_confusion.tsv](expected/analysis_w2/agreement_confusion.tsv)

Per-field paired label counts for every label pair and reported population. Frozen statistical output for the named period.

SHA-256 `d45eebc51437b2ca48d9f53bb27d1993ce3a1bf9e6a6e848a561832017d69458`

Columns `field`, `population`, `n`, `definition`, `coder_a`, `coder_b`, `count`, `comparison`, `scope`, `coder_c`, `agreement_cohort`.

### [expected/analysis_w2/coded_posts.tsv](expected/analysis_w2/coded_posts.tsv)

One row per selected post, joined to member and post IDs, with each code and consensus/either fields. Frozen statistical output for the named period.

SHA-256 `6254bc45261916451c11bde0346a071fb91c7b9b01f3da8cb28df4fbe754cc68`

Columns `pid`, `bioguide`, `name`, `handle`, `date`, `url`, `is_repost`, `repost_time_basis`, `time_utc`, `member_key`, `coder_a_about`, `coder_a_names_huang`, `coder_a_target`, `coder_a_stance_hn`, `coder_a_intensity`, `coder_a_stance_admin`, `coder_a_calls_for`, `coder_a_own_words`, `coder_a_confidence`, `coder_b_about`, `coder_b_names_huang`, `coder_b_target`, `coder_b_stance_hn`, `coder_b_intensity`, `coder_b_stance_admin`, `coder_b_calls_for`, `coder_b_own_words`, `coder_b_confidence`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `coder_c_about`, `coder_c_names_huang`, `coder_c_target`, `coder_c_stance_hn`, `coder_c_intensity`, `coder_c_stance_admin`, `coder_c_calls_for`, `coder_c_own_words`, `coder_c_confidence`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`.

### [expected/analysis_w2/committee_rosters.tsv](expected/analysis_w2/committee_rosters.tsv)

The assignments used by the models, including the two subcommittees' leaders. Frozen statistical output for the named period. Committee citations replace local filenames.

SHA-256 `a021e665005ff62f04e91f5dfb79e4231beb4f535ff14760b50b3cef959122df`

Columns `committee`, `bioguide`, `member`, `title`, `in_serving_cohort`, `source`.

### [expected/analysis_w2/member_table.tsv](expected/analysis_w2/member_table.tsv)

One row per serving member, with cohort, committee, account, posting, coding and money fields. Frozen statistical output for the named period.

SHA-256 `38552fd31d7529f6e75677069fb79a74b6a4a093c0f9175bfad2d1aff776d5b5`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`, `coder_c_about`, `coder_c_names_huang`, `coder_c_critical`, `coder_c_hostile`, `coder_c_critical_hostile`, `coder_c_own_critical_hostile`, `coder_c_supportive`, `coder_c_neutral`, `coder_c_max_intensity`, `coder_c_sum_intensity`, `coder_c_admin_critical`, `coder_c_hn_and_admin_critical`, `coder_c_admin_critical_without_hn`, `coder_c_explicit_huang_critical_hostile`, `coder_c_person_targeted_huang_critical_hostile`, `coder_c_critical_hostile_with_inferred_repost_day`, `coder_c_first_critical_hostile`, `coder_c_last_critical_hostile`, `unanimous_about`, `unanimous_names_huang`, `unanimous_critical`, `unanimous_hostile`, `unanimous_critical_hostile`, `unanimous_own_critical_hostile`, `unanimous_supportive`, `unanimous_neutral`, `unanimous_max_intensity`, `unanimous_sum_intensity`, `unanimous_admin_critical`, `unanimous_hn_and_admin_critical`, `unanimous_admin_critical_without_hn`, `unanimous_explicit_huang_critical_hostile`, `unanimous_person_targeted_huang_critical_hostile`, `unanimous_critical_hostile_with_inferred_repost_day`, `unanimous_first_critical_hostile`, `unanimous_last_critical_hostile`, `two_of_three_about`, `two_of_three_names_huang`, `two_of_three_critical`, `two_of_three_hostile`, `two_of_three_critical_hostile`, `two_of_three_own_critical_hostile`, `two_of_three_supportive`, `two_of_three_neutral`, `two_of_three_max_intensity`, `two_of_three_sum_intensity`, `two_of_three_admin_critical`, `two_of_three_hn_and_admin_critical`, `two_of_three_admin_critical_without_hn`, `two_of_three_explicit_huang_critical_hostile`, `two_of_three_person_targeted_huang_critical_hostile`, `two_of_three_critical_hostile_with_inferred_repost_day`, `two_of_three_first_critical_hostile`, `two_of_three_last_critical_hostile`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `posts_all_w1`, `posts_all_w2`.

### [expected/analysis_w2/posted_by_group.tsv](expected/analysis_w2/posted_by_group.tsv)

Critical-poster counts, group denominators and definition by coding mode. Frozen statistical output for the named period.

SHA-256 `b3c71ab8c5cd956a14b2cb87aabf6a284e0c83aad583fde3d28348afb8859bf7`

Columns `coding`, `group`, `n`, `members_with_post`, `share`, `definition`.

### [expected/analysis_w2/results_corr.tsv](expected/analysis_w2/results_corr.tsv)

Spearman ranks, permutation probabilities and definitions by coding mode, sample, exposure and outcome. Frozen statistical output for the named period.

SHA-256 `464670585934404ba2268dd00a9e3f6695fd512a3ae52ad705944f97691b2433`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `rho`, `permutation_p`, `permutations`, `seed`, `status`, `definition`, `method`.

### [expected/analysis_w2/results_crosstab.tsv](expected/analysis_w2/results_crosstab.tsv)

Four employee-gift groups and outcomes, with member counts, shares, Wilson intervals and equal-proportion tests. Frozen statistical output for the named period.

SHA-256 `da6fdb867224c461bee531323852dd2776b11eeba0f26aa9dabf0dc149ecd3ec`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `group`, `members`, `cases`, `share`, `ci_low`, `ci_high`, `cohort_members`, `eligible_members`, `homogeneity_stat`, `homogeneity_df`, `homogeneity_p`, `homogeneity_method`, `homogeneity_status`.

### [expected/analysis_w2/results_decomposition.tsv](expected/analysis_w2/results_decomposition.tsv)

Subject and criticism posting rates with member-level and post-level denominators. Frozen statistical output for the named period.

SHA-256 `e74e5f849f092c21a3dd3c680862a85aa2548ac593e7f6bf271771bf9261ad93`

Columns `coding`, `variant`, `stratum`, `group`, `members`, `members_with_subject_post`, `share_with_subject_post`, `members_with_critical_post_given_subject`, `share_critical_given_subject`, `subject_posts`, `subject_posts_per_100_members`, `all_posts`, `all_posts_per_member`, `share_of_all_posts_on_subject`, `critical_subject_posts`, `critical_share_of_subject_posts`, `definition`.

### [expected/analysis_w2/results_dose.tsv](expected/analysis_w2/results_dose.tsv)

Gift tier sample, cases, shares, Wilson interval, means and trend test. Frozen statistical output for the named period.

SHA-256 `37fabf7e0fdc5b8ea2a8a5a660d57535c0628f51ba6f3695e8327b5e3e2cbeb4`

Columns `coding`, `variant`, `tier`, `n`, `cases`, `share`, `ci_low`, `ci_high`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `definition`, `method`, `outcome`, `coverage_variant`.

### [expected/analysis_w2/results_groups_profile.tsv](expected/analysis_w2/results_groups_profile.tsv)

Composition of the four groups by party, chamber, committee, geography, contribution amounts and posting volume. Frozen statistical output for the named period.

SHA-256 `b83f1f3627ff0f4fa56310e3bdd58b55dd7963ec39f21ba0600cbeb4b3ba7690`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `group`, `members`, `dimension`, `category`, `value`, `count`, `share`, `known_members`, `rank`.

### [expected/analysis_w2/results_joint.tsv](expected/analysis_w2/results_joint.tsv)

Crude and adjusted joint-company logistic models, including fitted interactions, contrasts and diagnostics. Frozen statistical output for the named period.

SHA-256 `c4aec4edef6bb1999903ffe47dc07bb74e770fd72c90fa0332b1059bcfa39ec2`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `n`, `members_with_outcome`, `model`, `term`, `term_type`, `term_definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `omitted_covariates`, `log_coefficient`, `wald_p`, `log_likelihood`.

### [expected/analysis_w2/results_mirror.tsv](expected/analysis_w2/results_mirror.tsv)

Odds and correlation counterparts for the matched exposure and associated outcomes. Frozen statistical output for the named period.

SHA-256 `c8b9950e7084c17a81ba07d924ec5707801bea428981dcdd7ce1346bdb3b0ea1`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `rho`, `permutation_p`, `permutations`, `seed`.

### [expected/analysis_w2/results_models.tsv](expected/analysis_w2/results_models.tsv)

Adjusted logistic and count-model coefficients, ratios, intervals, p values, diagnostics and statuses. Frozen statistical output for the named period.

SHA-256 `7ccc7d4d297a2554801e87aa404f4bf0c6bcae6e2f4a1e69b2e309547129131f`

Columns `coding`, `variant`, `specification`, `family`, `n`, `term`, `definition`, `ratio`, `ci_low`, `ci_high`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `method`, `dispersion_alpha`, `status`, `log_coefficient`, `wald_p`, `log_likelihood`, `outcome`, `total_outcome_posts`, `coverage_variant`.

### [expected/analysis_w2/results_or.tsv](expected/analysis_w2/results_or.tsv)

Odds ratios, contingency cells, Woolf intervals, Fisher tests and party stratification. Frozen statistical output for the named period.

SHA-256 `83b9cbc3cad897f067f29ff9f4c7277273264e0175586979545a7e0afbff3403`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`.

### [expected/analysis_w2/results_robust.tsv](expected/analysis_w2/results_robust.tsv)

Odds, dose, rank and model results under each robustness restriction. Frozen statistical output for the named period.

SHA-256 `dbcbd17d8cdedb5dd35e3d02de9d6128f4571fa4729e0c1690cea1c736f2ecc2`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `tier`, `cases`, `share`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `rho`, `permutation_p`, `permutations`, `seed`, `specification`, `family`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `term`, `dispersion_alpha`, `log_coefficient`, `ratio`, `wald_p`, `log_likelihood`, `coverage_variant`, `total_outcome_posts`.

### [expected/analysis_w2/results_stratified.tsv](expected/analysis_w2/results_stratified.tsv)

Within- and across-stratum odds ratios by each company's gifts, cells, intervals and heterogeneity tests. Frozen statistical output for the named period.

SHA-256 `f8bc442d47ede6a8a8a02fec16e915f822a5b2920440cceb9942471249f1a0f4`

Columns `window`, `variant`, `basis`, `anthropic_field`, `nvidia_field`, `coding`, `stratum`, `outcome`, `exposure`, `other_company`, `other_company_gifts`, `estimate_type`, `n`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `informative_n`, `informative_other_gift_levels`, `heterogeneity_stat`, `heterogeneity_df`, `heterogeneity_p`, `heterogeneity_status`, `heterogeneity_method`.

### [expected/analysis_w2/top_posters.tsv](expected/analysis_w2/top_posters.tsv)

Highest post counts or summed intensity, with per-member metrics and gifts by channel. Frozen statistical output for the named period.

SHA-256 `0840453ad052f08feb7d399c93957787aa49d4de8e8bc71f6bc51034aa53554a`

Columns `coding`, `ranked_by`, `rank`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_w2/who_posted.tsv](expected/analysis_w2/who_posted.tsv)

Every qualifying member in each coding mode with post counts and cohort labels. Frozen statistical output for the named period.

SHA-256 `eb640efb2441f6e9cb14769018a2a1cc81e5b21c7ef09a10f47b20e5fcd1508f`

Columns `coding`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/author_posts_in_collection.tsv](expected/author_posts_in_collection.tsv)

Collected posts that quote or repost the study author's posts, with the recorded post text and each reader's codes where available. The all-posts exports, supplemental quote text and three blind selections. The outcome flag tests removing each post on its own in all primary analyses.

SHA-256 `5f139fb13f80c8fcf94aee3792466c9d90efb493ad2164d681109267b435ebe0`

Columns `window`, `member`, `bioguide`, `handle`, `account_type`, `date`, `status_url`, `kind`, `author_handle`, `author_status_url`, `own_text`, `pid`, `coder_a_about`, `coder_a_stance_hn`, `coder_a_intensity`, `coder_b_about`, `coder_b_stance_hn`, `coder_b_intensity`, `coder_c_about`, `coder_c_stance_hn`, `coder_c_intensity`, `consensus_about`, `consensus_critical_hostile`, `member_outcome_changes_if_set_aside`.

### [expected/author_posts_sensitivity.tsv](expected/author_posts_sensitivity.tsv)

Number of changed contingency cells in the headline table and post tallies before and after setting aside all listed posts. One row per primary analysis. Collected posts count the full exports. Other tallies use the analysis cohort. Changes subtract the original count from the count after setting aside the posts.

SHA-256 `88dc6520fdd0b65abab912573bc9b11d1a80094354140cfad89d7e002b0017c5`

Columns `analysis`, `headline_cells_changed`, `collected_posts_before`, `collected_posts_after`, `collected_posts_change`, `selected_posts_before`, `selected_posts_after`, `selected_posts_change`, `posts_all_before`, `posts_all_after`, `posts_all_change`, `posts_original_before`, `posts_original_after`, `posts_original_change`, `posts_reposts_before`, `posts_reposts_after`, `posts_reposts_change`, `subject_posts_before`, `subject_posts_after`, `subject_posts_change`, `neutral_subject_posts_before`, `neutral_subject_posts_after`, `neutral_subject_posts_change`, `critical_subject_posts_before`, `critical_subject_posts_after`, `critical_subject_posts_change`.

### [expected/cards/both/a/cards_text.tsv](expected/cards/both/a/cards_text.tsv)

Visible strings per card and page element. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `e8d2b59f1e09f6b8a5f0eadd49d002dddbd60359bd48f86a5d6115246680e716`

Columns `view`, `element`, `text`.

### [expected/cards/both/a/numbers.tsv](expected/cards/both/a/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `851d33e3a126839c1122abb15544f893416e5b2e5d90718bc5c545f9790fd63c`

Columns `id`, `view`, `value as printed`, `raw value`, `source file`, `selector or formula`.

### [expected/cards/both/c/cards_text.tsv](expected/cards/both/c/cards_text.tsv)

Visible strings per card and page element. Final draft names, ranks and dates card builder. Static design facts use public design labels.

SHA-256 `17fadbab3b8413c4c9b13ce212d5d4ab9d7004f1abf5de9944d703f7585d1c76`

Columns `view`, `element`, `text`.

### [expected/cards/both/c/numbers.tsv](expected/cards/both/c/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft names, ranks and dates card builder. Static design facts use public design labels. Canonical public event URLs replace local filenames.

SHA-256 `ae1a75ec44d54eae6c750bf721b89c55205f8cdb7608a3b0fa69d02d988c429e`

Columns `id`, `view`, `value`, `raw_value`, `source_file`, `selector_or_formula`.

### [expected/cards/both/d/cards_text.tsv](expected/cards/both/d/cards_text.tsv)

Visible strings per card and page element. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `4f78aed85d9c3948e78bf9a182db6e76529f7e688e3bc09ff769fc73b857376c`

Columns `view`, `element`, `text`.

### [expected/cards/both/d/derived.tsv](expected/cards/both/d/derived.tsv)

Member and post denominator decompositions and additional comparison calculations for the cards. Released card builder calculation table.

SHA-256 `41a05f4c13638b554650ca93164cd686bf4079bc114ba7bd9111d629512bdd83`

Columns `view`, `measure`, `group`, `k`, `n`, `value`, `interval`, `formula`.

### [expected/cards/both/d/numbers.tsv](expected/cards/both/d/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `b6bf934c32e78928c3c4876474417fe649b9cbd90b0cdf3e3ec45ad297c5e773`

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

SHA-256 `cd96ff1c5fae09264ab6191fd607887ce6341299e4bdfc4c8acb3b54967e7085`

Columns `view`, `element`, `text`.

### [expected/cards/window2/a/numbers.tsv](expected/cards/window2/a/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `7532a7b980bd73655c1e44782e2e4dd84d74a3617afeeec59db43c2af130798c`

Columns `id`, `view`, `value as printed`, `raw value`, `source file`, `selector or formula`.

### [expected/cards/window2/c/cards_text.tsv](expected/cards/window2/c/cards_text.tsv)

Visible strings per card and page element. Final draft names, ranks and dates card builder. Static design facts use public design labels.

SHA-256 `32e0e479649f7332c8799651076c0d4f146d58bee70629dd872b6f76416c2fb3`

Columns `view`, `element`, `text`.

### [expected/cards/window2/c/numbers.tsv](expected/cards/window2/c/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft names, ranks and dates card builder. Static design facts use public design labels. Canonical public event URLs replace local filenames.

SHA-256 `89637e16dc17b5e203b40f2f6fe52f8492ee79cce1da856f1273ce0daad994fe`

Columns `id`, `view`, `value`, `raw_value`, `source_file`, `selector_or_formula`.

### [expected/cards/window2/d/cards_text.tsv](expected/cards/window2/d/cards_text.tsv)

Visible strings per card and page element. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `1a548fb226320c581001b64c41a3c3ecc1d659e76c53f59fb64b4bbcd61ed77a`

Columns `view`, `element`, `text`.

### [expected/cards/window2/d/derived.tsv](expected/cards/window2/d/derived.tsv)

Member and post denominator decompositions and additional comparison calculations for the cards. Released card builder calculation table.

SHA-256 `97e1f11d6a810540d5325704f42e8e0d9f8f25ce6c6d323cddcc02d86f82ed55`

Columns `view`, `measure`, `group`, `k`, `n`, `value`, `interval`, `formula`.

### [expected/cards/window2/d/numbers.tsv](expected/cards/window2/d/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `f96b65014a01d8ae5d1b5490346cfece0c8d9cce01e15f6ce2f0ce1d5dffabfc`

Columns `id`, `view`, `printed`, `raw`, `source_file`, `selector_or_formula`, `format`.

### [expected/controls/results_controls_dose.tsv](expected/controls/results_controls_dose.tsv)

Dollars by tier, outcome counts, Wilson intervals and trend tests for the selected dose comparison. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `1ce57c44737c5e2ce66d77f7c4c7371233818935a9dd38c914a7df34426ce28a`

Columns `window`, `coding`, `exposure`, `outcome`, `scheme`, `tier`, `bound_usd`, `n`, `cases`, `share`, `ci_low`, `ci_high`, `trend_z`, `trend_p`.

### [expected/controls/results_controls_groups.tsv](expected/controls/results_controls_groups.tsv)

Exposure overlap groups and within-group subject and criticism comparisons. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `d2ffc61c96b37ea82949aaf963498f6e9c3fddfe03ede91ae177c63b74a32388`

Columns `window`, `section`, `comparison`, `anthropic`, `nvidia`, `tech_other`, `members`, `subject_cases`, `subject_share`, `criticism_cases`, `criticism_share`, `subject_exposed_share`, `subject_unexposed_share`, `subject_exposed_case`, `subject_exposed_noncase`, `subject_unexposed_case`, `subject_unexposed_noncase`, `subject_odds_ratio`, `subject_ci_low`, `subject_ci_high`, `subject_fisher_p`, `subject_status`, `criticism_exposed_share`, `criticism_unexposed_share`, `criticism_exposed_case`, `criticism_exposed_noncase`, `criticism_unexposed_case`, `criticism_unexposed_noncase`, `criticism_odds_ratio`, `criticism_ci_low`, `criticism_ci_high`, `criticism_fisher_p`, `criticism_status`.

### [expected/controls/results_controls_models.tsv](expected/controls/results_controls_models.tsv)

Crude and adjusted logistic estimates by outcome and term, with model size, sparsity notes and omitted covariates. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `20853ffa8e12d1d534dcf647433f5f4b31ec6cfaea0cc1693595756e29689321`

Columns `window`, `coding`, `outcome`, `model`, `term`, `odds_ratio`, `ci_low`, `ci_high`, `wald_p`, `log_coefficient`, `n`, `events`, `parameters`, `events_or_nonevents_per_parameter`, `method`, `status`, `sparsity_note`, `omitted_terms`, `fundraising_tercile_upper_limits`.

### [expected/controls/results_controls_or.tsv](expected/controls/results_controls_or.tsv)

Unadjusted odds, contingency cells, intervals and p values for the named exposures. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `479b5fe3cd79ce6c1dd1e7eebccceb2513ae4a6e4ce1b65f957097d592acb898`

Columns `window`, `coding`, `exposure`, `outcome`, `direction`, `population`, `exposed_in_population`, `n`, `exposed_share`, `unexposed_share`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`.

### [expected/controls/results_fundraising_terciles.tsv](expected/controls/results_fundraising_terciles.tsv)

Member counts and outcome shares at the fundraising tercile cutoffs. Rebuilt from the frozen input member controls and the three consensus member tables.

SHA-256 `a55cf9d8d3f52b858a39e3fb4aa27bd63d23ddeee982e6d8b63b4c59f15edd37`

Columns `window`, `tier`, `members`, `subject_cases`, `subject_share`, `criticism_cases`, `criticism_share`, `lower_cutoff`, `upper_cutoff`.

### [expected/controls_report.md](expected/controls_report.md)

Report on the employee-gift and fundraising controls, with study limits. The completed statistical report, with portable source links and rerun instructions.

SHA-256 `f8c84218fc96bde1ca01d5022d2e7c432f46e1419e27330618659106c807b63a`

Free text.

### [expected/coverage_balance.tsv](expected/coverage_balance.tsv)

Composition of covered and uncovered members under each coverage rule. Rebuilt from coverage by member, chamber, party and frozen employee gift exposure.

SHA-256 `4a27f708c643e0cceb5cfdf595face952369f169e43c72280085fdbc81597a53`

Columns `definition`, `coverage`, `dimension`, `category`, `members`, `cohort_members`, `share`.

### [expected/coverage_members.tsv](expected/coverage_members.tsv)

Analysis coverage by member, including accepted accounts, finished passes and incomplete-handle reasons. Rebuilt from the register, final walk receipts and post identities using the analysis rule.

SHA-256 `65d0688b2da49bd98b40009edfaf3e1f6c5afc6471a86adc19c2042dff55e902`

Columns `bioguide`, `name`, `handles_in_register`, `handles_finished_both_passes`, `official_handle_finished`, `every_handle_finished`, `posts_exported`, `posts_on_topic`, `target_handles`, `target_handles_finished`, `every_target_handle_finished`, `uncovered_reason`.

### [expected/third_reader.tsv](expected/third_reader.tsv)

Binary criticism vote counts for the third-read sensitivity. Derived from all three code files in the release. The primary analysis remains A/B.

SHA-256 `4bc5a148e1dd8f0d9c67a26642f4368e38544bcfd728480b2514c70c06e4626e`

Columns `measure`, `count`.

## Disclosure script

### [src/analysis/author_posts_in_collection.py](src/analysis/author_posts_in_collection.py)

Rebuilds the two disclosure tables. SHA-256 `98fed74afac47df78bfdfbdf604217d43b6f0f766f07452fb8c35fa6ab61d097`
