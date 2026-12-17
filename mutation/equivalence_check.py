"""Evidence for the equivalence of surviving candidate mutants M20 and M21.

Compares the corrected function with the mutated function for every integer subtotal in
[-100, 30000] (covers the negative edge and both thresholds, 10,000 and 15,000, with margin)
and every combination of the two Boolean flags. Exceptions are compared as outcomes too.

Run from the project root:  python mutation/equivalence_check.py

This is supporting evidence; the argument for equivalence is the control-flow reasoning in the
report (premium customers always return before the mutated condition is reached).
"""
import itertools
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from bookstore import pricing  # noqa: E402

SOURCE = pathlib.Path(pricing.__file__).read_text(encoding="utf-8")
CHECKS = [
    ("M20", "discount_rate", "if coupon:", "if coupon or premium:"),
    ("M21", "shipping_fee", "if express:", "if express or premium:"),
]


def outcome(func, *args):
    try:
        return func(*args)
    except Exception as exc:  # compare exceptions as values
        return type(exc).__name__


for mid, name, old, new in CHECKS:
    assert SOURCE.count(old) == 1, f"{mid}: '{old}' not unique in pricing.py"
    namespace = {}
    exec(compile(SOURCE.replace(old, new), f"<{mid}>", "exec"), namespace)
    original, mutant = getattr(pricing, name), namespace[name]
    inputs = list(itertools.product(range(-100, 30001), (False, True), (False, True)))
    diffs = [args for args in inputs if outcome(original, *args) != outcome(mutant, *args)]
    print(f"{mid} {name}: {len(inputs)} inputs compared, {len(diffs)} differences"
          + (f", first: {diffs[0]}" if diffs else ""))
