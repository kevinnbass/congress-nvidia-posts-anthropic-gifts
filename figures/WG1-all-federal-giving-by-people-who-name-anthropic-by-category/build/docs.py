"""Writes README.md, LIMITS.md, claims.tsv, sources.tsv and REPRODUCE.md from record/ and elements.tsv; with --checks F writes CHECKS.md
from the printed output of build/check.py; with --manifest writes MANIFEST.tsv and MANIFEST.sha256 over every file of the entry.
Usage: python3 -I -B build/docs.py [--checks F] [--manifest]"""
import csv, hashlib, sys
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

E = Path(__file__).resolve().parent.parent
def tsv(p): return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
def usd(x): return f'${D(x):,.2f}'
def about(n): return int((D(n) / 10).quantize(D(1), ROUND_HALF_UP)) * 10
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen']
def word(n): return WORDS[n] if 0 <= n < len(WORDS) else f'{n:,}'
def w(n, t): (E / n).write_text(t, encoding='utf-8')


def main():
    S = {r['element_id']: r for r in tsv(E / 'elements.tsv')}
    C = {r['key']: r for r in tsv(E / 'record/categories.tsv')}
    LF = {r['figure']: r for r in tsv(E / 'record/limits_figures.tsv')}
    DT = {r['field']: r['value'] for r in tsv(E / 'record/dates.tsv')}
    T5 = tsv(E / 'record/super_pac_top5.tsv')
    tot = C['total']
    if '--manifest' not in sys.argv or '--docs' in sys.argv:
        w('README.md', '\n'.join([
            '# WG1: all federal giving by people who name Anthropic as employer, by category',
            f"{usd(tot['usd'])} in federal political gifts dated Jan. 1, 2025 or later, {DT['filings_phrase']}, on lines that name Anthropic as employer, from {tot['givers']} names as filed (about {about(tot['givers'])} people).",
            f"Members of Congress {usd(C['members']['usd'])} ({C['members']['share_pct']}%); super PACs and hybrid PACs, committees that may take gifts of any size, {usd(C['super_hybrid']['usd'])} ({C['super_hybrid']['share_pct']}%); the other rows on the card.",
            "The picture is figure.png (figure.html is the same boxes, positioned); every text and number is in elements.tsv with the record row it rests on; record/ holds the study owner's tables and the lines behind them.",
            'Read LIMITS.md first; REPRODUCE.md rebuilds the card and CHECKS.md gives the tests.', '']))
        ol, st, em, mr, ld = LF['other_lines'], LF['state'], LF['em13_members'], LF['members_row'], LF['leads']
        PA, OA, LD = tsv(E / 'record/person_alias.tsv'), tsv(E / 'record/outside_alias.tsv'), tsv(E / 'record/late_destinations_read.tsv')
        import importlib.util
        spec = importlib.util.spec_from_file_location('recount', E / 'build/recount.py'); RC = importlib.util.module_from_spec(spec); spec.loader.exec_module(RC)
        NP = RC.name_pairs(RC.table(E / 'record')[1])
        assert NP and not any(both for _, both in NP), 'a pair of names that may be one person stands twice in one row'
        w('LIMITS.md', '\n'.join([
            '# Limits: what cuts against the card, first', '',
            "1. **People, not the company.** The count is of people who name Anthropic as employer on the line of a filing. It is not a count of the company's money: a person's gift is that person's own money.",
            f"2. **\"About {about(tot['givers'])}\" is not an exact count of people.** The filings give {tot['givers']} names as filed. People outside the study's record are told apart by name, city and state as filed: {word(len(NP))} pairs of names may be one person each (the same first and last name, another town or a longer name); none is proven, so each counts as filed, and no pair stands twice in one row (build/recount.py prints the pairs). People who stood under two keys or two names count once ({word(len(PA) + len(OA))}: record/person_alias.tsv and record/outside_alias.tsv, each with the proof), and a conduit's copy of one gift filed at another address is out (record/wide_all_lines_outside.tsv, first column)." + ''.join(f" The five-gift table prints {t['name_on_card']} for the line filed as \"{t['name_as_filed']}\": the filing gives the two name words in the other order (record/person_alias.tsv)." for t in T5 if t['name_on_card'] != t['name_as_filed']),
            f"3. **Members-only figures already published are a different, narrower count.** The study's one-method count for comparing thirteen companies holds {usd(em['usd'])} from {em['people']} donors (members' committees, gifts dated Jan. 1, 2025 or later, from committees' and conduits' filings, the same method for every company). This card's Members row is {usd(mr['usd'])} from {mr['people']} people (the study's own record of members' committees, refunded money out, gifts first filed in the late reports in). The study's public table of members' gifts still counts four refunded gifts ({usd(LF['members_refunds_out']['usd'])}, out of this card) and lacks {usd(LF['members_late_in']['usd'])} first filed in the late reports (in this card). The counts are never added to each other, and a comparison between companies takes the one-method count.",
            '4. **Nothing here compares companies.** The other twelve companies are not counted on this basis (every destination, lines naming the employer); no figure here may stand beside another company\'s.',
            f"5. **State gifts are held apart:** {usd(st['usd'])} from {st['people']} donors of the record, where a state's register could be searched; not all states are searchable. Never inside this federal total.",
            f"6. **Lines that name no employer or another employer** (the same people, matched by name and ZIP code): {usd(ol['usd'])} from {ol['people']} donors, apart and not in the total. Leads (lines that only may be a person's): {usd(ld['usd'])}, never added.",
            f"7. **Dates.** {S['foot.1']['text']} Gifts first filed in reports received after the earlier cutoff are in ({usd(LF['late_in']['usd'])}, {LF['late_in']['people']} lines, record/late_lines_kept.tsv). Not in: gifts in {DT['not_in_after']}; gifts under $200 given straight to a committee, which need not be itemized. {word(len(LD)).capitalize()} late lines whose destination the report states stand under {', '.join(sorted({C[r['category']]['label'] for r in LD}))} (record/late_destinations_read.tsv).",
            f"8. **What the table is short of or uncertain in, in the study owner's words:** gifts under $200 given straight to a committee (not itemized); reports filed after the cutoff; state gifts; the identity of people outside the record (name, city and state as filed); fifteen conduit refund lines that name no committee, not matched to any gift. Refunded money taken out: {usd(LF['refunds_out']['usd'])} in {LF['refunds_out']['people']} cases (record/refunds_taken_out.tsv), each settled from the committee's own filings against what the tables held.",
            f"9. **{C['conduit']['label']}.** {word(int(C['conduit_members']['lines'])).capitalize()} gifts sent through a conduit for members' committees, not in the Members row ({usd(C['conduit_members']['usd'])}), and {word(int(C['conduit_unstated']['lines']))} gifts to the conduit ActBlue itself ({usd(C['conduit_unstated']['usd'])}) are one thin row, so that the rows add to the total to the cent. The FEC's committee file lists ActBlue as a hybrid PAC; these small gifts stay in the thin row and out of the row of super PACs and hybrid PACs, whose count of people they would raise.",
            f"10. **The record's line table of other federal gifts** (record/donor_other_federal.tsv) is copied without its column network_link, a note of another record; record/copies.tsv gives the sha256 of the table before the cut.", '']))
        rows = ['n\telement_id\tsentence\trests_on']
        n = 0
        for r in tsv(E / 'elements.tsv'):
            if r['kind'] != 'text': continue
            n += 1; rows.append(f"{n}\t{r['element_id']}\t{r['text']}\t{r['rests_on']}")
        w('claims.tsv', '\n'.join(rows) + '\n')
        cp = {r['name']: r for r in tsv(E / 'record/copies.tsv')}
        src = ['source_id\twhat\tpublic_address\tsaved_or_dated\tsha256_of_the_copy_read\twhat_it_gives_here',
               "FEC_BULK\tthe FEC's bulk file of individual contributions, 2025-26\thttps://www.fec.gov/data/browse-data/?tab=bulk-data\tfile of Nov. 22, 2026\t\tlines of people outside the study's record (record/wide_all_lines_outside.tsv, column ptr)",
               "FEC_EFILE\telectronic filings of the committees\thttps://www.fec.gov/data/filings/\treceived to the cutoff in record/dates.tsv\t\tthe study's record lines (record/donor_gifts.tsv, record/donor_other_federal.tsv), the lines first filed in the late reports (record/late_lines_kept.tsv, columns filing and line) and refunds (record/refunds_taken_out.tsv)"]
        for i, t in enumerate(T5, 1):
            src.append(f"TOP5_{i}\tfiling {t['filing']} of {t['committee_as_filed']} ({t['committee_id']}), the line of {t['name_as_filed']}, {t['date']}, {usd(t['usd'])}\thttps://docquery.fec.gov/cgi-bin/forms/{t['committee_id']}/{t['filing']}/\t\t\tthe five-gift table, rank {i}")
        for nme, r in cp.items():
            src.append(f"REC_{nme}\t{r['what_it_is']}\t(this folder) record/{nme}\t{r['read_from']}\t{r['sha256']}\tsee elements.tsv rests_on")
        w('sources.tsv', '\n'.join(src) + '\n')
        w('REPRODUCE.md', '\n'.join([
            '# Reproduce', '', 'Python 3 with Pillow (12.1 used). From this folder:', '',
            '```', 'python3 -I -B build/build.py --elements --draw   # elements.tsv from record/, then figure.png, figure.html, layout.tsv',
            'python3 -I -B build/check.py                     # the tests and their planted faults',
            'python3 -I -B build/recount.py                   # the rows recounted from the lines in record/', '```', '',
            'The rows: record/categories.tsv, made from record/wide_final.tsv (the study owner\'s table; rows of period "2025 on" with basis "names Anthropic on the line" or "refunded money the tables still held, taken out", the three parts added), checked against record/wide_final.out and recounted from the lines by build/recount.py (record lines in record/donor_gifts.tsv and record/donor_other_federal.tsv with the keys of record/person_alias.tsv; lines of people outside the record in record/wide_all_lines_outside.tsv, with the names joined by record/outside_alias.tsv; lines first filed in the late reports in record/late_lines_kept.tsv, with the destinations of record/late_destinations_read.tsv; refunded money in record/refunds_taken_out.tsv; earmarked lines at a conduit PAC in record/conduit_pac_lines.tsv). record/donor_other_federal.tsv lacks the column network_link (cut; record/copies.tsv gives the sha256 before the cut); the recount does not read that column. People in a row: a person whose net in the row is above zero.',
            'The five-gift table: record/super_pac_top5.tsv, the five largest of record/super_pac_row_lines.tsv, which are the lines of the super PAC row from record/donor_other_federal.tsv (categories "super PAC" and "hybrid PAC", dated Jan. 1, 2025 or later, not leads, employer on the line names Anthropic), record/wide_all_lines_outside.tsv (kept, category super_hybrid) and record/late_lines_kept.tsv (category super_hybrid). They add to the row to the cent (build/check.py, test top5).',
            'The date words: record/dates.tsv, from the newest section of the owner\'s ruling that gives them.',
            'Fonts: build/fonts (Inter, SIL Open Font License).', '']))
    if '--checks' in sys.argv:
        out = Path(sys.argv[sys.argv.index('--checks') + 1]).read_text(encoding='utf-8')
        w('CHECKS.md', '# Checks\n\nNo person has checked any of this. build/check.py, run from this folder, printed:\n\n```\n' + out.strip() + '\n```\n\n'
          'Each test runs on the real files and then on a planted fault that it must refuse. Not repeatable from this folder: the reading of the filings themselves (the study owner read the lines of the five-gift table it names at the FEC\'s bulk file).\n')
    if '--manifest' in sys.argv:
        files = sorted(p for p in E.rglob('*') if p.is_file() and p.name not in ('MANIFEST.tsv', 'MANIFEST.sha256') and '__pycache__' not in p.parts)
        rows = ['path\tsha256\tbytes']; sums = []
        for p in files:
            h = hashlib.sha256(p.read_bytes()).hexdigest(); rel = p.relative_to(E).as_posix()
            rows.append(f'{rel}\t{h}\t{p.stat().st_size}'); sums.append(f'{h}  {rel}')
        w('MANIFEST.tsv', '\n'.join(rows) + '\n'); w('MANIFEST.sha256', '\n'.join(sums) + '\n')
    print('docs written')


if __name__ == '__main__':
    main()
