"""Controlled mutation experiment runner.

Usage (from the project root, with the corrected implementation checked out):

    python mutation/run_mutation.py <label> <test path> [<test path> ...]

Example:

    python mutation/run_mutation.py starter  tests/test_starter.py
    python mutation/run_mutation.py expanded tests

For every mutant in mutation/mutants.py the runner:
  1. checks that the baseline suite passes on the unmodified code,
  2. applies exactly one mutant (one line, one change),
  3. runs pytest on the given test paths (timeout 60 s),
  4. restores the original file (always, also on errors) and re-runs the suite on the restored
     code, stopping if it does not pass (guards against leaked mutants),
and finally checks with `git diff` that bookstore/ is identical to HEAD.

Bytecode caching is disabled and bookstore/__pycache__ is removed before every pytest run.

Classification from the pytest exit code: 1 -> killed (at least one test failed),
0 -> survived, 2/3/4/5 -> invalid (collection/import/usage error), timeout -> timeout.
Equivalence is never decided here; it is a manual analysis recorded in the report.

Output: mutation/results/<label>.md (table) and mutation/results/<label>/<id>.txt (raw pytest output).
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mutants import MUTANTS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
TIMEOUT = 60
# Stale bytecode must never be reused: CPython validates .pyc files by source size and mtime
# (1 s resolution), so a same-size mutant restored within the same second would keep running.
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")


def clear_bytecode():
    for cache in (ROOT / "bookstore").rglob("__pycache__"):
        shutil.rmtree(cache)


def run_pytest(paths):
    clear_bytecode()
    cmd = [sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", *paths]
    try:
        proc = subprocess.run(cmd, cwd=ROOT, env=ENV, capture_output=True, text=True,
                              timeout=TIMEOUT)
    except subprocess.TimeoutExpired as exc:
        return None, (exc.stdout or "") if isinstance(exc.stdout, str) else ""
    return proc.returncode, proc.stdout + proc.stderr


def apply(mutant):
    mid, file, line, _op, old, new = mutant
    path = ROOT / file
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    target = lines[line - 1]
    if target.count(old) != 1:
        raise RuntimeError(f"{mid}: '{old}' does not occur exactly once on {file}:{line}: {target!r}")
    lines[line - 1] = target.replace(old, new)
    path.write_bytes("".join(lines).encode("utf-8"))
    return path, raw, target.strip(), lines[line - 1].strip()


def main():
    label, paths = sys.argv[1], sys.argv[2:]
    out_dir = ROOT / "mutation" / "results" / label
    out_dir.mkdir(parents=True, exist_ok=True)

    code, output = run_pytest(paths)
    (out_dir / "baseline.txt").write_text(output, encoding="utf-8")
    if code != 0:
        sys.exit(f"Baseline suite does not pass (exit {code}); see {out_dir / 'baseline.txt'}")

    rows = []
    for mutant in MUTANTS:
        mid, file, line, op, _old, _new = mutant
        path, original, before, after = apply(mutant)
        try:
            code, output = run_pytest(paths)
        finally:
            path.write_bytes(original)
        check, check_output = run_pytest(paths)
        if check != 0:
            sys.exit(f"ERROR: suite fails on restored code after {mid}:\n{check_output}")
        (out_dir / f"{mid}.txt").write_text(f"{file}:{line}\n- {before}\n+ {after}\n\n{output}",
                                            encoding="utf-8")
        if code is None:
            status = "timeout"
        elif code == 1:
            status = "killed"
        elif code == 0:
            status = "survived"
        else:
            status = f"invalid (exit {code})"
        killers = re.findall(r"^FAILED (\S+)", output, flags=re.M)
        rows.append((mid, f"{file}:{line}", op, before, after, status, killers))
        print(f"{mid} {status:9} {len(killers):3} failing tests")

    clean = subprocess.run(["git", "diff", "--quiet", "--", "bookstore"], cwd=ROOT).returncode == 0
    if not clean:
        sys.exit("ERROR: bookstore/ differs from HEAD after the experiment")

    killed = sum(r[5] == "killed" for r in rows)
    survived = sum(r[5] == "survived" for r in rows)
    other = len(rows) - killed - survived
    with open(ROOT / "mutation" / "results" / f"{label}.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# Mutation run: {label}\n\nTest paths: `{' '.join(paths)}`\n\n")
        f.write("| Mutant | Location | Operator | Original | Mutated | Outcome | Killing tests |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for mid, loc, op, before, after, status, killers in rows:
            k = "<br>".join(f"`{t}`" for t in killers) if killers else "-"
            f.write(f"| {mid} | `{loc}` | {op} | `{before}` | `{after}` | {status} | {k} |\n")
        f.write(f"\nKilled: {killed}, survived: {survived}, timeout/invalid: {other}, total: {len(rows)}.\n")
        f.write("Restoration checks: the suite passed on the restored code after every mutant, and "
                "`git diff --quiet -- bookstore` succeeded after the run.\n")
    print(f"killed {killed}, survived {survived}, other {other}; clean tree: {clean}")


if __name__ == "__main__":
    main()
