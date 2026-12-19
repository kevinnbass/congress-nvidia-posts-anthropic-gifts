#!/usr/bin/env python3
"""Make the entry's tables, the card, the README and the manifest again from build/ and the cited entries, in one command:

    python3 -I -B build/rebuild.py

Runs, in order: build/make_record.py, build/build_card.py build/spec.json figure, build/make_readme.py, build/make_manifest.py.
The cited entries are read beside this entry (../<entry>/), or in the folder named by the environment variable REPO_FIGURES,
which every step is given unchanged. Stops at the first step that fails. Then run build/check.py.
"""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
STEPS = [["build/make_record.py"], ["build/build_card.py", "build/spec.json", "figure"], ["build/make_readme.py"], ["build/make_manifest.py"]]
for step in STEPS:
    r = subprocess.run([sys.executable, "-I", "-B", *step], cwd=HERE)
    if r.returncode:
        print(f"rebuild: {step[0]} failed", file=sys.stderr); sys.exit(r.returncode)
print("rebuild: done")
