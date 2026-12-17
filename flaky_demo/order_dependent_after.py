"""Repaired version of order_dependent_before.py.

Repair by isolation: every test receives its own Bookstore from a fixture and creates the
state it needs itself (test_ship_order places its own order). No test reads or writes state
created by another test, so the result no longer depends on the execution order.
"""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({'A': 5})      # new object for every test


def test_full_stock_is_available(shop):
    assert shop.stock['A'] == 5


def test_place_order(shop):
    shop.place('O1', 'A', 2, 1000)
    assert shop.stock['A'] == 3


def test_ship_order(shop):
    shop.place('O1', 'A', 2, 1000)  # arrange its own precondition
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
