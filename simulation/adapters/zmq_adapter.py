"""
ZMQ PUB/SUB fake source adapter.

Publishes events as msgpack-encoded messages on a ZMQ PUB socket.
Use when your system subscribes to a ZMQ PUB socket for events.

Requirements:
    pip install pyzmq msgpack

Usage:
    from simulation.adapters.zmq_adapter import ZmqFakeSource

    with ZmqFakeSource(address="tcp://127.0.0.1:15557") as source:
        source.publish({"type": "tick", "symbol": "BTCUSDT", "price": "50000"})
        # or run a full scenario:
        source.run_scenario(events, tick_interval=0.05)

The system under test should connect its ZMQ SUB socket to the same
address before the test starts.

Topic filtering:
    If your system uses ZMQ topic filtering, pass a topic_field parameter
    to specify which dict key to use as the ZMQ topic prefix.
    Default: sends with empty topic (matches all subscribers).
"""
from typing import Any

from simulation.pattern.fake_source import FakeSource

try:
    import zmq
    import msgpack
except ImportError as e:
    raise ImportError(
        f"ZMQ adapter requires pyzmq and msgpack: {e}\n"
        "Install with: pip install pyzmq msgpack"
    ) from e


class ZmqFakeSource(FakeSource):
    """ZMQ PUB socket fake source.

    Binds a PUB socket and publishes events as msgpack-encoded messages.
    The system under test connects a SUB socket to the same address.

    Args:
        address: ZMQ bind address (e.g., "tcp://127.0.0.1:15557")
        topic_field: Optional dict key to use as ZMQ topic prefix.
                     If None, sends with empty topic.
    """

    def __init__(
        self,
        address: str = "tcp://127.0.0.1:15557",
        topic_field: str | None = None,
    ) -> None:
        self._address = address
        self._topic_field = topic_field
        self._ctx = zmq.Context()
        self._socket = self._ctx.socket(zmq.PUB)
        self._socket.bind(address)

    def publish(self, event: dict[str, Any]) -> None:
        """Publish an event as msgpack on the ZMQ PUB socket."""
        payload = msgpack.packb(event, use_bin_type=True)
        if self._topic_field and self._topic_field in event:
            topic = str(event[self._topic_field]).encode()
            self._socket.send_multipart([topic, payload])
        else:
            self._socket.send(payload)

    def close(self) -> None:
        """Close ZMQ socket and context."""
        self._socket.close()
        self._ctx.term()
