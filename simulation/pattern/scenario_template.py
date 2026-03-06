"""
Scenario definition template.

Scenarios are plain data: lists of event dicts in time order.
They encode domain knowledge as executable test cases.

Write one scenario for each historical expensive bug:
- What state made the bug possible?
- What sequence of events triggered it?
- What is the correct outcome?

The test asserts on the correct outcome. If the bug regresses,
the assertion fails with a message explaining the root cause.

Example from a real trading system:
    A pricing side inversion (ESC-001) caused REVERSE entries to
    calculate at spot_ask instead of spot_bid. The bug was:
    - Syntactically symmetric with the correct FORWARD path
    - Passed all unit tests (function was internally consistent)
    - Approved by same-family code review (pattern looked right)
    - Only caught by cross-family audit (different priors)

    A simulation scenario with a REVERSE entry and a PnL sign
    assertion would have caught it on the first run:

        # Inject ticks that trigger a REVERSE entry
        # Assert that PnL is positive (correct direction)
        # If PnL is negative, the side is inverted

Naming convention: SCENARIO_<DOMAIN>_<WHAT_IT_TESTS>
"""
from dataclasses import dataclass
from typing import Any


# {{ DEFINE YOUR EVENT TYPE }}
# @dataclass
# class DomainEvent:
#     """Single event in a scenario.
#
#     Fields should match what your system expects at its external boundary.
#     Examples:
#     - Market data: symbol, bid, ask, timestamp
#     - API request: method, path, body
#     - Message queue: topic, payload, metadata
#     """
#     pass


# {{ DEFINE YOUR SCENARIOS }}

# Scenario: Happy path
# Tests that the basic flow works end-to-end under normal conditions.
# SCENARIO_HAPPY_PATH: list[dict[str, Any]] = [
#     # Event 1: Initial conditions (e.g., market opens, request arrives)
#     {"type": "...", "data": "..."},
#     # Event 2-N: Normal operation
#     # Event N+1: Resolution / completion
# ]

# Scenario: Regression test for your most expensive bug
# Name it after the bug so future readers know exactly what it guards.
# SCENARIO_ESC001_REGRESSION: list[dict[str, Any]] = [
#     # Reproduce the exact conditions that triggered the bug
#     # The assertion in the test should fail if the bug is reintroduced
# ]
