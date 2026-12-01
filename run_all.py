"""Run Project 1 from start to finish.

Usage:
    python run_all.py             run every step
    python run_all.py --quick     run only the first four steps (tests, dataset check, parquet file, EDA)
    python run_all.py --list      show the steps and stop
    python run_all.py --start 8   start at step 8 (after a failure)
"""

import argparse
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

# The repository folder (the folder this file is in)
ROOT = Path(__file__).resolve().parent

# The printed output of every step is saved here (git ignores this folder)
LOG_DIR = ROOT / "p1_monitoring_budget" / "logs"

# Start of the module path of the project scripts
SRC = "p1_monitoring_budget.src."

# Each step: name, arguments after "python", and True if the quick run includes it
STEPS = [
    ("unit tests", ["-m", "pytest", "-q"], True),
    ("dataset check", ["data/download.py"], True),
    ("parquet file", ["-m", SRC + "load_data"], True),
    ("EDA figures and checks", ["-m", SRC + "eda"], True),
    ("baseline models", ["-m", SRC + "baseline"], False),
    ("baseline table", ["-m", SRC + "analyze"], False),
    ("column check", ["-m", SRC + "column_check"], False),
    ("regime (i)", ["-m", SRC + "run_experiment"], False),
    ("regime (ii)", ["-m", SRC + "run_regime2"], False),
    ("regime tables", ["-m", SRC + "analyze_regimes"], False),
    ("host-keyed spread", ["-m", SRC + "host_keyed_spread"], False),
    ("robustness checks", ["-m", SRC + "robustness"], False),
    ("figures 1 to 3", ["-m", SRC + "figures"], False),
    ("summary table", ["-m", SRC + "summary_table"], False),
    ("print: results overview", ["-m", SRC + "inspect_results"], False),
    ("print: scorer", ["-m", SRC + "inspect_scorer"], False),
    ("print: scorer leaf 3", ["-m", SRC + "inspect_leaf3"], False),
    ("print: scorer on three splits", ["-m", SRC + "inspect_splits"], False),
    ("print: all models", ["-m", SRC + "inspect_more"], False),
]


def slug(name):
    # A file name made from the step name
    return "".join(c if c.isalnum() else "_" for c in name)


def run_step(number, total, name, args):
    # Show the step, run it, print its output and save the output in a log file
    print(f"\n=== step {number} of {total}: {name} ===", flush=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOG_DIR / f"{number:02d}_{slug(name)}.txt"
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")

    start = time.time()
    with open(log_path, "w", encoding="utf-8") as log:
        process = subprocess.Popen(
            [sys.executable] + args,
            cwd=ROOT, env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        )
        for line in process.stdout:
            print(line, end="", flush=True)
            log.write(line)
        process.wait()
    return process.returncode, time.time() - start


def main():
    parser = argparse.ArgumentParser(description="Run Project 1 from start to finish.")
    parser.add_argument("--quick", action="store_true", help="only tests, dataset check, parquet file and EDA")
    parser.add_argument("--list", action="store_true", help="show the steps and stop")
    parser.add_argument("--start", type=int, default=1, help="start at this step number")
    args = parser.parse_args()

    # A strange character in the output must not stop the run
    sys.stdout.reconfigure(errors="replace")

    # The quick run uses only the steps marked True
    steps = [s for s in STEPS if s[2]] if args.quick else STEPS

    if args.list:
        for number, (name, command, _) in enumerate(steps, start=1):
            print(f"{number:2d}. {name}")
        return

    print("Python", sys.version.split()[0], "on", platform.platform())
    results = []
    total_start = time.time()

    for number, (name, command, _) in enumerate(steps, start=1):
        if number < args.start:
            continue
        code, seconds = run_step(number, len(steps), name, command)
        results.append((number, name, seconds))

        # Stop at the first step that fails
        if code != 0:
            print(f"\nSTOPPED: step {number} ({name}) failed with exit code {code}.")
            print(f"Fix the problem, then continue with: python run_all.py --start {number}" + (" --quick" if args.quick else ""))
            sys.exit(1)

    print("\n=== time per step ===")
    for number, name, seconds in results:
        print(f"{number:2d}. {name:35s} {seconds / 60:7.1f} min")
    print(f"total {(time.time() - total_start) / 60:.1f} min")
    print("Done. Run 'git status --short' to compare the results with the committed files.")


if __name__ == "__main__":
    main()