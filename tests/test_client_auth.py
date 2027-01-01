import base64
import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ROOT = Path(__file__).parents[1]
GUARD = ROOT / "tor" / "require-client-auth.sh"

spec = importlib.util.spec_from_file_location("client_auth", ROOT / "scripts" / "client_auth.py")
client_auth = importlib.util.module_from_spec(spec)
spec.loader.exec_module(client_auth)


def decode(key):
    return base64.b32decode(key + "====")


def run_guard(directory):
    return subprocess.run(  # noqa: S603
        [shutil.which("sh"), str(GUARD), "echo", "started"],
        env={"CLIENT_AUTH_DIR": str(directory), "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
    )


def valid_line():
    return f"descriptor:x25519:{client_auth.generate_keypair()[1]}\n"


def test_keypair_matches():
    private, public = client_auth.generate_keypair()
    assert len(private) == len(public) == 52
    derived = X25519PrivateKey.from_private_bytes(decode(private)).public_key()
    assert derived.public_bytes_raw() == decode(public)


@pytest.mark.parametrize("name", ["", "../x", "a b", "-a", "A", "a" * 33, "a\n"])
def test_bad_names_are_rejected(name):
    with pytest.raises(ValueError):
        client_auth.check_name(name)


def test_guard_starts_with_a_valid_client(tmp_path):
    (tmp_path / "alice.auth").write_text(valid_line())
    result = run_guard(tmp_path)
    assert result.returncode == 0
    assert result.stdout == "started\n"


def test_guard_refuses_missing_directory(tmp_path):
    assert run_guard(tmp_path / "absent").returncode == 1


def test_guard_refuses_no_clients(tmp_path):
    (tmp_path / "notes.txt").write_text(valid_line())
    assert run_guard(tmp_path).returncode == 1


@pytest.mark.parametrize("content", ["", "junk\n", "descriptor:x25519:SHORT\n", "TWO_LINES"])
def test_guard_refuses_any_invalid_file(tmp_path, content):
    if content == "TWO_LINES":
        content = valid_line() * 2
    (tmp_path / "alice.auth").write_text(valid_line())
    (tmp_path / "bob.auth").write_text(content)
    result = run_guard(tmp_path)
    assert result.returncode == 1
    assert "started" not in result.stdout


def test_add_writes_a_private_key_only_the_owner_can_read(tmp_path, monkeypatch):
    sent = []
    monkeypatch.setattr(client_auth, "in_volume", lambda *a, stdin=None: sent.append(stdin))
    monkeypatch.setattr(client_auth, "restart_tor", lambda: None)
    monkeypatch.setattr(client_auth, "onion_address", lambda: "a" * 56 + ".onion")

    out = client_auth.add("alice", tmp_path)

    host, kind, curve, private = out.read_text().strip().split(":")
    assert (host, kind, curve) == ("a" * 56, "descriptor", "x25519")
    assert out.stat().st_mode & 0o777 == 0o600
    assert private not in sent[0]
    with pytest.raises(FileExistsError):
        client_auth.add("alice", tmp_path)


def test_revoking_the_last_client_stops_tor(monkeypatch):
    clients = ["alice"]
    calls = []
    monkeypatch.setattr(client_auth, "list_clients", lambda: list(clients))
    monkeypatch.setattr(client_auth, "in_volume", lambda *a, **k: clients.clear())
    monkeypatch.setattr(client_auth, "compose", lambda *a, **k: calls.append(a))
    client_auth.revoke("alice")
    assert calls == [("stop", "tor")]
