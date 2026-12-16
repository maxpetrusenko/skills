"""The app server must heal itself, because a wedged listener fakes a driver bug.

Observed failure: a Python process held 127.0.0.1:8811 without answering HTTP (its
stdout pipe had filled and it blocked). Every run then died with
ERR_EMPTY_RESPONSE, which reads like Playwright breaking rather than a dead server.

The wedged listener is a separate process here on purpose: reaping an in-process
socket would mean killing the test runner, which is exactly what the guard in
common.reap_port prevents.
"""

from __future__ import annotations

import socket
import subprocess
import sys
import textwrap
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.runners import common  # noqa: E402

HOLDER = textwrap.dedent(
    """
    import socket, sys, time
    port = int(sys.argv[1])
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", port))
    sock.listen(8)
    print("ready", flush=True)
    held = []
    while True:
        connection, _ = sock.accept()
        held.append(connection)   # accept forever, answer never
    """
)


def spawn_wedged_listener(port: int) -> subprocess.Popen:
    proc = subprocess.Popen(
        [sys.executable, "-c", HOLDER, str(port)],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    )
    assert proc.stdout.readline().strip() == "ready"
    return proc


def test_app_responds_is_false_for_a_silent_listener():
    port = 8899
    holder = spawn_wedged_listener(port)
    try:
        assert common._port_free(port) is False
        assert common.app_responds(port, timeout_s=0.5) is False
    finally:
        holder.kill()
        holder.wait(timeout=5)


def test_start_app_server_reaps_a_wedged_listener_and_serves():
    port = 8898
    holder = spawn_wedged_listener(port)
    proc = None
    try:
        proc, base_url = common.start_app_server(port=port, timeout_s=20.0)
        assert base_url == f"http://127.0.0.1:{port}/"
        assert holder.poll() is not None, "the wedged listener should have been reaped"
        with urllib.request.urlopen(base_url, timeout=5) as response:
            body = response.read()
            assert response.status == 200
            assert b"<" in body  # the real app, not an empty reply
        # and it still answers a second request (the pipe-buffer failure mode)
        with urllib.request.urlopen(base_url, timeout=5) as second:
            assert second.status == 200
    finally:
        holder.kill()
        if proc is not None:
            try:
                proc.terminate()
            except Exception:
                pass
