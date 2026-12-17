# Mutation run: round1_starter

Test paths: `tests/test_starter.py`

| Mutant | Location | Operator | Original | Mutated | Outcome | Killing tests |
|---|---|---|---|---|---|---|
| M01 | `bookstore/pricing.py:2` | ROR | `if subtotal < 0:` | `if subtotal <= 0:` | survived | - |
| M02 | `bookstore/pricing.py:4` | ROR | `if premium and subtotal >= 10000:` | `if premium and subtotal > 10000:` | survived | - |
| M03 | `bookstore/pricing.py:4` | LOR | `if premium and subtotal >= 10000:` | `if premium or subtotal >= 10000:` | survived | - |
| M04 | `bookstore/pricing.py:5` | CRP | `return 15` | `return 10` | survived | - |
| M05 | `bookstore/pricing.py:9` | CRP | `return 5` | `return 0` | survived | - |
| M06 | `bookstore/pricing.py:14` | CRP | `if subtotal < 0:` | `if subtotal < -1:` | survived | - |
| M07 | `bookstore/pricing.py:16` | ROR | `if subtotal >= 15000:` | `if subtotal > 15000:` | survived | - |
| M08 | `bookstore/pricing.py:16` | CRP | `if subtotal >= 15000:` | `if subtotal >= 10000:` | survived | - |
| M09 | `bookstore/pricing.py:21` | CRP | `return 1500` | `return 1000` | survived | - |
| M10 | `bookstore/pricing.py:26` | AOR | `discount = subtotal * discount_rate(subtotal, premium, coupon) // 100` | `discount = subtotal * discount_rate(subtotal, premium, coupon) / 100` | survived | - |
| M11 | `bookstore/pricing.py:27` | AOR | `return subtotal - discount + shipping_fee(subtotal, premium, express)` | `return subtotal + discount + shipping_fee(subtotal, premium, express)` | survived | - |
| M12 | `bookstore/orders.py:12` | ROR | `if sku not in self.stock or quantity <= 0 or unit_price <= 0:` | `if sku not in self.stock or quantity < 0 or unit_price <= 0:` | survived | - |
| M13 | `bookstore/orders.py:12` | LOR | `if sku not in self.stock or quantity <= 0 or unit_price <= 0:` | `if sku not in self.stock or quantity <= 0 and unit_price <= 0:` | survived | - |
| M14 | `bookstore/orders.py:14` | ROR | `if quantity > self.stock[sku]:` | `if quantity >= self.stock[sku]:` | survived | - |
| M15 | `bookstore/orders.py:17` | AOR | `self.stock[sku] -= quantity` | `self.stock[sku] += quantity` | killed | `tests/test_starter.py::test_order_reduces_stock` |
| M16 | `bookstore/orders.py:30` | ROR | `if order['status'] != 'PLACED':` | `if order['status'] == 'PLACED':` | survived | - |
| M17 | `bookstore/orders.py:32` | AOR | `self.stock[order['sku']] += order['quantity']` | `self.stock[order['sku']] -= order['quantity']` | survived | - |
| M18 | `bookstore/orders.py:16` | AOR | `total = order_total(quantity * unit_price, premium, coupon, express)` | `total = order_total(quantity + unit_price, premium, coupon, express)` | survived | - |
| M19 | `bookstore/orders.py:24` | ROR | `if order['status'] != 'PLACED':` | `if order['status'] == 'PLACED':` | survived | - |
| M20 | `bookstore/pricing.py:8` | LOR | `if coupon:` | `if coupon or premium:` | survived | - |
| M21 | `bookstore/pricing.py:20` | LOR | `if express:` | `if express or premium:` | survived | - |

Killed: 1, survived: 20, timeout/invalid: 0, total: 21.
Restoration checks: the suite passed on the restored code after every mutant, and `git diff --quiet -- bookstore` succeeded after the run.
