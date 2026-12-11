# R-217: the classes of a post naming data centers, and the rule for a member. Written before any post of the selection was read.

Scope: each own post (not a repost) of the selection made by `tools/dc_select.py` (the rule of the first test). The reader reads the post's
own text only (column `text` of the public table), not a quoted post, a card or a linked page. A post is classed by what its author says,
in the author's own words. Reporting what someone else wants (a voter, a State, another member) is not the author's position unless the
author says the author is for it or against it. Example sentences below are made up for this file; none is taken from a post.

## The seven classes of a post

(P) FOR A PAUSE. The author asks for, backs or welcomes a pause, moratorium, halt or freeze on new data centers (or their building,
permits or connections) across a jurisdiction: the nation, a State, a county, a city or a town, for a time or until conditions are met.
Deciding words: pause, moratorium, halt, freeze, "stop building", "no new data centers" applied to a whole jurisdiction, with the author
for it.
  e.g. "We need a national moratorium on new AI data centers until the grid can handle them."
  e.g. "Proud our county voted to pause data center permits for a year. Every town should do the same."

(L) FOR A LIMIT OR A CONDITION, SHORT OF A PAUSE. The author asks for, backs, introduces or welcomes a rule that conditions or bars
building in one respect, not a general pause: data centers pay for their own power or grid; water limits; pollution limits; local say,
zoning or consent; permits or reviews; disclosure (no secret deals or NDAs); a bar on one kind of site (public lands, farmland, a named
base) or on one named project. Deciding words: "pay their fair share", "pay for their own power", "protect ratepayers", "local control",
"final say", "ban data centers on public lands", "stop this data center", a bill or provision that does one of these, with the author
for it.
  e.g. "My bill makes sure tech companies, not families, pay for the power lines their server farms need."
  e.g. "No data center belongs on the wildlife refuge north of town, and I will fight to keep it off that land."

(S) SCEPTICAL OF THE BUILD-OUT, WITHOUT ASKING FOR A RULE. The author speaks against data centers, their spread, or a measure easing
them, on costs, power bills, tax breaks, subsidies, jobs claims, land, water, noise or pollution, but asks for no pause and no specific
rule or condition. Opposing a bill because it speeds data centers, or attacking an opponent for favoring data centers, is S unless the
post asks for a condition (then L) or a pause (then P).
  e.g. "These giant server warehouses promise jobs and deliver twenty, plus a higher electric bill for everyone else."
  e.g. "My opponent handed out tax breaks to data centers while our families paid more for power."

(A) AGAINST A PAUSE OR A LIMIT. The author speaks against a pause, moratorium, freeze or ban on data centers, or against limits or
conditions on them, or mocks others for wanting one. Deciding words: "not a moratorium", "a freeze would", "stopping data centers"
named as a fault of others, "hard pass" on a plan that includes stopping them.
  e.g. "A moratorium on data centers would hand the AI race to Beijing."
  e.g. "Their plan: shut down new data centers and raise your taxes. No thanks."

(B) FOR THE BUILD-OUT. The author welcomes, celebrates or calls for more data centers or more power for them, without asking for a
condition and without speaking against a pause or limit.
  e.g. "Thrilled to welcome a new data center campus to our district and the hundreds of jobs it brings."
  e.g. "To win on AI we must build data centers and the power plants to run them here at home."

(M) A MENTION WITH NO SIDE. Data centers are named, but the author takes no side on them: news shared without a view, a list of
industries, a hearing or event announced, a question asked, a topic named, or a side taken on something else (chips sent abroad, a
company's dealings, a person's conflicts) in which data centers are only a setting.
  e.g. "Tune in at 3 for our hearing on energy demand from data centers."
  e.g. "The company's new data center overseas raises questions about where its chips end up."

(X) NOT ABOUT DATA CENTERS AFTER ALL. The words match the pattern but name something else (a nickname, a building or office that is
not a computing facility, a phrase in another sense).
  e.g. "Join us at the downtown Data Center Plaza for the parade."
  e.g. "The state's data center for veterans' records is open on Saturday." (an office, not a computing facility)

## When a post has parts of two classes
The post takes the first class in this order: P, A, L, S, B, M, X. So a post that is for building but asks that data centers pay for
their power is L; a post against a national freeze but for local limits is A; a post that complains of bills and asks for a ratepayer
rule is L; a post welcoming a bill that both speeds building and makes data centers pay is L.
A post for a pause or a limit only on data centers abroad (for example in a country that may divert chips) is M here: this count is about
the build-out at home.
Supporting a whole bill whose provisions include a condition on data centers counts as L only when the post itself names the condition
on data centers (pay, power, water, disclosure, local say). Opposing a whole bill because it speeds data centers is S, or L if the post
names the condition it wants.

## The rule for a member
1. Counts "members with one post or more of a class" count a member once in every class that one or more of the member's posts has.
2. Where one class per member is needed (lists by name), the member takes the first class held by any of the member's posts in the
   order P, A, L, S, B, M, X.
3. A member with posts of both P and A is listed under both P and A, with both days and both sets of deciding words, and is named as
   holding both.

## The reader's record
For each post: the class, the deciding words (an exact run of the post's own text, at most 20 words; for M or X the words that show no
side, or the words in another sense) and the reader (`read 1` or `read 2`). The reader reads from a queue that holds a queue number, the
day and the post's text only: no name, no handle, no address, no party, no roster mark.
Every post classed P or L in read 1, and a sample of 60 of the others drawn with a fixed seed, are read again in read 2 from a new queue
in a new order that shows no class. Where the two reads differ, the class kept is settled by these rules, applied to the words of the
post, and the rule is named in `TWO_READS_differences.tsv`.
