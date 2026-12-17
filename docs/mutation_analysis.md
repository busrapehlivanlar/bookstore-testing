# Controlled mutation experiment

## Setup

- Baseline: corrected implementation (tag `corrected`); both suites pass on it.
- Suites compared on the same mutants:
  - **starter**: `tests/test_starter.py` (2 tests, unchanged from the original project)
  - **expanded**: `tests/` (starter + `test_pricing.py` + `test_orders.py`, 84 tests)
- 21 single-change mutants (`mutation/mutants.py`), operators: relational (ROR, 8),
  arithmetic (AOR, 5), logical/Boolean (LOR, 4), constant replacement (CRP, 4).
- Runner: `mutation/run_mutation.py`. For each mutant it applies one change, runs pytest,
  restores the file, re-runs the suite on the restored code (must pass) and finally checks
  `git diff --quiet -- bookstore`. No mutant was committed.
- Reproduce (from the project root):

  ```
  python mutation/run_mutation.py round1_starter tests/test_starter.py
  python mutation/run_mutation.py round1_expanded tests
  python mutation/equivalence_check.py
  ```

- Raw results: `mutation/results/round1_starter.md`, `mutation/results/round1_expanded.md`,
  one pytest log per mutant in `mutation/results/<label>/Mnn.txt`.

## Results

| Mutant | Location | Op. | Original -> mutated | Starter | Expanded | Killed by (expanded, examples) |
|---|---|---|---|---|---|---|
| M01 | pricing.py:2 | ROR | `subtotal < 0` -> `subtotal <= 0` | survived | killed (4) | `test_discount_zero_subtotal_is_valid[*]` |
| M02 | pricing.py:4 | ROR | `subtotal >= 10000` -> `> 10000` | survived | killed (4) | `test_discount_rate_decision_table[DR1-D2-boundary10000-R-P2]` |
| M03 | pricing.py:4 | LOR | `premium and subtotal` -> `premium or subtotal` | survived | killed (9) | `test_discount_rate_decision_table[DR3-D3-at-threshold-R-P3]` |
| M04 | pricing.py:5 | CRP | `return 15` -> `return 10` | survived | killed (6) | `test_discount_rate_decision_table[DR1-*]` |
| M05 | pricing.py:9 | CRP | `return 5` -> `return 0` | survived | killed (6) | `test_discount_rate_decision_table[DR3-*]` |
| M06 | pricing.py:14 | CRP | `subtotal < 0` -> `subtotal < -1` | survived | killed (4) | `test_shipping_negative_subtotal_raises[*-boundary-minus1]` |
| M07 | pricing.py:16 | ROR | `subtotal >= 15000` -> `> 15000` | survived | killed (5) | `test_shipping_free_at_or_above_threshold[boundary15000-*]` |
| M08 | pricing.py:16 | CRP | `15000` -> `10000` | survived | killed (6) | `test_shipping_fee_decision_table[*-boundary14999-*]` |
| M09 | pricing.py:21 | CRP | `return 1500` -> `return 1000` | survived | killed (4) | `test_shipping_fee_decision_table[SR3-S7-boundary14999-R-P5]` |
| M10 | pricing.py:26 | AOR | `// 100` -> `/ 100` | survived | killed (2) | `test_order_total[T-E1-*]` (rounding) |
| M11 | pricing.py:27 | AOR | `subtotal - discount` -> `+` | survived | killed (8) | `test_order_total[*]` |
| M12 | orders.py:12 | ROR | `quantity <= 0` -> `quantity < 0` | survived | killed (1) | `test_invalid_order_raises_and_changes_nothing[Q-E1-boundary-quantity0]` |
| M13 | orders.py:12 | LOR | `quantity <= 0 or unit_price` -> `and` | survived | killed (2) | `test_invalid_order_raises_and_changes_nothing[Q-E1-boundary-quantity0]`, `[U-E1-boundary-price0]` |
| M14 | orders.py:14 | ROR | `quantity > self.stock[sku]` -> `>=` | survived | killed (1) | `test_place_exactly_available_stock` |
| M15 | orders.py:17 | AOR | `-= quantity` -> `+= quantity` | **killed (1)** | killed (11) | starter: `test_order_reduces_stock` |
| M16 | orders.py:30 | ROR | `!= 'PLACED'` -> `== 'PLACED'` (cancel) | survived | killed (7) | `test_cancel_placed_order_restores_stock` |
| M17 | orders.py:32 | AOR | `+= order['quantity']` -> `-=` | survived | killed (3) | `test_cancel_placed_order_restores_stock` |
| M18 | orders.py:16 | AOR | `quantity * unit_price` -> `+` | survived | killed (6) | `test_place_stores_order_and_reduces_stock` |
| M19 | orders.py:24 | ROR | `!= 'PLACED'` -> `== 'PLACED'` (ship) | survived | killed (5) | `test_ship_placed_order` |
| M20 | pricing.py:8 | LOR | `if coupon:` -> `if coupon or premium:` | survived | survived | **equivalent** |
| M21 | pricing.py:20 | LOR | `if express:` -> `if express or premium:` | survived | survived | **equivalent** |

