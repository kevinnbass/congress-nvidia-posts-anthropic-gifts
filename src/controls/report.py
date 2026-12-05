"""Render the short report from final member and model tables."""
import argparse
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

from common import tsv

WINDOW = {'w1': 'Oct. 27–Nov. 26', 'w2': 'Nov. 27–Dec. 4', 'both': 'Both windows'}
SUBJECT, CRITICISM = 'any_about', 'any_critical_hostile'
LABELS = {'ai_platforms': 'Other AI developers and platforms', 'chip_companies': 'Other chip companies',
          'tech_other': 'Any other technology employer', 'non_tech': 'Large non-technology employers',
          'anthropic': 'Anthropic', 'nvidia': 'Nvidia'}


def fmt(value):
    return f'{float(value):.3g}' if value not in ('', None) else '—'


def estimate(row, prefix=''):
    if not row[prefix+'odds_ratio']:
        return 'not estimable'
    return (f"{fmt(row[prefix+'odds_ratio'])} ({fmt(row[prefix+'ci_low'])}–"
            f"{fmt(row[prefix+'ci_high'])})")


def crude(row, prefix=''):
    cells = '/'.join(row[prefix+k] for k in ('exposed_case', 'exposed_noncase', 'unexposed_case', 'unexposed_noncase'))
    return cells + ' · ' + estimate(row, prefix)


