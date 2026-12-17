# State-transition design: order lifecycle

Requirements R-O3 to R-O7 (`docs/requirements.md`).

## States and events

- States: `PLACED`, `SHIPPED`, `CANCELLED`. A pseudo-state "no order" exists before `place()`;
  an order ID that was never placed is treated as "unknown".
- Events: `place()`, `ship(order_id)`, `cancel(order_id)`.
- Terminal states: `SHIPPED`, `CANCELLED` (R-O6).

## State diagram (valid transitions only)

```
                place()                 ship()
   (no order) ----------> PLACED ------------------> SHIPPED      [terminal]
                            |
                            | cancel()  / stock += quantity
                            v
                         CANCELLED                                [terminal]
```

## State-transition table (every state x every event)

Starting point for every cell: inventory `{'A': 5}`, order `O1` placed for 2 units (stock 3),
then driven into the row's state. "No change" means status and stock are the same before and after.

| ID | Current state | Event | Expected next state | Expected effect | Valid? | Req. |
|---|---|---|---|---|---|---|
| ST1 | (no order) | `place()` valid | PLACED | stock -= quantity, total stored | yes | R-O3 |
| ST2 | (no order) | `place()` invalid | (no order) | `ValueError`, no change | no | R-O2 |
| ST3 | PLACED | `ship` | SHIPPED | stock unchanged (3) | yes | R-O4 |
| ST4 | PLACED | `cancel` | CANCELLED | stock restored (3 -> 5) | yes | R-O5 |
| ST5 | SHIPPED | `ship` | SHIPPED | `ValueError`, no change | no | R-O6 |
| ST6 | SHIPPED | `cancel` | SHIPPED | `ValueError`, no change (stock stays 3) | no | R-O5, R-O6 |
| ST7 | CANCELLED | `ship` | CANCELLED | `ValueError`, no change | no | R-O6 |
| ST8 | CANCELLED | `cancel` | CANCELLED | `ValueError`, stock not restored a second time (stays 5) | no | R-O5, R-O6 |
| ST9 | unknown ID | `ship` | - | `KeyError` | no | R-O7 |
| ST10 | unknown ID | `cancel` | - | `KeyError` | no | R-O7 |

Two valid transitions from `PLACED` (ST3, ST4), plus order creation (ST1). Every other
(state, event) pair is invalid and must leave state and inventory untouched.

## Transition sequences

Single transitions do not show "exactly once" behaviour, so these sequences are also tested:

| ID | Sequence | Expected final state | Expected stock (start 5, qty 2) | Req. |
|---|---|---|---|---|
| SQ1 | place -> ship | SHIPPED | 3 | R-O3, R-O4 |
| SQ2 | place -> cancel | CANCELLED | 5 | R-O5 |
| SQ3 | place -> cancel -> cancel | CANCELLED, 2nd cancel `ValueError` | 5 (not 7) | R-O5, R-O6 |
| SQ4 | place -> ship -> cancel | SHIPPED, cancel `ValueError` | 3 | R-O6 |
| SQ5 | two orders on same SKU, cancel one | other order unaffected | stock reflects only the cancelled order | R-O5 |

## Exploratory run against the original implementation

Every cell ST3-ST10 was exercised on tag `baseline-original` (interactive script, before the pytest
suite was written):

| Cell | Expected | Actual | Result |
|---|---|---|---|
| ST3 PLACED/ship | SHIPPED, stock 3 | SHIPPED, stock 3 | as expected |
| ST4 PLACED/cancel | CANCELLED, stock 5 | CANCELLED, stock 5 | as expected |
| ST5 SHIPPED/ship | `ValueError`, no change | `ValueError`, no change | as expected |
| ST6 SHIPPED/cancel | `ValueError`, SHIPPED, stock 3 | **no error, CANCELLED, stock 5** | **differs** |
| ST7 CANCELLED/ship | `ValueError`, no change | `ValueError`, no change | as expected |
| ST8 CANCELLED/cancel | `ValueError`, stock 5 | `ValueError`, stock 5 | as expected |
| ST9 unknown/ship | `KeyError` | `KeyError` | as expected |
| ST10 unknown/cancel | `KeyError` | `KeyError` | as expected |

ST6 is an invalid transition that the implementation accepts: a shipped order can be cancelled and
its stock is returned to inventory. It is found only because the table forces every
(state, event) pair to be considered; partitions and decision tables do not reach it.
