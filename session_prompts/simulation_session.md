---
# How to use this prompt
# 1. Fill in {{ PLACEHOLDERS }} with your project's values
# 2. Add to your project's prompts/ or docs/ directory
# 3. Feed to Claude Code as the session goal — NOT as injected context
#
# Why not as injected context: your CLAUDE.md is the authoritative
# source the PM uses for routing. Feeding a session prompt as context
# alongside CLAUDE.md creates competing instructions. Instead, the PM
# reads the prompt as a file from disk and follows it as a task list.
---

# Simulation Session Prompt

Goal: Build simulation test infrastructure for {{ PROJECT_NAME }} that
catches domain-semantic bugs (pricing errors, PnL sign inversions, state
machine violations) that unit tests with mocks cannot detect.

---

## Step 0: Prerequisites

1. Read `{{ LESSONS_LEARNED_FILE }}` in full. Identify the most expensive
   bug classes — these are the first scenarios to simulate.
2. Read `{{ INDEX_FILE }}` to understand the system architecture.
3. Identify the system boundary: where do external events enter the system?
   This is where fake events will be injected.
4. Identify the state stores: where does the system persist outcomes?
   This is where assertions will be made.
5. Identify the most expensive historical bug. If you have a concrete
   incident (with a commit hash, a lesson ID, or an incident report),
   use it. If not, pick the highest-severity entry from
   `{{ LESSONS_LEARNED_FILE }}` that is semantic (not a process failure).

---

## Step 1: Design the harness

The simulation harness is the infrastructure that lets you run the real
system with fake external inputs and assert on real internal state.

Answer these questions before writing any code:

### 1a. What is the system boundary?

The boundary is the interface between your system and the external world.
Events from outside cross this boundary. Examples:

- A WebSocket connection receiving market data
- A ZMQ socket receiving trade events
- An HTTP endpoint receiving webhook callbacks
- A message queue consuming events from an upstream service

The fake source adapter will operate at this boundary. It will inject
events through the same interface that real events use, so the system
processes them through the full real code path.

### 1b. What transport does the boundary use?

| Transport | Adapter pattern |
|-----------|----------------|
| ZMQ PUB/SUB | Fake publisher on the same topic socket |
| HTTP webhook | Fake HTTP server or direct function call |
| WebSocket | Fake WebSocket server or message injection |
| Redis pub/sub | Fake Redis publisher |
| In-process queue | Direct queue.put() |
| File/DB polling | Write fake data to temp file/DB |

Choose the adapter that matches your system. If your system uses multiple
transports at the boundary, you may need multiple fake source adapters.

### 1c. What state to assert on?

Assertions should be on domain outcomes stored in persistent state.
Examples:

- Database records (orders, positions, PnL entries, state transitions)
- In-memory cache state (if accessible via API or direct reference)
- API responses (if the harness can call the API after event processing)
- Log entries (as a last resort — fragile but sometimes necessary)

Prefer database assertions. They are stable, inspectable, and independent
of display logic.

### 1d. What isolation is needed?

The harness must not corrupt real data. Isolation requirements:

- **Database**: Use temp databases created per test run. Copy schema but
  not data. Delete after test.
- **Network**: Use unique ports or in-process transports to avoid
  colliding with a running instance.
- **Config**: Use a test-specific config that points to temp databases
  and test ports. Do not modify production config.
- **Filesystem**: Use temp directories for any file output. Clean up
  after test.

---

## Step 2: Implement the fake source adapter

The fake source adapter injects events at the system boundary. It must:

1. **Match the real transport protocol.** If the real system receives
   ZMQ multipart messages with a topic frame, the fake source must send
   ZMQ multipart messages with the same topic frame format.

2. **Provide domain-specific inject helpers.** Instead of raw byte
   injection, provide typed helpers:
   ```
   inject_orderbook_update(symbol, bids, asks, timestamp)
   inject_trade_event(symbol, price, quantity, side, timestamp)
   inject_funding_rate(symbol, rate, timestamp)
   ```
   These helpers construct the correct wire format internally.

