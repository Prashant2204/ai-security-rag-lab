"""Publish the local Advisor's recent diagnostics from a private inherited socket."""

from datetime import UTC, datetime
import json
import os
from pathlib import Path
import socket
import sys
import time

from app.generation.diagnostics import MAX_DEVELOPMENT_RECORD_BYTES
from evaluation.analytics_snapshot import publish_snapshot
from evaluation.trace_summary import trace_identity


MAX_REQUESTS = 512
PUBLISH_INTERVAL_SECONDS = 1.0


class LiveOperations:
    def __init__(self, directory):
        self.directory = directory
        self.requests = {}
        self.dirty = False
        self.error = None

    def receive(self, data):
        if len(data) > MAX_DEVELOPMENT_RECORD_BYTES:
            return
        try:
            event = json.loads(data)
            kind, request_id = trace_identity(event)
        except (ValueError, RecursionError):
            return

        if request_id not in self.requests:
            if len(self.requests) == MAX_REQUESTS:
                del self.requests[next(iter(self.requests))]
            self.requests[request_id] = {}
        records = self.requests[request_id]
        if kind not in records:
            records[kind] = (datetime.now(UTC), event)
            self.dirty = True

    def publish(self):
        if not self.dirty:
            return
        entries = [entry for request in self.requests.values() for entry in request.values()]
        timestamps, records = zip(*entries)
        window = {"start": min(timestamps).isoformat(), "end": max(timestamps).isoformat()}
        try:
            publish_snapshot(list(records), cohort="local_operational", window=window, directory=self.directory)
        except OSError:
            self._report_error("write_failed")
            return  # Keep the bounded capture and retry on the next tick.
        except (ValueError, RecursionError):
            self._report_error("invalid_capture")
            self.requests.clear()  # A bad batch cannot poison future publications.
        else:
            self.error = None
        self.dirty = False

    def _report_error(self, code):
        if code != self.error:
            print(f"Live operations: {code}", file=sys.stderr, flush=True)
            self.error = code


def collect(receiver, directory, parent_pid):
    capture = LiveOperations(directory)
    next_publish = time.monotonic() + PUBLISH_INTERVAL_SECONDS
    while os.getppid() == parent_pid:
        receiver.settimeout(max(next_publish - time.monotonic(), 0.001))
        try:
            data = receiver.recv(MAX_DEVELOPMENT_RECORD_BYTES + 1)
        except TimeoutError:
            pass
        else:
            if not data:  # The launcher sends an empty datagram on orderly shutdown.
                break
            capture.receive(data)
        if time.monotonic() >= next_publish:
            capture.publish()
            next_publish = time.monotonic() + PUBLISH_INTERVAL_SECONDS
    capture.publish()


if __name__ == "__main__":
    with socket.socket(fileno=int(sys.argv[1])) as receiver:
        collect(receiver, Path(sys.argv[2]), int(sys.argv[3]))
