"""Localhost event bus. Any tool can integrate by POSTing to /event.

The custom header is required so that web pages cannot trigger the buddy:
a browser must preflight such a request, and the preflight is never allowed.
"""
import json
import os
import threading
import urllib.request
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "127.0.0.1", 47821
HEADER = "X-Claude-Buddy"
TYPES = ("done", "test", "settings", "quit")
_MAX_BODY = 4096


@dataclass
class Event:
    type: str = "done"
    source: str = "unknown"
    message: str = ""
    kind: str = ""


class _Handler(BaseHTTPRequestHandler):
    timeout = 3

    def do_POST(self):
        try:
            if self.path != "/event" or self.headers.get(HEADER) != "1":
                return self._reply(403)
            length = int(self.headers.get("Content-Length", 0))
            if not 0 <= length <= _MAX_BODY:
                return self._reply(413)
            body = json.loads(self.rfile.read(length) or b"{}")
            event = Event(str(body.get("type", "done")),
                          str(body.get("source", "unknown"))[:40],
                          str(body.get("message", ""))[:40],
                          str(body.get("kind", ""))[:12])
            if event.type not in TYPES:
                return self._reply(400)
        except (ValueError, AttributeError):
            return self._reply(400)
        self.server.sink(event)
        self._reply(204)

    def _reply(self, status):
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):  # pythonw has no stderr
        pass


class _Server(ThreadingHTTPServer):
    # The port doubles as a single-instance lock. Elsewhere than Windows,
    # reuse only skips the wait after a restart; two listeners still clash.
    allow_reuse_address = os.name != "nt"
    daemon_threads = True


def serve(sink, port=PORT):
    """Start listening; raises OSError if another instance owns the port."""
    server = _Server((HOST, port), _Handler)
    server.sink = sink
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def send(event_type="done", source="manual", message="", port=PORT, kind=""):
    """Deliver an event to a running buddy. Returns False if none answers."""
    request = urllib.request.Request(
        "http://%s:%d/event" % (HOST, port),
        data=json.dumps({"type": event_type, "source": source,
                         "message": message, "kind": kind}).encode(),
        headers={HEADER: "1", "Content-Type": "application/json"},
    )
    # Ignore system proxies: this must stay on the local machine.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=1.5):
            return True
    except OSError:
        return False
