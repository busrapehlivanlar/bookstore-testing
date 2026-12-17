"""Inventory and order lifecycle tests.

Derived from docs/test_design/01_equivalence_partitions_bva.md (sections 4: quantity, price,
stock, SKU, order ID) and docs/test_design/03_state_transition.md (ST1-ST10, SQ1-SQ5).
Every test names the design item and requirement (docs/requirements.md).

Each test gets a fresh Bookstore from a fixture, so no state is shared between tests.
"""
import copy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """Fresh inventory: A has 5 units, B is out of stock."""
    return Bookstore({'A': 5, 'B': 0})


@pytest.fixture
def shop_with_order(shop):
    """Fresh inventory with one existing order O0 (1 x A), so stock A = 4."""
    shop.place('O0', 'A', 1, 1000)
    return shop


def snapshot(store):
    """Copy of the observable state, used to prove that nothing changed."""
    return copy.deepcopy(store.stock), copy.deepcopy(store.orders)


def put_in_state(store, state):
    """Place order O1 (2 x A at 1,000) and drive it into the requested state."""
    store.place('O1', 'A', 2, 1000)
    if state == 'SHIPPED':
        store.ship('O1')
    elif state == 'CANCELLED':
        store.cancel('O1')


# ---------------------------------------------------------------------------
# Valid placement (R-O1, R-O3) - ST1
# ---------------------------------------------------------------------------

def test_place_stores_order_and_reduces_stock(shop):
    """K-E1 (quantity < stock), ST1, R-O3."""
    total = shop.place('O1', 'A', 4, 1000)
    assert total == 4000 + 1000
    assert shop.stock['A'] == 1
    assert shop.orders['O1'] == {'sku': 'A', 'quantity': 4,
                                 'total': 5000, 'status': 'PLACED'}


def test_place_exactly_available_stock(shop):
    """K-E2 boundary (quantity = stock), R-O1, R-O3."""
    total = shop.place('O1', 'A', 5, 1000)
    assert total == 5000 + 1000
    assert shop.stock['A'] == 0
    assert shop.orders['O1']['status'] == 'PLACED'


def test_place_minimum_quantity_and_price(shop):
    """Q-E2 and U-E2 lower boundaries (quantity 1, unit price 1), R-O1, R-O3."""
    total = shop.place('O1', 'A', 1, 1)
    assert total == 1 + 1000
    assert shop.stock['A'] == 4
    assert shop.orders['O1']['total'] == 1001


@pytest.mark.parametrize("flags, expected_total", [
    pytest.param({'premium': True}, 10000 - 1500 + 500, id="premium-subtotal10000-R-P2"),
    pytest.param({'coupon': True}, 2000 - 100 + 1000, id="coupon-R-P3"),
    pytest.param({'express': True}, 2000 + 1500, id="express-R-P5"),
])
def test_place_stores_calculated_total_with_flags(shop, flags, expected_total):
    """R-O3: stored total is the pricing total for this order's flags."""
    quantity, unit_price = (4, 2500) if flags.get('premium') else (2, 1000)
    total = shop.place('O1', 'A', quantity, unit_price, **flags)
    assert total == expected_total
    assert shop.orders['O1']['total'] == expected_total


def test_two_orders_on_same_sku_both_reduce_stock(shop):
    """R-O3: each order reduces stock by its own quantity."""
    shop.place('O1', 'A', 2, 1000)
    shop.place('O2', 'A', 2, 1000)
    assert shop.stock['A'] == 1
    assert set(shop.orders) == {'O1', 'O2'}


def test_inventory_is_copied_from_constructor_argument():
    """Bookstore keeps its own copy of the stock mapping (no hidden shared state)."""
    initial = {'A': 5}
    store = Bookstore(initial)
    store.place('O1', 'A', 2, 1000)
    assert initial == {'A': 5}