def summarize_model(rows, model):
    out = []
    for window in WINDOW:
        values = [estimate(rows[window, outcome, model, term])
                  for term in ('anthropic_any', 'nvidia_any', 'tech_other_any', 'non_tech_any')
                  for outcome in (SUBJECT, CRITICISM)]
        cells = [' / '.join(values[i:i+2]) for i in range(0,len(values),2)]
        out.append('| ' + ' | '.join([WINDOW[window], *cells]) + ' |')
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tables", required=True, type=Path)
    p.add_argument("--inputs", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    tables, data = args.tables, args.inputs
    controls = list(tsv(data / "controls_by_member.tsv"))
    odds = {(r['window'],r['exposure'],r['outcome']): r for r in tsv(tables/'results_controls_or.tsv')}
    models = {(r['window'],r['outcome'],r['model'],r['term']): r for r in tsv(tables/'results_controls_models.tsv')}
    contrast = {r['window']:{'subject': [], 'criticism': [], 'adding': []} for r in odds.values()}
    cohort_labels = {r['window']:r['population'] for r in odds.values()}
    for row in tsv(tables/'results_controls_groups.tsv'):
        if row['section'] == 'comparison':
            group = ('adding' if row['comparison'].startswith('Adding') else
                     'subject' if row['comparison'].endswith(', subject') else 'criticism')
            contrast[row['window']][group] = row
    fundraising = {(r['window'], r['tier']): r for r in tsv(tables/'results_fundraising_terciles.tsv')}
    dose = list(tsv(tables/'results_controls_dose.tsv'))
    dose_cases = {o: ', '.join(f"{r['cases']}/{r['n']}" for r in dose if r['window'] == 'both' and r['outcome'] == o)
                  for o in (SUBJECT, CRITICISM)}
    allocation_proof = list(tsv(data/'control_shared_cap_dispositions.tsv'))
    caps = len({(r['employer'], r['committee_id'], r['filed_name_key']) for r in allocation_proof})
    cap_supported = sum(bool(r['gross_conduit_filing']) for r in allocation_proof)
    difference = list(tsv(data/'replay_differences.tsv'))
    evidence = Counter()
    for part in sorted((data / "employee_lines").glob("*.tsv")):
        for row in tsv(part):
            evidence[row["company"]] += 1
    overlaps = sum(1 for _ in tsv(data/'fundraising_summary_period_overlaps.tsv'))
    control_count = sum(int(r['fundraising_cycle_summary_reports']) > 0 for r in controls)
    complete_summary = sum(int(r['fundraising_cycle_eligible_reports']) > 0 and
                           r['fundraising_cycle_summary_reports'] == r['fundraising_cycle_eligible_reports'] for r in controls)
    crossing = sum(int(r['fundraising_cycle_crossing_reports']) for r in controls)
    ambiguous_refunds = sum('cannot uniquely bind' in r['disposition']
                            for r in tsv(data/'employee_conduit_refund_checks.tsv'))
    latest_conduit = max(r['cov_through'] for r in tsv(data/'conduit_reports.tsv'))
    audit = 'audit: incomplete independent source review of the new employer and fundraising rows remains open.'
    if difference:
        audit = 'audit: incomplete reference replay differences and independent source review remain open.'
    line = [
        '# Employee-gift and fundraising controls',
        '',
        f"The analysis joins employee gifts from {len(evidence)-2} control employers in the FEC archive through Dec. 3 to the study’s consensus coding of {len(controls)} members’ X posts about Nvidia, Jensen Huang and AI chips for China. It uses the same member committee map, latest reports, reported reversals, ActBlue and WinRed earmarks, uncovered 48-hour notices and documented shared allocations as the Nvidia reference. The two conduits’ latest reports cover through {latest_conduit[:4]}-{latest_conduit[4:6]}-{latest_conduit[6:]}. [Employer patterns and spellings](../data/controls/employer_patterns.tsv).",
        (f"Both reference reruns matched the matched Nvidia filing replay for all {len(controls)} members, to the cent and by gift count, from Jan. 1, 2025 and Jan. 1, 2026. The {caps} control-employer shared-allocation cap alerts had separate filed gross earmarks for {cap_supported}/{len(allocation_proof)} allocation lines. [Independent reproduction instructions](../AGENTS.md) and [allocation evidence](../data/controls/control_shared_cap_dispositions.tsv)." if not difference else
         f"The reference replay has {len(difference)} member/company/date differences. See [the filing differences](replay_differences.tsv)."),
        f"Fundraising is signed, nonmemo itemised individual Schedule A receipts and the count of positive entries. 2026 cycle-to-date totals sum Form 3 and 3X period receipts. This yields summary dollars for {control_count} members, with every eligible summary present for {complete_summary}. Gross committee totals include transfers. {crossing} summary periods cross into 2025 and contribute only to the dated itemised measure. Explicit cross-form amendments supersede the earlier report. {overlaps} overlapping cycle periods remain. [Report totals](../data/controls/fundraising_by_report.tsv) and [filing dispositions](../data/controls/fundraising_report_dispositions.tsv).",
        '',
        '## Did members post on the subject or post criticism?',
        '',
        'Cells are exposed cases / exposed noncases / unexposed cases / unexposed noncases. Parentheses give Woolf 95% intervals. An exposure means positive net dollars since Jan. 1, 2025. The outcomes use the study’s consensus coding.',
        '',
        '| Window | Exposure | Subject | Criticism | Criticism among subject posters |',
        '| --- | --- | --- | --- | --- |',
    ]
    for w, display in WINDOW.items():
        for e in ('tech_other', 'non_tech', 'ai_platforms', 'chip_companies'):
            fields = [crude(odds[w,e,o]) for o in (SUBJECT, CRITICISM, 'critical_given_about')]
            line.append('| ' + ' | '.join([f'{display} (n={cohort_labels[w]})', LABELS[e], *fields]) + ' |')
    line.extend([
        '',
        '## Overlap between employers',
        '',
        '| Window | Other tech among members with neither reference employer, subject | Same comparison, criticism | Adding Anthropic among members with other tech gifts, subject / criticism |',
        '| --- | --- | --- | --- |',
    ])
    for w, display in WINDOW.items():
        line.append('| ' + ' | '.join([display, crude(contrast[w]['subject'], 'subject_'),
                                      crude(contrast[w]['criticism'], 'criticism_'),
                                      ' · '.join(estimate(contrast[w]['adding'], field+'_') for field in ('subject','criticism'))]) + ' |')
    line.extend([
        '',
        '## Fundraising size and adjusted estimates',
        '',
        'Each pair gives the subject and criticism ORs with 95% intervals. Fundraising terciles keep ties together. The log-dollar unit is one unit of log(1 + dollars).',
        '',
        '| Window | Fundraising log dollars alone | Middle vs. bottom tercile | Top vs. bottom tercile |',
        '| --- | --- | --- | --- |',
    ])
    for w, display in WINDOW.items():
        cells = [' / '.join(estimate(models[w, o, model, term]) for o in (SUBJECT, CRITICISM)) for model, term in
                 [('fundraising_log_dollars_only','fundraising_log_dollars'),
                  ('fundraising_terciles_only','fundraising_middle_vs_bottom'),
                  ('fundraising_terciles_only','fundraising_top_vs_bottom')]]
        line.append('| ' + ' | '.join([display, *cells]) + ' |')
    line.extend([
        '',
        'The adjusted indicator model includes all four employee-gift exposures, fundraising, party, chamber, the four study committee flags and all-post volume.',
        '',
        '| Window | Anthropic | Nvidia | Other technology | Non-technology |',
        '| --- | --- | --- | --- | --- |',
        *summarize_model(models, 'employee_indicators_adjusted'),
        '',
        f"The dose view uses {LABELS.get(dose[0]['exposure'], 'OpenAI' if dose[0]['exposure'] == 'openai' else dose[0]['exposure'])}, which had the largest pooled lower confidence bound for the subject OR among eligible controls. Pooled subject cases by tier were {dose_cases[SUBJECT]}, and criticism cases were {dose_cases[CRITICISM]}. [Dollar tiers and trend tests](controls/results_controls_dose.tsv) and [full models](controls/results_controls_models.tsv).",
        '',
        '**What this does and does not show.** ' + 'In the crude comparisons, gifts from other technology employees and from non-technology employees went with higher odds of a subject post in every window. For both controls, the pooled criticism odds were higher across all members, and the intervals among subject posters included one. Among members with neither Anthropic nor Nvidia gifts, the other-technology estimates were positive and imprecise. Itemised fundraising alone was positively associated with both outcomes in the second and pooled windows. In the adjusted indicator model, the intervals for both broad employer controls and fundraising included one. The Anthropic indicator intervals stayed above one for both outcomes in the first and pooled windows. Nvidia’s indicator estimates were below one in all three windows, with intervals below one in the first. These comparisons measure associations across members. The timing and available controls leave causal direction unresolved.',
        '',
        f'Employer labels come from the filed employer or occupation fields. Unitemised gifts with no employer-bearing record are unseen. {ambiguous_refunds} candidate refund matches lacked a unique receipt link. Some gift dates overlap the post windows. The second window ends Dec. 4 at 18:44:10 Chicago time. All-post volume includes the posts used in the outcomes. Sparse cells and many comparisons limit precision.',
        '',
        "Rebuild the frozen analysis with `python3 -I reproduce.py`. The filing replay requires the upstream FEC archive.",
        '',
        audit,
    ])
    assert len(line) <= 60, len(line)
    args.out.write_text('\n'.join(line)+'\n')


if __name__ == '__main__':
    main()
