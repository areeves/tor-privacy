# tor-privacy

A hardened Tor v3 onion service, then an encrypted file dead-drop that runs on it.

**For education and personal use only.**

> Status: Milestone 1.2 (client authorization). Only clients holding an authorized key can connect.

## Documentation

- [Proposal and milestones](docs/tor-privacy-projects-proposal.md)
- [Decisions](docs/decisions.md)
- [Architecture](docs/architecture.md)
- [Infrastructure threat model](docs/threat-model-infrastructure.md)
- [Application threat model](docs/threat-model-application.md)

## Layout

| Path | Contents |
|------|----------|
| `service/` | FastAPI backend |
| `client/` | CLI client |
| `tor/` | Tor configuration |
| `scripts/` | Client keys and monitoring |
| `tests/` | Tests |

## Development

Requires [uv](https://docs.astral.sh/uv/).

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv build
```

## How to run

Requires Docker with Compose and [uv](https://docs.astral.sh/uv/). The full guide comes in
Milestone 1.5.

Tor will not start until at least one client is authorized, so add one first. This builds and
starts the stack too:

```sh
uv run python scripts/client_auth.py add alice
docker compose logs -f tor    # wait for "Bootstrapped 100%"
docker compose exec tor cat /var/lib/tor/onion_service/hostname
```

Open `http://<that address>` in Tor Browser (use `http`, not `https`). When it asks for the private
key, paste the last field of `~/.config/tor-privacy/client_auth/alice.auth_private` (the part after
`x25519:`). You should see `Hello from the onion service.` A new address can take a few minutes to
become reachable.

`docker compose down` stops the stack and keeps the address and clients. `docker compose down -v`
deletes both, and you then need to add clients again.

## Client keys

```sh
uv run python scripts/client_auth.py add <name>      # new key pair; restarts Tor
uv run python scripts/client_auth.py list
uv run python scripts/client_auth.py revoke <name>   # restarts Tor
```

- **Generation:** an x25519 key pair is made on the host. Only the public key goes into the Tor
  volume. The private key is written once, with mode 0600, and cannot be recovered from the service.
- **Distribution:** `add` generates the private key on the service host. Give the `.auth_private`
  file to its user over an end-to-end encrypted channel or removable media, then delete your copy.
  Use one key per person or device.
- **Using it:** paste the key into Tor Browser, or put the file in the directory named by
  `ClientOnionAuthDir` in a client Tor's `torrc`.
- **Revocation:** `revoke` removes the public key and restarts Tor. Revoking the last client stops
  Tor.
- **Rotation:** add a new client name, move the user to it, then revoke the old one.

## Verify that other clients are refused

In a new Tor Browser session (use "New Identity", and do not save the key):

1. Open the address and cancel the key prompt. The page must not load.
2. Enter a made-up or revoked key. The page must not load.
3. Enter the authorized key. The page loads.

## License

MIT
