"""Controlled test-order shuffling for the flaky-test demonstration only.

This conftest.py is loaded only when pytest collects files in flaky_demo/, so it does not affect
the main suite in tests/. The order is shuffled with the seed in the environment variable
FLAKY_DEMO_SEED, so every observed order can be reproduced exactly.
"""
import os
import random


def pytest_collection_modifyitems(config, items):
    seed = os.environ.get("FLAKY_DEMO_SEED")
    if seed is not None:
        random.Random(int(seed)).shuffle(items)


def pytest_report_header(config):
    return f"flaky demo: FLAKY_DEMO_SEED={os.environ.get('FLAKY_DEMO_SEED')}"
