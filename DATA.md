# Data dictionary

These files freeze the first window. Read TSV and CSV tables using a delimited-file reader with quoting and embedded line breaks enabled. Blank means absent, unavailable or unestimated as defined for the column. Booleans are generally `yes` and `no`. Dollar fields use US dollars unless the label specifies another quantity. Each entry gives the file's SHA-256 and columns in order. The root manifest covers the entire release. [Methods](METHODS.md) · [Agent instructions](AGENTS.md)

## Keys, text and filing fields

- **Membership.** `bioguide` identifies the member. `member_key` is the local-to-the-data race and card key used to bind money to members. Party uses D, R or I. `seat` and `district` are from the collection roster. `x_official` and `x_official_id` are public account identifiers. `source` in the committee file records the published roster reference. `in_serving_cohort` is the flag used when making committee indicators.
- **Accounts.** `handle` is as recorded, including a leading at-sign if present. `user_id` is the platform's account ID. `decision` gives the original collected, rejected or unreachable status. `source` and `second_source` identify account discovery or verification methods. `posts_in_window` is the number in the source account register and can differ from the final joined table.
- **Posts.** `date` is a Chicago calendar day, `time_utc` the source timestamp, and `status_id` the numeric part of the public `url`. A pure repost can use the original post's ID and timestamp. When the collected row has a distinct member status URL, `original_url` can preserve the original ID. `is_repost`, `self_repost` and `is_reply` are recorded flags. `repost_time_basis=position` flags a repost with inferred in-window placement and no reliable share day. `topics` is a semicolon-separated screen result. `topic_basis` describes the screen source, such as keywords or context. `parent_*`, `quoted_url` and `link_urls` give available public context. The author fields identify public accounts. The analysis uses the codebook labels as its stance measures.
- **Post text.** `text` is the collector's source text, including appended X Article text where present. `quoted_text` is the quoted content, `parent_text` is saved reply context, `article_text` is the article extract alone and `card_*` are link preview fields. SHA-256 of each of these six original UTF-8 field values is kept for every all-posts row. There are 2,109 retained text rows including all topic-file rows and the selector-pattern and blind-file union, and 40,533 rows with these text fields emptied. One contact email in a retained, off-blind post is omitted in the two exports. Its original hash remains. The full-text comparison in the blind selection is byte-for-byte. Public links and status IDs are retained.
- **Coding.** `pid` is the blinded post identifier. The original sort and ID order is preserved. See the [codebook](data/coding/CODEBOOK.md) for the stance, intensity, judgment, basis and confidence columns. `consensus_*` and `either_*` are joint aggregations of readers A and B. `coder_a_*` and `coder_b_*` mean the individual reads. C has its own code and recode files.
- **Money.** `usd`, `amount`, `amount_usd`, `dollars` and `counted` are the respective signed analytical amounts. Names, employers and occupations are kept in the filed form where the original export carries it. `name_on_cards` records the source card display spelling. `*_since_YYYY` means dated at or after the start of that calendar year. `*_all` means all on file under that basis. `anthropic_any_channel` means at least one Anthropic channel has a positive amount. `gift` in the replay is the project's count contribution for that entry, which can be zero for an adjustment. `recipient`, `payee`, `honoree` and `committee` retain the original roles. `kind` and `basis` describe the receipt, allocation, refund or reversal.
- **FEC references.** `filing_file`, `donor_filing_file`, `file` and FEC values in `filing` are report identifiers. `filing_committee_id`, `donor_filing_committee_id` and `committee_id` identify committees. `tran`, `filing_tran`, `transaction` and similarly named fields identify the transaction within a filer. `line_no` and `filing_line_no` are line references in the held report. The older replay `line` values are FEC sub-IDs on bulk evidence, and `pack_sub_id` is a FEC sub-ID where held. `pack_row_id` and `pack_rows` are project record locators. `pack_public_url` contains a held public reference. `donor_pointer_source` labels which evidence supplied the donor details. The frozen gift extract contains 8 entries without an employer spelling and 23 without an FEC filing number, pack public URL or pack sub-ID. Blanks reflect limited pointers in these source exports.
- **Senate references.** `lobbyist_id` is a Senate disclosure identifier, `registrant` the filing firm, `item` or a corresponding replay `line` the LD-203 item. `url` or the replay `filing` opens the LD-203 report where recorded. `rule` or `basis` is the recorded quarter and allocation or adjustment basis.
- **Outputs.** The [statistical definitions](METHODS.md#statistical-definitions) explain the measures and sample fields. A result row's `definition`, `status`, `method` and `variant` describe the outcome and fit. In card ledgers, the ID matches an HTML fact marker and `source_file` and `selector_or_formula` (with spaces in one ledger) trace the value. `k` and `n` in the engagement table are the numerator and denominator. `value` is the underlying measure and `interval` the interval when drawn.

The code, derived results and cards are distributed under the included license. The source filings and posts retain their respective source rights. [CC BY 4.0 terms](LICENSE)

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

### [data/coding/key/README.md](data/coding/key/README.md)

Access note for blind readers and analysts. Repository packaging.

SHA-256 `fa42cf8cfc640778001200e73b843054f7cd9188343ac7ccea9fd8982fbf4aed`

Free text.

### [data/coding/key/posts_key.tsv](data/coding/key/posts_key.tsv)

Identity join from blinded PID to the post and author. Published selector key, reproduced byte for byte. Analysts only.

SHA-256 `4fcbfd19de306c378255f4e1b739ea15fd30ae61970fe90866267e56fd269694`

Columns `pid`, `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `topics`, `is_repost`, `self_repost`, `time_utc`.

### [data/coding/posts_blind.tsv](data/coding/posts_blind.tsv)

Shuffled, identity-free input sent to each reader. Published blind file, reproduced byte for byte by the selector.

SHA-256 `b6fbbeb611a265085ed96961fbdc74976d432e14f9edfa1e1a1dc61bb7f22ed9`

Columns `pid`, `date`, `is_repost`, `is_reply`, `text`, `quoted_text`.

### [data/figures/events.tsv](data/figures/events.tsv)

Dated public event annotations for the day-by-day card. First-window annotated events in the card builder, with canonical URLs taken from the saved public releases.

SHA-256 `0f625a4df273a83d3146f2a9f555fe0110c66e11e9a02988226f06ae333224ca`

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

SHA-256 `1e94f88c02912a14170ce0682f758cee2947749fa93ef20fa83039d5a58cebfa`

Columns `bioguide`, `name`, `handle`, `account_type`, `date`, `url`, `text`, `topics`, `topic_basis`, `is_repost`, `self_repost`, `quoted_text`, `article_text`, `parent_text`, `card_title`, `card_description`, `time_utc`, `status_id`, `original_url`, `quoted_url`, `is_reply`, `repost_time_basis`, `link_urls`, `parent_url`, `parent_author`, `parent_fetch`, `text_retained`, `text_sha256`, `quoted_text_sha256`, `article_text_sha256`, `parent_text_sha256`, `card_title_sha256`, `card_description_sha256`.

### [data/study.json](data/study.json)

Recorded window, build date, selection parameters and filing cutoff. Study manifest, blind selector, final card stamps and matched replay report.

SHA-256 `7149566c94b1797bd6f5da82cea8e6348faede5f8bf95097880f8cc48c03f1f2`

Columns `timezone`, `window_start`, `window_end`, `published_build_date`, `pid_prefix`, `selection_seed`, `next_window_end`, `population_date`, `conduit_on_file_through`.

## Expected outputs

### [expected/analysis/agreement.tsv](expected/analysis/agreement.tsv)

Per-field paired sample, raw agreement, Cohen's κ, weights and status. Frozen first-window statistical output.

SHA-256 `8d3c12703ca133c87d4bd9da1f827a7dd8a8e672c64fae6055c1ecfbf6cd0831`

Columns `field`, `population`, `n`, `definition`, `raw_agreement`, `kappa`, `weighting`, `status`.

### [expected/analysis/agreement_confusion.tsv](expected/analysis/agreement_confusion.tsv)

Per-field paired label counts for every label pair and reported population. Frozen first-window statistical output.

SHA-256 `17c69d76ab48e9dc3ea9052a96343d74203d36f8f0206792a26d9c5f702a7445`

Columns `field`, `population`, `n`, `definition`, `coder_a`, `coder_b`, `count`.

### [expected/analysis/coded_posts.tsv](expected/analysis/coded_posts.tsv)

One row per selected post, joined to member and post IDs, with each code and consensus/either fields. Frozen first-window statistical output.

SHA-256 `0a77f6e07220fa028d8db157bbb2fb6d3254d72ea5e23ea56a889a9793f07d8d`

Columns `pid`, `bioguide`, `name`, `handle`, `date`, `url`, `is_repost`, `repost_time_basis`, `time_utc`, `member_key`, `coder_a_about`, `coder_a_names_huang`, `coder_a_target`, `coder_a_stance_hn`, `coder_a_intensity`, `coder_a_stance_admin`, `coder_a_calls_for`, `coder_a_own_words`, `coder_a_confidence`, `coder_b_about`, `coder_b_names_huang`, `coder_b_target`, `coder_b_stance_hn`, `coder_b_intensity`, `coder_b_stance_admin`, `coder_b_calls_for`, `coder_b_own_words`, `coder_b_confidence`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`.

### [expected/analysis/committee_rosters.tsv](expected/analysis/committee_rosters.tsv)

The assignments used by the models, including the two subcommittees' leaders. Frozen first-window statistical output. Committee citations replace local filenames.

SHA-256 `a021e665005ff62f04e91f5dfb79e4231beb4f535ff14760b50b3cef959122df`

Columns `committee`, `bioguide`, `member`, `title`, `in_serving_cohort`, `source`.

### [expected/analysis/member_table.tsv](expected/analysis/member_table.tsv)

One row per serving member, with cohort, committee, account, posting, coding and money fields. Frozen first-window statistical output.

SHA-256 `eff72bd8d2086ec25466ed8dddbc2ebc9565e7bd9316a635cf8cbaf6a228653e`

Columns `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `committee_full_leader`, `committee_leader_roles`, `accounts_collected`, `accounts_with_posts`, `accounts_unreachable`, `posts_all`, `posts_original`, `posts_reposts`, `reposts_placed_by_timeline`, `posts_selected`, `consensus_about`, `consensus_names_huang`, `consensus_critical`, `consensus_hostile`, `consensus_critical_hostile`, `consensus_own_critical_hostile`, `consensus_supportive`, `consensus_neutral`, `consensus_max_intensity`, `consensus_sum_intensity`, `consensus_admin_critical`, `consensus_hn_and_admin_critical`, `consensus_admin_critical_without_hn`, `consensus_explicit_huang_critical_hostile`, `consensus_person_targeted_huang_critical_hostile`, `consensus_critical_hostile_with_inferred_repost_day`, `consensus_first_critical_hostile`, `consensus_last_critical_hostile`, `coder_a_about`, `coder_a_names_huang`, `coder_a_critical`, `coder_a_hostile`, `coder_a_critical_hostile`, `coder_a_own_critical_hostile`, `coder_a_supportive`, `coder_a_neutral`, `coder_a_max_intensity`, `coder_a_sum_intensity`, `coder_a_admin_critical`, `coder_a_hn_and_admin_critical`, `coder_a_admin_critical_without_hn`, `coder_a_explicit_huang_critical_hostile`, `coder_a_person_targeted_huang_critical_hostile`, `coder_a_critical_hostile_with_inferred_repost_day`, `coder_a_first_critical_hostile`, `coder_a_last_critical_hostile`, `coder_b_about`, `coder_b_names_huang`, `coder_b_critical`, `coder_b_hostile`, `coder_b_critical_hostile`, `coder_b_own_critical_hostile`, `coder_b_supportive`, `coder_b_neutral`, `coder_b_max_intensity`, `coder_b_sum_intensity`, `coder_b_admin_critical`, `coder_b_hn_and_admin_critical`, `coder_b_admin_critical_without_hn`, `coder_b_explicit_huang_critical_hostile`, `coder_b_person_targeted_huang_critical_hostile`, `coder_b_critical_hostile_with_inferred_repost_day`, `coder_b_first_critical_hostile`, `coder_b_last_critical_hostile`, `either_about`, `either_names_huang`, `either_critical`, `either_hostile`, `either_critical_hostile`, `either_own_critical_hostile`, `either_supportive`, `either_neutral`, `either_max_intensity`, `either_sum_intensity`, `either_admin_critical`, `either_hn_and_admin_critical`, `either_admin_critical_without_hn`, `either_explicit_huang_critical_hostile`, `either_person_targeted_huang_critical_hostile`, `either_critical_hostile_with_inferred_repost_day`, `either_first_critical_hostile`, `either_last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis/posted_by_group.tsv](expected/analysis/posted_by_group.tsv)

