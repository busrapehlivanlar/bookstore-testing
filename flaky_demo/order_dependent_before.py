"""DEMONSTRATION ONLY - intentionally order-dependent tests. Not part of the final suite.

All tests share one module-level Bookstore object, so each test sees whatever the previously
executed tests did to it:

- test_place_order modifies the shared inventory (it is a "polluter").
- test_full_stock_is_available assumes the inventory is untouched (a "victim" of the polluter).
- test_ship_order depends on an order that only test_place_order creates.

Each test passes when run alone or in the order it was written in, which is how such tests
usually slip into a suite.
"""
from bookstore.orders import Bookstore

SHOP = Bookstore({'A': 5})          # shared mutable state: the cause of the flakiness


def test_full_stock_is_available():
    assert SHOP.stock['A'] == 5


def test_place_order():
    SHOP.place('O1', 'A', 2, 1000)
    assert SHOP.stock['A'] == 3


def test_ship_order():
    SHOP.ship('O1')                 # KeyError if test_place_order has not run yet
    assert SHOP.orders['O1']['status'] == 'SHIPPED'
