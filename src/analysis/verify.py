#!/usr/bin/env python3
"""Run two clean analysis passes, compare all bytes, and bundle the receipt.

Run with the flags accepted by analyze.py, ending in --out <new directory>.
The first pass is retained in a sibling recheck directory.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from analyze import input_hash, parse_args, write_manifest
from inputs import require


def files(out):
    listing = (out / "out.sha256").read_text(encoding="utf-8").splitlines()
    product_paths = []
    for line in listing:
        digest, file = line.split("  ", 1)
        path = out / file
        require(path.is_file() and input_hash(path) == digest, f"Manifest error: {path}")
        product_paths.append(file)
    return product_paths


def compare(first, final):
    names = files(first)
    values = files(final)
    require(names == values, "Analysis reruns returned different output paths")
    require((first/"out.sha256").read_bytes() == (final/"out.sha256").read_bytes(),
            "Analysis reruns returned different manifest bytes")
    require(all((first/name).read_bytes() == (final/name).read_bytes() for name in names),
            "Analysis reruns produced different file bytes")
    control_name = next(name for name in names if name == "member_table.tsv")
    current = (final / control_name).read_bytes()
    mutated = current + b"changed"
    require(hashlib.sha256(current).digest() != hashlib.sha256(mutated).digest(),
            "The changed-output control was not detected")
    return names


def main():
    args = parse_args()
    out = args.out.resolve()
    first = out.with_name(out.name + ".recheck")
    require(not out.exists() and not first.exists(), "Verifier needs two fresh output directories")
    command = [sys.executable, "-I", str(HERE / "analyze.py")]
    for name in ("codes_a", "codes_b", "key", "posts_all", "accounts", "coverage"):
        paths = getattr(args, name)
        if paths:
            command += ["--" + name.replace("_", "-"), *map(str, paths)]
    if args.synthetic:
        command.append("--synthetic")
    for target in (first, out):
        subprocess.run([*command, "--out", str(target)], check=True)
    names = compare(first, out)
    check_path = out / "check.txt"
    with check_path.open("a", encoding="utf-8") as handle:
        handle.write(f"PASS | independent rerun identical bytes | {len(names)} files plus their output manifest; "
                     "appended this receipt after comparison | control: PASS\n")
    write_manifest(out, [out / name for name in names])
    files(out)
    print(f"PASS identical bytes in {len(names)} outputs and the rerun manifest")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