Critical-poster counts, group denominators and definition by coding mode. Frozen first-window statistical output.

SHA-256 `abe2203c972df2b8ad3962a2d4da6029f7f21d0cf5c3997ba619c7f080ce29d5`

Columns `coding`, `group`, `n`, `members_with_post`, `share`, `definition`.

### [expected/analysis/results_corr.tsv](expected/analysis/results_corr.tsv)

Spearman ranks, permutation probabilities and definitions by coding mode, sample, exposure and outcome. Frozen first-window statistical output.

SHA-256 `81ee82da95d71802c2df21a16e13d7332b5eea5d3521d2ae8bcddc9db5efb7ff`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `rho`, `permutation_p`, `permutations`, `seed`, `status`, `definition`, `method`.

### [expected/analysis/results_dose.tsv](expected/analysis/results_dose.tsv)

Gift tier sample, cases, shares, Wilson interval, means and trend test. Frozen first-window statistical output.

SHA-256 `690b8bb2f56352e7a969dc528dba422e1840473d24e0c49f9b484b4429a9885e`

Columns `coding`, `variant`, `tier`, `n`, `cases`, `share`, `ci_low`, `ci_high`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `definition`, `method`.

### [expected/analysis/results_mirror.tsv](expected/analysis/results_mirror.tsv)

