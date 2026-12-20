#!/usr/bin/env python3
"""List the entry files in a stable order with SHA-256 digests and byte counts."""

from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
MANIFESTS = {"MANIFEST.sha256", "MANIFEST.tsv"}


def main():
    sums = []
    table = ["path\tsha256\tbytes\n"]
    for path in sorted(HERE.rglob("*")):
        relative = path.relative_to(HERE)
        name = relative.as_posix()
        if name in MANIFESTS or "__pycache__" in relative.parts or not path.is_file():
            continue
        data = path.read_bytes()
        digest = sha256(data).hexdigest()
        sums.append(f"{digest}  {name}\n")
        table.append(f"{name}\t{digest}\t{len(data)}\n")
    (HERE / "MANIFEST.sha256").write_bytes("".join(sums).encode("utf-8"))
    (HERE / "MANIFEST.tsv").write_bytes("".join(table).encode("utf-8"))
    print(f"manifest: {len(sums)} files")


if __name__ == "__main__":
    main()
