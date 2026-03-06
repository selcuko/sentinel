"""
Generic fake event source for simulation tests.

Pattern:
1. FakeSource binds to a port the system under test subscribes to
2. Test publishes scripted events via run_scenario()
3. System processes events normally (real code, real DB)
4. Test asserts on final DB/state (not on mocks)

This pattern catches bugs that unit tests miss because it tests
behavioral correctness: given this sequence of external events,
does the system end up in the right state?

The key insight: assert on DB/state, not on mocks.
Mocks prove "the function was called." DB assertions prove
"the system reached the correct state." These are very different
things -- a function can be called with wrong arguments and still
appear "called" to a mock.

Adapt for your transport:
- ZMQ:   simulation/adapters/zmq_adapter.py
- HTTP:  simulation/adapters/http_adapter.py
- Redis: simulation/adapters/redis_adapter.py
"""
from abc import ABC, abstractmethod
from typing import Any
import time


class FakeSource(ABC):
    """Abstract base class for fake event sources.

    Subclasses implement the transport-specific publish() and close()
    methods. The run_scenario() method is transport-agnostic.
    """

    @abstractmethod
    def publish(self, event: dict[str, Any]) -> None:
        """Publish a single event to the system under test.

        The event dict should match whatever format your system expects
        at its external boundary. For example:
        - ZMQ: the dict gets msgpack-encoded and sent on a PUB socket
        - HTTP: the dict becomes the JSON body of a POST request
        - Redis: the dict gets JSON-encoded and published to a channel
        """
        ...

    def run_scenario(
        self,
        events: list[dict[str, Any]],
        tick_interval: float = 0.05,
    ) -> None:
        """Publish a sequence of events at tick_interval seconds each.

        Compresses time: 60 events at 0.05s = 3 seconds wall clock,
        representing whatever real-world time span the events cover.

        Args:
            events: Ordered list of event dicts to publish
            tick_interval: Seconds between events (default 50ms)
        """
        for event in events:
            self.publish(event)
            time.sleep(tick_interval)

    @abstractmethod
    def close(self) -> None:
        """Clean up transport resources (sockets, connections, etc.)."""
        ...

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
