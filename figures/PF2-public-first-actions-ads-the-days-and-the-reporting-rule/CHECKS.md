# Checks

`python3 -I -B build/check.py` makes every table and page again from `record/` and compares them byte for byte; counts the words, the dollars, the ballot, the spots and the days a second time by other code; holds the quotations of the rule against its saved text; tests the page and the manifest; then plants faults in scratch copies, each of which must be reported. Below is the output of its last run before the manifest was written; the manifest and its own planted fault are tested when the command is run on the finished folder.

What the checks cannot do: hear a film, open a station's paper, or say that a State's page is right. The readings of the films, the dollars and spots read from the papers and the ballot rows are taken as `record/` holds them.

```
ok      tables and pages made again from record/ are the same, byte for byte
ok      words: class, closing words and vote words of every film, counted a second time
ok      money: every dollar column of every member, counted a second time from the papers
ok      ballot and TV flights: every row, counted a second time
ok      spots, invoices, days and the control, counted a second time from the readings of the papers
ok      the rule and the report: every quotation stands in the saved text
ok      page: links, typed numbers, words not used, no folder paths
caught  a member moved to another class in members.tsv  ->  Josh Hawley: class of the ask keep fighting, counted again ['thank', 'thank']
caught  the same, seen by making the tables again  ->  tables/members.tsv is not what record/ gives
caught  a dollar added twice: the FEC notice also in the TV column  ->  Nikki Budzinski tv_invoiced_usd: 104964.75, counted again 0.00
caught  a dollar added twice: an order counted beside its invoice  ->  one buy counted in two columns: KARK-TV 5337680
caught  a dollar added twice: an invoice listed again under another id in the sources  ->  make_tables.py stops: AssertionError
caught  a vote word planted in the spoken words, everything made again  ->  Josh Hawley: vote words in the film YAvb748Gwes: ['vote', 'vote']
caught  a vote word planted in the screen text, everything made again  ->  Marsha Blackburn: vote words in the film M4n8sDy9VQ4: ['november']
caught  the control ad loses its vote words  ->  the control ad shows no vote word: the test proves nothing
caught  a closing sentence changed in members.tsv  ->  Tom Cotton: the closing words are not in both readings
caught  a member put on a ballot who was on none  ->  Jim Banks: ballot seat held, read again not on a ballot
caught  an ad left out of the super PACs without its refund, everything made again  ->  make_tables.py stops: AssertionError
caught  a TV buy moved into the 60 days before the election  ->  Brian J. Mast: a TV buy in the days of the rule: WPBF 2026-08-19 to 2026-09-08
caught  one of the two announcements left out  ->  README.md is not what record/ gives
caught  a bar of the second picture moved  ->  build/twelve.html is not what tables/windows.tsv gives
caught  a flight moved into the 60 days, everything made again  ->  make_tables.py stops: AssertionError: ('John R. Moolenaar', 'last')
caught  a spot after Sept. 1 in the readings, everything made again  ->  Ashley Moody: a spot outside the flight
caught  a spot after Sept. 1 in tv_spots.tsv  ->  tv_spots.tsv: a day, a clock time or a rate is not what the paper was read to say
caught  Baird marked as run  ->  James R. Baird: shown_to_have_run says "yes, by invoice" with 0 spots on invoices and 0 on an affidavit
caught  the control emptied  ->  window_control.tsv shows no hit: "none was found" proves nothing
caught  an invoice filed twice also counted twice  ->  KETK abab2f53: 176 rows in tv_spots.tsv, counted again 88
caught  one spot of an invoice left out, everything made again  ->  make_tables.py stops: AssertionError: ('326a9fd1-d8fa-4611-883c-eaa46f382699', Decimal('58259.00'), Decimal('58349.00'))
caught  a word of the rule changed  ->  RULE.md: not in the text as saved: within 90 days before a general election for the office sought by the candidate;
caught  a bar of the calendar moved  ->  build/calendar.html is not what tables/windows.tsv gives
caught  a number of the page changed  ->  README.md is not what record/ gives
caught  a number typed into the template  ->  README.template.md: the number 17 is typed, not taken from a table
caught  a word this entry does not use  ->  LIMITS.md: a word this entry does not use
caught  a folder path in a table  ->  tables/google.tsv: a folder path or a working name
caught  a link to nothing  ->  README.md: a link to nothing: LIMIT.md
all checks hold and every planted fault is caught
```
