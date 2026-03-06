"""
Pytest configuration and fixtures for simulation tests.

This is a TEMPLATE -- fill in the {{ PLACEHOLDERS }} with your
project-specific values before using.

The fixtures follow a pattern:
1. Create a temporary database (or state store)
2. Start the system under test with fake external dependencies
3. Yield the harness to the test
4. Stop the system and clean up

Key principle: use real application code, fake only the external boundary.
"""
import pytest
from typing import Any

# {{ IMPORT YOUR HARNESS }}
# from tests.simulation.harness import SimulationHarness
# {{ IMPORT YOUR CONFIG }}
# from your_project.config import AppConfig


def pytest_configure(config: pytest.Config) -> None:
    """Register simulation marker."""
    config.addinivalue_line(
        "markers",
        "simulation: Integration tests using the simulation harness "
        "(real services, fake external dependencies)",
    )


# {{ UNCOMMENT AND CUSTOMIZE THESE FIXTURES }}

# @pytest.fixture
# def test_config() -> AppConfig:
#     """Create a simulation-specific config with safe limits.
#
#     Key settings:
#     - Small notional sizes (minimize blast radius)
#     - Short timeouts (tests shouldn't wait)
#     - Temp database paths (isolation between tests)
#     """
#     return AppConfig(
#         # {{ YOUR CONFIG FIELDS }}
#     )


# @pytest.fixture
# async def harness(test_config: AppConfig):
#     """Provide a started simulation harness.
#
#     Usage in tests:
#         async def test_something(harness):
#             harness.inject_event({"type": "tick", "price": "100.00"})
#             await harness.process_events()
#             results = harness.query_state()
#             assert results[0]["status"] == "OPEN"
#     """
#     async with SimulationHarness(config=test_config) as h:
#         yield h
