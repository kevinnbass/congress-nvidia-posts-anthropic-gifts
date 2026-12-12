-- The queries that gave the reports of every year, 2016 to 2025, run on a database copy of the federal lobbying register (taken April 9 to
-- 13, 2026; see record/copy.tsv). lda_filings holds one row a filing as the register's interface (lda.gov/api/v1/filings/) gives it; its
-- activities are in lda_filing_activities, one row an issue text. The latest version of a report is the last one posted for the same
-- client, registrant, year and quarter; an amendment stands before a termination report and that before a first report of the same time.
-- 1. Every quarterly report, 2016 to 2025, each version ranked (rn = 1 is the latest):
with v as (
  select filing_uuid, filing_type, filing_year, filing_period, dt_posted,
         client::jsonb->>'id' as client_id, client::jsonb->>'name' as client,
         registrant::jsonb->>'id' as registrant_id, registrant::jsonb->>'name' as registrant
  from lda_filings
  where filing_year between '2016' and '2025' and filing_type ~ '^(Q[1-4]Y?|[1-4](A|T|@)Y?)$'
)
select v.*, row_number() over (partition by client_id, registrant_id, filing_year, filing_period
         order by dt_posted::timestamptz desc,
                  case when filing_type ~ '[A@]' then 2 when filing_type ~ 'T' then 1 else 0 end desc,
                  filing_uuid desc) as rn
from v;
-- 2. Every issue text that the rule could match (a wider net; the rule itself is applied by tools of Python, see REPRODUCE.md):
select filing_uuid, filing_year, activity_seq, general_issue_code, description
from lda_filing_activities
where filing_year between '2016' and '2025'
  and (description ~* 'artificial' or description ~ '(^|[^A-Za-z0-9])A\.?I\.?($|[^A-Za-z0-9])');
-- The rule: an issue text holds the words "artificial intelligence" (artificial[\s-]+intelligen, any case), or the letters AI standing
-- alone (not inside a longer word, a code or a dotted abbreviation such as R.A.I.S.E.). Where the letters stand for something else,
-- read in the words around them (AI/AN, American Indian/Alaska Native; Amnesty International; a water allocation) or only in the title
-- of an "AI Traffic Act", the report is not counted: record/letters_read_out.tsv.
-- 3. The day of the copy:
select min(_ingested_at), max(_ingested_at), max(dt_posted::timestamptz), count(*) filter (where filing_year = '2026') from lda_filings;
