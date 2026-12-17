# Defect reports

All defects were found on the original implementation (tag `baseline-original`) by the expanded
suite; raw output: `evidence/02_expanded_suite_vs_original/pytest_expanded_vs_original.txt`.
Requirement IDs refer to `docs/requirements.md`. Each defect is corrected in its own commit.

| ID | Summary | Requirement | Location | Found by | Severity |
|---|---|---|---|---|---|
| D1 | Premium discount threshold excludes exactly 10,000 | R-P2 | `bookstore/pricing.py:4` | BVA (boundary 10,000) | Medium |
| D2 | Ordering exactly the available stock is rejected | R-O1 | `bookstore/orders.py:14` | BVA (quantity = stock) | Medium |
| D3 | A shipped order can be cancelled and its stock is restored | R-O5, R-O6 | `bookstore/orders.py:30` | State-transition table (ST6, SQ4) | High |

Severity scale: High = corrupts persistent state (inventory/order status); Medium = wrong result
for a valid input at a boundary, no state corruption.

---

## D1 - Premium discount threshold excludes exactly 10,000

- **Requirement:** R-P2 "Premium customers receive 15 % discount for subtotals of *at least*
  10,000 cents, otherwise 10 %."
- **Location:** `bookstore/pricing.py`, line 4, function `discount_rate`.
- **Reproducing tests:**
  - `tests/test_pricing.py::test_discount_rate_decision_table[DR1-D2-boundary10000-R-P2]`
  - `tests/test_pricing.py::test_discount_rate_decision_table[DR1-D1-boundary10000-coupon-R-P3]`
  - `tests/test_pricing.py::test_order_total[T-E3-premium-boundary10000]`
  - `tests/test_orders.py::test_place_stores_calculated_total_with_flags[premium-subtotal10000-R-P2]`
- **Steps:** `discount_rate(10000, premium=True, coupon=False)`
- **Expected:** `15`; `order_total(10000, True, False, False)` = 10,000 - 1,500 + 500 = `9000`.
- **Actual:** `10`; `order_total(...)` = `9500` (`assert 10 == 15`, `assert 9500 == 9000`).
- **Not detected by:** representatives 5,000 and 20,000, or 10,001: only the value 10,000 differs.
- **Root cause:** strict comparison `subtotal > 10000` where the requirement says "at least".
- **Impact:** a premium customer with a subtotal of exactly 10,000 is overcharged by 500 cents.
- **Proposed correction:** `if premium and subtotal >= 10000:`

## D2 - Ordering exactly the available stock is rejected

- **Requirement:** R-O1 "A new order requires ... sufficient stock. *Ordering exactly the
  available stock is permitted.*"
- **Location:** `bookstore/orders.py`, line 14, method `Bookstore.place`.
- **Reproducing test:** `tests/test_orders.py::test_place_exactly_available_stock`
- **Steps:** `Bookstore({'A': 5}).place('O1', 'A', 5, 1000)`
- **Expected:** returns `6000`, stock of A becomes `0`, order `O1` has status `PLACED`.
- **Actual:** `ValueError: insufficient stock` raised at `bookstore/orders.py:15`; no order created.
- **Not detected by:** quantities below stock (4) or above stock (6), including the starter test
  (stock 5, quantity 2): only quantity = stock differs.
- **Root cause:** `quantity >= self.stock[sku]` treats "equal" as insufficient.
- **Impact:** the last units of every SKU can never be sold.
- **Proposed correction:** `if quantity > self.stock[sku]:`

## D3 - A shipped order can be cancelled and its stock is restored

- **Requirements:** R-O5 "Only PLACED orders can be ... cancelled"; R-O6 "SHIPPED and CANCELLED
  are terminal states. Invalid transitions raise ValueError and must not change state or inventory."
- **Location:** `bookstore/orders.py`, line 30, method `Bookstore.cancel`.
- **Reproducing tests:**
  - `tests/test_orders.py::test_invalid_transition_raises_and_changes_nothing[ST6-SHIPPED-cancel-R-O5-R-O6]`
  - `tests/test_orders.py::test_cancel_after_ship_keeps_order_shipped`
- **Steps:** `s = Bookstore({'A': 5}); s.place('O1', 'A', 2, 1000); s.ship('O1'); s.cancel('O1')`
- **Expected:** `ValueError`; status stays `SHIPPED`; stock of A stays `3`.
- **Actual:** no exception (`Failed: DID NOT RAISE <class 'ValueError'>`); status becomes
  `CANCELLED`; stock of A becomes `5` (observed in the exploratory run,
  `docs/test_design/03_state_transition.md`).
- **Not detected by:** equivalence partitions and decision tables; found only because the
  state-transition table covers every (state, event) pair.
- **Root cause:** the guard rejects only `CANCELLED` (`order['status'] == 'CANCELLED'`) instead of
  accepting only `PLACED`, unlike `ship`, which correctly checks `!= 'PLACED'`.
- **Impact:** inventory corruption: units already shipped to a customer reappear as available
  stock and can be sold again; a shipped order's status is overwritten.
- **Proposed correction:** `if order['status'] != 'PLACED':`

---

## Correction status

| ID | Fix commit | Change | Tests after this commit |
|---|---|---|---|
| D1 | `402c8b6` | `subtotal > 10000` -> `subtotal >= 10000` | 81 passed, 3 failed (D2, D3 remain) |
| D2 | `a39f774` | `quantity >= self.stock[sku]` -> `quantity > self.stock[sku]` | 82 passed, 2 failed (D3 remains) |
| D3 | `e2ecd9b` | `order['status'] == 'CANCELLED'` -> `order['status'] != 'PLACED'` | 84 passed, 0 failed |

Each fix changes one line. No test or assertion was modified to obtain the passing result.
Outputs: `evidence/03_fixes/after_D1.txt`, `after_D2.txt`, `after_D3.txt`.
The original implementation remains available as tag `baseline-original`; the corrected one is
tagged `corrected`.
