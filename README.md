# Online Bookstore testing project

Student: Büşra Pehlivanlar (220315051) - individual project.
Repository: https://github.com/busrapehlivanlar/bookstore-testing (private).
Report: `report/Bookstore_Test_Report.pdf` (editable copy: `.docx`).

The requirements in the project brief are the test oracle; the implementation is not the
specification. The original starter code is preserved as git tag `baseline-original`, the corrected
code as tag `corrected`.

## Running the final tests

From this directory (the one containing `requirements.txt`), with Python 3.12:

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

Expected result: 84 passed; 100 % statement and 100 % branch coverage.

## Reproducing the other experiments

    # mutation experiment (21 mutants, starter vs expanded suite)
    python mutation/run_mutation.py round1_starter tests/test_starter.py
    python mutation/run_mutation.py round1_expanded tests
    python mutation/equivalence_check.py

    # flaky (order-dependent) test demonstration, 10 runs before and after the repair
    python flaky_demo/run_flaky_demo.py 10

## Contents

| Path | Content |
|---|---|
| `bookstore/` | application (corrected) |
| `tests/` | `test_starter.py` (supplied, unchanged), `test_pricing.py`, `test_orders.py` |
| `.github/workflows/tests.yml` | CI workflow (supplied, unchanged) |
| `docs/` | requirement IDs, test designs, defect reports, mutation, CI and flaky-test analyses |
| `mutation/` | mutant definitions, runner, equivalence check, mutation log and raw outputs |
| `flaky_demo/` | flaky-test demonstration (not collected by the main suite) |
| `evidence/` | baseline, expanded-suite, fix, coverage and CI outputs |
| `report/` | final report |
