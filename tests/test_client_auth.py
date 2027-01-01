import base64
import shutil
import subprocess
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ROOT = Path(__file__).parents[1]
GUARD = ROOT / "tor" / "require-client-auth.sh"
MANAGE = ROOT / "tor" / "client-auth.sh"


def decode(key):
    return base64.b32decode(key + "====")


def public_key():
    raw = X25519PrivateKey.generate().public_key().public_bytes_raw()
    return base64.b32encode(raw).decode().rstrip("=")


def manage(tmp_path, *args):
    return subprocess.run(  # noqa: S603
        [shutil.which("sh"), str(MANAGE), *args],
        env={
            "CLIENT_AUTH_DIR": str(tmp_path / "clients"),
            "HOSTNAME_FILE": str(tmp_path / "hostname"),
            "PATH": "/usr/bin:/bin",
        },
        capture_output=True,
        text=True,
    )


def run_guard(directory):
    return subprocess.run(  # noqa: S603
        [shutil.which("sh"), str(GUARD), "echo", "started"],
        env={"CLIENT_AUTH_DIR": str(directory), "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
    )


def valid_line():
    return f"descriptor:x25519:{public_key()}\n"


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


def test_add_stores_only_the_matching_public_key(tmp_path):
    result = manage(tmp_path, "add", "alice")
    assert result.returncode == 0
    private = result.stdout.strip()
    stored = tmp_path / "clients" / "alice.auth"
    public = stored.read_text().strip().removeprefix("descriptor:x25519:")
    derived = X25519PrivateKey.from_private_bytes(decode(private)).public_key()
    assert derived.public_bytes_raw() == decode(public)
    assert stored.stat().st_mode & 0o777 == 0o600
    assert run_guard(tmp_path / "clients").returncode == 0


def test_add_prints_the_auth_private_line_once_the_address_exists(tmp_path):
    (tmp_path / "hostname").write_text("a" * 56 + ".onion\n")
    private, line = manage(tmp_path, "add", "alice").stdout.split()
    assert line == f"{'a' * 56}:descriptor:x25519:{private}"


def test_add_does_not_replace_a_client(tmp_path):
    manage(tmp_path, "add", "alice")
    before = (tmp_path / "clients" / "alice.auth").read_text()
    assert manage(tmp_path, "add", "alice").returncode == 1
    assert (tmp_path / "clients" / "alice.auth").read_text() == before


def test_list_and_revoke(tmp_path):
    manage(tmp_path, "add", "alice")
    manage(tmp_path, "add", "bob")
    assert manage(tmp_path, "revoke", "alice").returncode == 0
    assert manage(tmp_path, "list").stdout == "bob\n"
    assert manage(tmp_path, "revoke", "alice").returncode == 1


@pytest.mark.parametrize("name", ["", "../x", "a b", "-a", "A", "a" * 33, "a\n", "a\nb"])
def test_bad_names_are_rejected(tmp_path, name):
    assert manage(tmp_path, "add", name).returncode == 1
    assert not list(tmp_path.rglob("*.auth"))