Odds and correlation counterparts for the matched exposure and associated outcomes. Frozen first-window statistical output.

SHA-256 `f723a187b161153c46f82346cb2edefd039aa9399b313ee4e13fd1bc398247d4`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `rho`, `permutation_p`, `permutations`, `seed`.

### [expected/analysis/results_models.tsv](expected/analysis/results_models.tsv)

Adjusted logistic and count-model coefficients, ratios, intervals, p values, diagnostics and statuses. Frozen first-window statistical output.

SHA-256 `80c0c5ea95a3df0de6172d9473cdd4e6d5e7c199d4ce91faf0a551cd781114bd`

Columns `coding`, `variant`, `specification`, `family`, `n`, `term`, `definition`, `ratio`, `ci_low`, `ci_high`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `method`, `dispersion_alpha`, `status`, `log_coefficient`, `wald_p`, `log_likelihood`.

### [expected/analysis/results_or.tsv](expected/analysis/results_or.tsv)

Odds ratios, contingency cells, Woolf intervals, Fisher tests and party stratification. Frozen first-window statistical output.

SHA-256 `6d7b1c63ebe64f0730eeeb50efda524e500674f3ea01b17fd9571c81e655a120`

Columns `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`.

### [expected/analysis/results_robust.tsv](expected/analysis/results_robust.tsv)

