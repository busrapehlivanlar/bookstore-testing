"""Pricing tests.

Derived from docs/test_design/01_equivalence_partitions_bva.md (EP/BVA) and
docs/test_design/02_decision_tables.md (decision tables). Every test id names the design
item and the requirement it checks (docs/requirements.md). All amounts are integer cents.
"""
import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee

ALL_FLAG_COMBINATIONS = [
    pytest.param(False, False, id="flags-FF"),
    pytest.param(False, True, id="flags-FT"),
    pytest.param(True, False, id="flags-TF"),
    pytest.param(True, True, id="flags-TT"),
]


# ---------------------------------------------------------------------------
# R-P1: negative subtotal is invalid, zero is valid (D-E1, S-E1, rule N)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("subtotal", [
    pytest.param(-1, id="boundary-minus1"),
    pytest.param(-500, id="representative"),
])
@pytest.mark.parametrize("premium, coupon", ALL_FLAG_COMBINATIONS)
def test_discount_negative_subtotal_raises(subtotal, premium, coupon):
    """D-E1 / rule N, R-P1."""
    with pytest.raises(ValueError):
        discount_rate(subtotal, premium, coupon)


@pytest.mark.parametrize("subtotal", [
    pytest.param(-1, id="boundary-minus1"),
    pytest.param(-500, id="representative"),
])
@pytest.mark.parametrize("premium, express", ALL_FLAG_COMBINATIONS)
def test_shipping_negative_subtotal_raises(subtotal, premium, express):
    """S-E1 / rule N, R-P1."""
    with pytest.raises(ValueError):
        shipping_fee(subtotal, premium, express)


def test_order_total_negative_subtotal_raises():
    """R-P1 through order_total."""
    with pytest.raises(ValueError):
        order_total(-1, False, False, False)


@pytest.mark.parametrize("premium, coupon, expected", [
    pytest.param(True, False, 10, id="premium"),
    pytest.param(False, True, 5, id="coupon"),
    pytest.param(False, False, 0, id="none"),
])
def test_discount_zero_subtotal_is_valid(premium, coupon, expected):
    """Boundary 0 (lowest valid value), R-P1 with R-P2/R-P3."""
    assert discount_rate(0, premium, coupon) == expected


@pytest.mark.parametrize("premium, express, expected", [
    pytest.param(True, False, 500, id="premium"),
    pytest.param(False, True, 1500, id="express"),
    pytest.param(False, False, 1000, id="standard"),
])
def test_shipping_zero_subtotal_is_valid(premium, express, expected):
    """Boundary 0 (lowest valid value), R-P1 with R-P5."""
    assert shipping_fee(0, premium, express) == expected


# ---------------------------------------------------------------------------
# Discount decision table (reduced rules DR1-DR4), thresholds at boundaries
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("subtotal, premium, coupon, expected", [
    # DR1: >= 10,000, premium, coupon don't care -> 15 %
    pytest.param(10000, True, False, 15, id="DR1-D2-boundary10000-R-P2"),
    pytest.param(10000, True, True, 15, id="DR1-D1-boundary10000-coupon-R-P3"),
    pytest.param(20000, True, False, 15, id="DR1-D2-representative-R-P2"),
    # DR2: < 10,000, premium, coupon don't care -> 10 %
    pytest.param(9999, True, False, 10, id="DR2-D6-boundary9999-R-P2"),
    pytest.param(9999, True, True, 10, id="DR2-D5-boundary9999-coupon-R-P3"),
    pytest.param(5000, True, False, 10, id="DR2-D6-representative-R-P2"),
    # DR3: non-premium, coupon, threshold don't care -> 5 %
    pytest.param(9999, False, True, 5, id="DR3-D7-below-threshold-R-P3"),
    pytest.param(10000, False, True, 5, id="DR3-D3-at-threshold-R-P3"),
    # DR4: non-premium, no coupon, threshold don't care -> 0 %
    pytest.param(9999, False, False, 0, id="DR4-D8-below-threshold-R-P3"),
    pytest.param(10000, False, False, 0, id="DR4-D4-at-threshold-R-P3"),
])
def test_discount_rate_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# ---------------------------------------------------------------------------
# Shipping decision table (reduced rules SR1-SR4), threshold at boundaries
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("premium, express", ALL_FLAG_COMBINATIONS)
@pytest.mark.parametrize("subtotal", [
    pytest.param(15000, id="boundary15000"),
    pytest.param(20000, id="representative"),
])
def test_shipping_free_at_or_above_threshold(subtotal, premium, express):
    """SR1 (S1-S4): both flags don't care, R-P4."""
    assert shipping_fee(subtotal, premium, express) == 0


@pytest.mark.parametrize("subtotal, premium, express, expected", [
    pytest.param(14999, True, False, 500, id="SR2-S6-boundary14999-R-P5"),
    pytest.param(14999, True, True, 500, id="SR2-S5-boundary14999-express-R-P5"),
    pytest.param(14999, False, True, 1500, id="SR3-S7-boundary14999-R-P5"),
    pytest.param(14999, False, False, 1000, id="SR4-S8-boundary14999-R-P5"),
    pytest.param(5000, False, False, 1000, id="SR4-S8-representative-R-P5"),
])
def test_shipping_fee_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# ---------------------------------------------------------------------------
# Order total (R-P6, R-P7)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("subtotal, premium, coupon, express, expected", [
    # T-E3: below free shipping, total = subtotal - discount + shipping
    pytest.param(5000, False, False, False, 5000 - 0 + 1000, id="T-E3-standard"),
    pytest.param(5000, False, False, True, 5000 - 0 + 1500, id="T-E3-express"),
    pytest.param(5000, True, False, False, 5000 - 500 + 500, id="T-E3-premium"),
    pytest.param(10000, True, False, False, 10000 - 1500 + 500, id="T-E3-premium-boundary10000"),
    pytest.param(0, False, False, False, 1000, id="T-E3-zero-subtotal"),
    # T-E1: discount amount rounded down
    pytest.param(1999, False, True, False, 1999 - 99 + 1000, id="T-E1-coupon-99.95-rounds-to-99"),
    pytest.param(1999, True, False, False, 1999 - 199 + 500, id="T-E1-premium-199.9-rounds-to-199"),
    # T-E2: shipping based on original subtotal, not on discounted amount
    pytest.param(16000, True, False, False, 16000 - 2400 + 0, id="T-E2-premium-discounted-below-15000"),
    pytest.param(15000, False, True, False, 15000 - 750 + 0, id="T-E2-coupon-boundary15000"),
])
def test_order_total(subtotal, premium, coupon, express, expected):
    """R-P6 (formula and rounding), R-P7 (shipping uses original subtotal)."""
    assert order_total(subtotal, premium, coupon, express) == expected
