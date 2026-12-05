"""Employer label adjudications observed in the first full filed-spelling census."""
import re

from employer_rules import PATTERNS as CANDIDATE_PATTERNS, REFERENCES

# These values were filed in the employer field while the occupation alone
# matched a target. Keep occupation-field matching for reversed job/company
# entries, while excluding the specific conflicting labels in saved records.
OCCUPATION_CONFLICTS = {
    'google': r'DPWORLD|SELF(?: EMPLOYED)?',
    'amazon': r'LOGICAL LLC',
    'apple': r'WGE',
    'amd': r'PUBLICIS SAPIENT',
    'intel': r'COMPTECH|BAE(?: SYSTEMS)?|RCPS|AGILE DEFENSE|USAF|DOJ/ATF',
    'att': r'BANK OF AMERICA|LAW OFFICES OF TERRY D\. BORK|CWA EMPLOYEE|SELF(?: EMPLOYED)?|SEKF|MCGUIREWOODS LLP',
}
PATTERNS = dict(CANDIDATE_PATTERNS)
for company, conflicting_employer in OCCUPATION_CONFLICTS.items():
    original = CANDIDATE_PATTERNS[company].pattern
    opening = r'(?:^| \| )'
    assert original.startswith(opening)
    company_label = original[len(opening):]
    employer_match = '^' + company_label
    occupation_match = (r'^(?!\s*(?:' + conflicting_employer + r')\s* \| )'
                        r'.*? \| ' + company_label)
    PATTERNS[company] = re.compile(employer_match + '|' + occupation_match)


def matches(employer, occupation):
    label = (employer + ' | ' + occupation).upper()
    return tuple(key for key, pattern in PATTERNS.items() if pattern.search(label))
