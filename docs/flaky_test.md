# Flaky / order-dependent test investigation

All files are in `flaky_demo/`, separate from the final suite. The file names do not match
pytest's `test_*.py` pattern, so `python -m pytest` (locally and in CI) never collects them; the
main suite still collects exactly 84 tests.

## The unstable tests (`order_dependent_before.py`)

Three tests share one module-level object, `SHOP = Bookstore({'A': 5})`:

| Test | Reads / writes shared state | Role |
|---|---|---|
| `test_full_stock_is_available` | expects stock 5 | victim: fails if an order was placed before it |
| `test_place_order` | places `O1`, stock 5 -> 3 | polluter: changes state seen by later tests |
| `test_ship_order` | ships `O1` | dependent: raises `KeyError` unless `test_place_order` ran first |

**Cause:** the tests are not independent. Their outcome depends on which tests ran before them in
the same process, not on the code under test. In the order in which they are written, pytest's
default, all three pass (`flaky_demo/logs/before_default_order.txt`), so the problem stays hidden
until the order changes: a test is run alone, a test is added or renamed, tests are selected with
`-k`, or a plugin randomises or parallelises the order.

## How the instability was made observable and reproducible

`flaky_demo/conftest.py` shuffles the collected tests with `random.Random(seed)`, where the seed
comes from the environment variable `FLAKY_DEMO_SEED`. The shuffling is the controlled dependency:
every order can be reproduced exactly from its seed. `flaky_demo/run_flaky_demo.py` runs each
version 10 times with seeds 1-10, so both versions see the same 10 orders.

## Repair (`order_dependent_after.py`)

Isolation: a `shop` fixture creates a new `Bookstore` for every test, and `test_ship_order`
places its own order instead of relying on another test. The assertions are unchanged; only the
setup moved from shared module state into each test.

## Results (10 runs each, `flaky_demo/results.md`)

| Seed | Execution order | Before repair | After repair |
|---|---|---|---|
| 1 | place -> ship -> full_stock | 1 failed (full_stock) | 3 passed |
| 2 | place -> ship -> full_stock | 1 failed (full_stock) | 3 passed |
| 3 | place -> ship -> full_stock | 1 failed (full_stock) | 3 passed |
| 4 | ship -> place -> full_stock | 2 failed (ship, full_stock) | 3 passed |
| 5 | full_stock -> place -> ship | 3 passed | 3 passed |
| 6 | place -> full_stock -> ship | 1 failed (full_stock) | 3 passed |
| 7 | ship -> full_stock -> place | 1 failed (ship) | 3 passed |
| 8 | ship -> place -> full_stock | 2 failed (ship, full_stock) | 3 passed |
| 9 | full_stock -> ship -> place | 1 failed (ship) | 3 passed |
| 10 | place -> full_stock -> ship | 1 failed (full_stock) | 3 passed |
| **Runs with a failure** | | **9 / 10** | **0 / 10** |

Seed 5 is the only order in which the unrepaired tests pass, and it is the written order. Every
failure matches the cause: `full_stock` fails whenever it runs after `place`, and `ship` fails
whenever it runs before `place`.

## Relation to the main suite

The main suite avoids this problem by design: `tests/test_orders.py` obtains a fresh `Bookstore`
from the `shop` / `shop_with_order` fixtures in every test, and the pricing functions are pure (no
state). `test_inventory_is_copied_from_constructor_argument` also checks that a `Bookstore` copies
the dictionary it receives, so two objects created from the same data cannot share stock.

Reproduce: `python flaky_demo/run_flaky_demo.py 10` (raw logs in `flaky_demo/logs/`).
