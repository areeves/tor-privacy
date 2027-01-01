"""Run the backend with `python -m service`."""

import ipaddress
import os

import uvicorn

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000


def bind_host(value: str) -> str:
    """Accept only a literal loopback or private IP address, never a wildcard."""
    address = ipaddress.ip_address(value)
    if address.is_unspecified or not address.is_private:
        raise ValueError(f"refusing to listen on {value!r}: use a loopback or private IP")
    return value


def main() -> None:
    uvicorn.run(
        "service.app:app",
        host=bind_host(os.environ.get("SERVICE_HOST", DEFAULT_HOST)),
        port=int(os.environ.get("SERVICE_PORT", DEFAULT_PORT)),
        server_header=False,
        date_header=False,
        access_log=False,
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()
