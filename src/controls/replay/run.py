"""Replay the employer and fundraising inputs from a prepared local FEC archive."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
STEPS = ("scan_conduits", "employees", "reconcile_employee", "conduit_refunds", "audit_caps", "aggregate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True, help="Daily FEC ZIP files and the filings index.")
    parser.add_argument("--filing-inputs", type=Path, required=True,
                        help="Saved filings and metadata, member committee map and committee master data.")
    parser.add_argument("--out", type=Path, required=True, help="New or resumable output folder.")
    parser.add_argument("--step", choices=STEPS, help="Run only this stage using the prior intermediate files.")
    args = parser.parse_args()
    archive, inputs, out = (path.resolve() for path in (args.archive, args.filing_inputs, args.out))
    required = (archive / "index.sqlite", inputs / "members.sqlite", inputs / "races.json")
    if not all(path.is_file() for path in required):
        parser.error("the archive index, member SQLite map and race map are required")
    if out in {archive, inputs} or any(out.is_relative_to(path) for path in (archive, inputs)):
        parser.error("choose an output directory separate from the read-only filing inputs and archive")
    for name in ("tables", "work"):
        (out / name).mkdir(exist_ok=True, parents=True)
    env = dict(os.environ, CONTROL_REPLAY_ARCHIVE=str(archive), CONTROL_REPLAY_FILINGS=str(inputs),
               CONTROL_REPLAY_OUTPUT=str(out), OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    # Keep sibling modules importable in isolated mode, without using the caller's PYTHONPATH.
    program = ("import runpy, sys; from pathlib import Path; "
               "script = Path(sys.argv[1]); sys.argv = sys.argv[1:]; "
               "sys.path[:0] = [str(script.parent), str(script.parent.parent)]; "
               "runpy.run_path(str(script), run_name='__main__')")
    for step in (args.step,) if args.step else STEPS:
        subprocess.run([sys.executable, "-I", "-B", "-c", program, str(HERE / f"{step}.py")],
                       cwd=out, env=env, check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
