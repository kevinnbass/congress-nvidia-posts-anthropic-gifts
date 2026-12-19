#!/usr/bin/env python3
"""Make the entry's tables, the card and the manifest again from what is in record/ and build/, in one command:

    python3 -I -B build/rebuild.py

Runs, in order: build/make_sources.py, build/make_record.py, build/build_card.py build/spec.json figure,
build/make_manifest.py. (build/make_pages.py, which makes the texts and the crops from the PDFs, is not needed after a change
of the hearing's words; run it first when a PDF changes.) Stops at the first step that fails. Then run build/check.py.
"""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
STEPS = [["build/make_sources.py"], ["build/make_record.py"], ["build/build_card.py", "build/spec.json", "figure"], ["build/make_manifest.py"]]
for step in STEPS:
    r = subprocess.run([sys.executable, "-I", "-B", *step], cwd=HERE)
    if r.returncode:
        print(f"rebuild: {step[0]} failed", file=sys.stderr); sys.exit(r.returncode)
print("rebuild: done")