Odds, dose, rank and model results under each robustness restriction. Frozen first-window statistical output.

SHA-256 `3bd9430fb5b7bc8c9f98d2180fc926a87320b04e6a2227e4cf5882d95659737f`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`, `interaction_stat`, `interaction_p`, `interaction_strata`, `informative_parties`, `informative_n`, `party_cell_counts`, `tier`, `cases`, `share`, `mean_posts`, `mean_summed_intensity`, `trend_z`, `trend_p`, `trend_n`, `rho`, `permutation_p`, `permutations`, `seed`, `specification`, `family`, `members_with_outcome`, `total_critical_hostile_posts`, `omitted_covariates`, `ratio_kind`, `term`, `dispersion_alpha`, `log_coefficient`, `ratio`, `wald_p`, `log_likelihood`.

### [expected/analysis/top_posters.tsv](expected/analysis/top_posters.tsv)

Highest post counts or summed intensity, with per-member metrics and gifts by channel. Frozen first-window statistical output.

SHA-256 `3bbbfe28d87a9a08056e8058ae4294410db1d1f0d30b51ee23e1988121c495df`

Columns `coding`, `ranked_by`, `rank`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis/who_posted.tsv](expected/analysis/who_posted.tsv)

Every qualifying member in each coding mode with post counts and cohort labels. Frozen first-window statistical output.

SHA-256 `77c91fe9b25570ab51d2ee63d7a6aaca4bdeee9244a64d2b7b0bb59a691a1112`

Columns `coding`, `n`, `definition`, `bioguide`, `member_key`, `name`, `party`, `chamber`, `state`, `house_china`, `senate_banking`, `house_foreign_affairs`, `house_intelligence`, `committee_leader`, `about`, `names_huang`, `critical`, `hostile`, `critical_hostile`, `own_critical_hostile`, `supportive`, `neutral`, `max_intensity`, `sum_intensity`, `admin_critical`, `hn_and_admin_critical`, `admin_critical_without_hn`, `explicit_huang_critical_hostile`, `person_targeted_huang_critical_hostile`, `critical_hostile_with_inferred_repost_day`, `first_critical_hostile`, `last_critical_hostile`, `anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_since_2026`, `anthropic_pac`, `anthropic_pac_since_2025`, `anthropic_pac_since_2026`, `anthropic_lobbyist`, `anthropic_lobbyist_since_2025`, `anthropic_lobbyist_since_2026`, `nvidia_employee_all`, `nvidia_employee_since_2025`, `nvidia_employee_since_2026`, `nvidia_lobbyist_since_2025`, `nvidia_lobbyist_since_2026`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`, `anthropic_employee_replay_since_2026`, `anthropic_any_channel`.

