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
| `scripts/` | Monitoring |
| `tests/` | Tests |

## Development

Lint and tests run in a container:

```sh
docker compose run --rm --build test
```

## How to run

Requires only Docker with Compose. The full guide comes in Milestone 1.5.

Tor will not start until at least one client is authorized, so add one first:

```sh
docker compose build
docker compose run --rm keys add alice    # prints alice's private key once
docker compose up -d
docker compose logs -f tor                # wait for "Bootstrapped 100%"
docker compose exec tor cat /var/lib/tor/onion_service/hostname
```

Open `http://<that address>` in Tor Browser (use `http`, not `https`). When it asks for the private
key, paste the one printed by `add`. You should see `Hello from the onion service.` A new address
can take a few minutes to become reachable.

`docker compose down` stops the stack and keeps the address and clients. `docker compose down -v`
deletes both, and you then need to add clients again.

## Client keys

```sh
docker compose run --rm keys add <name>
docker compose run --rm keys list
docker compose run --rm keys revoke <name>
docker compose restart tor                 # required after add or revoke
```

- **Generation:** an x25519 key pair is made in a container with no network. Only the public key is
  stored. The private key is printed once and cannot be recovered; clear your terminal afterwards.
- **Distribution:** send the key over an end-to-end encrypted channel. Use one key per person or
  device.
- **Using it:** paste the key into Tor Browser, or save the `.auth_private` line (printed once Tor
  has an address) in the directory named by `ClientOnionAuthDir` in a client Tor's `torrc`.
- **Revocation:** `revoke`, then restart Tor. A revoked client keeps access until the restart. With
  no clients left, Tor refuses to start.
- **Rotation:** add a new client name, move the user to it, then revoke the old one.

## Verify that other clients are refused

In a new Tor Browser session (use "New Identity", and do not save the key):

1. Open the address and cancel the key prompt. The page must not load.
2. Enter a made-up or revoked key. The page must not load.
3. Enter the authorized key. The page loads.

## License

MIT
