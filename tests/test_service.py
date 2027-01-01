import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

import pytest

from service.__main__ import DEFAULT_HOST, bind_host


def test_default_bind_is_loopback():
    assert DEFAULT_HOST == "127.0.0.1"


@pytest.mark.parametrize("host", ["127.0.0.1", "::1", "172.30.57.3"])
def test_bind_host_accepts_local_addresses(host):
    assert bind_host(host) == host


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "8.8.8.8", "localhost", ""])  # noqa: S104
def test_bind_host_rejects_wildcard_public_and_names(host):
    with pytest.raises(ValueError):
        bind_host(host)


@pytest.fixture
def server():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = os.environ | {"SERVICE_HOST": "127.0.0.1", "SERVICE_PORT": str(port)}
    process = subprocess.Popen([sys.executable, "-m", "service"], env=env)  # noqa: S603
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=1).close()
                break
            except OSError:
                time.sleep(0.1)
        else:
            pytest.fail("server did not start")
        yield f"http://127.0.0.1:{port}"
    finally:
        process.terminate()
        process.wait(timeout=10)


def test_serves_static_page_without_identifying_headers(server):
    with urllib.request.urlopen(server + "/", timeout=5) as response:  # noqa: S310
        assert response.read() == b"Hello from the onion service.\n"
        assert "server" not in response.headers
        assert "date" not in response.headers


@pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json"])
def test_api_docs_are_disabled(server, path):
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(server + path, timeout=5)  # noqa: S310
    assert error.value.code == 404
