"""Filed company aliases, matched in either the employer or occupation field."""
import re

REFERENCES = {
    'anthropic': re.compile(r'\b(ANTHROPIC|ANTROPIC|ANTRHOPIC|ANTHROPICAI)\b'),
    'nvidia': re.compile(r'\b(NVIDIA|NVDIA|NIVIDIA|NVIDA|NIVIDA|NVIDEA|NVIDIACORP|NVIDIACORPORATION)\b'),
}
GROUPS = {
    'ai_platforms': ('openai', 'google', 'microsoft', 'meta', 'amazon', 'apple'),
    'chip_companies': ('amd', 'intel', 'qualcomm', 'micron', 'broadcom'),
    'non_tech': ('jpmorgan_chase', 'goldman_sachs', 'boeing', 'lockheed_martin', 'pfizer',
                 'walmart', 'comcast', 'att'),
}
GROUPS['tech_other'] = GROUPS['ai_platforms'] + GROUPS['chip_companies']
ALIASES = {
    'openai': r'OPEN[ -]?AI(?:[ -]+(?:OPCO|GLOBAL|HOLDINGS|FOUNDATION|GROUP|PUBLIC BENEFIT CORPORATION|PBC|LP))?',
    'google': r'(?:GOOGLE(?:[ -]+(?:[A-Z]{2}|CLOUD|RESEARCH|FIBER|X|DEEP[ -]?MIND|ALPHABET|YOUTUBE))?|ALPHABET(?:[ -]+GOOGLE)?|(?:GOOGLE[ -]+)?DEEP[ -]?MIND|WAYMO|YOU[ -]?TUBE)(?:\s*\((?:GOOGLE|ALPHABET|DEEP[ -]?MIND|YOUTUBE)\))?',
    'microsoft': r'MICRO[ -]?SOFT(?:[ -]+(?:RESEARCH|AZURE|AI|GAMING|CLOUD))?',
    'meta': r'(?:META(?:[ -]+(?:PLATFORMS|REALITY LABS|AI|RESEARCH))?|FACE[ -]?BOOK)(?:\s*\((?:FACE[ -]?BOOK|META|META PLATFORMS)\))?',
    'amazon': r'(?:AMAZON(?:\.COM)?(?:[ -]+(?:WEB[ -]+SERVICES|AWS|DEVELOPMENT CENTER(?: U\.?S\.?)?|DATA SERVICES|SERVICES(?: LLC)?|DIGITAL SERVICES|RETAIL|LOGISTICS|STUDIOS|PRIME VIDEO|FULFILLMENT(?: CENTER)?))?|AWS)(?:\s*\((?:AWS|AMAZON(?: WEB SERVICES)?)\))?',
    'apple': r'APPLE(?:[ -]+(?:COMPUTER|RETAIL|STORE|OPERATIONS|SERVICES))?',
    'amd': r'(?:AMD|ADVANCED[ -]+MICRO[ -]+DEVICES)(?:\s*\((?:AMD|ADVANCED MICRO DEVICES)\))?',
    'intel': r'INTEL(?:[ -]+(?:FOUNDRY|PRODUCTS))?',
    'qualcomm': r'QUALCOMM(?:[ -]+TECHNOLOGIES)?',
    'micron': r'MICRON(?:[ -]+(?:TECHNOLOGY|SEMICONDUCTOR(?: PRODUCTS)?|MEMORY))?',
    'broadcom': r'BROADCOM(?:[ -]+(?:LIMITED|SEMICONDUCTOR|SOFTWARE))?',
    'jpmorgan_chase': r'(?:J\.?[ -]*P\.?[ -]*MORGAN(?:[ -]*(?:CHASE(?:[ -]+(?:BANK|BANKING|AND CO\.?|& CO\.?))?|SECURITIES|ASSET MANAGEMENT|PRIVATE BANK))?|CHASE[ -]+BANK)(?:\s*\(JPMC\))?|JPMC',
    'goldman_sachs': r'(?:THE[ -]+)?GOLDMAN[ -]*SACHS(?:[ -]+(?:GROUP|BANK(?: USA)?|ASSET MANAGEMENT|AND CO\.?|& CO\.?))?',
    'boeing': r'(?:THE[ -]+)?BOEING(?:[ -]+(?:COMPANY|COMMERCIAL AIRPLANES|DEFENSE(?:,? SPACE (?:&|AND) SECURITY)?|GLOBAL SERVICES))?',
    'lockheed_martin': r'LOCKHEED[ -]+MARTIN(?:[ -]+(?:AERONAUTICS|SPACE(?: SYSTEMS)?|MISSILES AND FIRE CONTROL|ROTARY AND MISSION SYSTEMS))?',
    'pfizer': r'PFIZER(?:[ -]+(?:PHARMACEUTICALS|GLOBAL SUPPLY))?',
    'walmart': r'WAL[ -]?MART(?:[ -]+(?:STORES|ASSOCIATES|US|U\.S\.|LABS|GLOBAL TECH))?',
    'comcast': r'COMCAST(?:[ -]+(?:CABLE(?: COMMUNICATIONS)?|BUSINESS|NBCUNIVERSAL|NBC UNIVERSAL))?',
    'att': r'(?:AT[ &.\-]*T|AMERICAN TELEPHONE (?:AND|&) TELEGRAPH)(?:[ -]+(?:SERVICES|MOBILITY|COMMUNICATIONS|CORPORATE|LABS|WIRELESS|BROADBAND))?',
}
# Reserve separators for the two fields as joined by the original ledger.
LEGAL = r'(?:\s*,?\s+(?:INC(?:ORPORATED)?|CORP(?:ORATION)?|CO(?:MPANY)?|L\.?L\.?C|L\.?L\.?P|L\.?P|LTD|LIMITED|N\.?A))?'
PATTERNS = dict(REFERENCES, **{
    name: re.compile(r'(?:^| \| )\s*(?:' + alias + ')' + LEGAL + r'[.\s]*(?= \| |$)')
    for name, alias in ALIASES.items()
})
# Literal prefilter only. Every valid regular-expression alternative contains
# one of these, and the filed fields still have to pass PATTERNS.
STEMS = (
    'NVIDIA', 'NVDIA', 'NIVIDIA', 'NVIDA', 'NIVIDA', 'NVIDEA',
    'ANTHROP', 'ANTROPIC', 'ANTRHOPIC', 'OPEN', 'GOOGLE', 'ALPHABET',
    'DEEP', 'WAYMO', 'TUBE', 'MICRO', 'META', 'FACE', 'AMAZON', 'AWS',
    'APPLE', 'AMD', 'INTEL', 'QUALCOMM', 'MICRON', 'BROADCOM', 'MORGAN',
    'CHASE', 'JPMC', 'GOLDMAN', 'BOEING', 'LOCKHEED', 'PFIZER', 'MART',
    'COMCAST', 'AT&T', 'ATT', 'AT T', 'AT.', 'AT-', 'AMERICAN TELEPHONE',
)


def matches(employer, occupation):
    text = (employer + ' | ' + occupation).upper()
    return tuple(company for company, pattern in PATTERNS.items() if pattern.search(text))