### [expected/analysis_extra/subject_by_source.tsv](expected/analysis_extra/subject_by_source.tsv)

Consensus subject-posting comparison for every source in the mirror card, with four member counts, the odds ratio, its Woolf interval and two-sided Fisher p. [The subject-posting script](src/analysis/subject_by_source.py) uses the rebuilt member table and is run by [the reproducer](reproduce.py).

SHA-256 `3949fe58b6c868c0d83df098844b79355275142eb99b63933f3b68d0d97f792c`

Columns `analysis`, `coding`, `variant`, `stratum`, `exposure`, `outcome`, `n`, `definition`, `exposed_case`, `exposed_noncase`, `unexposed_case`, `unexposed_noncase`, `odds_ratio`, `ci_low`, `ci_high`, `fisher_p`, `status`, `method`.

### [expected/analysis_report.md](expected/analysis_report.md)

Frozen analysis report including the exploratory results and limits. The statistical analysis report, with portable rerun commands.

SHA-256 `774db3f141d1851f3a3afe2f78450a49c1ca30d5372cbcea953061f906dbb575`

Free text.

### [expected/cards/comparisons/cards_text.tsv](expected/cards/comparisons/cards_text.tsv)

Visible strings per card and page element. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `d2822b47510dc37d0c72c3c606d8f3a7d37f16113a77772f490b4ed65f05e66d`

Columns `view`, `element`, `text`.

### [expected/cards/comparisons/numbers.tsv](expected/cards/comparisons/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft estimates, comparisons and subject posting card builder. Static design facts use public design labels.

SHA-256 `8b83d2fdcca1b3529042a46e63931f5b84bde94f30677d2ab6a6b84839cb548b`

Columns `id`, `view`, `printed`, `raw`, `source_file`, `selector_or_formula`, `format`.

### [expected/cards/derived.tsv](expected/cards/derived.tsv)

Member and post denominator decompositions for the subject-posting cards. First draft engagement calculation table, identical to the final comparison set.

SHA-256 `c8125669c434be13a067a00887d2fc65bc7b8d1e687888accfbb49c0bcaf4231`

Columns `view`, `measure`, `group`, `k`, `n`, `value`, `interval`, `formula`.

### [expected/cards/names/cards_text.tsv](expected/cards/names/cards_text.tsv)

Visible strings per card and page element. Final draft names, ranks and dates card builder. Static design facts use public design labels.

SHA-256 `a1bf6d85be5b3b400a7279d2d3ad6b87eafba6ce12948fb6f1619c4b92673c0d`

Columns `view`, `element`, `text`.

### [expected/cards/names/numbers.tsv](expected/cards/names/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft names, ranks and dates card builder. Static design facts use public design labels. Canonical public event URLs replace local filenames.

SHA-256 `94469abe469b3f5455cd0a4e7c728799580b0846c24760e9ffcafbe4c2fba25f`

Columns `id`, `view`, `value`, `raw_value`, `source_file`, `selector_or_formula`.

### [expected/cards/shares/cards_text.tsv](expected/cards/shares/cards_text.tsv)

Visible strings per card and page element. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `2424ac17c27d8a47c2947db0bd2cd5111251479e3de109921b8f8f064efd2e53`

Columns `view`, `element`, `text`.

### [expected/cards/shares/numbers.tsv](expected/cards/shares/numbers.tsv)

One numeric fact per card marker, including value, unrounded input and source selector or formula. Final draft shares and tiers card builder. Static design facts use public design labels.

SHA-256 `f8c2d44678c8fd6d10b5bf790b61d52cd20ee8d332744fe556e2559ce9f29115`

Columns `id`, `view`, `value as printed`, `raw value`, `source file`, `selector or formula`.

### [expected/third_reader.tsv](expected/third_reader.tsv)

Binary criticism vote counts for the third-read sensitivity. Derived from all three code files in the release. The primary analysis remains A/B.

SHA-256 `4bc5a148e1dd8f0d9c67a26642f4368e38544bcfd728480b2514c70c06e4626e`

Columns `measure`, `count`.
