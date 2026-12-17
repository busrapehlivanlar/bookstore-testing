# Decision tables

Values: `T` = true, `F` = false, `-` = don't care (the condition does not affect the action).
Negative subtotals are handled separately (rule N), as required by the brief: they raise
`ValueError` regardless of the flags (R-P1), so they are not combined with the threshold condition.

Reduction rule: two rules can be merged when they differ in exactly one condition and have the
same action; that condition becomes `-` in the merged rule. Each reduced table is checked by
counting the full-table rules it covers (each `-` doubles the count).

## 1. Discount rate (`discount_rate`), subtotal >= 0

Conditions: C1 subtotal >= 10,000; C2 premium; C3 coupon. Requirements R-P2, R-P3.

### Complete table (2^3 = 8 rules)

| | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 |
|---|---|---|---|---|---|---|---|---|
| C1 subtotal >= 10,000 | T | T | T | T | F | F | F | F |
| C2 premium | T | T | F | F | T | T | F | F |
| C3 coupon | T | F | T | F | T | F | T | F |
| **Discount %** | 15 | 15 | 5 | 0 | 10 | 10 | 5 | 0 |

### Reduced table (4 rules)

| | DR1 | DR2 | DR3 | DR4 |
|---|---|---|---|---|
| C1 subtotal >= 10,000 | T | F | - | - |
| C2 premium | T | T | F | F |
| C3 coupon | - | - | T | F |
| **Discount %** | 15 | 10 | 5 | 0 |
| Covers | D1, D2 | D5, D6 | D3, D7 | D4, D8 |

Justification:

- DR1 (D1 + D2) and DR2 (D5 + D6): coupon is don't care for premium customers because premium
  and coupon discounts do not stack (R-P3); a premium customer gets the premium rate whether or not
  a coupon is present.
- DR3 (D3 + D7) and DR4 (D4 + D8): the 10,000 threshold is defined only for premium customers
  (R-P2); a non-premium customer's rate depends only on the coupon.
- Coverage check: 2 + 2 + 2 + 2 = 8 complete rules.

Rule N: subtotal < 0, any flags -> `ValueError` (R-P1).

## 2. Shipping fee (`shipping_fee`), subtotal >= 0

Conditions: C1 subtotal >= 15,000; C2 premium; C3 express. Requirements R-P4, R-P5.

### Complete table (2^3 = 8 rules)

| | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|
| C1 subtotal >= 15,000 | T | T | T | T | F | F | F | F |
| C2 premium | T | T | F | F | T | T | F | F |
| C3 express | T | F | T | F | T | F | T | F |
| **Shipping (cents)** | 0 | 0 | 0 | 0 | 500 | 500 | 1,500 | 1,000 |

### Reduced table (4 rules)

| | SR1 | SR2 | SR3 | SR4 |
|---|---|---|---|---|
| C1 subtotal >= 15,000 | T | F | F | F |
| C2 premium | - | T | F | F |
| C3 express | - | - | T | F |
| **Shipping (cents)** | 0 | 500 | 1,500 | 1,000 |
| Covers | S1-S4 | S5, S6 | S7 | S8 |

Justification:

- SR1 (S1-S4): at or above 15,000 shipping is free for every customer (R-P4); both flags are
  don't care. Merged in two steps: S1+S2 and S3+S4 (express), then the results (premium).
- SR2 (S5 + S6): below the threshold a premium customer pays 500 whether or not express is
  selected (R-P5: express price applies to non-premium customers only).
- SR3 and SR4 cannot be reduced: they differ in C3 and have different actions.
- Coverage check: 4 + 2 + 1 + 1 = 8 complete rules.

Rule N: subtotal < 0, any flags -> `ValueError` (R-P1).

## 3. From tables to tests

- Every reduced rule gets at least one test. For a threshold condition the test uses the boundary
  values from `01_equivalence_partitions_bva.md` (9,999 / 10,000 and 14,999 / 15,000) instead of
  arbitrary representatives, so one test covers both a decision rule and a boundary.
- A don't-care condition is not left untested by assumption: the merged values are also exercised
  (e.g. premium with and without coupon in DR1 and DR2; premium with and without express in SR2;
  all four flag combinations in SR1) to confirm that the reduction holds in the implementation.
