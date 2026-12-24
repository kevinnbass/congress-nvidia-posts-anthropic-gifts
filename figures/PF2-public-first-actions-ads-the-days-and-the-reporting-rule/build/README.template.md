# The {films_read} ads read praise {members_read} members of Congress, and none asks for a vote

![A calendar of 2026: TV ads naming {win_flights} candidates for Congress ran after each primary and were over before Sept. 4, when the last 60 days began; Nikki Budzinski's ran inside the 30 days before the primary and was reported; Byron Donalds ran for governor, Josh Hawley and Jim Banks were on no ballot](the-days-of-the-tv-ads.png)

Public First Action, a nonprofit, named {members_named} members of Congress in {ads_nonprofit} ads on artificial intelligence found through Dec. 23, 2026, and an AI model (Gemini 3.8 Flash) read the words of {films_read} of them, twice each. All {films_praise} praise the member and ask viewers to thank the member or to say keep going, keep fighting or stand strong; the words vote, elect, ballot, candidate and November stand in none. Of the {members_named} members named, {on_ballot} were on a 2026 ballot and {no_ballot}, Josh Hawley and Jim Banks, were not.

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. No filing found says whose money paid for these ads. (Anthropic's words: [February](https://www.anthropic.com/news/donate-public-first-action), [July](https://www.anthropic.com/news/donation-public-first-action), where it says the money cannot be used to influence an election.)

## The days

A TV ad that names a candidate for Congress must be reported to the Federal Election Commission if it runs within 30 days before the primary or 60 days before the general election and such ads cost more than $10,000 in a year ([the rule and the one report](RULE.md)). {win_flights} candidates for Congress were named in TV flights on station papers:

{days_table}

These are the days booked on the papers found; the days of the billed spots are in [windows.tsv](tables/windows.tsv) (Mast's first is {mast_first_spot}, Moolenaar's only one {moolenaar_first_spot}).

The {win_flights} flights began after the primaries. {win_next_day} were booked from the day after. By the papers found, all were over by {win_last_day}. The 60 days began on {win_sixty}.

- **On the invoices** {spots_congress} spots naming {spots_congress_members} of these candidates have a clock time, {spots_moody} of them naming Ashley Moody ({spots_moody_first} to {spots_moody_last}); {spots_congress_after_sept1} ran after Sept. 1. Cable bills list a spot once for each zone: {spots_congress_cable} of the {spots_congress} are such lines ([each spot](tables/tv_spots.tsv), [each invoice counted twice](tables/tv_spots_by_invoice.tsv)).
- **James R. Baird:** {baird_orders} stations have orders ({baird_ordered}) and no paper shows that the ad ran.
- **Jim Banks:** the flight of {banks_first} to {banks_last} stands inside the 60 days, and Banks was on no ballot. Byron Donalds stood for governor, which the rule does not cover.
- **{win_notice_member}'s** ad is the one in a report: it ran from {win_notice_day}, before the primary of {win_notice_primary}.

The {win_billed} with bills on file in one picture: [the last 60 days and the TV ads](the-12-tv-ads-and-the-60-days.png). These are days, not a reason ([each member's days, papers and doubts](tables/windows.tsv); [would a later flight have been seen?](tables/window_control.tsv)).

[One row a member](tables/members.tsv) · [every ad with its words](tables/ads.tsv) · [the test on vote words](tables/no_vote_words.tsv) · [the rule](RULE.md) · [limits](LIMITS.md) · [sources](sources.tsv)

| The ad asks viewers to | members |
|---|---:|
| tell the member to keep fighting | {keep_fighting} |
| tell the member to keep going ("keep going", "keep putting", "keep standing") | {keep_going} |
| thank the member | {thank} |
| tell the member to stand strong | {stand_strong} |
| not read | {not_read} |

## The {members_named} members

{members_table}

The words are the closing sentences as the AI model heard them. "Invoiced" is what TV stations billed; a zero is no invoice on file, not no ad. The rows stand by TV invoiced. Orders with no invoice are not in that column and could change the order: Byron Donalds has {donalds_ordered} of them, Ashley Moody {moody_ordered}. Where nothing follows the seat, the member stood for that seat in 2026.

## What this does not show

- **An election year.** {on_ballot} of the {members_named} stood on a ballot in 2026: {seat_held} for the seat they hold (Mike Kennedy under a new district number, UT-04) and {another_office} for governor. {house} of the {members_named} sit in the House, where every seat is up every two years. For {between} members the ads ran after the member's own primary and before the general election. For {before_primary} members they ran before the primary (Byron Donalds, {donalds_first} to {donalds_last}, TV and Google together, before the {donalds_primary} primary for governor of Florida; Josh Gottheimer; Marsha Blackburn, by the day the film was first seen), and for Nikki Budzinski across it. An ad that asks for no vote can still be seen by voters.
- **One ad is not read.** The TV ad naming Jim Banks is known from station papers alone; no film and no words of it were found. It is also the only one of the {ads_nonprofit} on record as running after {second_last_day} ({banks_first} to {banks_last}).
- **One more ad is not the nonprofit's.** A Google text ad headed "Nikki Budzinski for Congress - Fighting for Illinois Workers" prints "Paid for by Public First", a super PAC. It is listed, marked and in no count.
- **The plain reading as issue ads.** All {cards_phone} films show a Washington phone number for the member's office, and the closing cards of {cards_bill} name a bill (S. 1705, H.R. 9477, S. 1367 twice, S. 1748).
- **Meta was last read on Nov. 27, 2026.** It refused the reading of Dec. 24 (UTC). Later ads there are unknown, not zero.
- **Nobody listened.** The words were read by an AI model. No person has checked them against the sound.
- **Why these members** is in no record read here.

## The money on record, each kind apart

| kind | US dollars |
|---|---:|
| TV, invoiced by stations | {tv_invoiced} |
| TV, on one affidavit that the ad ran | {tv_affidavit} |
| TV, ordered, with no invoice on file | {tv_ordered} |
| Google, the nonprofit's account, a range | {google_low} to {google_high} |
| Google, its films in two super PACs' accounts, a range | {google_other_low} to {google_other_high} |
| Meta, ads that name a member, a range | {meta_low} to {meta_high} |
| One notice to the Federal Election Commission | {fec_usd} |

These are different kinds of figure and are not to be added. Apart from them, two super PACs, Defending Our Values PAC and Jobs and Democracy PAC, reported {pac_usd} for and against {pac_candidates} candidates through Nov. 23, 2026; a third, Public First, reported none. They are other sponsors, and none of the {members_named} is among those candidates ([super_pacs.tsv](tables/super_pacs.tsv)).

## More

- [The ballot of each member](tables/ballot.tsv), [who paid, as each ad says it](tables/who_paid.tsv), [TV by label](tables/tv_by_label.tsv), [each TV buy](tables/tv_buys.tsv), [each station paper](tables/tv_documents.tsv), [Google](tables/google.tsv), [Meta](tables/meta.tsv), [the FEC notice](tables/fec.tsv)
- [What changed since the entry of Dec. 19](tables/changes_since_PF1.tsv). That [earlier entry](../PF1-public-first-actions-ads-the-members-named-and-the-asks/) stays as it was; the gifts to the members named are there, beside the rate of all Congress.
- [Every number of this page with its table and row](tables/numbers.tsv)

## Check it

```
python3 -I -B build/check.py
```

It makes every table and this page again from `record/`, compares them, and plants faults that it must catch ([REPRODUCE.md](REPRODUCE.md), [CHECKS.md](CHECKS.md)). Tables are tab separated, without quoting.
