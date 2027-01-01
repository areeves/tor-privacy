# tor-privacy

A hardened Tor v3 onion service, then an encrypted file dead-drop that runs on it.

**For education and personal use only.**

> Status: Milestone 1.1 (minimal onion service). **No client authorization yet:** anyone who has
> the `.onion` address can connect.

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
| `scripts/` | Key handling and monitoring |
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

Requires Docker with Compose. The full guide comes in Milestone 1.5.

```sh
docker compose up -d --build
docker compose logs -f tor    # wait for "Bootstrapped 100%"
docker compose exec tor cat /var/lib/tor/onion_service/hostname
```

Open `http://<that address>` in Tor Browser (use `http`, not `https`). You should see
`Hello from the onion service.` A new address can take a few minutes to become reachable.

`docker compose down` stops the stack and keeps the address. `docker compose down -v` deletes the
onion keys, and the next start creates a new address.

## License

MIT
