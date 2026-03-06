"""
HTTP webhook fake source adapter.

Starts a local HTTP server that can:
1. Send events as HTTP POST requests to the system under test
2. Receive and record incoming HTTP requests from the system

Use when your system:
- Receives events via HTTP webhooks
- Calls out to HTTP APIs that you want to fake

Requirements:
    No additional dependencies (uses stdlib http.server + urllib)

Usage (sending events to system):
    from simulation.adapters.http_adapter import HttpFakeSource

    with HttpFakeSource(target_url="http://localhost:8000/webhook") as source:
        source.publish({"event": "order_filled", "order_id": "123"})
        source.run_scenario(events, tick_interval=0.1)

Usage (recording requests from system):
    from simulation.adapters.http_adapter import HttpFakeServer

    with HttpFakeServer(port=9999) as server:
        # system calls http://localhost:9999/api/orders
        requests = server.get_recorded_requests()
        assert len(requests) == 1
        assert requests[0]["method"] == "POST"
"""
import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Any
from urllib.request import Request, urlopen

from simulation.pattern.fake_source import FakeSource


class HttpFakeSource(FakeSource):
    """HTTP POST fake source.

    Publishes events by sending HTTP POST requests with JSON bodies
    to a target URL (the system under test's webhook endpoint).

    Args:
        target_url: URL to POST events to
        headers: Optional dict of HTTP headers to include
    """

    def __init__(
        self,
        target_url: str = "http://localhost:8000/webhook",
        headers: dict[str, str] | None = None,
    ) -> None:
        self._target_url = target_url
        self._headers = headers or {"Content-Type": "application/json"}

    def publish(self, event: dict[str, Any]) -> None:
        """Send event as JSON POST to target URL."""
        data = json.dumps(event).encode("utf-8")
        req = Request(
            self._target_url,
            data=data,
            headers=self._headers,
            method="POST",
        )
        urlopen(req, timeout=5)

    def close(self) -> None:
        """No persistent resources to clean up."""
        pass


class _RecordingHandler(BaseHTTPRequestHandler):
    """HTTP handler that records all incoming requests."""

    recorded: list[dict[str, Any]] = []

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        self.recorded.append({
            "method": "POST",
            "path": self.path,
            "headers": dict(self.headers),
            "body": json.loads(body) if body else None,
        })
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"status": "ok"}')

    def do_GET(self):
        self.recorded.append({
            "method": "GET",
            "path": self.path,
            "headers": dict(self.headers),
            "body": None,
        })
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"status": "ok"}')

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass


class HttpFakeServer:
    """HTTP server that records incoming requests.

    Use this to capture and assert on requests your system makes
    to external HTTP APIs.

    Args:
        port: Port to listen on
    """

    def __init__(self, port: int = 9999) -> None:
        self._port = port
        self._handler = type(
            "Handler",
            (_RecordingHandler,),
            {"recorded": []},
        )
        self._server = HTTPServer(("127.0.0.1", port), self._handler)
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            daemon=True,
        )
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        if self._thread:
            self._thread.join(timeout=5)

    def get_recorded_requests(self) -> list[dict[str, Any]]:
        return list(self._handler.recorded)

    def clear(self) -> None:
        self._handler.recorded.clear()

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *_):
        self.stop()
