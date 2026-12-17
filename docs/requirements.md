# Requirement identifiers (test oracle)

Source: project brief, section 4 "Authoritative functional requirements".
Monetary values are integer cents. Each test in the suite refers to one or more of these IDs.

## Pricing

| ID | Requirement |
|---|---|
| R-P1 | A negative subtotal raises `ValueError` (both discount and shipping). Zero is a valid subtotal. |
| R-P2 | Premium customer: 15 % discount if subtotal >= 10,000, otherwise 10 %. |
| R-P3 | Non-premium customer: 5 % discount with a coupon, otherwise 0 %. Premium and coupon discounts do not stack. |
| R-P4 | Shipping is free (0) if subtotal >= 15,000. |
| R-P5 | Below 15,000: premium shipping 500; non-premium express 1,500; other shipping 1,000. |
| R-P6 | Total = subtotal - discount + shipping. Discount amount is rounded down to whole cents. |
| R-P7 | Shipping eligibility is based on the original (pre-discount) subtotal. |

## Inventory and order lifecycle

| ID | Requirement |
|---|---|
| R-O1 | A new order requires a unique order ID, an existing SKU, quantity > 0, unit price > 0 and sufficient stock. Ordering exactly the available stock is permitted. |
| R-O2 | An invalid order raises `ValueError` and changes neither inventory nor orders. |
| R-O3 | A successful order decreases stock by its quantity, stores its calculated total and has status `PLACED`. |
| R-O4 | Only `PLACED` orders can be shipped. Shipping sets status `SHIPPED` and does not change stock. |
| R-O5 | Only `PLACED` orders can be cancelled. Cancelling sets status `CANCELLED` and restores the reserved stock exactly once. |
| R-O6 | `SHIPPED` and `CANCELLED` are terminal. An invalid transition raises `ValueError` and changes neither state nor inventory. |
| R-O7 | Shipping or cancelling an unknown order ID raises `KeyError`. |
