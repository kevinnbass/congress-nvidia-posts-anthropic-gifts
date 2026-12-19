#!/usr/bin/env python3
"""Write MANIFEST.sha256 and MANIFEST.tsv for every file of this entry (the two manifests and bytecode aside)."""
import hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
rows = []
for p in sorted(HERE.rglob("*")):
    rel = p.relative_to(HERE).as_posix()
    if p.is_file() and not rel.startswith("MANIFEST") and "__pycache__" not in rel:
        rows.append((rel, hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_size))
(HERE / "MANIFEST.sha256").write_text("".join(f"{s}  {n}\n" for n, s, _ in rows))
(HERE / "MANIFEST.tsv").write_text("path\tsha256\tbytes\n" + "".join(f"{n}\t{s}\t{b}\n" for n, s, b in rows))
print(f"manifest: {len(rows)} files")
