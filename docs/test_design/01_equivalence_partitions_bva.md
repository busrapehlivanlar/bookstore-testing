# Equivalence partitioning and boundary value analysis

Notation: `V` = valid partition, `I` = invalid partition. Boundary values are taken on both
sides of every partition edge (last value of one partition, first value of the next).
All amounts in cents. Requirement IDs refer to `docs/requirements.md`.

## 1. Subtotal - discount (`discount_rate`)

The partitions of the subtotal depend on the customer flags, so they are listed per flag combination.

| ID | Input condition | Class | Expected | Representative | Req. |
|---|---|---|---|---|---|
| D-E1 | subtotal < 0 (any flags) | I | `ValueError` | -500 | R-P1 |
| D-E2 | premium, 0 <= subtotal < 10,000 | V | 10 % | 5,000 | R-P2 |
| D-E3 | premium, subtotal >= 10,000 | V | 15 % | 20,000 | R-P2 |
| D-E4 | non-premium, coupon, subtotal >= 0 | V | 5 % | 5,000 | R-P3 |
| D-E5 | non-premium, no coupon, subtotal >= 0 | V | 0 % | 5,000 | R-P3 |
| D-E6 | premium and coupon (no stacking) | V | same as premium alone (10 % / 15 %) | 5,000 / 20,000 | R-P3 |

Boundary values:

| Edge | Values | Expected | Req. |
|---|---|---|---|
| invalid / valid | -1, 0 | `ValueError`, valid (0 % / 5 % / 10 % depending on flags) | R-P1 |
| premium 10 % / 15 % | 9,999 ; 10,000 | 10 %, 15 % | R-P2 |

For non-premium customers the subtotal has no threshold above zero, so only the -1 / 0 edge applies.

## 2. Subtotal - shipping (`shipping_fee`)

| ID | Input condition | Class | Expected | Representative | Req. |
|---|---|---|---|---|---|
| S-E1 | subtotal < 0 (any flags) | I | `ValueError` | -500 | R-P1 |
| S-E2 | 0 <= subtotal < 15,000, premium | V | 500 | 5,000 | R-P5 |
| S-E3 | 0 <= subtotal < 15,000, non-premium, express | V | 1,500 | 5,000 | R-P5 |
| S-E4 | 0 <= subtotal < 15,000, non-premium, standard | V | 1,000 | 5,000 | R-P5 |
| S-E5 | subtotal >= 15,000 (any flags) | V | 0 | 20,000 | R-P4 |

Boundary values:

| Edge | Values | Expected | Req. |
|---|---|---|---|
| invalid / valid | -1, 0 | `ValueError`, paid shipping | R-P1, R-P5 |
| paid / free | 14,999 ; 15,000 | paid (500 / 1,500 / 1,000), 0 | R-P4, R-P5 |

## 3. Order total (`order_total`)

| ID | Input condition | Expected | Req. |
|---|---|---|---|
| T-E1 | discount amount has a fraction of a cent (e.g. 5 % of 1,999 = 99.95) | discount rounded down (99) | R-P6 |
| T-E2 | discounted subtotal falls below 15,000 but original subtotal >= 15,000 (e.g. premium 16,000 -> 13,600) | shipping still free | R-P7 |
| T-E3 | original subtotal < 15,000 | total = subtotal - discount + paid shipping | R-P6 |

## 4. Order placement (`Bookstore.place`)

### Quantity

| ID | Condition | Class | Expected | Representative | Req. |
|---|---|---|---|---|---|
| Q-E1 | quantity <= 0 | I | `ValueError`, no state change | -3 | R-O1, R-O2 |
| Q-E2 | quantity >= 1 (stock sufficient) | V | order placed | 2 | R-O1, R-O3 |

Boundary values: 0 (invalid), 1 (valid).

### Unit price

| ID | Condition | Class | Expected | Representative | Req. |
|---|---|---|---|---|---|
| U-E1 | unit_price <= 0 | I | `ValueError`, no state change | -100 | R-O1, R-O2 |
| U-E2 | unit_price >= 1 | V | order placed | 1,000 | R-O1, R-O3 |

Boundary values: 0 (invalid), 1 (valid).

### Quantity relative to stock (example: stock = 5)

| ID | Condition | Class | Expected | Representative | Req. |
|---|---|---|---|---|---|
| K-E1 | quantity < stock | V | placed, stock = stock - quantity | 4 -> stock 1 | R-O3 |
| K-E2 | quantity = stock | V | placed, stock = 0 | 5 -> stock 0 | R-O1, R-O3 |
| K-E3 | quantity > stock | I | `ValueError`, stock unchanged | 6 | R-O1, R-O2 |

Boundary values: 4, 5, 6 (stock - 1, stock, stock + 1). Additional case: stock = 0, quantity = 1 -> `ValueError`.

### SKU and order ID

| ID | Condition | Class | Expected | Req. |
|---|---|---|---|---|
| K-E4 | SKU exists in inventory | V | order placed | R-O1 |
| K-E5 | SKU not in inventory | I | `ValueError`, no state change | R-O1, R-O2 |
| K-E6 | order ID not used before | V | order placed | R-O1 |
| K-E7 | order ID already used | I | `ValueError`, existing order and stock unchanged | R-O1, R-O2 |

For every invalid class the test must check three things: the exception, unchanged `stock` and
unchanged `orders`.

## 5. Exploratory observations against the original implementation

Values chosen from the boundary analysis above were tried interactively on the original code
(tag `baseline-original`) before writing the pytest suite. They will be confirmed by reproducing
tests and documented as defects in Phase B.

| Input | Expected (requirement) | Actual | Req. |
|---|---|---|---|
| `discount_rate(10000, True, False)` | 15 | 10 | R-P2 |
| `Bookstore({'A': 5}).place('O1', 'A', 5, 1000)` | placed, stock 0 | `ValueError('insufficient stock')` | R-O1 |

Neither difference is visible with partition representatives alone (5,000 / 20,000, or quantity
2 / 4 / 6): both lie exactly on a boundary.

A third difference (cancelling a `SHIPPED` order) was found with the state-transition table; see
`03_state_transition.md`.
