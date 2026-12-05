"""Compare subject posting on the five filing bases used by b2-mirror."""
import argparse
from decimal import Decimal
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from analyze import write_table
from inputs import MONEY_FIELDS, indexed, require, rows
from methods import odds_fields, table
import numpy as np

SOURCES = (
    "anthropic_employee_replay_since_2025",
    "anthropic_pac",
    "anthropic_lobbyist_since_2025",
    "nvidia_employee_since_2025",
    "nvidia_lobbyist_since_2025",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--members", required=True, type=Path,
                        help="Member table rebuilt by analyze.py from the frozen inputs")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    members = indexed(rows(args.members), "bioguide").values()
    require(bool(members), "No serving members in the rebuilt member table")
    about = np.array([int(member["consensus_about"]) > 0 for member in members])
    records = []
    for source in SOURCES:
        with_gifts = np.array([Decimal(member[source]) > 0 for member in members])
        cells = table(with_gifts, about)
        definition = (f"All serving members; {MONEY_FIELDS[source]} (positive net amount); "
                      "At least one post about Huang/Nvidia or advanced chip exports to China")
        records.append(dict(analysis="odds ratio", coding="consensus", variant="full recorded window",
                            stratum="all", exposure=f"{source}_any", outcome="any_about", n=len(members),
                            definition=definition, **odds_fields(cells)))
    write_table(args.out, records)


if __name__ == "__main__":
    main()
