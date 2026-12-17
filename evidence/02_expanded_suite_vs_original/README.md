# Expanded suite run against the original implementation

Implementation: `bookstore/` identical to tag `baseline-original` (checked with `git diff`).
Suite: `tests/test_starter.py` (unchanged) + `tests/test_pricing.py` + `tests/test_orders.py`.

Result: **84 tests, 77 passed, 7 failed.** Raw output: `pytest_expanded_vs_original.txt`.

| Failing test | Design item | Requirement | Suspected defect |
|---|---|---|---|
| `test_discount_rate_decision_table[DR1-D2-boundary10000-R-P2]` | DR1, boundary 10,000 | R-P2 | D1 |
| `test_discount_rate_decision_table[DR1-D1-boundary10000-coupon-R-P3]` | DR1, boundary 10,000 | R-P2, R-P3 | D1 |
| `test_order_total[T-E3-premium-boundary10000]` | T-E3, boundary 10,000 | R-P2, R-P6 | D1 |
| `test_place_stores_calculated_total_with_flags[premium-subtotal10000-R-P2]` | R-O3 with premium at 10,000 | R-P2, R-O3 | D1 |
| `test_place_exactly_available_stock` | K-E2, quantity = stock | R-O1 | D2 |
| `test_invalid_transition_raises_and_changes_nothing[ST6-SHIPPED-cancel-R-O5-R-O6]` | ST6 | R-O5, R-O6 | D3 |
| `test_cancel_after_ship_keeps_order_shipped` | SQ4 | R-O6 | D3 |

## Coverage of the expanded suite on the original implementation

| Metric | Count | Percentage |
|---|---|---|
| Statement coverage | 50 / 50 | 100.0 % |
| Branch coverage | 26 / 26 | 100.0 % |

Raw output: `coverage_expanded_vs_original.txt`, `coverage_expanded_vs_original.xml`.

Observation: the starter suite (60.0 % statements, 42.3 % branches) found none of the three
defects. The expanded suite reaches 100 % of both metrics, but the defects are found by the
boundary and state-transition test *values*, not by coverage itself: the faulty lines were already
executed at lower coverage levels (e.g. `quantity >= self.stock[sku]` runs in every starter
order test) without revealing the fault.