Numbers in brackets: how many tests failed. The full list of killing tests per mutant is in the
`round1_*.md` tables.

## Equivalent mutants (M20, M21)

Both survived both suites. They were not assumed equivalent because they survived; they were
analysed:

- **M20** (`discount_rate`, line 8): line 8 is reached only when `premium` is false, because every
  premium call returns at line 5 or line 7. Inside line 8 `premium` is therefore always `False`,
  and `coupon or premium` equals `coupon` for every reachable input.
- **M21** (`shipping_fee`, line 20): same structure; premium calls below the threshold return 500
  at line 19, so `premium` is always `False` at line 20.
- Supporting evidence: `mutation/equivalence_check.py` compares the corrected and mutated function
  for every integer subtotal in [-100, 30000] and all four flag combinations (120,404 inputs each,
  including the -1/0, 9,999/10,000 and 14,999/15,000 edges): 0 differences for both
  (`mutation/results/equivalence_check.txt`). Inputs outside the required scope (non-Boolean
  flags) are excluded, as allowed by the brief.

No mutant was invalid or timed out.

## Mutation scores

Score = killed / (killed + non-equivalent survived) x 100. Equivalent, invalid and timeout mutants
are excluded and reported separately.

| Suite | Killed | Survived (non-equivalent) | Equivalent | Invalid | Timeout | Score |
|---|---|---|---|---|---|---|
| starter | 1 | 18 | 2 | 0 | 0 | 1 / 19 = **5.3 %** |
| expanded | 19 | 0 | 2 | 0 | 0 | 19 / 19 = **100.0 %** |

## Surviving non-equivalent mutants and additional tests

- Starter suite: 18 non-equivalent survivors. Every one of them is killed by tests that the expanded
  suite adds (table above), i.e. the expanded suite is the set of additional tests for these
  survivors; rerunning the experiment with it gives 0 non-equivalent survivors.
- Expanded suite: no non-equivalent survivors, so no further tests were needed.
- Weak spots: M12 and M14 are each killed by exactly one test (the quantity-0 boundary and the
  quantity = stock boundary). Removing either boundary test would let the mutant survive, which
  shows that these specific boundary values, not the number of tests, kill the mutant.

## Coverage versus mutation score

| Suite | Statement coverage | Branch coverage | Mutation score |
|---|---|---|---|
| starter | 60.0 % (30/50) | 42.3 % (11/26) | 5.3 % |
| expanded | 100.0 % (50/50) | 100.0 % (26/26) | 100.0 % |

The starter coverage report marks these mutated lines as executed: pricing.py 2, 4, 14, 16, 26,
27 and orders.py 12, 14, 16, 17. Of the 18 non-equivalent mutants that survived the starter suite,
12 (M01, M02, M03, M06, M07, M08, M10, M11, M12, M13, M14, M18) are on executed lines. Executing a
faulty line is not the same as checking its result: `test_order_reduces_stock` runs the whole
pricing calculation but asserts only the stock, so wrong totals (M10, M11, M18) go unnoticed.
Coverage measures what the tests execute; the mutation score measures what they check.

## Tool problem encountered: stale bytecode (documented, fixed, run repeated)

The first version of the runner produced inconsistent results: for example, M12 (a change in
`orders.py`) was "killed" by 9 tests, 6 of which were `test_order_total` cases in the pricing module.
Those were the same failures as M11 (`pricing.py`, `-` -> `+`).

- Cause: CPython reuses `__pycache__/*.pyc` when the source file's size and modification time
  (1-second resolution) match. M11 does not change the file size, and the restore happened within
  the same second, so the following runs executed the cached mutant instead of the restored file.
- Fix: the runner now deletes `bookstore/__pycache__` before every pytest run, sets
  `PYTHONDONTWRITEBYTECODE=1`, and re-runs the suite on the restored code after each mutant,
  aborting if it does not pass.
- The contaminated output is kept in `mutation/invalid_run_stale_bytecode/` and is not used for
  any number in this report. All results above come from the corrected runner.
