"""Mutant definitions for the controlled mutation experiment.

Each mutant is a single change on one line of the corrected implementation (tag `corrected`).
`old` must occur exactly once on the given line; it is replaced by `new`.
Operators: relational (ROR), arithmetic (AOR), Boolean / logical (LOR), constant replacement (CRP).
"""

MUTANTS = [
    # id,   file,                   line, operator, old,                          new
    ("M01", "bookstore/pricing.py", 2,  "ROR", "subtotal < 0",                 "subtotal <= 0"),
    ("M02", "bookstore/pricing.py", 4,  "ROR", "subtotal >= 10000",            "subtotal > 10000"),
    ("M03", "bookstore/pricing.py", 4,  "LOR", "premium and subtotal",         "premium or subtotal"),
    ("M04", "bookstore/pricing.py", 5,  "CRP", "return 15",                    "return 10"),
    ("M05", "bookstore/pricing.py", 9,  "CRP", "return 5",                     "return 0"),
    ("M06", "bookstore/pricing.py", 14, "CRP", "subtotal < 0",                 "subtotal < -1"),
    ("M07", "bookstore/pricing.py", 16, "ROR", "subtotal >= 15000",            "subtotal > 15000"),
    ("M08", "bookstore/pricing.py", 16, "CRP", "15000",                        "10000"),
    ("M09", "bookstore/pricing.py", 21, "CRP", "return 1500",                  "return 1000"),
    ("M10", "bookstore/pricing.py", 26, "AOR", "// 100",                       "/ 100"),
    ("M11", "bookstore/pricing.py", 27, "AOR", "subtotal - discount",          "subtotal + discount"),
    ("M12", "bookstore/orders.py",  12, "ROR", "quantity <= 0",                "quantity < 0"),
    ("M13", "bookstore/orders.py",  12, "LOR", "quantity <= 0 or unit_price",  "quantity <= 0 and unit_price"),
    ("M14", "bookstore/orders.py",  14, "ROR", "quantity > self.stock[sku]",   "quantity >= self.stock[sku]"),
    ("M15", "bookstore/orders.py",  17, "AOR", "self.stock[sku] -= quantity",  "self.stock[sku] += quantity"),
    ("M16", "bookstore/orders.py",  30, "ROR", "order['status'] != 'PLACED'",  "order['status'] == 'PLACED'"),
    ("M17", "bookstore/orders.py",  32, "AOR", "+= order['quantity']",         "-= order['quantity']"),
    ("M18", "bookstore/orders.py",  16, "AOR", "quantity * unit_price",        "quantity + unit_price"),
    ("M19", "bookstore/orders.py",  24, "ROR", "order['status'] != 'PLACED'",  "order['status'] == 'PLACED'"),
    # Candidate equivalent mutants (see mutation/equivalence_check.py)
    ("M20", "bookstore/pricing.py", 8,  "LOR", "if coupon:",                   "if coupon or premium:"),
    ("M21", "bookstore/pricing.py", 20, "LOR", "if express:",                  "if express or premium:"),
]
