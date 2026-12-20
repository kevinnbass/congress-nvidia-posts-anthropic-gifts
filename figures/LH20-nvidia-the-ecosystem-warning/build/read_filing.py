"""Read an SEC filing. S5 is stored as consecutive portions of the original PDF."""

import csv
from hashlib import sha256
from pathlib import Path


FILE = "record/nvda-20260125.pdf"
SIZE = 24_481_462
SHA256 = "510a0b90a6ae3751842c5cdcfcf2ca3683e663e718e118c171da190817cfdde1"
PART_SIZE = 5_000_000
FIELDS = ("source_id", "file", "part", "path", "bytes", "sha256", "file_bytes", "file_sha256")


def read_filing(path):
    """Return the original bytes for a filename in the table of SEC documents."""
    path = Path(path)
    if path.name != Path(FILE).name:
        return path.read_bytes()

    if path.exists():
        raise ValueError(f"Keep {FILE} in separate parts.")
    count = (SIZE + PART_SIZE - 1) // PART_SIZE
    with (path.parent / "parts.tsv").open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
        if tuple(next(reader, ())) != FIELDS:
            raise ValueError("Unexpected columns in parts.tsv")
        rows = list(reader)
    if len(rows) != count:
        raise ValueError(f"Expected {count} rows for {FILE} in parts.tsv")

    names = {f"{path.name}.part{i:02d}" for i in range(1, count + 1)}
    actual = {p.name for p in path.parent.glob(path.name + ".part*")}
    if names != actual:
        raise ValueError(f"Missing or extra parts for {FILE}: {sorted(names ^ actual)}")

    data = bytearray()
    for i, row in enumerate(rows, 1):
        name = f"{FILE}.part{i:02d}"
        size = min(PART_SIZE, SIZE - len(data))
        if (len(row) != len(FIELDS) or row[:5] != ["S5", FILE, str(i), name, str(size)]
                or row[6:] != [str(SIZE), SHA256]):
            raise ValueError(f"Expected the original report and part {i} in parts.tsv")
        part = (path.parent / Path(name).name).read_bytes()
        if len(part) != size or sha256(part).hexdigest() != row[5]:
            raise ValueError(f"Length or SHA-256 differs for {name}")
        data.extend(part)
    if len(data) != SIZE or sha256(data).hexdigest() != SHA256:
        raise ValueError(f"Length or SHA-256 differs for the complete {FILE}")
    return bytes(data)