# ---------------------------------------------------------------------------
# Invalid placement (R-O1, R-O2) - ST2: ValueError and no change at all
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("order_id, sku, quantity, unit_price", [
    pytest.param('O1', 'A', 0, 1000, id="Q-E1-boundary-quantity0"),
    pytest.param('O1', 'A', -3, 1000, id="Q-E1-negative-quantity"),
    pytest.param('O1', 'A', 1, 0, id="U-E1-boundary-price0"),
    pytest.param('O1', 'A', 1, -100, id="U-E1-negative-price"),
    pytest.param('O1', 'A', 5, 1000, id="K-E3-boundary-quantity-stock+1"),
    pytest.param('O1', 'B', 1, 1000, id="K-E3-out-of-stock-sku"),
    pytest.param('O1', 'Z', 1, 1000, id="K-E5-unknown-sku"),
    pytest.param('O0', 'A', 1, 1000, id="K-E7-duplicate-order-id"),
])
def test_invalid_order_raises_and_changes_nothing(shop_with_order, order_id, sku,
                                                  quantity, unit_price):
    """ST2, R-O1, R-O2 (stock A is 4 because O0 already holds 1 unit)."""
    before = snapshot(shop_with_order)
    with pytest.raises(ValueError):
        shop_with_order.place(order_id, sku, quantity, unit_price)
    assert snapshot(shop_with_order) == before


# ---------------------------------------------------------------------------
# State transitions (R-O4 to R-O7) - docs/test_design/03_state_transition.md
# ---------------------------------------------------------------------------

def test_ship_placed_order(shop):
    """ST3, SQ1: PLACED -> SHIPPED, stock unchanged, R-O4."""
    put_in_state(shop, 'PLACED')
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3


def test_cancel_placed_order_restores_stock(shop):
    """ST4, SQ2: PLACED -> CANCELLED, stock restored, R-O5."""
    put_in_state(shop, 'PLACED')
    shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock['A'] == 5


@pytest.mark.parametrize("state, event", [
    pytest.param('SHIPPED', 'ship', id="ST5-SHIPPED-ship-R-O6"),
    pytest.param('SHIPPED', 'cancel', id="ST6-SHIPPED-cancel-R-O5-R-O6"),
    pytest.param('CANCELLED', 'ship', id="ST7-CANCELLED-ship-R-O6"),
    pytest.param('CANCELLED', 'cancel', id="ST8-CANCELLED-cancel-R-O5-R-O6"),
])
def test_invalid_transition_raises_and_changes_nothing(shop, state, event):
    """Terminal states reject every event without changing status or stock."""
    put_in_state(shop, state)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        getattr(shop, event)('O1')
    assert snapshot(shop) == before
    assert shop.orders['O1']['status'] == state


@pytest.mark.parametrize("event", [
    pytest.param('ship', id="ST9-unknown-ship-R-O7"),
    pytest.param('cancel', id="ST10-unknown-cancel-R-O7"),
])
def test_unknown_order_id_raises_key_error(shop_with_order, event):
    before = snapshot(shop_with_order)
    with pytest.raises(KeyError):
        getattr(shop_with_order, event)('NO-SUCH-ORDER')
    assert snapshot(shop_with_order) == before


def test_cancel_twice_restores_stock_only_once(shop):
    """SQ3: place -> cancel -> cancel, stock 5 (not 7), R-O5 'exactly once'."""
    put_in_state(shop, 'PLACED')
    shop.cancel('O1')
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.stock['A'] == 5


def test_cancel_after_ship_keeps_order_shipped(shop):
    """SQ4: place -> ship -> cancel, still SHIPPED, stock 3, R-O6."""
    put_in_state(shop, 'PLACED')
    shop.ship('O1')
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3


def test_cancel_one_of_two_orders_affects_only_that_order(shop):
    """SQ5: cancelling O1 restores only O1's quantity, O2 stays PLACED, R-O5."""
    shop.place('O1', 'A', 2, 1000)
    shop.place('O2', 'A', 1, 1000)
    shop.cancel('O1')
    assert shop.stock['A'] == 4
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.orders['O2']['status'] == 'PLACED'
