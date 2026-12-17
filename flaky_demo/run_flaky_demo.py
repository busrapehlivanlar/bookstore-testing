"""Runs the order-dependent demo before and after the repair, 10 times each.

Usage (from the project root):  python flaky_demo/run_flaky_demo.py [runs]

Run i uses FLAKY_DEMO_SEED=i for both files, so "before" and "after" see the same 10 orders.
Writes flaky_demo/results.md and the raw pytest output of every run to flaky_demo/logs/.
"""
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEMO = ROOT / "flaky_demo"
RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 10


def run(file, seed):
    env = dict(os.environ, FLAKY_DEMO_SEED=str(seed), PYTHONDONTWRITEBYTECODE="1")
    cmd = [sys.executable, "-m", "pytest", "-v", "-p", "no:cacheprovider",
           f"flaky_demo/{file}"]
    proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    out = proc.stdout + proc.stderr
    order = [m.group(1) for m in re.finditer(r"::(test_\w+) (PASSED|FAILED|ERROR)", out)]
    failed = [m.group(1) for m in re.finditer(r"::(test_\w+) (?:FAILED|ERROR)", out)]
    summary = re.findall(r"=+ (.*) in [\d.]+s", out)
    return order, failed, summary[-1] if summary else "?", out


def main():
    (DEMO / "logs").mkdir(exist_ok=True)
    rows, totals = [], {}
    for label, file in (("before", "order_dependent_before.py"), ("after", "order_dependent_after.py")):
        bad = 0
        for seed in range(1, RUNS + 1):
            order, failed, summary, out = run(file, seed)
            (DEMO / "logs" / f"{label}_seed{seed}.txt").write_text(out, encoding="utf-8")
            bad += bool(failed)
            rows.append((label, seed, " -> ".join(o.replace("test_", "") for o in order),
                         summary, ", ".join(failed) or "-"))
            print(f"{label:6} seed {seed:2}: {summary}")
        totals[label] = bad
    with open(DEMO / "results.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("# Flaky-test demonstration results\n\n")
        f.write(f"Command: `python flaky_demo/run_flaky_demo.py {RUNS}` (seed = run number).\n\n")
        f.write("| Version | Seed | Execution order | Outcome | Failing tests |\n|---|---|---|---|---|\n")
        for r in rows:
            f.write("| " + " | ".join(str(x) for x in r) + " |\n")
        f.write(f"\nRuns with at least one failure: before {totals['before']}/{RUNS}, "
                f"after {totals['after']}/{RUNS}.\n")
    print(totals)


if __name__ == "__main__":
    main()
