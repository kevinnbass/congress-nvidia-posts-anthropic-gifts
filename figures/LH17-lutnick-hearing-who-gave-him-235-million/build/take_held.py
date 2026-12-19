#!/usr/bin/env python3
"""Copy the held sources into record/, each only if its sha256 is the one named here (any other copy is refused).

    python3 -I -B build/take_held.py LH7_ENTRY_FOLDER DIG_PAGES_FOLDER ROSTER_PAGES_FOLDER

LH7_ENTRY_FOLDER     the entry LH7-lutnick-hearing-what-congress-gave of this repository: its record/ holds the hearing's
                     captions, the keeper's reading of the sound, Public Law 119-74 and the two Budget Appendix chapters,
                     copied here unchanged (the same sha256 as in that entry)
DIG_PAGES_FOLDER     the saved pages of the dig D7 (each fetched 2026-12-19 from senate.gov or appropriations.senate.gov)
ROSTER_PAGES_FOLDER  the saved pages of the dig M2 (the Banking Committee's membership page, fetched 2026-12-19)
"""
import hashlib, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
LH7 = {
    "committee_captions_lines.tsv": "4d1dd2cc0435a3d1289267d6e955b8409604290b796acd8236194d311c34d7c8",
    "sound_reading_of_record_3_lh7.tsv": "f7c7498ec8561c41ba1e9eb5a59718cb5102bce793d331eee0cc7bba185d4e32",
    "PLAW-119publ74.pdf": "932d086758adb86542fe62f0ba7eb936d580907cfbb69e2a4f47d50a11501684",
    "PLAW-119publ74.txt": "789e5b1a350955916dcf9df622b2a77e5d4682dd2dc862defd2223c8859ef454",
    "BUDGET-2026-APP-2-6.pdf": "017c84c4c0c2bf6fee03201775d1abe9ec76fbbf1c9bc8732c3446e38a7f4bb3",
    "BUDGET-2026-APP-2-6.txt": "607052717109a377cc7d10b5d01a3ff4a5ae5061269398ab92254ba2e93e2584",
    "BUDGET-2027-APP-2-6.pdf": "a7c7e12eddd33612364194b0e9138b43da42e2894375da02ba315688ef3ab301",
    "BUDGET-2027-APP-2-6.txt": "dc635492f5fbfc14046019374311f454ddb665e40e8e3bf3b2a4da98644b71c6",
}
DIG = {
    "senate_vote_119_2_00011.xml": "b26ec9898899f33a23b55d3906a6d48d0a6e9d183a15ea574c77257fc3f38126",
    "sac_cjs_subcommittee.html": "8a9b8652ce3785e3d77b54c708982ed4af3d76512db8e5a84a92ff087ac60b8d",
    "sac_members.html": "5fc579336cc3777ff515128da15766dbe739ed8a7b9d2c0a57cde5b9d6726ef4",
    "fy26_cjs_senate_report.pdf": "b2147931e0f62e4b7d11c08977cacf3dba57576ef23d69744e6b48c46538f0c7",
    "cjsfy2027.pdf": "1d67ee92bf369543086e8f18368ce65417e1d3301ab0d66981e4c8bb0b43f662",
    "sac_five_fy27_bills.html": "c9f060c96ca3276316681a18abd72758ce29ab4c5715104accbff0b35302ed13",
    "sac_82_15_release.html": "b7259b644efcff184cbaf26d849a0ebba907cc819ced4d23fc9b73dc46d316cb",
}
ROSTER = {"banking_membership.html": "aa729ee5cd8c1023c844494010219751f34a13e3bfba1fbca1fac405db66acdb"}


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr); return 2
    n = 0
    for folder, names in ((Path(argv[0]) / "record", LH7), (Path(argv[1]), DIG), (Path(argv[2]), ROSTER)):
        for name, want in names.items():
            got = hashlib.sha256((folder / name).read_bytes()).hexdigest()
            if got != want:
                print(f"take_held: {name} is not the copy named (sha256 {got})", file=sys.stderr); return 1
            shutil.copyfile(folder / name, HERE / "record" / name); n += 1
    print(f"take_held: {n} files, each the copy its sha256 names")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
