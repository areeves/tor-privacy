"""Add, list and revoke Tor v3 onion service clients."""

import argparse
import base64
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ROOT = Path(__file__).resolve().parents[1]
SERVICE_DIR = "/var/lib/tor/onion_service"
AUTH_DIR = f"{SERVICE_DIR}/authorized_clients"
NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")


def _base32(raw: bytes) -> str:
    return base64.b32encode(raw).decode("ascii").rstrip("=")


def generate_keypair() -> tuple[str, str]:
    """Return (private, public) x25519 keys in the base32 form Tor expects."""
    key = X25519PrivateKey.generate()
    return _base32(key.private_bytes_raw()), _base32(key.public_key().public_bytes_raw())


def check_name(name: str) -> str:
    if not NAME.fullmatch(name):
        raise ValueError("name must be 1-32 characters: a-z, 0-9, '_' or '-'")
    return name


def compose(*args: str, stdin: str | None = None) -> str:
    result = subprocess.run(  # noqa: S603
        ["docker", "compose", *args],  # noqa: S607
        cwd=ROOT,
        input=stdin,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    return result.stdout


def in_volume(script: str, *args: str, stdin: str | None = None) -> str:
    """Run a shell snippet against the Tor volume, whether or not Tor is running."""
    return compose(
        "run", "--rm", "--no-deps", "-T", "tor", "sh", "-c", script, "sh", *args, stdin=stdin
    )


def restart_tor() -> None:
    compose("up", "-d", "--build")
    # Tor reads authorized_clients only at start; restarting also drops open circuits.
    compose("restart", "tor")


def onion_address(timeout: float = 60) -> str:
    deadline = time.monotonic() + timeout
    while True:
        try:
            return compose("exec", "-T", "tor", "cat", f"{SERVICE_DIR}/hostname").strip()
        except subprocess.CalledProcessError:
            if time.monotonic() > deadline:
                raise
            time.sleep(1)


def add(name: str, out_dir: Path) -> Path:
    check_name(name)
    out_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    out = out_dir / f"{name}.auth_private"
    if out.exists():
        raise FileExistsError(f"{out} already exists")

    private, public = generate_keypair()
    # noclobber (set -C) refuses to replace an existing client.
    in_volume(
        'set -C; umask 077; mkdir -p "$1" && cat > "$1/$2.auth"',
        AUTH_DIR,
        name,
        stdin=f"descriptor:x25519:{public}\n",
    )
    restart_tor()
    host = onion_address().removesuffix(".onion")

    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as file:
        file.write(f"{host}:descriptor:x25519:{private}\n")
    return out


def list_clients() -> list[str]:
    output = in_volume('for f in "$1"/*.auth; do [ -f "$f" ] && echo "$f"; done; true', AUTH_DIR)
    return sorted(Path(line).stem for line in output.splitlines())


def revoke(name: str) -> None:
    check_name(name)
    if name not in list_clients():
        raise ValueError(f"no client named {name!r}")
    in_volume('rm -- "$1/$2.auth"', AUTH_DIR, name)
    if list_clients():
        restart_tor()
    else:
        # Leave nothing running: Tor would refuse to start without a client.
        compose("stop", "tor")
        print("That was the last client. Tor is stopped until you add another.", file=sys.stderr)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add_parser = commands.add_parser("add", help="authorize a new client")
    add_parser.add_argument("name")
    add_parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path.home() / ".config" / "tor-privacy" / "client_auth",
        help="where to write the client's private key (default: %(default)s)",
    )
    commands.add_parser("list", help="list authorized clients")
    commands.add_parser("revoke", help="remove a client").add_argument("name")
    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            print(f"Private key written to {add(args.name, args.out_dir)}")
        elif args.command == "list":
            print("\n".join(list_clients()))
        else:
            revoke(args.name)
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))
    except subprocess.CalledProcessError as error:
        sys.exit(f"docker compose failed with exit code {error.returncode}")


if __name__ == "__main__":
    main()
