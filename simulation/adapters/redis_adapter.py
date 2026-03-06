"""
Redis pub/sub fake source adapter.

Publishes events to a Redis channel as JSON-encoded messages.
Use when your system subscribes to Redis channels for events.

Requirements:
    pip install redis

Usage:
    from simulation.adapters.redis_adapter import RedisFakeSource

    with RedisFakeSource(channel="events", host="localhost") as source:
        source.publish({"type": "tick", "price": "100.00"})
        source.run_scenario(events, tick_interval=0.05)

The system under test should subscribe to the same Redis channel
before the test starts.
"""
import json
from typing import Any

from simulation.pattern.fake_source import FakeSource

try:
    import redis
except ImportError as e:
    raise ImportError(
        f"Redis adapter requires redis-py: {e}\n"
        "Install with: pip install redis"
    ) from e


class RedisFakeSource(FakeSource):
    """Redis pub/sub fake source.

    Publishes events as JSON-encoded messages to a Redis channel.

    Args:
        channel: Redis channel name to publish to
        host: Redis host (default "localhost")
        port: Redis port (default 6379)
        db: Redis database number (default 0)
    """

    def __init__(
        self,
        channel: str = "events",
        host: str = "localhost",
        port: int = 6379,
        db: int = 0,
    ) -> None:
        self._channel = channel
        self._client = redis.Redis(host=host, port=port, db=db)

    def publish(self, event: dict[str, Any]) -> None:
        """Publish event as JSON to Redis channel."""
        self._client.publish(self._channel, json.dumps(event))

    def close(self) -> None:
        """Close Redis connection."""
        self._client.close()
