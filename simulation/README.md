# Simulation Test Harness

A generalized framework for simulation testing -- also known as scenario integration tests, replay tests, or behavioral integration tests. The name is not standardized across the industry, but the pattern is consistent: fake at the boundary, real in the middle, assert on final state.

## Where simulation tests sit in the test pyramid

```
         /  E2E  \          Real system, real dependencies, real network
        /----------\        Slow, flaky, expensive to maintain
       / Simulation \       Real system, FAKE boundaries, real DB
      /--------------\      Fast, deterministic, catches semantic bugs
     /   Integration   \    Real modules wired together, mocked edges
    /--------------------\  Medium speed, catches wiring bugs
   /     Unit Tests       \ Single function/class, all deps mocked
  /________________________\ Fast, catches logic bugs in isolation
```

Simulation tests occupy a specific and valuable niche. They are faster and more deterministic than full E2E tests because external dependencies (exchanges, APIs, message brokers) are replaced with fake sources that inject scripted events. But they catch bugs that unit tests miss because the real application code processes those events through the real service layer, writing to a real database.

## The three-part structure

Every simulation test has three parts:

### 1. Fake source (the boundary)

A `FakeSource` publishes scripted events into the system at its external boundary. This is where the system normally receives data from the outside world -- market data feeds, webhook callbacks, message queue subscriptions.

```python
from simulation.adapters.zmq_adapter import ZmqFakeSource

with ZmqFakeSource(address="tcp://127.0.0.1:15557") as source:
    source.run_scenario(events, tick_interval=0.05)
```

The fake source compresses time. Sixty events at 50ms intervals takes 3 seconds of wall clock time, but can represent hours of real-world market activity.

### 2. Real engine (the middle)

The system under test runs with real application code. Real strategy logic, real risk checks, real order management, real database writes. Nothing in the middle is mocked or stubbed.

This is the critical difference from unit tests: the entire service layer is exercised as a connected whole, not as isolated functions.

### 3. DB assertions (the output)

Tests assert on the final database state -- not on mock invocations. This is the single most important design decision in the framework.

```python
# After running the scenario:
rows = db.execute("SELECT status, pnl FROM opportunities WHERE symbol = ?", (symbol,))
assert rows[0]["status"] == "CLOSED"
assert Decimal(rows[0]["pnl"]) > 0, "PnL should be positive for correct entry direction"
```

## The key insight: assert on state, not on mocks

Mocks prove "the function was called." DB assertions prove "the system reached the correct state." These are very different things.

A function can be called with wrong arguments and still appear "called" to a mock. Consider a pricing function that receives `spot_ask` instead of `spot_bid` -- the mock assertion `mock_place_order.assert_called_once()` passes either way. But the database will show a negative PnL when it should be positive.

Mock-based tests answer: "Was the code path executed?"
State-based tests answer: "Did the system produce the correct outcome?"

The second question is the one that matters for production correctness.

## Transport adapters

Choose the adapter that matches how your system receives external events:

### ZMQ (`simulation/adapters/zmq_adapter.py`)

For event-driven systems using ZMQ PUB/SUB messaging. The fake source binds a PUB socket and publishes msgpack-encoded events. Your system connects a SUB socket to the same address.

```python
from simulation.adapters.zmq_adapter import ZmqFakeSource

with ZmqFakeSource(address="tcp://127.0.0.1:15557", topic_field="symbol") as source:
    source.publish({"symbol": "BTCUSDT", "bid": "50000.00", "ask": "50001.00"})
```

Requires: `pip install pyzmq msgpack`

### HTTP (`simulation/adapters/http_adapter.py`)

For webhook-based systems or systems that call external HTTP APIs.

Two components:
- `HttpFakeSource`: sends events as HTTP POST requests to the system under test
- `HttpFakeServer`: records incoming HTTP requests from the system (acts as a fake external API)

