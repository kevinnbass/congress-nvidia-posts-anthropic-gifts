#!/usr/bin/env python3
"""Make the entry's tables, the card, the README and the manifest again from what is in record/ and build/, in one command:

    python3 -I -B build/rebuild.py

Runs, in order: build/make_pages.py, build/make_sources.py, build/make_record.py, build/build_card.py build/spec.json figure,
build/make_readme.py, build/make_manifest.py. Stops at the first step that fails. Then run build/check.py.
"""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
STEPS = [["build/make_pages.py"], ["build/make_sources.py"], ["build/make_record.py"], ["build/build_card.py", "build/spec.json", "figure"], ["build/make_readme.py"], ["build/make_manifest.py"]]
for step in STEPS:
    r = subprocess.run([sys.executable, "-I", "-B", *step], cwd=HERE)
    if r.returncode:
        print(f"rebuild: {step[0]} failed", file=sys.stderr); sys.exit(r.returncode)
print("rebuild: done")
