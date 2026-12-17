# Continuous integration

Repository: https://github.com/busrapehlivanlar/bookstore-testing (private)
Workflow: `.github/workflows/tests.yml` (supplied with the starter project, not modified).

## Workflow inspection

| Aspect | Setting in `tests.yml` | Meaning |
|---|---|---|
| Trigger | `on: [push, pull_request]` | Runs on every push to any branch or tag and on every pull request. |
| Runner | `runs-on: ubuntu-latest` | GitHub-hosted Linux VM, fresh for every run (no state carried between runs). |
| Checkout | `actions/checkout@v4` | Gets the pushed commit. |
| Python version | `actions/setup-python@v5`, `python-version: '3.12'` | Same major/minor version as the local environment (3.12.10). |
| Installation | `python -m pip install -r requirements.txt` | Installs pytest (>=8,<9) and pytest-cov (>=5,<8); ranges, not pinned versions. |
| Tests and coverage | `python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` | Runs the whole suite (all of `tests/`) with statement and branch coverage; a failing test makes the step exit with code 1 and the job fail. |
| Artifact upload | `actions/upload-artifact@v4`, `if: always()`, name `coverage`, path `coverage.xml` | Uploads the coverage report even when the test step fails. |

Observations:

- The workflow has no coverage threshold (`--cov-fail-under`), so a drop in coverage does not fail
  the build; only failing tests do.
- Dependency versions are ranges, so two runs on different days may use different pytest
  versions. The runs below used pytest 8.4.2 and pytest-cov 7.1.0 (see the logs).
- GitHub shows an annotation that the actions target Node.js 20, which is deprecated and forced to
  run on Node.js 24. It is a warning only and did not affect the results.

## The three recorded runs

| # | Commit | Change | Run | Result |
|---|---|---|---|---|
| 1 | `5d73a7f` | corrected implementation + full suite | [50139683561](https://github.com/busrapehlivanlar/bookstore-testing/actions/runs/50139683561) | success: 84 passed, 100 % statements and branches |
| 2 | `0a455d2` | temporary fault: `subtotal >= 15000` -> `subtotal > 15000` in `shipping_fee` (violates R-P4) | [50139895552](https://github.com/busrapehlivanlar/bookstore-testing/actions/runs/50139895552) | failure: 5 failed, 79 passed |
| 3 | `6600d02` | `git revert` of the fault | [50140115301](https://github.com/busrapehlivanlar/bookstore-testing/actions/runs/50140115301) | success: 84 passed |

Failing tests in run 2 (from `evidence/04_ci/run2_temporary_fault/failed_log.txt`):

```
FAILED tests/test_pricing.py::test_shipping_free_at_or_above_threshold[boundary15000-flags-FF] - assert 1000 == 0
FAILED tests/test_pricing.py::test_shipping_free_at_or_above_threshold[boundary15000-flags-FT] - assert 1500 == 0
FAILED tests/test_pricing.py::test_shipping_free_at_or_above_threshold[boundary15000-flags-TF] - assert 500 == 0
FAILED tests/test_pricing.py::test_shipping_free_at_or_above_threshold[boundary15000-flags-TT] - assert 500 == 0
FAILED tests/test_pricing.py::test_order_total[T-E2-coupon-boundary15000] - assert 15250 == 14250
```

In run 2 the test step failed (exit code 1) and the artifact step still ran because of
`if: always()`, so the coverage report of the failing build is available too.
The fault and its revert are both kept in the history; `bookstore/` after `6600d02` is identical
to `5d73a7f`.

## Earlier runs that also show regression detection

Before the defects were fixed, the history produced the same pattern without any planned fault:
the original implementation with only the starter tests passed CI (e.g. commit `ee117d7`), the
commit that added the expanded suite failed (`ad1aafd`, 7 failed), and CI turned green again after
the fixes (`b7d068d`). The faulty code was green while the suite was weak: CI can only report what
the tests check.

## Evidence

`evidence/04_ci/run1_success/`, `run2_temporary_fault/`, `run3_restored/`: `run_summary.txt`
(`gh run view`), `full_log.txt` (`gh run view --log`), `failed_log.txt` for run 2
(`gh run view --log-failed`) and the downloaded `coverage` artifact.