```python
from simulation.adapters.http_adapter import HttpFakeSource, HttpFakeServer

# Send events to the system
with HttpFakeSource(target_url="http://localhost:8000/webhook") as source:
    source.publish({"event": "order_filled", "order_id": "123"})

# Record what the system sends out
with HttpFakeServer(port=9999) as server:
    # ... system runs and calls http://localhost:9999/api/orders ...
    requests = server.get_recorded_requests()
    assert requests[0]["method"] == "POST"
```

Requires: no additional dependencies (stdlib only).

### Redis (`simulation/adapters/redis_adapter.py`)

For systems using Redis pub/sub for event distribution.

```python
from simulation.adapters.redis_adapter import RedisFakeSource

with RedisFakeSource(channel="market_events", host="localhost") as source:
    source.publish({"type": "tick", "price": "100.00"})
```

Requires: `pip install redis`

### Custom adapters

Extend `FakeSource` for any other transport. You only need to implement two methods:

```python
from simulation.pattern.fake_source import FakeSource

class MyCustomSource(FakeSource):
    def publish(self, event: dict) -> None:
        # Send event via your transport
        ...

    def close(self) -> None:
        # Clean up resources
        ...
```

The `run_scenario()` method and context manager support are inherited automatically.

## The one test worth writing first

Find the most expensive bug in your project's history. Write a scenario that reproduces the conditions that caused it. Assert on the correct outcome.

This single test provides more value than 100 unit tests for that specific failure class, because:

1. It tests the exact failure mode that already cost you money/time
2. It exercises the full code path, not isolated functions
3. It catches regressions that look syntactically correct but are semantically wrong
4. It documents the bug as an executable specification

If a bug has happened once, it will happen again. The simulation scenario is your permanent regression guard.

## Real-world example: ESC-001

A pricing side inversion in a trading system caused REVERSE entries to calculate at `spot_ask` instead of `spot_bid`. The characteristics of this bug:

- **Syntactically symmetric** with the correct FORWARD path -- the code looked right
- **Passed all unit tests** -- the function was internally consistent
- **Passed code review** -- the reviewer (same model family) had the same blind spots
- **Only caught by cross-family audit** -- a reviewer with different priors noticed the semantic error

A simulation test with a REVERSE entry scenario and a PnL sign assertion would have caught it on the first run:

```python
@pytest.mark.simulation
def test_reverse_entry_pnl_is_positive(harness):
    """ESC-001 regression: REVERSE entry must use spot_bid, not spot_ask.

    If PnL is negative, the pricing side is inverted.
    """
    # Inject market ticks that trigger a REVERSE entry
    harness.inject_scenario(SCENARIO_ESC001_REGRESSION)

    # Wait for processing
    harness.process_all()

    # Assert on DB state
    opportunity = harness.query_latest_opportunity()
    assert opportunity["direction"] == "REVERSE"
    assert Decimal(opportunity["pnl"]) > 0, (
        "REVERSE entry PnL is negative -- pricing side inversion detected. "
        "Check that REVERSE spread uses spot_bid, not spot_ask."
    )
```

The unit test for the spread calculation function passed because the function was internally consistent -- it correctly computed a spread given its inputs. The bug was that the wrong input was passed. Only a test that exercises the full path from market data to database state can catch this class of error.

## File structure

```
simulation/
  pattern/
    fake_source.py         # Abstract base class for fake event sources
    conftest.py            # Pytest fixtures template (customize for your project)
    scenario_template.py   # Scenario definition template with examples
  adapters/
    zmq_adapter.py         # ZMQ PUB/SUB transport adapter
    http_adapter.py        # HTTP webhook transport adapter
    redis_adapter.py       # Redis pub/sub transport adapter
  README.md                # This file
```

## Getting started

1. Copy `pattern/conftest.py` into your test directory and fill in the placeholders
2. Choose the transport adapter that matches your system's external boundary
3. Define your first scenario in `pattern/scenario_template.py` format
4. Write a test that injects the scenario and asserts on database state
5. Start with your most expensive historical bug -- that is the highest-value test