3. **Support timing control.** Events in a scenario have a logical
   ordering but may need specific timing (e.g., "event B arrives 100ms
   after event A"). The adapter should support:
   - Sequential injection (events processed in order)
   - Timed injection (events injected with specified delays)
   - Batch injection (multiple events injected simultaneously)

4. **Be an async context manager.** Setup and teardown should be handled
   by `async with`:
   ```
   async with FakeSource(config) as source:
       await source.inject_orderbook_update(...)
       await asyncio.sleep(0.1)  # allow processing
       # assert on state
   ```

If the sentinel framework provides a base class in `simulation/adapters/`,
extend it for your specific transport. If not, create one following the
pattern above.

---

## Step 3: Implement the harness

The harness wires the real system services with fake external dependencies.
It must:

1. **Create temp databases** with the real schema but no data. For SQLite:
   ```
   # Create temp DB, apply schema, return path
   ```

2. **Create test config** pointing to temp databases and test ports.

3. **Start the system services** that process events. These are the REAL
   services, not mocks. The whole point of simulation testing is that the
   code under test is the actual production code.

4. **Provide the fake source** for event injection.

5. **Provide DB connections** for assertions. The test reads the temp
   database to verify outcomes.

6. **Implement lifecycle as async context manager:**
   ```
   async with SimulationHarness(config) as harness:
       await harness.source.inject_event(...)
       await harness.wait_for_processing()
       rows = harness.query("SELECT * FROM orders WHERE ...")
       assert len(rows) == 1
   ```

7. **Clean up everything on exit.** Temp databases deleted, services
   stopped, ports released. No state leaks between tests.

---

## Step 4: Write scenario data for the most expensive historical bug

Choose the bug identified in Step 0. Write the scenario as plain data —
a sequence of events that, when processed by the system, should produce
a specific domain outcome.

### Scenario structure

```
Scenario: {{ BUG_ID }} — {{ one-line description }}

Context:
  {{ 2-3 sentences explaining the domain context. Why does this matter?
     What is the financial/operational impact of getting this wrong? }}

Setup:
  {{ Any preconditions — existing positions, config values, etc. }}

Events (in time order):
  1. {{ event type }} — {{ key parameters }}
     # Comment: why this event matters
  2. {{ event type }} — {{ key parameters }}
     # Comment: what the system should do in response
  3. {{ event type }} — {{ key parameters }}
     # Comment: this is where the bug manifests

Expected outcome:
  {{ What should be true in the database/state after all events? }}
  {{ Be specific: "PnL should be negative", "order should be in state X" }}

Bug behavior (what went wrong historically):
  {{ What the system actually did when the bug was present }}
  {{ Why unit tests did not catch it }}
```

Write the scenario data as a plain data structure (list of dicts, dataclass
instances, or similar) that the test can iterate over. Include comments
in the data explaining the domain context. A developer reading the scenario
should understand the domain invariant being tested without reading the
implementation code.

---

## Step 5: Write the test

The test uses the harness fixture, injects scenario events, waits for
processing, and asserts on database state.

Structure:

```
async def test_{{ bug_id }}_regression(harness):
    """
    Regression test for {{ BUG_ID }}: {{ one-line description }}.

    Domain invariant: {{ the rule that must be true }}.

    If this test fails, it means the system is computing {{ X }}
    incorrectly, which would result in {{ financial/operational impact }}.
    """
    # Setup: create any precondition state
    ...

    # Inject events from scenario
    for event in scenario_events:
        await harness.source.inject_event(event)

    # Wait for processing to complete
    await harness.wait_for_processing()

    # Assert on domain outcomes
    result = harness.query("SELECT ... FROM ...")
    assert result.pnl < 0, (
        f"Expected negative PnL for a losing trade, got {result.pnl}. "
        f"This indicates a pricing side inversion (see {{ BUG_ID }})."
    )
```

Key rules for the test:

- **Assert on domain outcomes, not implementation details.** "PnL should
  be negative" is a domain assertion. "spread.close_price should equal
  orderbook.best_bid" is an implementation assertion. Prefer domain.
- **Error messages must explain the domain invariant.** A failing test
  should tell the developer WHAT went wrong in domain terms, not just
  WHAT value was unexpected.
- **One scenario per test function.** Do not combine multiple scenarios
  into one test. Each test should be independently runnable and its
  failure should point to exactly one issue.

---

## Step 6: Run the test, verify it passes

Run the test against the current (correct) codebase:

```
pytest {{ SIMULATION_TEST_DIR }}/test_{{ bug_id }}.py -v
```

The test MUST pass. If it fails on the current codebase:

- The harness setup is wrong (most common)
- The scenario data does not match the current system behavior
- The assertion is incorrect

Debug and fix before proceeding. A simulation test that fails on correct
code is worse than no test — it creates noise that masks real failures.

---

## Step 7: Intentionally reintroduce the bug, verify test fails

This is the critical validation step. It proves the test actually detects
the bug it claims to detect.

1. Temporarily revert the fix for {{ BUG_ID }}. If the fix was a single
   commit, use `git stash` or manually revert the specific lines.
2. Run the test again. It MUST fail.
3. Verify the failure message is clear and points to the correct issue.
4. Restore the correct code: `git checkout -- <file>` or `git stash pop`.
5. Run the test again. It MUST pass.

If the test passes with the bug reintroduced, the test is not testing what
it claims. The scenario is wrong, the assertion is wrong, or the harness
is bypassing the buggy code path. Debug and fix.

This step is non-negotiable. A simulation test that passes with both
correct and incorrect code is verification theater. It provides false
confidence and wastes CI time.

---

## Step 8: Add to CI and commit

1. Add the simulation test to the CI pipeline so it runs on every PR
   or merge to `{{ DEFAULT_BRANCH }}`.
2. Commit the harness, adapter, scenario, and test as separate logical
   commits:
   - Harness infrastructure (if new)
   - Fake source adapter (if new)
   - Scenario data + test for {{ BUG_ID }}
3. Update `{{ LESSONS_LEARNED_FILE }}` for the relevant entry:
   `Enforcement: Simulation test (test_{{ bug_id }}.py)`

---

## Repeating for additional scenarios

After the first scenario is complete and committed, repeat Steps 4-7
for the next most expensive bug class. Each scenario is independent
and follows the same pattern:

1. Write scenario data with domain context comments
2. Write test with domain-level assertions
3. Verify test passes on correct code
4. Verify test fails on buggy code
5. Commit

Aim to cover at least the top 3 most expensive historical bug classes
in a single simulation session. Prioritize by severity and by how
recently the bug occurred (recent bugs indicate active risk areas).

---

## Session close checklist

- [ ] Simulation harness implemented and working
- [ ] Fake source adapter matches real transport protocol
- [ ] At least one scenario written with domain context comments
- [ ] Test passes on correct code
- [ ] Test fails on intentionally buggy code (verified)
- [ ] Test added to CI
- [ ] `{{ LESSONS_LEARNED_FILE }}` updated with simulation enforcement refs
- [ ] All changes committed and pushed
