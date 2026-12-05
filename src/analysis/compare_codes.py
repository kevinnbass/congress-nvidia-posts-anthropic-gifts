"""Compare a completed blind read with a second read using the published agreement rules."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

from analyze import agreement, write_table
from inputs import indexed, load_codes, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", required=True, type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    key = indexed(rows(args.blind), "pid")
    reference = load_codes([args.reference], key)
    candidate = load_codes([args.candidate], key)
    summary, _ = agreement(reference, candidate)
    if args.out.exists():
        parser.error("choose a new output file")
    write_table(args.out, summary)
    print(f"{len(key)} posts compared, agreement written to {args.out}")


if __name__ == "__main__":
    main()
