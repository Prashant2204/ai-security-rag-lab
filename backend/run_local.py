"""Run the single loopback Uvicorn worker with a local analytics companion."""

from contextlib import ExitStack, contextmanager, suppress
import os
import signal
import socket
import subprocess
import sys

import uvicorn

from app.api.analytics import SNAPSHOT_DIRECTORY
from app.generation.diagnostics import relay_development_records


@contextmanager
def capture_live_operations(directory=SNAPSHOT_DIRECTORY):
    with ExitStack() as sockets:
        try:
            receiver, sender = socket.socketpair(type=socket.SOCK_DGRAM)
            sockets.enter_context(receiver)
            sockets.enter_context(sender)
            receiver.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 64 * 1024)
            sender.setblocking(False)
            publisher = subprocess.Popen(
                [sys.executable, "-B", "-m", "evaluation.live_operations", str(receiver.fileno()),
                 str(directory), str(os.getpid())],
                env={"PATH": os.defpath, "HF_HUB_OFFLINE": "1", "LOCAL_LIVE_INFERENCE_ENABLED": "false"},
                pass_fds=(receiver.fileno(),), start_new_session=True,
            )
        except OSError:
            print("Live operations: collector_unavailable", file=sys.stderr)
            yield
            return
        receiver.close()

        try:
            with relay_development_records(sender):
                yield
        finally:
            with suppress(OSError):
                sender.send(b"")
            try:
                status = publisher.wait(timeout=3)
            except subprocess.TimeoutExpired:
                publisher.kill()
                status = publisher.wait()
            if status:
                print("Live operations: collector_stopped", file=sys.stderr)


if __name__ == "__main__":
    # Uvicorn re-raises SIGTERM after shutdown. Unwind the companion context too.
    signal.signal(signal.SIGTERM, lambda signum, _: sys.exit(128 + signum))
    with capture_live_operations():
        uvicorn.run("app.main:app", host="127.0.0.1", port=8000, workers=1, limit_concurrency=8,
                    access_log=False, proxy_headers=False)
